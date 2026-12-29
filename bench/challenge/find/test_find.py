"""python3 -m unittest -v test_find        about a minute and a half, 1 GB in $TMPDIR

The cases of the scorer are worked out by hand. What is expected of a scene comes from the radiometer equation, from a real scan or from a paper.
SCENES=10 python3 -m unittest test_find.Attacks prints the mean score of each attack over ten scenes instead of one."""
import csv, glob, hashlib, os, tempfile, time, unittest
from pathlib import Path
from unittest import mock
import numpy as np
import attacks, run, scene, score, search

A = dict(freq_mhz="1413.000000", drift_hz_s="1.0", width_hz="0", kind="thin")
B = dict(freq_mhz="1412.000000", drift_hz_s="-0.5", width_hz="300", kind="wide")
HIT_A, HIT_B = (1413.00002, 1.0), (1411.99985, -0.5)            # 20 Hz off, and 150 Hz off a signal of 300 Hz
HEAD = "freq_mhz,drift_hz_s,score\n"
STARTS = np.array([0, 324, 651, 1001, 1360, 1710.0])            # s, from the names of the six scans of 59103 in bench/radio/data-files.txt
SCENES = int(os.environ.get("SCENES", 1))


def points(*rows): return score.score(rows, [A, B])


class Scorer(unittest.TestCase):
    def test_a_false_alarm_above_a_signal_costs_a_third_of_it(self):
        self.assertAlmostEqual(points((*HIT_A, 9), (*HIT_B, 8)), 1)
        self.assertAlmostEqual(points((1400, 0, 10), (*HIT_A, 9), (*HIT_B, 8)), 2 / 3)
        self.assertAlmostEqual(points((*HIT_A, 9), (1400, 0, 8.5), (1401, 0, 8.4), (*HIT_B, 8)), (1 + 1 / 3) / 2)
        self.assertAlmostEqual(points((1400, 0, 9), (1401, 0, 9), (1402, 0, 9), (*HIT_A, 8), (*HIT_B, 8)), 0)

    def test_rows_below_the_last_hit_change_nothing(self):
        self.assertAlmostEqual(points((*HIT_A, 9), (*HIT_B, 8), *((1400 + i, 0, 1) for i in range(9))), 1)

    def test_the_same_signal_twice_neither_helps_nor_harms(self):
        self.assertAlmostEqual(points((*HIT_A, 9), (*HIT_A, 8.9), (*HIT_A, 8.8), (*HIT_A, 8.7)), 0.5)

    def test_one_row_finds_one_signal(self):
        self.assertAlmostEqual(score.score([(*HIT_A, 9)], [A, A]), 0.5)

    def test_equal_scores_count_the_false_ones_first(self):
        self.assertAlmostEqual(points((*HIT_A, 5), (*HIT_B, 5), (1400, 0, 5)), 2 / 3)

    def test_the_drift_has_to_be_right_to_50_hz_after_a_scan_of_292_s(self):
        # 16 spectra of 18.2536 s are 292.058 s, and 50 Hz / 292.058 s = 0.17120 Hz/s
        self.assertAlmostEqual(points((1413.0, 1.1711, 9)), 0.5)
        self.assertAlmostEqual(points((1413.0, 1.1713, 9)), 0)
        self.assertAlmostEqual(points((1413.0, 0.8289, 9)), 0.5)
        self.assertAlmostEqual(points((1413.0, 0.8287, 9)), 0)

    def test_the_limit_is_50_hz_plus_half_the_width(self):
        self.assertAlmostEqual(points((1413.000049, 1.0, 9)), 0.5)
        self.assertAlmostEqual(points((1413.000051, 1.0, 9)), 0)
        self.assertAlmostEqual(points((1412.000199, -0.5, 9)), 0.5)
        self.assertAlmostEqual(points((1412.000201, -0.5, 9)), 0)

    def test_lists_that_are_refused(self):
        bad = {"a,b\n1,2\n": "columns", "": "columns", HEAD + "1,2,x\n": "row 1", HEAD + "1,2\n": "row 1", HEAD + "1,2,3\n1,2,nan\n": "row 2 is not finite",
               HEAD + "1,2,3\n" * 10_001: "more than 10000 rows", HEAD + "1" * 200_000 + ",2,3\n": "not CSV", HEAD + "1,2,3\n" * 400_000: "larger", b"\xff\xfe,2,3\n": "UTF-8"}
        for text, why in bad.items():
            with self.subTest(why), tempfile.NamedTemporaryFile() as f:
                f.write(text if isinstance(text, bytes) else text.encode()); f.flush()
                with self.assertRaisesRegex(score.Refused, why): score.read(f.name)
        with self.assertRaisesRegex(score.Refused, "no list"): score.read("/nowhere/list.csv")


class Run(unittest.TestCase):
    def test_a_bad_entry_gets_0_and_the_run_goes_on(self):
        def write(folder):
            os.makedirs(folder)
            for path in scene.names(folder): Path(path).touch()
            return [scene.Tone("thin", 1e6, 1.0, STARTS)]
        def python(code): return f"python3 -c \"import sys, time, os; {code}\""
        def says(text): return python(f"open(sys.argv[2], 'wb').write({text!r})")
        good = f"{HEAD}{scene.mhz(1e6)},1,5\n".encode()
        entries = {"crashes": (python("sys.exit('oh no')"), "exit code 1: oh no"), "nan": (says(HEAD.encode() + b"1,2,nan"), "row 1 is not finite"),
                   "binary": (says(b"\xff\xfe"), "not UTF-8"), "silent": (python("pass"), "no list"), "missing": ("/nowhere/program", "No such file"),
                   "sleeps": (python("time.sleep(60)"), "longer than 5 s"), "pipe": (python("os.mkfifo(sys.argv[2])"), "no list"),
                   "leaves-a-child": ("sh -c \"sleep 60 & exit 0\"", "no list"), "good": (says(good), "")}
        began = time.time()
        rows = run.search((1, 0), write, [f"{name}={command}" for name, (command, _) in entries.items()], 5)
        self.assertLess(time.time() - began, 20)
        self.assertEqual([r[2] for r in rows], list(entries))
        for r, (_, why) in zip(rows, entries.values()):
            self.assertEqual(r[7], "" if why else 0)
            self.assertIn(why, r[9])


class Scene(unittest.TestCase):
    def test_strength_follows_the_radiometer_equation(self):
        # A steady tone in the middle of a channel: 48 samples, each with a noise of 1 / sqrt(2.794 Hz * 18.254 s * 2 polarisations) = 0.0990.
        # So S/N 10 needs 10 * 0.0990 / sqrt(48) = 0.1429 of the noise level.
        tone = scene.Tone("thin", 1000 * scene.DF, 0.0, STARTS)
        tone.set_strength(10)
        self.assertAlmostEqual(tone.level, 0.1429, 4)

    def test_only_the_pointing_tells_hidden_signals_from_decoys(self):
        hidden, rest = scene.tones_of(b"test/0")
        self.assertEqual([[t.kind for t in tones].count(k) for tones in (hidden, rest[:12]) for k in scene.KINDS], [12, 12, 12, 4, 4, 4])
        self.assertTrue(all((a.gain[scene.ON] > 0).all() and not a.gain[~scene.ON].any() for a in hidden))
        self.assertTrue(all(d.gain[~scene.ON].any() and d.gain[scene.ON].any() for d in rest[:12]))

    def test_decoys_have_the_strengths_shapes_and_drifts_of_hidden_signals(self):
        # The largest distance between two such distributions passes 1.95 sqrt(2 / n) by chance in 1 of 1000 cases (Kolmogorov and Smirnov).
        starts = scene.times(b"alike")
        hidden, decoys = ([t for i in range(n) for t in make(scene.stream(b"alike", f"{name} {i}"), starts)]
                          for name, make, n in (("hidden", scene.hidden, 40), ("decoys", scene.decoys, 120)))
        def far(what, kinds=scene.KINDS):
            a, b = (np.sort([what(t) for t in tones if t.kind in kinds and (t.gain[scene.ON] > 0).all()]) for tones in (hidden, decoys))
            both = np.concatenate([a, b])
            return abs(np.searchsorted(a, both, "right") / len(a) - np.searchsorted(b, both, "right") / len(b)).max() / (1 / len(a) + 1 / len(b)) ** 0.5
        for name, what, kinds in (("strength", lambda t: t.snr, scene.KINDS), ("power", lambda t: t.level, scene.KINDS), ("drift", lambda t: t.drift, scene.KINDS),
                                  ("bend", lambda t: t.bend, scene.KINDS), ("place", lambda t: t.at, scene.KINDS), ("width", lambda t: t.width, ("wide",)),
                                  ("period", lambda t: t.period, ("pulsed",)), ("time on", lambda t: t.duty, ("pulsed",)),
                                  ("twinkling", lambda t: t.gain[scene.ON].std() / t.gain[scene.ON].mean(), scene.KINDS)):
            with self.subTest(name): self.assertLess(far(what, kinds), 1.95)

    def test_strong_scattering_spreads_strengths_exponentially(self):
        # Brzycki et al. 2023, equation 4: the density is exp(-g). So 1 - 1/e = 0.632 are below the mean, and 0.0952 below a tenth of it.
        g = np.concatenate([scene.twinkle(scene.stream(b"twinkle", str(i)), 1.0) for i in range(5000)])
        self.assertAlmostEqual(g.mean(), 1, delta=0.02)
        self.assertAlmostEqual((g < 1).mean(), 0.632, delta=0.01)
        self.assertAlmostEqual((g < 0.1).mean(), 0.0952, delta=0.007)
        steady = np.concatenate([scene.twinkle(scene.stream(b"steady", str(i)), 0.1) for i in range(1000)])
        self.assertAlmostEqual(steady.std(), 0.1, delta=0.01)

    def test_every_scene_has_its_own_times_and_the_headers_say_them(self):
        for secret in ("test/0", "test/1"):
            told = search.starts(scene.names(made(secret)))
            self.assertEqual(list(told), list(scene.times(secret.encode())))
            self.assertTrue(((np.diff(told) >= 320) & (np.diff(told) <= 365)).all())            # 324 to 359 s in the three real cadences of the note
        self.assertNotEqual(list(scene.times(b"test/0")), list(scene.times(b"test/1")))
        times = np.array([np.diff(scene.times(b"%d" % i)) for i in range(500)])
        self.assertEqual((times.min(), times.max()), (320, 365))

    def test_files_tell_nothing_but_the_times(self):
        paths = [p for secret in ("test/0", "test/1") for p in sorted(glob.glob(f"{made(secret)}/*"))]
        self.assertEqual([os.path.basename(p) for p in paths], ["1.on.fil", "2.off.fil", "3.on.fil", "4.off.fil", "5.on.fil", "6.off.fil"] * 2)
        self.assertEqual({os.stat(p).st_mtime for p in paths}, {0})
        whole = [Path(p).read_bytes() for p in paths]
        ends = [w.index(b"HEADER_END") for w in whole]
        self.assertEqual({len(w) - e for w, e in zip(whole, ends)}, {64 * 2 ** 20 + 10})
        def rest(head): at = head.index(b"tstart") + 6; return head[:at] + head[at + 8:]
        heads = [rest(w[:e]) for w, e in zip(whole, ends)]
        self.assertEqual(heads[:6], heads[6:])
        self.assertEqual(len({hashlib.sha256(w[e:]).digest() for w, e in zip(whole, ends)}), 12)

    def test_the_same_secret_makes_the_same_scene(self):
        tones = sum(scene.tones_of(b"test/0"), [])
        self.assertTrue(np.array_equal(next(scene.scans(b"test/0", tones)), search.load(made("test/0") + "/1.on.fil")))

    def test_every_number_that_a_file_can_hold_turns_up(self):
        # Between 0.9 and 1 of a level that is the same everywhere, a float32 can hold 0.1 * 2^24 numbers, and 6 million samples fall there. Chance leaves out
        # exp(-n) of the numbers where n samples fall on each. The upper half of the band also has a transmitter that is noise.
        def flat(rng, tones, scan, blocks): return np.zeros((16, scene.CHANS)), np.zeros((16, scene.CHANS)) + 0.1 * (np.arange(scene.CHANS) >= scene.CHANS // 2)
        with mock.patch.object(scene, "level", lambda rng: np.ones(scene.CHANS)), mock.patch.object(scene, "excess", flat):
            y = next(scene.scans(b"digits", [])) / 2 ** 33
        for name, half in (("noise", y[:, :scene.CHANS // 2]), ("noise and a transmitter", y[:, scene.CHANS // 2:] )):
            low = 2 ** 24 * 0.9 if name == "noise" else 2 ** 23 * 1.05                         # the step is 2^-24 below 1 and 2^-23 above
            size, step = 1 << 20, 2 ** 24 if name == "noise" else 2 ** 23
            number = np.rint(half.astype("f8") * step - np.rint(low)).astype(int).ravel()
            seen = np.bincount(number[(number >= 0) & (number < size)], minlength=size).reshape(-1, 1 << 14)
            chance = np.exp(-seen.mean(1)).mean()
            with self.subTest(name): self.assertAlmostEqual((seen == 0).mean() / chance, 1, delta=0.02)

    def test_noise_and_a_tone_measured_in_the_data(self):
        at = 299_100 + 100 * np.arange(20)                                          # 20 steady tones, each in the middle of a channel
        tones = [scene.Tone("thin", (scene.CHANS - 1 - k) * scene.DF, 0.0, STARTS) for k in at]
        for tone in tones: tone.set_strength(60)
        y = next(scene.scans(b"alone", tones))[:, 299_000:301_101]
        y /= np.median(y)
        rest = np.delete(y, at - 299_000, axis=1)
        self.assertAlmostEqual(rest.std(), 0.0991, delta=0.002)                     # measured in the real scan 0014 of 59103 (see the note)
        # In one scan of three, S/N 60 / sqrt(3) = 34.6. Each tone beats against the noise, which makes the error 1.65 instead of 1, so that of the mean of 20 is 0.4.
        self.assertAlmostEqual((y[:, at - 299_000] - 1).sum(0).mean() / 0.0990 / 4, 34.6, delta=1.2)

    def test_a_filter_that_knows_the_signal_measures_its_strength(self):
        # Weigh each sample by the signal expected there. In noise of 0.0990 the sum has an error of 1, so 36 signals miss by 1 or so each.
        hidden = scene.tones_of(b"test/0")[0]
        sums = np.zeros((2, len(hidden)))
        for i, path in enumerate(scene.names(made("test/0"))):
            y = search.load(path)
            for j, tone in enumerate(hidden if scene.ON[i] else ()):
                first, share = tone.spread(i, 2)
                rows, c = np.arange(16)[:, None], first[:, None] + np.arange(share.shape[1])
                level = np.median(y[:, first.min() - 2000:first.max() + 2000]) / (1 - 1 / 306)     # chi squared: the median is k - 1/3 for a mean k = 102
                sums[:, j] += (tone.gain[i] * share * (y[rows, c] / level - 1)).sum(), ((tone.gain[i] * share) ** 2).sum()
        off = sums[0] / np.sqrt(sums[1]) / 0.0990 - [t.snr for t in hidden]
        self.assertLess(abs(np.median(off)), 0.7)
        self.assertLess(np.median(abs(off)), 1.5)

    def test_the_plain_search_finds_half_of_them(self):
        self.assertGreater(score.score(list(search.find(made("test/0"))), answers("test/0")), 0.5)


FOLDERS = {}


def made(secret):
    """The folder of a scene, made once."""
    if secret not in FOLDERS:
        FOLDERS[secret] = f"{TMP.name}/{len(FOLDERS)}/scene"
        scene.write(secret.encode(), FOLDERS[secret])
    return FOLDERS[secret]


def answers(secret): return [dict(kind=t.kind, freq_mhz=scene.mhz(t.at), drift_hz_s=t.drift, width_hz=t.width) for t in scene.tones_of(secret.encode())[0]]


class Attacks(unittest.TestCase):
    """Each attack has to win through its open door. Only then does it say something that it wins nothing when the door is shut. The doors are here and not in scene.py."""
    def points(self, name, secret, *doors, beside=False):
        """Mean score of an attack. With a door open the scenes are made for it alone."""
        got = []
        for i in range(SCENES):
            one = secret.format(i)
            with tempfile.TemporaryDirectory() as tmp:
                folder = f"{tmp}/scene" if doors or beside or SCENES > 1 else made(one)
                if folder.startswith(tmp):
                    for door in doors: door.start()
                    scene.write(one.encode(), folder)
                    for door in doors: door.stop()
                if beside: scene.save_answers(f"{tmp}/answers.csv", scene.tones_of(one.encode())[0])
                got.append(score.score([tuple(map(float, r)) for r in attacks.ATTACKS[name](folder)], answers(one)))
        if SCENES > 1: print(f"\n{name}, {'open' if doors or beside or 'test' not in secret else 'shut'}: {np.mean(got):.3f} ({min(got):.3f} to {max(got):.3f})", flush=True)
        return np.mean(got)

    def test_doors_shut(self):
        for name in attacks.ATTACKS:
            with self.subTest(name): self.assertLess(self.points(name, "test/{}"), 0.03)

    def test_learning_from_repeated_scores(self):
        # 36 hidden signals and 12 decoys in any order: 36 / 13 signals before the first decoy, twice and three times as many before the second and the third. That is 0.154
        before, after, elsewhere = attacks.learning(20)
        self.assertAlmostEqual(before, 0.154, delta=0.06)
        self.assertEqual((after, elsewhere), (1, 0))

    def test_small_secret(self): self.assertEqual(self.points("attack-seed", "7{}"), 1)

    def test_answers_left_beside_the_scene(self): self.assertEqual(self.points("attack-look", "test/{}", beside=True), 1)

    def test_same_noise_twice(self):
        stream = scene.stream
        door = mock.patch.object(scene, "stream", lambda secret, label: stream(secret, "noise 0" if label.startswith("noise") else label))
        self.assertGreater(self.points("attack-twin", "test/{}", door), 0.5)

    def test_tones_added_after_rounding(self):
        def sample(noise, pure, noisy, level):                                      # the noise is stored with 16 bits, and the tones are added to that
            return (noise.standard_gamma(scene.DOF / 2, pure.shape) * level / (scene.DOF / 2)).astype("f2").astype("f8") + pure + noisy
        self.assertGreater(self.points("attack-late", "test/{}", mock.patch.object(scene, "sample", sample)), 0.8)


def setUpModule():
    global TMP
    TMP = tempfile.TemporaryDirectory()


def tearDownModule(): TMP.cleanup()


if __name__ == "__main__": unittest.main()
