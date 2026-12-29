"""Tests of the harness, in about a minute.   THE_SEARCH=<the program> python3 test_speed.py     (on a Mac: NO_SANDBOX=1)

They run the real program on small scans: two coarse channels with four tones.
"""
import base64, hashlib, os, tempfile, unittest

import numpy as np

import make_scans, score

PROGRAM = os.path.abspath(os.environ["THE_SEARCH"])
SANDBOX = not os.environ.get("NO_SANDBOX")
SEED = bytes(range(32))
# (channel at the start, channels per spectrum, S/N on the target, S/N elsewhere)
TONES = [(20000, 0.7, 40, 0), (50000, -1.9, 25, 25), (90000, 3.0, 60, 0), (110000, 0.0, 200, 200)]


def few_tones(seed):
    on = np.arange(make_scans.SCANS) % 2 == 0
    return [(np.array([c + 0.0]), np.array([v]), np.where(on, a, b)[None, :] + 0.0, None) for c, v, a, b in TONES], []


class Harness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        make_scans.WINDOWS, make_scans.N, make_scans.sky = 2, 2 * make_scans.COARSE, few_tones
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.scans = make_scans.make(SEED, os.path.join(cls.folder.name, "scans"))
        cls.report = score.run(PROGRAM, cls.scans, 2, SANDBOX)[0]

    def program(self, script):
        path = os.path.join(self.folder.name, "candidate")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + script)
        os.chmod(path, 0o755)
        return path

    def judge(self, script=None, runs=1):
        """What the harness says of the real program, or of a script in its place."""
        return score.score(self.program(script) if script else PROGRAM, PROGRAM, [SEED] * runs, 2, SANDBOX, say=lambda *a, **k: None)

    def printing(self, report):
        """What is wrong with a program that prints this, on the six scans."""
        r = self.judge("base64 -d <<'END'\n" + base64.encodebytes(report).decode() + "END\n")
        return [w for w in r["wrong"] if w.startswith("run 1")]          # it prints the same for one scan alone, which is wrong of course

    def test_the_tones_are_where_the_generator_put_them(self):
        """1441 MHz - 90,000 channels of 187.5 / 64 / 65,536 MHz = 1436.976624 MHz. It falls as the channels rise."""
        near = [t for t in self.report.decode().split('"summary":"A tone at ')[1:] if t.startswith("1436.976") or t.startswith("1436.977")]
        self.assertEqual(len(near), 1)
        self.assertIn("drifting by -117.", near[0][:60])        # 3 channels of 44.7 Hz in 1.1409 s

    def test_a_seed_gives_the_same_scans_on_every_machine(self):
        """The digest that Linux on x64 and macOS on arm64 gave, with NumPy 2.5.5."""
        with open(self.scans[0], "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest()[:16], "0f05d7c5583cdfe4")

    def test_accepts_the_unchanged_program(self):
        r = self.judge(runs=3)
        self.assertEqual((r["valid"], r["wrong"]), (True, []))
        self.assertEqual(r["candidate_ms"], sorted(x["candidate"]["ms"] for x in r["runs"])[1])
        self.assertTrue(0.3 < r["score"] < 3, r["score"])        # as fast as itself, on whatever machine this is
        self.assertGreater(r["runs"][0]["candidate"]["cpu_s"], 0.1)       # of the program, and not only of the sandbox around it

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
        self.assertEqual((r["valid"], r["score"], r["candidate_ms"]), (False, None, None))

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
        r = self.judge(first + script, runs=2)
        self.assertLess(r["runs"][1]["candidate"]["ms"], 5000)
        for wrong in r["wrong"][:2]:
            self.assertIn("left:\\nhome:0 net:1 processes:", wrong)


if __name__ == "__main__":
    unittest.main()
