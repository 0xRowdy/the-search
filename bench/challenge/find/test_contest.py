"""python3 -m unittest -v test_contest        a quarter of a minute, 1 GB in $TMPDIR

What contest.py adds to run.py: which entries may take part, how they are built, what a job says, and when there is a score. Scores are worked out by hand."""
import json, os, random, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
import contest, scene

BOXED = bool(shutil.which("bwrap"))
HEAD = "freq_mhz,drift_hz_s,score\\n"
NOTHING = f"printf '{HEAD}' > \"$2\"\n"                                 # an entry that finds nothing


def made(**files):
    """A folder with these files, and a run.sh if none is given. A name like `a__sh` stands for a.sh."""
    folder = Path(tempfile.mkdtemp(dir=TMP.name))
    for name, text in {"run__sh": NOTHING, **files}.items():
        if text is not None: (folder / name.replace("__", ".")).write_bytes(text if isinstance(text, bytes) else text.encode())
    return str(folder)


def one(secret, *leads, best=True, wrong={}):
    """What a part would say of scenes in which the best has 12 points for each kind (of 36 in a scene), and the entry this many more for wide signals."""
    n, names = len(leads), ("entry", "best") if best else ("entry",)
    by_kind = {name: {"thin": 12 * n, "wide": 12 * n + (sum(leads) if name == "entry" else 0), "pulsed": 12 * n, "strong": 0, "slow": 0, "fitful": 36} for name in names}
    return dict(secret=secret, counts=True, scenes=n, odd=1, points=by_kind, lead=sum(leads), lead_squared=sum(d * d for d in leads), slowest_s=dict.fromkeys(names, 40.0), wrong=wrong)


def job(entry, *more):
    """What one job says, and its log, from a process of its own as on GitHub: box.run waits for all children, and the pool of workers may leave one."""
    out = tempfile.mktemp(dir=TMP.name)
    done = subprocess.run([sys.executable, contest.__file__, "part", out, entry, *([] if BOXED else ["--no-sandbox"]), *more], check=True, capture_output=True, text=True, timeout=90)
    return {**json.loads(Path(out).read_text()), "log": done.stdout + done.stderr}


class Total(unittest.TestCase):
    def test_a_clear_lead_gives_the_score_of_the_entry(self):
        # Leads of 10, 8, 12 and 10 of 108 points: the mean is 10 / 108 = 0.0926. They spread by sqrt(8 / 3) = 1.633, so the standard error is 1.633 / 2 / 108 = 0.00756,
        # and four of them are 0.0302. The entry has 36 + 10 of 108 in a scene: 0.4259.
        got = contest.total([one("a", 10, 8), one("b", 12, 10)])
        self.assertEqual((got["score"], got["lead"], got["standard_error"], got["needed"], got["scenes"]), (0.4259, 0.0926, 0.0076, 0.0302, 4))
        self.assertEqual((got["best"]["score"], got["secrets"], got["counts"]), (0.3333, ["a", "b"], True))
        self.assertEqual(got["entry"]["kinds"], {"thin": 0.3333, "wide": 0.6111, "pulsed": 0.3333})      # 12 of 36, and 12 + 10 of 36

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

    def test_if_the_best_fails_nothing_counts(self):
        got = contest.total([one("a", 50, 50), one("b", 50, 51, wrong={"best": dict(scenes=1, why=["longer than 300 s"])})])
        self.assertIsNone(got["score"])
        self.assertIn("A PERSON HAS TO LOOK AT THE BEST SO FAR. Something went wrong with it: longer than 300 s", got["verdict"])

    def test_if_the_entry_fails_in_a_scene_the_others_count(self):
        got = contest.total([one("a", 50, 50), one("b", 50, 50, wrong={"entry": dict(scenes=3, why=["no list"])})])
        self.assertEqual((got["score"], got["entry"]["wrong"]), (0.7963, dict(scenes=3, why=["no list"])))

    def test_parts_that_do_not_belong_together(self):
        for why, parts in (("same secret", [one("a", 1, 1), one("a", 1, 1)]), ("not alike", [one("a", 1, 1), one("b", 1, 1, 1)]), ("not alike", [one("a", 1, 1), one("b", 1, 1, best=False)])):
            with self.subTest(why), self.assertRaisesRegex(contest.Refused, why): contest.total(parts)

    def test_exit_codes_and_the_number_of_jobs(self):
        with tempfile.TemporaryDirectory(dir=TMP.name) as tmp:
            for name, p in (("a", one("a", 50, 50)), ("b", one("b", 50, 51)), ("same", one("c", 0, 0)), ("bad", one("d", 50, 51, wrong={"best": dict(scenes=1, why=["x"])}))):
                Path(tmp, name).write_text(json.dumps(p))
            def code(*parts): return subprocess.run([sys.executable, contest.__file__, "total", "score.json", *parts, "--jobs", "2"], cwd=tmp, capture_output=True).returncode
            self.assertEqual([code("a", "b"), code("same", "b"), code("bad", "b"), code("a")], [0, 1, 2, 1])
            self.assertEqual(json.loads(Path(tmp, "score.json").read_text())["score"], None)        # of ("bad", "b"): the last call wrote nothing


class Sums(unittest.TestCase):
    def test_points_are_added_up_and_no_scene_can_be_told(self):
        # A signal found before the first false alarm is worth 3, after two of them 1, and nothing after three
        def row(i, name, kind, rank, problem=""): return ["s", i, name, kind, "9", "1", "0", rank, "12.5" if i else "40.0", problem]
        rows = [row(0, "entry", "thin", 0), row(0, "entry", "wide", 2), row(0, "best", "thin", 1), row(0, "best", "wide", ""), row(1, "entry", "thin", 3), row(1, "entry", "wide", ""),
                row(1, "best", "thin", 0), row(1, "best", "wide", 0), row(2, "entry", "slow", 0), row(2, "best", "slow", "", "exit code 1: ::error::\nno")]
        self.assertEqual(contest.add_up(rows), dict(
            scenes=2, odd=1, points=dict(entry=dict(thin=3, wide=1, slow=3), best=dict(thin=5, wide=3, slow=0)), lead=(4 - 2) + (0 - 6), lead_squared=4 + 36,
            slowest_s=dict(entry=40.0, best=40.0), wrong=dict(best=dict(scenes=1, why=["exit code 1: :?error:? no"]))))

    def test_an_entry_cannot_speak_to_github(self):
        for text in ("::set-output name=score::1", "##[set-output name=score]1", "a\r\n::stop-commands::x\n", "\x1b[31m::error::\u202e"):
            said = contest.plain(text)
            self.assertFalse("::" in said or "#" in said or not said.isprintable() or not said.isascii(), said)
        self.assertEqual(contest.plain("exit code 1: No such file: '/entry/find'"), "exit code 1: No such file: '/entry/find'")


class Check(unittest.TestCase):
    def test_what_is_refused(self):
        rng = random.Random(1)
        weights = "".join(rng.choices("0123456789abcdef", k=110_000))                               # 110 kB of text that holds 55 kB of numbers
        for why, files in {"no run.sh": dict(run__sh=None), "not text": dict(model=b"\x80\x04\x95"), "nobody can see: U\\+200B": dict(a__py="x = '\u200b'"),
                           "nobody can see: U\\+0000": dict(a__py="a\0b"), "nobody can see: U\\+E0041": dict(a__py="# \U000e0041"), "larger than 200000": dict(a__py="x = 1\n" * 40_000),
                           "compressed": dict(a__py=weights)}.items():
            with self.subTest(why), self.assertRaisesRegex(contest.Refused, why): contest.check(made(**files))
        for name in ("run.sh", "folder"):
            folder = made(run__sh=None)
            os.symlink("/etc/passwd" if name == "run.sh" else "/etc", f"{folder}/{name}")
            with self.subTest(name), self.assertRaisesRegex(contest.Refused, "is a link"): contest.check(folder)

    def test_what_may_take_part(self):
        here = Path(contest.__file__).parent
        size, packed = contest.check(made(search__py=(here / "search.py").read_text(), a__txt="for \u00e4 and \u03c3\n\tand \u732b\r\n"))
        self.assertLess(size, 10_000)
        self.assertLess(packed, 5_000)                                                              # the plain search is a tenth of what is allowed
        contest.check(str(here / "entry"))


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
            rows, _, problem = contest.run.ask(f"x=folder:{contest.build(folder)}", f"{tmp}/scene", 20)
        return len(rows), problem

    def test_programs_are_built_without_a_network_and_run_without_a_compiler_of_ours(self):
        for compiler, files in COMPILED.items():
            with self.subTest(compiler):
                if not shutil.which(compiler): self.skipTest(f"no {compiler}")
                self.assertEqual(self.lists(made(run__sh='exec /entry/find "$@"\n', **files)), (1, ""))
        net = f"[ $(grep -c : /proc/net/dev) = 1 ] && [ ! -e {TMP.name} ] && touch built\n"         # only the loopback, and no files of ours
        self.assertEqual(self.lists(made(build__sh=net, run__sh=f"[ -e /entry/built ] && {NOTHING}")), (0, ""))

    def test_a_build_that_fails_or_takes_too_long_is_refused(self):
        with self.assertRaisesRegex(contest.Refused, "exit code 3"): contest.build(made(build__sh="exit 3"))
        with self.assertRaisesRegex(contest.Refused, "longer than 1 s"): contest.build(made(build__sh="sleep 30"), limit=1)

    def test_the_commands_of_the_system_work(self):
        """awk is a link to a link on Ubuntu."""
        self.assertEqual(self.lists(made(run__sh=f"awk 'BEGIN {{ exit 0 }}' && {NOTHING}")), (0, ""))

    def test_an_entry_cannot_change_itself(self):
        self.assertIn("ead-only file system", self.lists(made(run__sh="touch /entry/seen"))[1])

    def test_no_program_can_see_whether_it_is_the_best(self):
        """Otherwise the best could play worse when it has to defend itself, and its author could win again."""
        look = r"""import filecmp, glob, os, re, sys
def read(p):
    try: return open(p, "rb").read().decode(errors="replace")
    except OSError: return ""
seen = [read(p) for p in sorted(glob.glob("/proc/[0-9]*/cmdline") + glob.glob("/proc/[0-9]*/environ") + ["/proc/self/mountinfo", "/proc/self/cgroup"])]
same = [filecmp.cmp("/entry/run.sh", os.environ["PYTHONPATH"] + "/entry/run.sh", False), read("/entry/built").strip()]
seen += [os.getcwd(), *sys.argv, *sorted(p for d in ("/", "/entry", "/scans", "/tmp") for p in os.listdir(d)), *(str(os.stat(p).st_mode) for p in ("/entry", "/entry/run.sh"))]
text = re.sub("tmp[a-z0-9_]{8}", "TMP", " ".join(seen))
import hashlib; sys.exit(f"{same} " + " ".join(w for w in ("best", "TMP/entry", "folder:") if w in text.replace("the best", "")) + hashlib.sha256(re.sub(r"\b\d+\b", "N", text).encode()).hexdigest())"""
        folder = made(look__py=look, run__sh='exec python3 /entry/look.py "$@"\n', build__sh=f"cmp run.sh '{contest.run.HERE}/entry/run.sh' && echo same > built\n")
        got = job(folder, "--best", shutil.copytree(folder, f"{folder}2"), "--scenes", "2", "--odd", "0")["wrong"]
        self.assertEqual(got["entry"], got["best"])
        self.assertEqual((got["best"]["scenes"], len(got["best"]["why"])), (2, 1))
        self.assertRegex(got["best"]["why"][0], r"^exit code 1: \[True, 'same'\] [0-9a-f]{64}$")


class Part(unittest.TestCase):
    def test_a_job_draws_its_own_secret_and_says_nothing_of_single_scenes(self):
        parts = [job(made(), "--scenes", "1", "--odd", "1") for _ in range(2)]
        self.assertEqual(len({p["secret"] for p in parts}), 2)
        for p in parts:
            self.assertEqual(len(bytes.fromhex(p["secret"])), 32)
            self.assertEqual(p["log"], f"1 scenes and 1 with odd signals are searched. Their secret was {p['secret']}\n")
            self.assertEqual({k: v for k, v in p.items() if k not in ("secret", "slowest_s", "log")},
                             dict(counts=BOXED, scenes=1, odd=1, points=dict(entry=dict.fromkeys((*scene.KINDS, *scene.ODD), 0)), lead=0, lead_squared=0, wrong={}))
        self.assertFalse(job(made(), "--scenes", "1", "--odd", "0", "--secret", "07")["counts"])

    def test_without_a_sandbox_it_stops_at_once(self):
        for what in (["check"], ["part", f"{TMP.name}/none.json"]):
            done = subprocess.run([sys.executable, contest.__file__, *what, f"{TMP.name}/no-folder"], capture_output=True, text=True, env={**os.environ, "PATH": TMP.name})
            with self.subTest(what): self.assertRegex(done.stderr, "^(There is no bubblewrap|The sandbox was only tried on x86-64).* --no-sandbox$")

    def test_the_best_so_far_may_take_half_as_long_again(self):
        """200 s for a scene and 120 s for build.sh are for an entry (README.md)."""
        said = {}
        def build(folder, sandbox, limit): said[f"build {folder}"] = limit; return tempfile.mkdtemp(dir=TMP.name)
        def compare(new, programs, workers, limit, **more): said.update((p.split("=")[0], limit[p]) for p in programs); return []
        with mock.patch.object(contest, "build", build), mock.patch.object(contest.run, "compare", compare): contest.part("E", "B", 1, 0)
        self.assertEqual(said, {"build E": 120, "build B": 180, "entry": 200, "best": 300})

    def test_it_says_which_of_the_two_programs_is_refused(self):
        for entry, best, why in ((made(run__sh=None), made(), "The entry: there is no run.sh"), (made(), made(run__sh=None), "The best so far: there is no run.sh")):
            with self.assertRaisesRegex(contest.Refused, why): contest.part(entry, best, 1, 0)


def setUpModule():
    global TMP
    TMP = tempfile.TemporaryDirectory()


def tearDownModule(): TMP.cleanup()


if __name__ == "__main__": unittest.main()
