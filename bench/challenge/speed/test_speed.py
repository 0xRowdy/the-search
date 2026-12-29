"""Tests of the harness, in about a minute.   THE_SEARCH=<the program> python3 test_speed.py     (on a Mac: NO_SANDBOX=1)

`Reports` runs the real program on small scans: two coarse channels with four tones. `Rules` has shell scripts in place of programs.
"""
import base64, hashlib, os, tempfile, unittest
from unittest import mock

import numpy as np

import make_scans, score

PROGRAM = os.path.abspath(os.environ["THE_SEARCH"])
SANDBOX = not os.environ.get("NO_SANDBOX")
SEED = bytes(range(32))
# (channel at the start, channels per spectrum, S/N on the target, S/N elsewhere)
TONES = [(20000, 0.7, 40, 0), (50000, -1.9, 25, 25), (90000, 3.0, 60, 0), (110000, 0.0, 200, 200)]


def few_tones(seed):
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
        return [w for w in r["wrong"] if w.startswith("a cadence: candidate")]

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
        r = self.judge(scans=2)
        self.assertEqual((r["valid"], r["wrong"]), (True, []))
        self.assertGreater(r["runs"][0]["candidate"]["cpu_s"], 0.05)       # of the program, and not only of the sandbox around it

    def test_accepts_another_day_and_version_and_nothing_else(self):
        other = self.report[:self.report.rindex(b',"made"')] + b',"made":{"on":"2030-01-31","version":"9.9.9"}}\n'
        self.assertEqual(self.printing(other), [])
        self.assertIn("no report", self.printing(other[:-2] + b',"more":1}\n')[0])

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


class Rules(Small):
    """What a score is made of. The programs print a report of one line, some of them after a rest."""

    SAYS = """echo '{"report":"'$1'","made":{"on":"2026-12-29","version":"1"}}'\n"""

    def judge(self, candidate, reference="set -- same\n", best=None, scans=3, threads=2):
        paths = [self.program(s + self.SAYS, n) for n, s in (("candidate", candidate), ("reference", reference), ("best", best or ""))]
        return score.score(*paths[:2], [SEED] * (scans + 1), threads, SANDBOX, best and paths[2], say=lambda *a, **k: None)

    def test_the_score_is_the_share_of_the_time(self):
        r = self.judge("sleep 0.2; set -- same\n", "sleep 0.8; set -- same\n")
        self.assertTrue(0.2 < r["score"] < 0.5, r["score"])

    def test_one_slow_and_one_fast_run_do_not_make_the_score(self):
        ms = iter([400, 800, 5000, 800, 320, 800, 80, 800, 500, 800, 400, 800])     # candidate and reference: five scans and the cadence
        with mock.patch.object(score, "run", lambda *a: (b'{"report":"x","made":{"on":"2026-12-29","version":"1"}}\n', {"ms": next(ms), "peak_mib": 1})):
            self.assertEqual(self.judge("", scans=5)["score"], 0.5)                          # of 0.4, 0.5 and 0.625

    def test_both_a_scan_and_a_cadence_are_checked(self):
        """There are 3 words after the files' names and 1 before."""
        for wrong_with in (1, 6):
            r = self.judge(f"[ $# = {wrong_with + 3} ] && set -- other || set -- same\n", scans=1)
            self.assertEqual((r["score"], len(r["wrong"])), (None, 1))

    def test_programs_get_the_threads_that_were_asked_for(self):
        self.assertEqual(self.judge("set -- $BLOOD_THREADS\n", "set -- 3\n", threads=3)["wrong"], [])

    def test_a_new_best_has_to_be_clearly_faster_on_the_same_scans(self):
        slow = "sleep 0.6; set -- same\n"
        r = self.judge(slow, slow, best=slow)
        self.assertEqual((r["score"], len(r["wrong"])), (None, 1))
        self.assertIn("no new best", r["wrong"][0])
        self.assertLess(self.judge("sleep 0.2; set -- same\n", slow, best=slow)["score"], 0.6)

    def test_a_slow_cadence_or_a_lot_of_memory_costs_the_score(self):
        self.assertIn("a cadence takes", self.judge("[ $# = 9 ] && sleep 1; set -- same\n", scans=1)["wrong"][0])
        self.assertIn("of memory", self.judge("printf -v x %300000000s; set -- same\n", scans=1)["wrong"][0])


if __name__ == "__main__":
    unittest.main()
