"""python3 -m unittest -v test_contest        a quarter of a minute, 1 GB in $TMPDIR

What contest.py adds to run.py: which entries may take part, how they are built, what a job says, and when there is a score. Scores are worked out by hand."""
import contextlib, json, os, random, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
import contest, scene

BOXED = bool(shutil.which("bwrap"))
HEAD = "freq_mhz,drift_hz_s,score\\n"
NOTHING = f"printf '{HEAD}' > \"$2\"\n"                                 # an entry that finds nothing


def made(**files):
    """A folder with these files, and a run.sh if none is given. A name like `a__sh` stands for a.sh."""
    folder = Path(tempfile.mkdtemp(dir=TMP.name))
    for name, text in {"run.sh": NOTHING, **{name.replace("__", "."): text for name, text in files.items()}}.items():
        if text is None: continue
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(text if isinstance(text, bytes) else text.encode())
    return str(folder)


def one(secret, *leads, best=True, wrong={}, tree="old", mine="new"):
    """What a part would say of scenes in which the best has 12 points for each kind (of 36 in a scene), and the entry this many more for wide signals. `wrong` says what
    failed: {name: (scenes, scenes with odd signals)}. `tree` and `mine` are what git calls the best and the entry."""
    n, names = len(leads), ("entry", "best") if best else ("entry",)
    by_kind = {name: {"thin": 12 * n, "wide": 12 * n + (sum(leads) if name == "entry" else 0), "pulsed": 12 * n, "strong": 0, "slow": 0, "fitful": 36} for name in names}
    return dict(secret=secret, counts=True, scenes=n, odd=1, points=by_kind, lead=sum(leads), lead_squared=sum(d * d for d in leads), slowest_s=dict.fromkeys(names, 40.0),
                sources={name: dict(commit=f"{t}-commit", tree=t) for name, t in zip(names, (mine, tree))}, wrong={name: failed(*wrong.get(name, (0, 0))) for name in names})


def failed(scenes, odd, why="no list"): return dict(scenes=scenes, odd=odd, why=[why] * (scenes + odd > 0))


def job(entry, *more):
    """What one job says, and its log, from a process of its own as on GitHub: box.run waits for all children, and the pool of workers may leave one."""
    out = tempfile.mktemp(dir=TMP.name)
    done = subprocess.run([sys.executable, f"{contest.run.HERE}/contest.py", "part", out, entry, *([] if BOXED else ["--no-sandbox"]), *more], check=True, capture_output=True, text=True, timeout=90)
    return {**json.loads(Path(out).read_text()), "log": done.stdout + done.stderr}


class Total(unittest.TestCase):
    def test_a_clear_lead_gives_the_score_of_the_entry(self):
        # Leads of 10, 8, 12 and 10 of 108 points: the mean is 10 / 108 = 0.0926. They spread by sqrt(8 / 3) = 1.633, so the standard error is 1.633 / 2 / 108 = 0.00756,
        # and four of them are 0.0302. The entry has 36 + 10 of 108 in a scene: 0.4259.
        got = contest.total([one("a", 10, 8), one("b", 12, 10)])
        self.assertEqual((got["score"], got["lead"], got["standard_error"], got["needed"], got["scenes"]), (0.4259, 0.0926, 0.0076, 0.0302, 4))
        self.assertEqual((got["best"]["score"], got["secrets"], got["counts"]), (0.3333, ["a", "b"], True))
        self.assertEqual(got["entry"]["kinds"], {"thin": 0.3333, "wide": 0.6111, "pulsed": 0.3333})      # 12 of 36, and 12 + 10 of 36
        self.assertEqual([(got[name]["commit"], got[name]["tree"]) for name in ("entry", "best")], [("new-commit", "new"), ("old-commit", "old")])

    def test_it_only_counts_if_every_part_does(self):
        parts = [one("a", 10, 8), one("b", 12, 10)]
        parts[1]["counts"] = False
        self.assertIs(contest.total(parts)["counts"], False)

    def test_a_lead_that_may_be_luck_gives_none(self):
        # 10, -6, 14 and 2: the mean is 5 / 108 = 0.0463, but they spread by sqrt(236 / 3) = 8.869. Four standard errors are 4 * 8.869 / 2 / 108 = 0.1642.
        got = contest.total([one("a", 10, -6), one("b", 14, 2)])
        self.assertEqual((got["score"], got["lead"], got["needed"]), (None, 0.0463, 0.1642))
        self.assertIn("leads the best so far by 4.63 points on the same 4 scenes and needs 16.42", got["verdict"])

    def test_a_small_lead_gives_none_however_sure_it_is(self):
        self.assertIsNone(contest.total([one("a", 1, 1), one("b", 1, 1)])["score"])                 # 1 / 108 is 0.93 points
        self.assertEqual(contest.total([one("a", *[1, 2] * 200), one("b", *[1, 2] * 200)])["needed"], 0.01)        # 1.39 points, and four errors are 0.07
        self.assertEqual(contest.total([one("a", *[1, 2] * 200), one("b", *[1, 2] * 200)])["score"], 0.3472)       # 37.5 / 108

    def test_the_best_again_gives_none(self):
        self.assertIsNone(contest.total([one("a", 0, 0), one("b", 0, 0)])["score"])

    def test_without_a_best_the_score_is_that_of_the_entry(self):
        got = contest.total([one("a", 0, 0, best=False), one("b", 0, 0, best=False)])
        self.assertEqual((got["score"], got["entry"]["odd"]), (0.3333, {"strong": 0, "slow": 0, "fitful": 1}))
        self.assertNotIn("lead", got)

    def test_the_best_may_fail_in_ten_scenes_that_count_and_in_all_the_others(self):
        """With more than ten a person has to look. So a best that fails now and then does not stop everybody (README.md, "If the best so far fails")."""
        for here, there, score in ((5, 5, 0.7963), (5, 6, None), (0, 11, None)):
            got = contest.total([one("a", 50, 50, wrong={"best": (here, 1)}), one("b", 50, 50, wrong={"best": (there, 1)})])
            with self.subTest((here, there)):
                self.assertEqual((got["score"], got["best"]["wrong"], "look" in got), (score, failed(here + there, 2), score is None))
        self.assertIn("NO SCORE. A PERSON HAS TO LOOK AT THE BEST SO FAR. It failed in 11 of 4 scenes: no list", got["verdict"])

    def test_the_verdict_says_how_often_the_best_failed(self):
        """Scenes with odd signals count here too, as a new best failed in none of them either. From five on it is a warning."""
        for scenes, odd, said in ((0, 0, "a score"), (1, 0, "a score. The best so far failed in 1 of 6 scenes"), (2, 2, "a score. The best so far failed in 4 of 6 scenes"),
                                  (4, 1, "a score. WARNING: the best so far failed in 5 of 6 scenes, and in none when it became the best")):
            got = contest.total([one("a", 50, 50, wrong={"best": (scenes, odd)}), one("b", 50, 50)])
            with self.subTest((scenes, odd)): self.assertEqual((got["verdict"], got["score"]), (said, 0.7963))
        self.assertRegex(contest.total([one("a", 0, 0, wrong={"best": (1, 0)}), one("b", 0, 0)])["verdict"], "^NO SCORE. It leads .* errors[.] The best so far failed in 1 of 6 scenes$")

    def test_an_entry_that_fails_once_is_no_new_best(self):
        for scenes, odd in ((1, 0), (0, 1)):
            for best in (True, False):
                got = contest.total([one("a", 50, 50, best=best), one("b", 50, 50, best=best, wrong={"entry": (scenes, odd)})])
                with self.subTest((scenes, odd, best)):
                    self.assertEqual((got["score"], got["entry"]["score"]), (None, 0.7963))
                    self.assertIn("NO SCORE. The entry failed in 1 of 6 scenes, and a new best may not fail at all: no list", got["verdict"])

    def test_if_the_best_changes_during_a_run_there_is_no_score(self):
        """What git calls its files counts, and not the commit: main may move on for other reasons."""
        parts, why = [one("a", 50, 50), one("b", 50, 50)], "NO SCORE. Another program became the best while this run was on"
        self.assertEqual(contest.total(parts, dict(commit="later", tree="old"))["score"], 0.7963)
        self.assertIn(why, (got := contest.total(parts, dict(commit="later", tree="newer")))["verdict"])
        self.assertIsNone(got["score"])
        self.assertIn(why, contest.total([one("a", 50, 50), one("b", 50, 50, tree="newer")], dict(commit="later", tree="newer"))["verdict"])

    def test_parts_that_do_not_belong_together(self):
        for why, parts in (("same secret", [one("a", 1, 1), one("a", 1, 1)]), ("not alike", [one("a", 1, 1), one("b", 1, 1, 1)]), ("not alike", [one("a", 1, 1), one("b", 1, 1, best=False)]), ("not alike", [one("a", 1, 1), one("b", 1, 1, mine="newer")])):
            with self.subTest(why), self.assertRaisesRegex(contest.Refused, why): contest.total(parts)
        with self.assertRaisesRegex(contest.Refused, "not compared with the best"): contest.total([one("a", 1, 1, best=False)], dict(commit="c", tree="old"))

    def test_exit_codes_and_the_number_of_jobs(self):
        with tempfile.TemporaryDirectory(dir=TMP.name) as tmp:
            for name, p in (("a", one("a", 50, 50)), ("b", one("b", 50, 51)), ("same", one("c", 0, 0)), ("bad", one("d", 50, 51, wrong={"best": (11, 0)})),
                            ("liar", one("e", 50, 51, wrong={"entry": (1, 0, contest.LOOK)}))):
                Path(tmp, name).write_text(json.dumps(p))
            def code(*parts): return subprocess.run([sys.executable, contest.__file__, "total", "score.json", *parts, "--jobs", "2"], cwd=tmp, capture_output=True).returncode
            self.assertEqual([code("a", "b"), code("same", "b"), code("liar", "b"), code("bad", "b"), code("a")], [0, 1, 1, 2, 1])
            self.assertEqual(json.loads(Path(tmp, "score.json").read_text())["score"], None)        # of ("bad", "b"): the last call wrote nothing


class Sums(unittest.TestCase):
    def test_points_are_added_up_and_no_scene_can_be_told(self):
        # A signal found before the first false alarm is worth 3, after two of them 1, and nothing after three
        def row(i, name, kind, rank, problem=""): return ["s", i, name, kind, "9", "1", "0", rank, "12.5" if i else "40.0", problem]
        rows = [row(0, "entry", "thin", 0), row(0, "entry", "wide", 2), row(0, "best", "thin", 1), row(0, "best", "wide", ""), row(1, "entry", "thin", 3), row(1, "entry", "wide", ""),
                row(1, "best", "thin", 0), row(1, "best", "wide", 0), row(2, "entry", "slow", "", "exit code 1: ::error::\nno"), row(2, "best", "slow", 0)]
        self.assertEqual(contest.add_up(rows), dict(
            scenes=2, odd=1, points=dict(entry=dict(thin=3, wide=1, slow=0), best=dict(thin=5, wide=3, slow=3)), lead=(4 - 2) + (0 - 6), lead_squared=4 + 36,
            slowest_s=dict(entry=40.0, best=40.0), wrong=dict(entry=failed(0, 1, "exit code 1: :?error:? no"), best=failed(0, 0))))

    def test_a_scene_in_which_the_best_fails_is_a_lead_of_0(self):
        """And what the best says then is not told to others, only how it failed."""
        def row(i, name, kind, rank, problem=""): return ["s", i, name, kind, "9", "1", "0", rank, "9.0", problem]
        rows = [row(0, "entry", "thin", 0), row(0, "best", "thin", 2), row(0, "best", "wide", 2)]
        for i, why in ((1, "exit code 1: buy my program"), (2, "longer than 300 s"), (3, "the list is not CSV: buy it")): rows += [row(i, "entry", "thin", 0), row(i, "best", "thin", "", why), row(i, "best", "wide", "", why)]
        rows += [row(4, "entry", "slow", 0), row(4, "best", "slow", "", "exit code 7: do")]
        got = contest.add_up(rows)
        self.assertEqual((got["scenes"], got["lead"], got["lead_squared"], got["points"]["entry"]["thin"]), (4, 3 - 2, 1, 12))
        self.assertEqual(got["wrong"], dict(entry=failed(0, 0), best=dict(scenes=3, odd=1, why=["exit code 1", "exit code 7", "longer than 300 s", "the list is not CSV"])))

    def test_an_entry_cannot_speak_to_github(self):
        for text in ("::set-output name=score::1", "##[set-output name=score]1", "a\r\n::stop-commands::x\n", "\x1b[31m::error::\u202e"):
            said = contest.plain(text)
            self.assertFalse("::" in said or "#" in said or not said.isprintable() or not said.isascii(), said)
        self.assertEqual(contest.plain("exit code 1: No such file: '/entry/find'"), "exit code 1: No such file: '/entry/find'")


class Check(unittest.TestCase):
    def test_what_is_refused(self):
        rng = random.Random(1)
        weights = "".join(rng.choices("0123456789abcdef", k=110_000))                               # 110 kB of text that holds 55 kB of numbers
        for why, files in {"no run.sh": {"run.sh": None, "a": ""}, "not text": {"model": b"\x80\x04\x95"}, "larger than 200000": {"a.py": "x = 1\n" * 40_000}, "compressed": {"a.py": weights},
                           # The same numbers in the names of folders, 200 characters each
                           "50000|200000 bytes": {"/".join([f"{i}", *(weights[k:k + 200] for k in range(1000 * i, 1000 * i + 1000, 200))]) + "/a": "" for i in range(110)},
                           "a.txt has the name|.gitattributes has": {".gitattributes": "a.txt export-ignore\n", "a.txt": "a"}, "sub/.gitattributes has": {"sub/.gitattributes": ""}, ".gitkeep/a has|.gitkeep has": {".gitkeep/a": ""},
                           "a\\?b has a character in its name that nobody can see: U\\+200B": {"a\u200bb": ""}, "a b(/c)? has a character in its name that nobody can see: U\\+000A": {"a\nb/c": ""}}.items():
            with self.subTest(why): self.refused(why, files)

    def test_characters_that_nobody_can_see(self):
        # Controls, a carriage return alone, spaces of other widths, joiners, writing directions, tags, and the ones that Unicode calls ignorable though they are letters or marks
        for c in "\0\x0b\x1b\r\x85\u00a0\u00ad\u200b\u200d\u202e\u2028\u3000\ufeff\U000e0041" + "\u034f\u115f\u17b4\u180b\u2800\u3164\ufe00\uffa0\U000e0100":
            with self.subTest(hex(ord(c))): self.refused(f"a.py has a character that nobody can see: U\\+{ord(c):04X}", {"a.py": f"x = '{c}'"})

    def refused(self, why, files):
        """As a folder, and as a commit."""
        folder = made(**files)
        with self.assertRaisesRegex(contest.Refused, why): contest.check(contest.read(folder))
        with commits(files) as (commit,), self.assertRaisesRegex(contest.Refused, why): contest.check(contest.read(commit))

    def test_links_are_refused(self):
        for name, to in (("run.sh", "/etc/passwd"), ("folder", "/etc"), ("nowhere", "none")):
            folder = made(**{"run.sh": None if name == "run.sh" else NOTHING})
            os.symlink(to, f"{folder}/{name}")
            with self.subTest(name), self.assertRaisesRegex(contest.Refused, "is a link"): contest.read(folder)
            with self.subTest(name), commits(folder) as (commit,), self.assertRaisesRegex(contest.Refused, "is a link"): contest.read(commit)
        os.symlink(made(), link := f"{TMP.name}/link")
        for path in (link, f"{link}/"):
            with self.assertRaisesRegex(contest.Refused, "is a link"): contest.read(path)
        with commits(link) as (commit,), self.assertRaisesRegex(contest.Refused, "has no folder"): contest.read(commit)

    def test_what_may_take_part(self):
        here = Path(contest.__file__).parent
        size, packed = contest.check(contest.read(made(**{"search.py": (here / "search.py").read_text(), "sub/a.txt": "for \u00e4 and \u03c3\n\tand \u732b\r\n", "git.txt": ""})))
        self.assertLess(size, 10_000)
        self.assertLess(packed, 5_000)                                                              # the plain search is a tenth of what is allowed
        contest.check(contest.read(str(here / "entry")))

    def test_a_commit_gives_what_the_folder_holds(self):
        files = {"run.sh": NOTHING, "sub/more/a.txt": "\u732b\r\n", "$Id$": "$Format:%H$ $Id$\n", "n" * 200 + "/\u00e4": ""}
        with commits(files, {"run.sh": "1"}, files) as names:
            self.assertEqual(contest.read(names[0]), {k: v.encode() for k, v in files.items()})
            self.assertEqual(contest.read(names[0]), contest.read(made(**files)))
            first, other, again = map(contest.source, names)
            self.assertEqual((first["commit"], first["tree"] == again["tree"], first["tree"] == other["tree"], first["commit"] == again["commit"]), (names[0][len("commit:"):], True, False, False))
            for none in ("commit:", "commit:nothing", "commit:--all", "commit:HEAD^^^"):
                with self.subTest(none), self.assertRaisesRegex(contest.Refused, "^git rev-parse"): contest.read(none)
        for none in ("", f"{TMP.name}/none"):
            with self.assertRaisesRegex(contest.Refused, "no folder"): contest.read(none)


@contextlib.contextmanager
def commits(*entries):
    """A repository with a commit for each of these entries, one after the other. An entry is {name: text}, or a path to copy from. Gives commit:COMMIT for each."""
    with tempfile.TemporaryDirectory(dir=TMP.name) as repo:
        find, names = Path(repo, "bench/challenge/find"), []
        shutil.copytree(contest.run.HERE, find, ignore=shutil.ignore_patterns("study", "entry", "__pycache__", "*.md"))
        shutil.copy(contest.run.box.__file__, find.parent)
        def git(*words): return subprocess.run(["git", "-C", repo, "-c", "user.name=a", "-c", "user.email=a@example.org", "-c", "commit.gpgsign=false", *words], check=True, capture_output=True, text=True).stdout.strip()
        git("init", "-q")
        for entry in entries:
            if (find / "entry").is_symlink(): (find / "entry").unlink()
            shutil.rmtree(find / "entry", ignore_errors=True)
            shutil.copytree(made(**entry), find / "entry") if isinstance(entry, dict) else shutil.copytree(entry, find / "entry", symlinks=True) if not os.path.islink(entry) else os.symlink("/etc", find / "entry")
            git("add", "-Af"); git("commit", "-q", "--allow-empty", "-m", "x")
            names.append("commit:" + git("rev-parse", "HEAD"))
        with mock.patch.object(contest.run, "HERE", str(find)): yield names


COMPILED = {
    "cc": dict(build__sh="cc -O2 -Wall -Werror -o find find.c -lm\n", find__c="""#include <stdio.h>
int main(int n, char **a) { FILE *f = fopen(a[2], "w"); return !f || fprintf(f, "freq_mhz,drift_hz_s,score\\n1413,0,1\\n") < 0 || fclose(f); }"""),
    "c++": dict(build__sh="c++ -O2 -o find find.cc\n", find__cc="""#include <fstream>
int main(int n, char **a) { std::ofstream(a[2]) << "freq_mhz,drift_hz_s,score\\n1413,0,1\\n"; }"""),
    "rustc": dict(build__sh="rustc -O find.rs\n", find__rs="""fn main() { std::fs::write(std::env::args().nth(2).unwrap(), "freq_mhz,drift_hz_s,score\\n1413,0,1\\n").unwrap() }"""),
    "blood": dict(build__sh="mkdir src && mv *.blood src && cd src && blood build -o ../find\n", package__blood='Package {\n    name: "find"\n    entry: "find.main"\n}\n', main__blood="""namespace find

pub fn main() needs { std.sys.Env, std.sys.Fs } fails { std.sys.IoError } {
    let a = std.os.args()
    std.sys.write_text(a[1], "freq_mhz,drift_hz_s,score\\n1413,0,1\\n")?
}
""")}


@unittest.skipUnless(BOXED, "there is no sandbox to test")
class Sandbox(unittest.TestCase):
    def lists(self, folder):
        """How many rows an entry lists, and what went wrong."""
        with tempfile.TemporaryDirectory(dir=TMP.name) as tmp:
            os.mkdir(f"{tmp}/scene")
            rows, _, problem = contest.run.ask(f"x=folder:{contest.build(contest.read(folder))}", f"{tmp}/scene", 20)
        return len(rows), problem

    def test_programs_are_built_without_a_network_and_run_without_a_compiler_of_ours(self):
        for compiler, files in COMPILED.items():
            with self.subTest(compiler):
                if not shutil.which(compiler): self.skipTest(f"no {compiler}")
                self.assertEqual(self.lists(made(run__sh='exec /entry/find "$@"\n', **files)), (1, ""))
        net = f"[ $(grep -c : /proc/net/dev) = 1 ] && [ ! -e {TMP.name} ] && touch built\n"         # only the loopback, and no files of ours
        self.assertEqual(self.lists(made(build__sh=net, run__sh=f"[ -e /entry/built ] && {NOTHING}")), (0, ""))

    def test_a_build_that_fails_or_takes_too_long_is_refused(self):
        with self.assertRaisesRegex(contest.Refused, "exit code 3: no :\\?tool"): contest.build(contest.read(made(build__sh="echo no ::tool; exit 3")))
        with self.assertRaisesRegex(contest.Refused, "longer than 1 s"): contest.build(contest.read(made(build__sh="sleep 30")), limit=1)

    def test_a_build_may_leave_links_and_folders_that_nobody_can_open(self):
        self.assertEqual(self.lists(made(build__sh="ln -s /etc/passwd a; ln -s none b; mkdir c && touch c/d && chmod 0 c\n")), (0, ""))

    def test_the_commands_of_the_system_work(self):
        """awk is a link to a link on Ubuntu."""
        self.assertEqual(self.lists(made(run__sh=f"awk 'BEGIN {{ exit 0 }}' && {NOTHING}")), (0, ""))

    def test_an_entry_cannot_change_itself(self):
        self.assertIn("ead-only file system", self.lists(made(run__sh="touch /entry/seen"))[1])

    def test_no_program_can_see_whether_it_is_the_best(self):
        """Otherwise the best could play worse when it has to defend itself, and its author could win again. All times are 0, also of what build.sh made."""
        look = r"""import filecmp, glob, os, re, sys
def read(p):
    try: return open(p, "rb").read().decode(errors="replace")
    except OSError: return ""
seen = [read(p) for p in sorted(glob.glob("/proc/[0-9]*/cmdline") + glob.glob("/proc/[0-9]*/environ") + ["/proc/self/mountinfo", "/proc/self/cgroup"])]
same = [filecmp.cmp("/entry/run.sh", os.environ["PYTHONPATH"] + "/entry/run.sh", False), read("/entry/built").strip()]
times = {t for d in ("/entry", os.environ["PYTHONPATH"] + "/entry") for p in [d, *glob.glob(d + "/**", recursive=True)] for t in (os.stat(p).st_mtime, os.stat(p).st_atime)}
seen += [os.getcwd(), *sys.argv, *sorted(p for d in ("/", "/entry", "/scans", "/tmp") for p in os.listdir(d)), *(str(os.stat(p).st_mode) for p in ("/entry", "/entry/run.sh", "/entry/sub", "/entry/sub/a"))]
text = re.sub("tmp[a-z0-9_]{8}", "TMP", " ".join(seen))
import hashlib; sys.exit(f"{same} {times} " + " ".join(w for w in ("best", "TMP/entry", "folder:") if w in text.replace("the best", "")) + hashlib.sha256(re.sub(r"\b\d+\b", "N", text).encode()).hexdigest())"""
        folder = made(**{"look.py": look, "run.sh": 'exec python3 /entry/look.py "$@"\n', "sub/a": "", "build.sh": f"cmp run.sh '{contest.run.HERE}/entry/run.sh' && mkdir more && touch more/b && echo same > built\n"})
        other = shutil.copytree(folder, f"{folder}2")
        for path in (other, f"{other}/run.sh", f"{other}/sub"): os.chmod(path, 0o700); os.utime(path, (5, 5))
        out = tempfile.mktemp(dir=TMP.name)
        code = "import contest, json, sys; contest.add_up = lambda rows: dict(rows=rows); json.dump(contest.part(*sys.argv[1:3], 2, 0), open(sys.argv[3], 'w'))"      # the result itself says less
        subprocess.run([sys.executable, "-c", code, folder, other, out], cwd=contest.run.HERE, check=True, timeout=90)
        said = {(r[2], r[9]) for r in json.loads(Path(out).read_text())["rows"]}
        self.assertEqual(sorted(name for name, _ in said), ["best", "entry"])
        self.assertEqual(len({why for _, why in said}), 1, said)
        self.assertRegex(said.pop()[1], r"^exit code 1: \[True, 'same'\] \{0.0\} [0-9a-f]{64}$")

    def test_only_names_and_what_is_in_the_files_get_into_the_build(self):
        folder = made(**{"sub/a": "", "b": ""})
        for path in (folder, f"{folder}/sub", f"{folder}/sub/a", f"{folder}/run.sh"): os.chmod(path, 0o777); os.utime(path, (5, 5))
        built = contest.build(contest.read(folder))
        mode = {p: os.stat(f"{built}/{p}").st_mode for p in ("", "b", "run.sh", "sub", "sub/a")}
        self.assertEqual((mode["run.sh"], mode["sub/a"], mode[""] & 0o777, mode["sub"] & 0o022), (mode["b"], mode["b"], 0o700, 0))
        self.assertEqual({t for p in mode for t in (os.stat(f"{built}/{p}").st_mtime, os.stat(f"{built}/{p}").st_atime)}, {0.0})


class Part(unittest.TestCase):
    def test_a_job_draws_its_own_secret_and_says_nothing_of_single_scenes(self):
        parts = [job(made(), "--scenes", "1", "--odd", "1") for _ in range(2)]
        self.assertEqual(len({p["secret"] for p in parts}), 2)
        for p in parts:
            self.assertEqual(len(bytes.fromhex(p["secret"])), 32)
            self.assertEqual(p["log"], f"1 scenes and 1 with odd signals are searched. Their secret was {p['secret']}\n")
            self.assertEqual({k: v for k, v in p.items() if k not in ("secret", "slowest_s", "log")},
                             dict(counts=False, sources=dict(entry=dict(folder=True)), scenes=1, odd=1, points=dict(entry=dict.fromkeys((*scene.KINDS, *scene.ODD), 0)), lead=0, lead_squared=0, wrong=dict(entry=failed(0, 0))))

    def test_without_a_sandbox_it_stops_at_once(self):
        for what in (["check"], ["part", f"{TMP.name}/none.json"]):
            done = subprocess.run([sys.executable, contest.__file__, *what, f"{TMP.name}/no-folder"], capture_output=True, text=True, env={**os.environ, "PATH": TMP.name})
            with self.subTest(what): self.assertRegex(done.stderr, "^(There is no bubblewrap|The sandbox was only tried on x86-64).* --no-sandbox$")

    def parts(self, times=1, scenes=1, **real):
        """What happens in jobs that build and search nothing: ("build", NAME, seconds), ("secret",) and ("search", {name: seconds}) in their order. The files `who` tell the programs apart."""
        seen, draw = [], contest.run.scenes
        def build(files, sandbox, limit): seen.append(("build", files["who"].decode(), limit)); return tempfile.mkdtemp(dir=TMP.name)
        def drawn(*a): seen.append(("secret",)); return draw(*a)
        def compare(new, programs, workers, limit, **more): seen.append(("search", {p.split("=")[0]: limit[p] for p in programs})); return []
        with mock.patch.object(contest, "build", build), mock.patch.object(contest.run, "compare", compare), mock.patch.object(contest.run, "scenes", drawn):
            for _ in range(times): contest.part(made(who="entry"), made(who="best"), scenes, 0)
        return seen

    def test_the_best_so_far_may_take_half_as_long_again(self):
        """200 s for a scene and 120 s for build.sh are for an entry (README.md)."""
        seen = self.parts()
        self.assertEqual((sorted(seen[:2]), seen[-1]), ([("build", "best", 180), ("build", "entry", 120)], ("search", {"entry": 200, "best": 300})))

    def test_the_secret_is_drawn_after_both_programs_are_built(self):
        self.assertEqual([what for what, *_ in self.parts()], ["build", "build", "secret", "search"])

    def test_who_is_built_first_and_who_searches_first_is_drawn(self):
        """Each time anew. Of the 8 ways that a job with two times four scenes can go, one is missing in 100 jobs with a chance of 8 (7/8)^100, 1 in 80,000."""
        seen = [who if what == "build" else next(iter(who)) for what, who, *_ in (s for s in self.parts(100, 8) if s != ("secret",))]
        self.assertEqual(len({(seen[k], *seen[k + 2:k + 4]) for k in range(0, len(seen), 4)}), 8)

    def test_it_says_which_of_the_two_programs_is_refused(self):
        """Of the best so far only that. A person has to look, and it is nobody else's affair what is in it."""
        with self.assertRaisesRegex(contest.Refused, "^there is no run.sh$"): contest.part(made(run__sh=None), made(), 1, 0)
        with self.assertRaisesRegex(contest.Look, "^It is not allowed or does not build: python3 contest.py check [^ ]+$"): contest.part(made(), made(run__sh=None), 1, 0)

    def test_a_run_from_commits(self):
        """As on GitHub: a part, and the sum. Here the best so far is changed in the end, or was never there."""
        with commits({"best.txt": ""}, {"entry.txt": ""}, {"run.sh": None, "a": ""}, {"run.sh": None}) as (best, entry, none, empty), tempfile.TemporaryDirectory(dir=TMP.name) as tmp:
            def call(*words):
                done = subprocess.run([sys.executable, f"{contest.run.HERE}/contest.py", *words, *([] if BOXED or words[0] == "total" else ["--no-sandbox"])], cwd=tmp, capture_output=True, text=True, timeout=90)
                return done.returncode, (done.stdout + done.stderr).strip().splitlines()[-1]
            self.assertEqual(call("part", "part.json", entry, "--best", best, "--scenes", "2", "--odd", "0")[0], 0)
            got = json.loads(Path(tmp, "part.json").read_text())
            self.assertEqual((got["counts"], got["sources"]), (BOXED, dict(entry=contest.source(entry), best=contest.source(best))))
            self.assertRegex(" ".join(map(str, call("total", "score.json", "part.json", "--best", best))), "^1 NO SCORE. It leads the best so far by 0.00 points on the same 2 scenes")
            self.assertRegex(" ".join(map(str, call("total", "score.json", "part.json", "--best", entry))), "^1 NO SCORE. Another program became the best")
            self.assertEqual(call("part", "part.json", entry, "--scenes", "1", "--odd", "0", "--secret", "07")[0], 0)
            self.assertEqual([json.loads(Path(tmp, "part.json").read_text())[k] for k in ("counts", "secret")], [False, "07"])           # scenes made again do not count
            for wrong in (none, empty, "commit:", ""):
                with self.subTest(wrong): self.assertRegex(" ".join(map(str, call("part", "none.json", entry, "--best", wrong))), f"^2 NO SCORE. {contest.LOOK} It is not allowed or does not build")
            self.assertRegex(" ".join(map(str, call("part", "none.json", none, "--best", best))), "^1 NO SCORE. there is no run.sh")
            self.assertRegex(" ".join(map(str, call("check", none))), "^1 NO SCORE. there is no run.sh")
            self.assertFalse(os.path.exists(f"{tmp}/none.json"))


def setUpModule():
    global TMP
    TMP = tempfile.TemporaryDirectory()


def tearDownModule(): TMP.cleanup()


if __name__ == "__main__": unittest.main()
