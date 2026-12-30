"""Tests of the harness, in 20 seconds.   THE_SEARCH=<the program> python3 test_speed.py     (on a Mac: NO_SANDBOX=1)

`Reports` runs the real program on small scans: two coarse channels with four tones. `Runs` has shell scripts in place of programs, and `Rules`
only says what programs did. `Best` and `Build` have scratch repositories, and `Build` a compiler that only copies. `Processor` has made-up computers.
"""
import base64, contextlib, hashlib, io, json, os, shutil, subprocess, sys, tempfile, unittest
from unittest import mock

import numpy as np

import make_scans, score

PROGRAM = os.path.abspath(os.environ["THE_SEARCH"])
SANDBOX = not os.environ.get("NO_SANDBOX")
SEED = bytes(range(32))
# (channel at the start, channels per spectrum, S/N on the target, S/N elsewhere)
TONES = [(20000, 0.7, 40, 0), (50000, -1.9, 25, 25), (90000, 3.0, 60, 0), (110000, 0.0, 200, 200)]


def few_tones(seed, turn):
    on = np.arange(make_scans.SCANS) % 2 == 0
    return 2, [(np.array([c + 0.0]), np.array([v]), np.where(on, a, b)[None, :] + 0.0, None) for c, v, a, b in TONES], []


class Small(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.enterClassContext(mock.patch.object(make_scans, "sky", few_tones))
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)

    def program(self, script, name="candidate"):
        path = os.path.join(self.folder.name, name)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + script)
        os.chmod(path, 0o755)
        return path


class Reports(Small):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.scans = make_scans.make(SEED, os.path.join(cls.folder.name, "scans"))
        cls.report = score.run(PROGRAM, cls.scans, 2, SANDBOX)[0]

    def judge(self, script=None, scans=1):
        """What the harness says of the real program, or of a script in its place."""
        return score.score(self.program(script) if script else PROGRAM, PROGRAM, [SEED] * (scans + 1), 2, SANDBOX, say=lambda *a, **k: None)

    def printing(self, report):
        """What is wrong with a program that prints this whatever it is given, as far as the cadence goes."""
        r = self.judge("base64 -d <<'END'\n" + base64.encodebytes(report).decode() + "END\n")
        return [w for w in r["wrong"] if w.startswith("a cadence: ")]

    def test_the_tones_are_where_the_generator_put_them(self):
        """The band falls from 1340.543511 MHz in steps of 187.5 / 64 / 65,536 MHz, and 90,000 of them are 4.023314 MHz."""
        near = [t for t in self.report.decode().split('"summary":"A tone at ')[1:] if t.startswith("1336.5201")]
        self.assertEqual(len(near), 1)
        self.assertIn("drifting by -117.", near[0][:60])        # 3 channels of 44.7 Hz in 1.1409 s

    def test_a_seed_gives_the_same_scans_on_every_machine(self):
        """The digest that Linux on x64 and macOS on arm64 gave, with NumPy 2.5.5."""
        with open(self.scans[0], "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest()[:16], "08edc9b2b7418438")

    def test_accepts_the_unchanged_program(self):
        with mock.patch.object(score, "SLOWER", 100):       # on a busy computer one of two equal searches can take much longer. The limit has a test of its own
            r = self.judge(scans=2)
        self.assertEqual((r["valid"], r["wrong"]), (True, []))
        self.assertGreater(r["runs"][0]["candidate"]["cpu_s"], 0.05)       # of the program, and not only of the sandbox around it

    def test_accepts_another_day_and_version_and_nothing_else(self):
        """What comes after them counts as well."""
        made = b',"made":{"on":"2030-01-31","version":"9.9.9"}'
        start, _, rest = self.report.partition(b',"made":{')
        end = rest.partition(b"}")[2]
        self.assertIn(b'"ceilings"', end)
        self.assertEqual(self.printing(start + made + end), [])
        whole = start + made + end
        for bad in (start + end[:-2] + made + b"}\n", whole[:-1], whole + b"\n",          # `made` in another place, a report cut short, one that goes on
                    start + made + end[:-2] + b',"more":1}\n', start + made + b"}\n", start + made + end.replace(b"[", b"[1", 1)):
            self.assertIn("byte ", self.printing(bad)[0])
        for bad in (start + end, start + made + made + end, start + made.replace(b"9.9.9", b"9" * 41) + end, start + made.replace(b"2030-01-31", b"today") + end):
            self.assertIn("no report", self.printing(bad)[0])

    def test_rejects_one_changed_byte(self):
        at = self.report.index(b"S/N ", len(self.report) // 2) + 4       # the first digit of an S/N
        bad = self.report[:at] + bytes([(self.report[at] - 47) % 10 + 48]) + self.report[at + 1:]
        self.assertEqual(self.printing(self.report), [])
        self.assertIn(f"byte {at} of", self.printing(bad)[0])

    def test_rejects_a_report_without_one_tone(self):
        a = self.report.index(b'{"id":"radio-')
        b = self.report.index(b'{"id":"radio-', a + 1)
        self.assertIn("byte ", self.printing(self.report[:a] + self.report[b:])[0])

    def test_rejects_a_program_that_fails_or_says_nothing(self):
        self.assertIn("exit 3", self.judge("exit 3")["wrong"][0])
        r = self.judge("true")
        self.assertEqual((r["valid"], r["score"]), (False, None))

    def test_stops_a_program_that_takes_too_long(self):
        old, score.LIMIT = score.LIMIT, 1
        self.addCleanup(setattr, score, "LIMIT", old)
        with self.assertRaisesRegex(RuntimeError, r"exit -9 after 1\.\d s"):
            score.run(self.program("exec sleep 30"), self.scans, 2, SANDBOX)

    @unittest.skipUnless(SANDBOX, "there is no sandbox to test")
    def test_the_sandbox_keeps_nothing_and_shows_nothing(self):
        """What a run leaves behind is gone in the next, it is alone with the scans, and what it starts ends with it."""
        script = """echo left > /tmp/left 2>/dev/null; echo left > /scans/left 2>/dev/null; echo left > /dev/shm/left
        (sleep 30; echo late) & disown
        echo "home:$(ls /home /root 2>/dev/null | wc -l) net:$(grep -c : /proc/net/dev) processes:$(ls /proc | grep -c '^[0-9]')"
        """
        first = 'echo "left:$(cat /tmp/left /scans/left /dev/shm/left 2>/dev/null)"\n'
        r = self.judge(first + script)
        self.assertLess(r["cadence"]["candidate"]["ms"], 5000)
        self.assertEqual(len(r["wrong"]), 2)
        for wrong in r["wrong"]:
            self.assertIn("left:\\nhome:0 net:1 processes:", wrong)


class Runs(Small):
    """What one run of a program may do and see. The programs are scripts that print something."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.scans = make_scans.make(SEED, os.path.join(cls.folder.name, "scans"), which=[0])

    def run_it(self, script, threads=2):
        return score.run(self.program(script), self.scans, threads, SANDBOX)[0].decode()

    def test_it_gets_the_threads_that_were_asked_for_and_no_other_variable(self):
        with mock.patch.dict(os.environ, {"A_SECRET": "of the runner"}):
            said = self.run_it("echo $BLOOD_THREADS; env\n", 3)
        self.assertEqual(said[:2], "3\n")
        self.assertNotIn("A_SECRET", said)

    @unittest.skipUnless(SANDBOX, "there is no sandbox to test")
    def test_it_cannot_change_the_scans(self):
        script = """f=$(echo /scans/*); echo x >> $f && echo changed; rm -f $f && echo removed; touch /scans/new && echo added; echo end"""
        with open(self.scans[0], "rb") as f:
            before = f.read()
        self.assertEqual(self.run_it(script), "end\n")
        with open(self.scans[0], "rb") as f:
            self.assertEqual(f.read(), before)

    def test_it_may_print_64_mib_and_no_more(self):
        self.assertEqual(len(self.run_it("head -c 67108864 /dev/zero")), 1 << 26)
        with self.assertRaisesRegex(RuntimeError, "exit"):
            self.run_it("head -c 67108865 /dev/zero")

    def test_time_and_memory_are_those_of_the_program(self):
        clock = score.run(self.program("sleep 0.3; printf -v x %300000000s; echo\n"), self.scans, 2, SANDBOX)[1]
        self.assertTrue(300 <= clock["ms"] < 3000, clock)
        self.assertTrue(280 < clock["peak_mib"] < 700, clock)              # 286 MiB, once or twice


class Rules(unittest.TestCase):
    """What a scoring makes of what the programs did. They are only pretended to have run, so all figures are exact."""

    def judge(self, scans=1, seeds=None, changed=lambda: False, **programs):
        """Of each program, a function of (threads, scans searched, how many scans before) that gives what differs from: says "same", 1000 ms, 100 MiB."""
        self.made, self.ran = [], []

        def make(seed, folder, threads, which, turn=None):
            os.makedirs(folder)
            self.made.append((seed, list(which), turn))
            return [os.path.join(folder, str(i)) for i in which]

        def run(name, files, threads, sandbox):
            self.ran.append((name, threads, len(files)))
            did = {"says": "same", "ms": 1000, "mib": 100, **(programs[name](threads, len(files), len(self.made) - 1) or {})}
            if did["says"] is None:
                raise RuntimeError("exit 3")
            return (b'{"report":"%s","made":{"on":"2026-12-29","version":"1"}}\n' % did["says"].encode(), {"ms": did["ms"], "peak_mib": did["mib"]})

        programs.setdefault("reference", lambda *a: {})
        seeds = seeds or [bytes([i]) * 32 for i in range(scans + 1)]
        with mock.patch.object(make_scans, "make", make), mock.patch.object(score, "run", run):
            return score.score("candidate", "reference", seeds, 4, False, "best" if "best" in programs else None, say=lambda *a, **k: None, changed=changed)

    def test_the_score_is_the_share_of_the_release_s_time(self):
        r = self.judge(3, candidate=lambda *a: {"ms": 250})
        self.assertEqual((r["score"], r["valid"], r["verdict"]), (0.25, True, "a score"))

    def test_one_slow_and_one_fast_run_do_not_make_the_score(self):
        r = self.judge(5, candidate=lambda t, n, i: {"ms": [400, 1000, 320, 8, 500, 400][i]}, reference=lambda t, n, i: {"ms": 800})
        self.assertEqual(r["score"], 0.5)                                   # of 0.4, 0.5 and 0.625: the arithmetic mean is 0.508

    def test_every_scan_has_a_seed_of_its_own_and_every_scoring_the_same_turns(self):
        """Which scan of its cadence is made follows from the seed. The whole cadence comes last, with the last seed."""
        orders = set()
        for k in range(3):
            seeds = [bytes([k, i]) * 16 for i in range(13)]
            self.judge(seeds=seeds, candidate=lambda *a: {})
            self.assertEqual([m[:2] for m in self.made], [(s, [k]) for s in seeds[:-1]] + [(seeds[-1], [0, 1, 2, 3, 4, 5])])
            order = [m[2] for m in self.made[:-1]]
            self.assertEqual(sorted(order), sorted(score.TURNS))
            orders.add(tuple(order))
        self.assertEqual(len(orders), 3)
        self.judge(36, candidate=lambda *a: {})
        self.assertEqual(sorted(m[2] for m in self.made[:-1]), sorted(3 * score.TURNS))
        self.assertEqual(set(score.TURNS), set(range(make_scans.TURNS)))

    def test_the_release_searches_a_scan_only_after_the_others(self):
        self.judge(candidate=lambda *a: {}, best=lambda *a: {})
        self.assertEqual([x[0] for x in self.ran[:3]], ["candidate", "best", "reference"])

    def test_a_wrong_report_costs_the_score_whichever_it_is(self):
        """On a scan alone or on the cadence, and also when a scan is only searched again, with 5 and 6 threads."""
        for wrong in (lambda t, n, i: n == 1 and t == 4, lambda t, n, i: n == 6, lambda t, n, i: t == 5 and i == 0, lambda t, n, i: t == 6 and i == 1):
            for says in ("other", None):
                r = self.judge(3, candidate=lambda *a: {"says": says} if wrong(*a) else {})
                self.assertEqual((r["score"], r["valid"], r["best_wrong"]), (None, False, []))
                self.assertIn("NO SCORE", r["verdict"])
        for i in range(36):
            self.assertFalse(self.judge(36, candidate=lambda t, n, k: {"says": "other"} if k == i else {})["valid"], i)

    def test_a_scoring_has_36_scans_and_a_cadence_and_4_threads(self):
        """If nothing else is asked for, as in the workflow. Each has a seed of its own, which is not known before."""
        said = {"wrong": [], "best_wrong": [], "verdict": "a score", "runs": []}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(score, "score", return_value=said) as scored, contextlib.redirect_stdout(io.StringIO()):
            with mock.patch.object(sys, "argv", ["", "--candidate", "a", "--reference", "b", "--out", os.path.join(d, "x")]):
                score.main(), score.main()
        (_, _, one, threads, sandbox, *_), (_, _, two, *_) = (c.args for c in scored.call_args_list)
        self.assertEqual((len(one), len(two), len({*one, *two}), threads, sandbox), (37, 37, 74, 4, True))

    def test_every_single_scan_is_searched_in_the_same_way_and_every_one_counts(self):
        """So a program cannot tell a search that matters from one that does not."""
        r = self.judge(36, candidate=lambda *a: {}, best=lambda *a: {})
        for name in ("candidate", "best", "reference"):
            self.assertEqual([x[1:] for x in self.ran if x[0] == name and x[1] == 4], [(4, 1)] * 36 + [(4, 6)] * (name != "best"))
        self.assertEqual([len(x) for x in r["runs"]], [5] * 36)             # the seed, the turn and three clocks
        for i in range(36):                                                 # one slower scan is left out, but two are not
            self.assertGreater(self.judge(36, candidate=lambda t, n, k: {"ms": 2000} if k in (i, (i + 1) % 36) else {})["score"], 1)

    def test_a_report_that_depends_on_the_number_of_threads_costs_the_score(self):
        """The release gets 4 threads. Six scans are searched by the candidate with 5 threads too, and six others with 6."""
        for one in (5, 6):
            self.assertFalse(self.judge(36, candidate=lambda t, n, i: {"says": "other"} if t == one else {})["valid"])
            self.assertEqual(sum(x == ("candidate", one, 1) for x in self.ran), 6)

    def test_a_new_best_has_to_be_clearly_faster_than_the_best(self):
        """However much faster than the release it is."""
        best = lambda *a: {"ms": 200}
        for ms, score_ in ((200, None), (190, None), (189, 0.189)):
            r = self.judge(3, candidate=lambda *a: {"ms": ms}, best=best)
            self.assertEqual((r["score"], r["time_to_best"], r["valid"]), (score_, ms / 200, score_ is not None))
        self.assertEqual(self.judge(3, candidate=lambda *a: {"ms": 300})["score"], 0.3)

    def test_if_the_best_changes_during_a_scoring_there_is_no_score(self):
        """However fast the candidate is. That is asked once, after all is measured."""
        asked = []
        for now, ms, score_ in ((False, 100, 0.1), (True, 100, None), (True, 200, None)):
            r = self.judge(3, candidate=lambda *a: {"ms": ms}, best=lambda *a: {"ms": 200}, changed=lambda: asked.append(len(self.ran)) or now)
            self.assertEqual((r["score"], r["valid"], r["best_wrong"], asked.pop(), asked), (score_, not now, [], len(self.ran), []))
            self.assertEqual(r["verdict"], "NO SCORE. another program became the best while this scoring was on. Start a new one" if now else "a score")

    def test_a_wrong_best_is_not_the_candidate_s_fault_and_calls_a_person(self):
        """The candidate is then scored against the release alone, but no score counts."""
        for says in ("other", None):
            wrong = lambda t, n, i: {"ms": 100, **({"says": says} if i == 1 else {})}
            r = self.judge(3, candidate=lambda *a: {"ms": 500}, best=wrong)
            self.assertEqual((r["score"], r["valid"], r["wrong"], r["time_to_best"], len(r["best_wrong"])), (0.5, False, [], None, 1))
            self.assertIn("A PERSON HAS TO LOOK", r["verdict"])
            self.assertEqual(sum(x[0] == "best" for x in self.ran), 2)      # it is not run again after that
            r = self.judge(3, candidate=lambda *a: {"says": "other"}, best=wrong)
            self.assertEqual((r["score"], r["valid"], bool(r["wrong"]), len(r["best_wrong"])), (None, False, True, 1))

    def test_a_release_that_fails_is_nobody_s_score(self):
        with self.assertRaises(RuntimeError):
            self.judge(candidate=lambda *a: {}, reference=lambda *a: {"says": None})

    def test_the_limits(self):
        """1.5 times the release's memory and 20 MiB, and for a cadence 1.1 times its time and half a second."""
        for did, valid in (({"mib": 170}, True), ({"mib": 171}, False)):
            self.assertEqual(self.judge(candidate=lambda *a: did)["valid"], valid)
            for one in (lambda t, n, i: n == 6, lambda t, n, i: t == 5, lambda t, n, i: t == 6):       # and with 5 or 6 threads, against the release with 4
                self.assertEqual(self.judge(2, candidate=lambda *a: did if one(*a) else {})["valid"], valid)
        for ms, valid in ((1600, True), (1601, False)):
            self.assertEqual(self.judge(candidate=lambda t, n, i: {"ms": ms} if n == 6 else {})["valid"], valid)
        self.assertTrue(self.judge(candidate=lambda t, n, i: {"ms": 2000} if n == 1 else {})["valid"])

    def test_the_exit_code_says_whether_the_score_counts(self):
        """Yukon scores every run that ends with 0."""
        for wrong, best_wrong, code in (([], [], 0), (["x"], [], 1), ([], ["x"], 2), (["x"], ["x"], 1)):
            with tempfile.TemporaryDirectory() as d:
                out = os.path.join(d, "score.json")
                said = {"wrong": wrong, "best_wrong": best_wrong, "verdict": "the verdict", "runs": []}
                with mock.patch.object(score, "score", return_value=said), mock.patch.object(sys, "argv", ["", "--candidate", "a", "--reference", "b", "--out", out]):
                    with contextlib.redirect_stdout(io.StringIO()) as printed:
                        self.assertEqual(score.main(), code)
                self.assertEqual(printed.getvalue().splitlines()[-1], "the verdict")
                with open(out) as f:
                    self.assertEqual(json.load(f)["wrong"], wrong)

    def test_the_best_is_looked_up_again_on_the_branch_it_is_from(self):
        said = {"wrong": [], "best_wrong": [], "verdict": "a score", "runs": []}
        for branch, looked in ((["--branch", "main"], [mock.call("/b", "main")]), ([], [])):
            with tempfile.TemporaryDirectory() as d, mock.patch.object(score, "score", return_value=said) as scored, mock.patch.object(score, "changed", return_value=True) as look:
                with mock.patch.object(sys, "argv", ["", "--candidate", "/a", "--reference", "/r", "--best", "/b", *branch, "--out", os.path.join(d, "x")]), contextlib.redirect_stdout(io.StringIO()):
                    score.main()
                self.assertEqual((scored.call_args.kwargs["changed"](), look.call_args_list), (bool(looked), looked))


class Turns(unittest.TestCase):
    def test_a_turn_moves_the_first_32_windows_on_by_4_in_a_ring(self):
        """Of the same seed, from make() to what scan() gets. The windows with more than 500 lines are those with crowds and bursts."""
        def full(turn):
            with mock.patch.object(make_scans, "scan", lambda seed, i, path, windows, lines, lifted: np.concatenate([l[0] for l in lines])), tempfile.TemporaryDirectory() as d:
                at = make_scans.make(SEED, os.path.join(d, "scans"), which=[0], turn=turn)[0]
            return {int(w) for w in np.flatnonzero(np.bincount(at.astype(int) // 65536) > 500)}
        self.assertGreater(len(full(0)), 10)
        for turn in range(1, 8):
            self.assertEqual(full(turn), {(w + 4 * turn) % 32 for w in full(0)})


class Processor(unittest.TestCase):
    """processor.sh, with a /proc/cpuinfo and a file `processor` of our own. The names are those that GitHub's machines gave on 2026-12-30."""
    OURS, OTHER = "AMD EPYC 9V74 80-Core Processor", "AMD EPYC 9V45 96-Core Processor"

    def counts(self, *cores, named=OURS + "\n"):
        with tempfile.TemporaryDirectory() as folder:
            script = shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "processor.sh"), folder)
            for name, text in (("processor", named), ("cpuinfo", "".join(f"processor\t: {i}\n{c}flags\t\t: fpu\n\n" for i, c in enumerate(cores)))):
                with open(os.path.join(folder, name), "w") as f:
                    f.write(text)
            p = subprocess.run([script, os.path.join(folder, "cpuinfo")], capture_output=True, text=True)
        self.assertEqual(p.stderr, "")
        return p.returncode == 0

    def test_only_the_processor_that_is_named_counts(self):
        def core(name): return f"model name\t: {name}\n"
        self.assertTrue(self.counts(*[core(self.OURS)] * 4))
        for name in (self.OTHER, "", "AMD EPYC 9V74", self.OURS + " v2", "Virtual " + self.OURS, self.OURS.lower()):
            self.assertFalse(self.counts(*[core(name)] * 4), name)
        self.assertFalse(self.counts(core(self.OURS), core(self.OTHER)))

    def test_nothing_is_not_the_same_as_nothing(self):
        for cores in ([], [""] * 4, ["model name\t: \n"] * 4):
            for named in ("", "\n", self.OURS):
                self.assertFalse(self.counts(*cores, named=named), (cores, named))


class Scratch(unittest.TestCase):
    """A repository with one of our scripts in it."""

    def start(self, script):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.origin, self.work = os.path.join(d.name, "origin"), os.path.join(d.name, "work")
        self.out, self.speed, self.tmp = os.path.join(d.name, "out"), "bench/challenge/speed", os.path.join(d.name, "tmp")
        self.env = {**{k: v for k, v in os.environ.items() if k != "NO_TESTS"}, "TMPDIR": self.tmp}
        os.mkdir(self.tmp)
        os.makedirs(os.path.join(self.origin, self.speed))
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), script), os.path.join(self.origin, self.speed))
        self.git(self.origin, "init", "-q", "-b", "main")

    def git(self, folder, *args):
        me = ["-c", "user.name=a", "-c", "user.email=a@example.org", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "-C", folder, *me, *args], check=True, capture_output=True)

    def write(self, folder, name, text):
        path = os.path.join(folder, self.speed, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", errors="surrogateescape") as f:
            f.write(text)
        os.chmod(path, 0o755)

    def commit(self, folder):
        self.git(folder, "add", "-A")
        self.git(folder, "commit", "-q", "--allow-empty", "-m", "x")

    def built(self):
        """What the program is, if there is one. Nothing may be left in the folder for temporary files."""
        self.assertEqual(os.listdir(self.tmp), [])
        if os.path.exists(self.out):
            with open(self.out) as f:
                return f.read()


class Build(Scratch):
    """build.sh, with a release and a compiler of our own. The program it "builds" is a list of all that is in radio/."""

    def setUp(self):
        self.start("build.sh")
        self.radio = os.path.join(self.origin, self.speed, "radio")
        self.theirs = {"a.blood": "old", "gone.blood": "old", "a_tests.blood": "the release's", "package.blood": "caps: []"}
        for name, text in self.theirs.items():
            self.write(self.origin, "../../../radio/" + name, text)
        self.write(self.origin, "../../../tools/install-blood.sh", '#!/usr/bin/env bash\ncd "$(dirname "$0")" && pwd\n')
        self.write(self.origin, "../../../tools/blood", """#!/usr/bin/env bash
case "$1" in
  build) for f in radio/*; do echo "$f: $(cat "$f")"; done > "$4";;
  test) echo spoiled > ../program; if grep -q wrong radio/a.blood; then exit 1; fi;;
esac
""")
        self.commit(self.origin)
        commit = subprocess.run(["git", "-C", self.origin, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout
        self.write(self.origin, "release", "v0 " + commit)

    def build(self, **files):
        """The program from a radio/ with these files, or from the release's, and what build.sh says."""
        for name, text in files.items():
            self.write(self.origin, "radio/" + name.replace("__", "."), text)
        p = subprocess.run([os.path.join(self.origin, self.speed, "build.sh"), self.out, *([self.radio] if files else [])], env=self.env, capture_output=True, text=True, errors="replace")
        program = self.built()
        self.assertEqual(p.returncode == 0, program is not None, p.stderr)
        return program, p.stdout + p.stderr

    def test_without_a_folder_it_is_the_release(self):
        self.assertEqual(self.build()[0], "radio/a.blood: old\nradio/a_tests.blood: the release's\nradio/gone.blood: old\nradio/package.blood: caps: []\n")

    def test_the_tests_and_the_package_are_the_release_s(self):
        """Whatever a contestant sends. The tests run after the program is built, and cannot change it."""
        mine = self.build(a__blood="new", b__blood="new", a_tests__blood="mine", b_tests__blood="mine", package__blood="caps: [.Fs]", notes__txt="mine")[0]
        self.assertEqual(mine, "radio/a.blood: new\nradio/a_tests.blood: the release's\nradio/b.blood: new\nradio/package.blood: caps: []\n")

    def test_the_release_s_tests_have_to_pass(self):
        self.assertIsNone(self.build(a__blood="wrong", a_tests__blood="mine")[0])
        self.env["NO_TESTS"] = "1"
        self.assertIn("radio/a.blood: wrong", self.build(a__blood="wrong")[0])

    def test_words_that_can_be_clocks_or_count_threads_are_refused(self):
        for word in ("std.perf.now_ns()", "use std.perf", "sleep(1)", "wait_clock_ns()", "x.lock_timeout(1)", "fiber_now()", "T.carrier_limit()", "std.tasks.job_id()", "f.wait_cancel(.Some(1))"):
            program, said = self.build(a__blood="let x = 1\n" + word)
            self.assertIsNone(program, word)
            self.assertIn("clocks", said)
        self.assertIsNotNone(self.build(a__blood="a perfect timeout, asleep, s.width, width(s), wait, cancel, job, id", a_tests__blood="std.perf")[0])

    def test_tasks_is_only_named_where_it_is_needed(self):
        """It knows the number of threads. The compiler of 0.0.24 takes the first eight of these spellings."""
        for way in ("std.tasks.Tasks.width()", "std.tasks.Tasks.width\t()", "(std.tasks.Tasks.width)()", "std.tasks.Tasks\n    .width()", "std.tasks.r#Tasks.r#width()",
                    "{ std.tasks.Tasks }.width()", "pub layer W: std.tasks.Tasks needs { std.tasks.Tasks } { .. }", "pub bundle B = { std.tasks.Tasks }",
                    '(" needs {", (std.tasks.Tasks.width)(), "}")', "needs { std.tasks.Tasks } { Tasks.width() }", "\0 Tasks.width()", "\udcff Tasks.width()"):
            program, said = self.build(a__blood="let x = 1\n" + way)
            self.assertIsNone(program, way)
            self.assertIn("number of threads", said)
        honest = "fn f() needs { std.tasks.Tasks } {\n    needs { std.sys.Fs, std.tasks.Tasks }\nneeds { std.tasks.Tasks, std.log.Log }\n/// if the caller's `Tasks` is. s.width"
        self.assertIsNotNone(self.build(a__blood=honest, a_tests__blood="provide { std.tasks.Tasks.Deterministic }")[0])

    def test_files_that_git_itself_reads_are_refused(self):
        for name in (".gitattributes", "more/.gitattributes", ".gitignore"):
            self.write(self.origin, "radio/" + name, "")
            program, said = self.build(a__blood="new")
            self.assertIsNone(program, name)
            self.assertIn(f"radio/{name}\nradio/ may not have files that git itself reads", said)
            os.remove(os.path.join(self.radio, name))
        self.assertIsNotNone(self.build(a__blood="new", git__txt="mine")[0])

    def test_tests_among_the_work_are_refused(self):
        program, said = self.build(a__blood='test "mine" {}')
        self.assertIsNone(program)
        self.assertIn("_tests.blood", said)


class Best(Scratch):
    """best.sh, with a build.sh that only copies radio/x, or writes "release"."""

    def setUp(self):
        self.start("best.sh")
        self.write(self.origin, "build.sh", """#!/usr/bin/env bash\nif [ $# = 1 ]; then echo release > "$1"; else cat "$2/x" > "$1"; fi\n""")
        self.commit(self.origin)

    def best(self, ref, radio=None):
        """What is built as the best when a commit with this radio/ is scored on a branch, checked out as the workflow does it."""
        shutil.rmtree(self.work, ignore_errors=True)
        self.git(self.origin, "checkout", "-q", "-B", ref, "main")
        if radio:
            self.write(self.origin, "radio/x", radio)
        self.commit(self.origin)
        self.git(self.origin, "checkout", "-q", "main")
        self.git(self.origin, "clone", "-q", "--depth", "1", "-b", ref, "file://" + self.origin, self.work)
        if os.path.exists(self.out):
            os.remove(self.out)
        p = subprocess.run([os.path.join(self.work, self.speed, "best.sh"), "refs/heads/" + ref, self.out], env=self.env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return self.built()

    def test_every_submission_has_a_best_to_beat(self):
        """An unchanged copy of the best too. Without a best on main, that is the release."""
        self.assertEqual(self.best("submissions/1", "mine"), "release\n")
        self.assertEqual(self.best("submissions/2"), "release\n")
        self.write(self.origin, "radio/x", "the best")
        self.commit(self.origin)
        for radio in ("mine", "the best", None):
            self.assertEqual(self.best("submissions/3", radio), "the best")
        self.assertEqual(self.best("some-branch", "the best"), "the best")

    def test_it_can_tell_whether_the_best_is_still_the_same(self):
        """What is in radio/ on main counts, and not the commit: main may move on for other reasons."""
        def changed(): return score.changed(self.out, "main", os.path.join(self.work, self.speed, "best.sh"))
        for name, radio in (("the first best", "a"), ("a new best", "b"), ("the one before is back", "a")):
            with self.subTest(name):
                self.best("submissions/1", "mine")
                self.assertFalse(changed())
                self.write(self.origin, "other.txt", name)
                self.commit(self.origin)
                self.assertFalse(changed())
                self.write(self.origin, "radio/x", radio)
                self.commit(self.origin)
                self.assertTrue(changed())
        shutil.rmtree(self.origin)
        with self.assertRaises(subprocess.CalledProcessError):
            changed()

    def test_only_the_baseline_has_none(self):
        self.assertIsNone(self.best("yukon/baseline/1", "mine"))
        self.assertEqual(self.best("submissions/yukon/baseline/1", "mine"), "release\n")

    def test_it_fails_if_the_best_cannot_be_had(self):
        self.best("submissions/1", "mine")
        shutil.rmtree(self.origin)
        os.remove(self.out)
        p = subprocess.run([os.path.join(self.work, self.speed, "best.sh"), "refs/heads/submissions/1", self.out], capture_output=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(os.path.exists(self.out))


if __name__ == "__main__":
    unittest.main()
