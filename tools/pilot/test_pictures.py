"""Tests pictures.py on made-up reports. Every light curve in here is SIMULATED.

  uv run --no-project --with numpy==2.4.0 --with matplotlib==3.10.8 python3 -I tools/pilot/test_pictures.py"""
import contextlib, importlib.util, io, json, os, struct, tempfile, unittest
from collections import Counter
from types import SimpleNamespace
import numpy as np

spec = importlib.util.spec_from_file_location("pictures", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures.py"))
pictures = importlib.util.module_from_spec(spec); spec.loader.exec_module(pictures)

MJD = [100 + 0.12 * k / 24 for k in range(55)] + [112 + 0.145 * k / 24 for k in range(145)]
HOURS = np.array([24 * (m - 112) for m in MJD])


def report(detector, random):
    """130 stars with an open dip, 20 pairs, 25 that pulsate and 200 ordinary ones. And 5 open dips and 5 pairs that end before the light is back. The report
    says "Real", because the script takes nothing else."""
    level = random.uniform(0.98, 1.02, len(MJD))
    def light(ab, share, ratio=1.0):
        flux = 10 ** (0.4 * (31.4 - ab)); err = 0.004 * 10 ** (0.2 * (ab - 20)); scatter = 1.4 * err * ratio
        y = flux * level * share * (1 + random.normal(size=len(MJD)) * scatter)
        missing = random.random(len(MJD)) < 0.01
        return {"ra": 80 + random.random(), "dec": -69 - random.random(), "ab_mag": ab, "scatter": scatter, "ratio": ratio,
                "flux_njy": [None if m else float(v) for v, m in zip(y, missing)], "err_njy": [None if m else float(flux * l * err) for l, m in zip(level, missing)]}
    def dip(ab, known, status, middle=None):
        half, middle, deep = random.uniform(1, 2.5), middle or random.uniform(4, 17), random.uniform(0.12, 0.3)
        seen = np.flatnonzero(abs(HOURS - middle) < 0.75 * half)
        detections.append({"target": {"name": f"star {len(detections)}"}, "checks": [{"name": "known variable star", "detail": known, "outcome": "Survived"}, {"name": "pulsating star or pair of stars", "detail": "", "outcome": "Survived"}]})
        statuses.append(status)
        dips.append({"first_mjd_utc": MJD[seen[0]], "last_mjd_utc": MJD[seen[-1]], "start_cut_off": False, "end_cut_off": False, "light": light(ab, 1 - deep * np.cos(np.pi / 2 * np.clip((HOURS - middle) / half, -1, 1)) ** 2, 1.2)})
    detections, statuses, dips = [], [], []
    for _ in range(130): dip(random.uniform(20.5, 22), "not listed", "Unvetted")
    for k in range(20): dip(19.0 if k < 6 else 20.5, f"OGLE-LMC-ECL-{k}, NC, 3 days", "Rejected")
    for k in range(5):
        dip(21, "not listed, unfinished", "Unvetted", middle=20.5)
        dip(20.5, f"OGLE-LMC-ECL-{k}, NC, unfinished", "Rejected", middle=0.4)
    pulsating = [{"listed": f"OGLE-LMC-RRLYR-{k}, RRab", "light": light(19.5, 1 + 0.2 * np.sin(2 * np.pi * HOURS / random.uniform(6, 10)))} for k in range(25)]
    ordinary = [light(ab, 1.0) for ab in np.linspace(19, 23, 200)]
    return {"detector": detector, "origin": "Real", "exposures": [{"mjd_utc": m, "level": float(l)} for m, l in zip(MJD, level)], "report": {"detections": detections}, "statuses": statuses,
            "stars": {"dips": dips, "pulsating": pulsating, "ordinary": ordinary}}


def chunks(path):
    """The names of the parts of a PNG file (W3C, PNG specification, 5.3)."""
    with open(path, "rb") as f: data = f.read()
    at, names = 8, []
    while at < len(data):
        length, name = struct.unpack(">I4s", data[at:at + 8]); names.append(name.decode()); at += 12 + length
    return names


class Drawn(unittest.TestCase):
    """What a whole run leaves behind."""
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory(); d = cls.d = cls.folder.name
        random = np.random.default_rng(1)
        cls.reports = [f"{d}/{n}.json" for n in (1, 2)]
        for n, path in enumerate(cls.reports):
            with open(path, "w") as f: json.dump(report(n + 1, random), f)
        cls.secret = ["a5" * 32, "b6" * 32, "c7" * 32]
        cls.key = cls.make("one", cls.secret)

    @classmethod
    def make(cls, name, secret):
        with open(f"{cls.d}/{name}.txt", "w") as f: f.write("\n".join(secret) + "\n")
        with contextlib.redirect_stdout(io.StringIO()) as said: pictures.main(f"{cls.d}/{name}.txt", cls.reports, f"{cls.d}/{name}")
        cls.said = said.getvalue()
        with open(f"{cls.d}/{name}/key.json") as f: return json.load(f)

    @classmethod
    def tearDownClass(cls): cls.folder.cleanup()

    def test_as_many_of_each_as_the_plan_says(self):
        # docs/adr/0008: 45 test pictures, 15 for each choice, of which 8 are real, and 75 open dips. Six explain.
        self.assertEqual(Counter((p["group"], p["answer"], p["origin"]) for p in self.key["pictures"]), {
            ("test", "A", "Real"): 8, ("test", "A", "SIMULATED"): 7, ("test", "B", "SIMULATED"): 15, ("test", "C", "SIMULATED"): 15, ("open", None, "Real"): 75,
            ("explain", "A", "Real"): 1, ("explain", "A", "SIMULATED"): 1, ("explain", "B", "Real"): 1, ("explain", "B", "SIMULATED"): 1, ("explain", "C", "SIMULATED"): 2})

    def test_each_star_is_labelled_wherever_its_numbers_are(self):
        with open(f"{self.d}/one/light.json") as f: light = json.load(f)
        self.assertEqual({k: v["origin"] for k, v in light.items()}, {p["picture"]: p["origin"] for p in self.key["pictures"]})
        # Only what the script made was made from something, and only that says so.
        for p in self.key["pictures"]: self.assertEqual((p["origin"], p["what"].split(":")[0]), ("SIMULATED",) * 2 if "like" in p else ("Real",) * 2)

    def test_no_report_on_simulated_data_is_drawn(self):
        with open(self.reports[0]) as f: d = json.load(f)
        with open(f"{self.d}/simulated.json", "w") as f: json.dump({**d, "origin": "Simulated"}, f)
        with self.assertRaisesRegex(SystemExit, "not a report on real data"): pictures.read([f"{self.d}/simulated.json"])

    def test_a_dip_with_a_side_missing_is_nowhere(self):
        opened, pairs, _, _ = pictures.read(self.reports)
        self.assertGreater(min(len(opened), len(pairs)), 0)
        self.assertFalse([s.name for s in opened if 19 < s.dip[1]] + [s.name for s in pairs if "unfinished" in s.name])
        with open(f"{self.d}/one/light.json") as f: light = json.load(f)
        for p in self.key["pictures"]:
            if p["answer"] == "B": continue
            y = np.array(light[p["picture"]]["light"]); low = int(np.argmin(y))
            # The noise in these reports is at most 2%, and the light is back within 2% for five measurements on both sides of the lowest one.
            five = [np.median(y[i:i + 5]) for i in range(len(y) - 4)]
            self.assertGreater(min(max(five[:max(low - 4, 1)]), max(five[low + 1:], default=0)), 0.97, p["what"])

    def test_no_open_dip_is_used_twice(self):
        used = [p["like"] for p in self.key["pictures"] if p["origin"] == "SIMULATED"] + [p["what"].split(": ")[2] for p in self.key["pictures"] if p["group"] == "open"]
        self.assertEqual(len(used), len(set(used)))

    def test_the_files_for_zooniverse_give_nothing_away(self):
        up = f"{self.d}/one/upload"
        names = [f"{n:03}.png" for n in range(1, 121)]
        self.assertEqual(sorted(os.listdir(up)), names + ["manifest.csv"])
        with open(f"{up}/manifest.csv") as f: self.assertEqual(f.read().split(), ["picture,image"] + [f"{n[:3]},{n}" for n in names])
        # Only what a picture needs: its size, the dots per metre, the picture, the end. No text, no EXIF, no time.
        self.assertEqual({tuple(c for c in chunks(f"{up}/{n}") if c != "IDAT") for n in names}, {("IHDR", "pHYs", "IEND")})
        self.assertEqual({os.stat(f"{up}/{n}").st_mtime for n in names}, {946684800})

    def test_the_secret_is_said_nowhere_but_in_its_own_file(self):
        for root, _, names in os.walk(f"{self.d}/one"):
            for n in names:
                with open(os.path.join(root, n), "rb") as f: data = f.read()
                self.assertNotIn(self.secret[0].encode(), data); self.assertNotIn(self.secret[1].encode(), data)
                self.assertEqual(self.secret[2].encode() in data, n == "key.json")
        for part in self.secret: self.assertNotIn(part, self.said)

    def test_no_dip_is_made_with_a_side_missing(self):
        opened, _, _, ordinary = pictures.read(self.reports)
        make, donor = pictures.Maker(1, ordinary), min(opened, key=lambda s: abs(s.ab - 21))
        def made():
            return [make.dip(shape, donor, False) is not None for shape in (pictures.even, pictures.fast_then_slow, pictures.slow_then_fast, pictures.two_bottoms) for _ in range(3)]
        self.assertGreaterEqual(sum(made()), 10)
        # The same star with its dip so late that it is faint until hour 20.4. The last measurement is at hour 20.88, so three are left after that.
        later = int((20.45 - donor.dip[1]) / 0.145)
        donor.light, donor.err, donor.dip = np.roll(donor.light, later), np.roll(donor.err, later), tuple(h + 0.145 * later for h in donor.dip)
        self.assertEqual(sum(made()), 0)

    def test_a_made_dip_looks_as_long_and_as_deep_as_the_open_one(self):
        opened, _, _, ordinary = pictures.read(self.reports)
        ratio = []
        for k, donor in enumerate(opened[:40]):
            # Written here once more: around the lowest of the medians of five, as far as a quarter of the largest loss is gone.
            sizes = []
            for h, y in ((donor.hours, donor.light), [np.array(pictures.Maker(k, ordinary).dipped(pictures.fast_then_slow, [donor])["light"][x]) for x in ("hours", "light")]):
                h, y = h[np.isfinite(y)], y[np.isfinite(y)] / np.nanmedian(y)
                five = np.array([np.median(y[max(0, i - 2):i + 3]) for i in range(len(y))])
                bottom = int(np.argmin(five)); back = np.flatnonzero(five >= 1 - 0.25 * (1 - five.min()))
                left, right = back[back < bottom][-1] + 1, back[back > bottom][0] - 1
                sizes.append((h[right] - h[left], 1 - five.min()))
            ratio.append(np.array(sizes[1]) / sizes[0])
        np.testing.assert_allclose(np.median(ratio, axis=0), 1, atol=0.02)

    def test_the_seed_decides_and_the_salts_do_not(self):
        pictures_of = lambda key: [p["sha256"] for p in key["pictures"]]
        self.assertEqual(pictures_of(self.make("salts", [self.secret[0], "d8" * 32, "e9" * 32])), pictures_of(self.key))
        # Some open dips are shown with both seeds, but nearly never under the same number.
        same = [a == b for a, b in zip(pictures_of(self.make("seed", ["fa" * 32] + self.secret[1:])), pictures_of(self.key))]
        self.assertLess(sum(same), 5)


class ByHand(unittest.TestCase):
    def test_a_dip_is_made_so_that_the_program_would_measure_what_it_measured(self):
        # A dip of cos^2 that takes 30% is 4 hours long and has its middle at hour 6. With noise of 5% what loses more than 15% is faint: cos^2 > 1/2, so
        # hours 5 to 7. Half of these points lie within half an hour of the middle, so the median loss is 0.3 cos^2(pi/8) = 0.256066.
        deep, half, middle = pictures.like(pictures.even, SimpleNamespace(noise=0.05, loss=0.256066, dip=(5.0, 7.0)))
        self.assertAlmostEqual(deep, 0.3, 3); self.assertAlmostEqual(half, 2, 2); self.assertAlmostEqual(middle, 6, 2)

    def test_the_shapes(self):
        x = np.array([-1, -0.8, -0.6, -0.5, 0, 0.2, 0.5, 1])
        for shape, share in ((pictures.even, [0, .0955, .3455, .5, 1, .9045, .5, 0]), (pictures.fast_then_slow, [0, .5, 1, None, None, .5, None, 0]), (pictures.two_bottoms, [0, .3455, None, 1, .5, None, 1, 0])):
            for got, want in zip(shape(x), share):
                if want is not None: self.assertAlmostEqual(got, want, 3, shape.__name__)
        np.testing.assert_allclose(pictures.slow_then_fast(x), pictures.fast_then_slow(-x))

    def test_three_faint_measurements_in_a_row_are_a_second_dip(self):
        hours, light = np.arange(20.0), np.ones(20)
        light[1:6] = 0.8
        second = lambda: pictures.second_dip(hours, light, 0.05, 0.15, 1, 5)      # stars as bright scatter by 15%, so 20% is no weaker dip
        self.assertFalse(second())
        light[[12, 14]] = 0.8
        self.assertFalse(second())
        light[13] = np.nan      # not measured, so the row goes on
        self.assertFalse(second())
        light[15] = 0.8
        self.assertTrue(second())

    def test_a_weaker_second_dip_is_one_too_and_a_drift_or_the_edge_of_the_dip_is_none(self):
        # The dip loses 20%, so a second one has to lose more than 5%. Two times the scatter is 2%. The search itself would see nothing with a noise of 5%.
        hours, one = np.arange(40.0), np.ones(40); one[10:16] = 0.8
        def second(places, light, base=one): 
            x = base.copy(); x[places] = light
            return pictures.second_dip(hours, x, 0.05, 0.01, 10, 15)
        self.assertTrue(second(slice(26, 31), 0.93)); self.assertTrue(second(slice(0, 5), 0.93), "one that has begun before")
        self.assertFalse(second(slice(26, 31), 0.96), "too weak")
        self.assertFalse(second(slice(26, 28), 0.93), "two points are no dip")
        self.assertFalse(second(slice(16, 22), 0.94), "the end of the dip")
        slow = one.copy(); slow[16:22] = 0.96
        self.assertFalse(second(slice(22, 28), 0.94, slow), "the light has not come back in between")
        self.assertFalse(second(slice(0, 40), one * (1 + 0.03 * np.sin(hours / 6))), "a drift of 3%")
        shallow = np.ones(40); shallow[10:16] = 0.95
        self.assertFalse(pictures.second_dip(hours, np.where((hours > 25) & (hours < 31), 0.985, shallow), 0.05, 0.01, 10, 15), "less than two times the scatter")

    def test_the_mirror_line_goes_through_the_middle_of_an_even_dip(self):
        # An even dip around hour 10.03, with a scatter of 2%. One stray point on its edge moves the middle between both ends, and not the line.
        hours, random, off = 0.145 * np.arange(145), np.random.default_rng(3), []
        for _ in range(40):
            light = 1 - 0.2 * pictures.even((hours - 10.03) / 2) + random.normal(size=145) * 0.02
            middle, half, _ = pictures.lowest_part(hours, light)
            off.append([abs(x - 10.03) for x in (middle, pictures.mirror(hours, light, middle, half))])
        old, new = np.median(off, axis=0)
        self.assertLess(new, 0.05); self.assertLess(new, 0.8 * old)
        # A lopsided one has no such line: blue and grey lie apart wherever it is.
        light = 1 - 0.2 * pictures.fast_then_slow((hours - 10) / 2)
        at = pictures.mirror(hours, light, *pictures.lowest_part(hours, light)[:2])
        near = abs(hours - at) < 1.5
        self.assertGreater(np.max(abs(light[near] - np.interp(2 * at - hours[near], hours, light))), 0.05)

    def test_the_second_panel_shows_nothing_but_measured_hours(self):
        hours = 0.145 * np.arange(145)
        # Up and down with a period of 8 hours. The lowest points are at hours 1 and 9 and 17, and the first a little lower. Its surroundings are cut off.
        light = 1 - 0.1 * np.cos(2 * np.pi * (hours - 1) / 8) - 0.005 * (hours < 3)
        at, reach = pictures.panel(hours, light)
        self.assertTrue(min(abs(at - 9), abs(at - 17)) < 0.2 and at - reach >= 0 and at + reach <= hours[-1], (at, reach))
        # One dip close to the beginning: the panel gets narrower, but it holds the dip.
        light = 1 - 0.2 * pictures.even((hours - 2.5) / 2)
        at, reach = pictures.panel(hours, light)
        self.assertAlmostEqual(at, 2.5, 1); self.assertAlmostEqual(reach, 2.5, 1)
        # In the middle it reaches 2.2 times as far as a quarter of the loss: 2.2 * 2/3 * 2 hours = 2.93.
        at, reach = pictures.panel(hours, 1 - 0.2 * pictures.even((hours - 10) / 2))
        self.assertAlmostEqual(at, 10, 1); self.assertAlmostEqual(reach, 2.93, delta=0.2)

    def test_a_stray_point_does_not_squeeze_the_picture(self):
        hours, err = 0.145 * np.arange(145), np.full(145, 0.01)
        light = 1 - 0.2 * pictures.even((hours - 10) / 2) + np.random.default_rng(3).normal(size=145) * 0.01
        low, high = pictures.limits(hours, light, err)
        self.assertLess(low, 100 * (light - err).min()); self.assertGreater(high, 100 * (light + err).max())
        far = light.copy(); far[[20, 120]] = 1.5, 0.5
        self.assertEqual([round(x) for x in pictures.limits(hours, far, err)], [round(low), round(high)])
        far = light.copy(); far[int(np.argmin(light))] = 0.6      # in the dip nothing is hidden
        self.assertLess(pictures.limits(hours, far, err)[0], 60)
        for row in (2, 3):                                        # two or three in a row are not stray
            far = light.copy(); far[20:20 + row] = 1.5
            self.assertGreater(pictures.limits(hours, far, err)[1], 150)

    def test_a_dip_is_seen_whole_if_the_usual_light_is_there_on_both_sides(self):
        # The scatter of stars as bright is 2%, so five in a row with a median of 98% or more are at the usual light (docs/research/20-volunteer-pilot.md).
        hours = np.arange(20.0)
        def whole(after, before=(1.0,) * 6):
            light = np.concatenate([before, [0.8] * 4, after])
            return pictures.seen_whole(hours[:len(light)], light, 0.02, len(before), len(before) + 3)
        self.assertTrue(whole([0.90, 0.95, 1.0, 0.99, 0.981, 0.97, 1.0]))
        self.assertFalse(whole([0.90, 0.95, 0.96, 0.97, 0.97, 0.975]), "the light is still coming back")
        self.assertFalse(whole([0.95, 1.01, 0.95, 0.96, 0.96, 0.95]), "one high measurement is chance")
        self.assertFalse(whole([1.0] * 4), "four are too few")
        self.assertTrue(whole([1.0, 1.0, np.nan, 1.0, 1.0, 1.0]), "a gap does not end the row")
        self.assertFalse(whole([1.0] * 6, before=(0.96,) * 6), "the other side counts as well")

    def test_a_dip_whose_bottom_was_not_measured_is_not_seen_whole(self):
        # Measured once an hour. The light is at 80% from hour 6 to hour 17, so the lowest part is 11 hours long and a quarter of it is 2.75 hours.
        hours, light = np.arange(30.0), np.where(abs(np.arange(30) - 11.5) < 6, 0.8, 1.0)
        def whole(*missing):
            seen = light.copy(); seen[list(missing)] = np.nan
            return pictures.seen_whole(hours, seen, 0.02, 6, 17)
        self.assertTrue(whole()); self.assertTrue(whole(11)); self.assertTrue(whole(9, 14))
        self.assertFalse(whole(11, 12), "3 hours without a measurement")
        self.assertTrue(whole(24, 25, 26), "a gap far from the dip")
        # A dip of two hours: the steps between its three measurements are half of it, but nothing is missing.
        self.assertTrue(pictures.seen_whole(hours, np.where(abs(np.arange(30) - 11) < 2, 0.8, 1.0), 0.02, 10, 12))

    def test_what_explains_a_choice_begins_and_ends_with_the_usual_light(self):
        hours = 0.145 * np.arange(145)
        dip = lambda middle, half: 1 - 0.3 * pictures.even((hours - middle) / half)
        self.assertTrue(pictures.explains(hours, dip(10, 3), 0.01))
        self.assertFalse(pictures.explains(hours, dip(19.5, 2), 0.01), "the end is missing")
        # The second panel holds 2.2 times what loses a quarter of the most: cos^2 > 1/4, 2/3 of 4 hours to each side of hour 15. So it ends at 20.87.
        self.assertTrue(pictures.explains(hours[:145], dip(15, 4), 0.01))
        self.assertFalse(pictures.explains(hours[:142], dip(15, 4)[:142], 0.01), "the measurements end at hour 20.4")
        self.assertFalse(pictures.explains(hours, dip(10, 3) - 0.05 * (hours < 1), 0.01), "it begins with the end of another dip")

    def test_the_longest_run(self):
        self.assertEqual(pictures.longest_run([5.0, 1.0, 1.1, 5.2, 5.1]), [0, 4, 3])


if __name__ == "__main__": unittest.main()
