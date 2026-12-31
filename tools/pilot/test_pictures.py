"""Tests pictures.py on made-up reports. Every light curve in here is SIMULATED.

  uv run --no-project --with numpy==2.4.0 --with matplotlib==3.10.8 python3 -I tools/pilot/test_pictures.py"""
import contextlib, hashlib, importlib.util, io, json, os, struct, tempfile, unittest
from collections import Counter
from types import SimpleNamespace
import numpy as np
from PIL import Image

spec = importlib.util.spec_from_file_location("pictures", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures.py"))
pictures = importlib.util.module_from_spec(spec); spec.loader.exec_module(pictures)

MJD = [100 + 0.12 * k / 24 for k in range(55)] + [112 + 0.145 * k / 24 for k in range(145)]
HOURS = np.array([24 * (m - 112) for m in MJD])


def report(detector, random):
    """130 stars with an open dip, 20 pairs, 25 that pulsate and 200 ordinary ones. And some that must not be used, each with the reason in its name. The report
    says "Real", because the script takes nothing else. Stars with a dip have larger errors than ordinary ones and scatter more, as in the real reports."""
    level = random.uniform(0.9, 1.1, len(MJD))
    def light(ab, share, ratio=1.0, larger=1.0):
        flux = 10 ** (0.4 * (31.4 - ab)); err = 0.004 * 10 ** (0.2 * (ab - 20)); scatter = 1.4 * err * ratio
        y = flux * level * share * (1 + random.normal(size=len(MJD)) * scatter)
        missing = random.random(len(MJD)) < 0.01
        return {"ra": 80 + random.random(), "dec": -69 - random.random(), "ab_mag": ab, "scatter": scatter, "ratio": ratio,
                "flux_njy": [None if m else float(v) for v, m in zip(y, missing)], "err_njy": [None if m else float(flux * l * err * larger) for l, m in zip(level, missing)]}
    def lost(middle, half, deep): return deep * np.cos(np.pi / 2 * np.clip((HOURS - middle) / half, -1, 1)) ** 2
    def dip(ab, known, status, middle=None, why="", outcome="Survived", half=None, share=None, ratio=1.5):
        half, middle, deep = half or random.uniform(1, 2.5), middle or random.uniform(4, 17), random.uniform(0.12, 0.3)
        if share is None: share = 1 - lost(middle, half, deep)
        seen = np.flatnonzero(abs(HOURS - middle) < 0.75 * half)
        detections.append({"target": {"name": f"star {len(detections)}{why}"}, "checks": [{"name": "known variable star", "detail": known, "outcome": "Survived"}, {"name": "pulsating star or pair of stars", "detail": "", "outcome": outcome}]})
        statuses.append(status)
        dips.append({"first_mjd_utc": MJD[seen[0]], "last_mjd_utc": MJD[seen[-1]], "start_cut_off": False, "end_cut_off": False, "light": light(ab, share, ratio, 1.3)})
    detections, statuses, dips = [], [], []
    pair = "OGLE-LMC-ECL-7, NC, 3 days"
    for _ in range(130): dip(random.uniform(20.5, 22), "not listed", "Unvetted")
    for k in range(20): dip(19.0 if k < 6 else 20.5, f"OGLE-LMC-ECL-{k}, NC, 3 days", "Rejected")
    for k in range(5):
        dip(21, "not listed", "Unvetted", middle=20.5, why=" UNFIT: it ends too early")
        dip(20.5, pair, "Rejected", middle=0.4, why=" UNFIT: it begins too late")
        for known, status in (("not listed", "Unvetted"), (pair, "Rejected")):
            dip(20.6, known, status, middle=6, half=2, why=" UNFIT: a second dip", share=1 - lost(6, 2, 0.25) - lost(15, 2, 0.12))
            # After this dip the light stays 4 times the scatter of stars as bright too low, 0.0056 at AB 20. The star's own scatter is three times as large, because the dip is
            # long, and light and dip together make the usual light lower. By its own scatter it would be back in 60 of 60 tries, and by that of stars as bright in none.
            dip(20.6, known, status, middle=15, half=4, why=" UNFIT: the light does not come back", share=np.minimum(1 - lost(15, 4, 0.3), np.where(HOURS > 15, 1 - 4 * 0.0056 * 10 ** 0.12, 1)), ratio=1.0)
        dip(20.5, "OGLE-LMC-ECL-7, C, 0.3 days", "Rejected", why=" UNFIT: the stars touch, so the light never rests")
        dip(20.5, pair, "Rejected", why=" UNFIT: up and down all the time", outcome="Explained")
        dip(21, "not listed", "Rejected", why=" UNFIT: not open")
    swing = lambda period: 1 + 0.2 * np.sin(2 * np.pi * HOURS / period)
    pulsating = [{"listed": f"OGLE-LMC-RRLYR-{k}, RRab", "light": light(19.5, swing(random.uniform(6, 10)))} for k in range(25)]
    pulsating += [{"listed": f"OGLE-LMC-RRLYR-{k}, UNFIT: one swing takes 40 hours", "light": light(19.5, swing(40))} for k in range(30, 35)]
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
        with open(f"{d}/one/light.json") as f: cls.light = json.load(f)
        cls.stars = pictures.read(cls.reports)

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
        self.assertEqual({k: v["origin"] for k, v in self.light.items()}, {p["picture"]: p["origin"] for p in self.key["pictures"]})
        # Only what the script made was made from something, and only that says so.
        for p in self.key["pictures"]: self.assertEqual((p["origin"], p["what"].split(":")[0]), ("SIMULATED",) * 2 if "like" in p else ("Real",) * 2)

    def test_no_report_on_simulated_data_is_drawn(self):
        with open(self.reports[0]) as f: d = json.load(f)
        with open(f"{self.d}/simulated.json", "w") as f: json.dump({**d, "origin": "Simulated"}, f)
        with self.assertRaisesRegex(SystemExit, "not a report on real data"): pictures.read([f"{self.d}/simulated.json"])

    def test_a_star_that_fits_no_answer_is_nowhere(self):
        opened, pairs, pulsating, _ = self.stars
        self.assertGreater(min(len(opened) - 200, len(pairs) - 30, len(pulsating) - 40), 0)
        self.assertEqual(Counter(s.name.split("UNFIT: ")[1] for some in (opened, pairs, pulsating) for s in some if "UNFIT" in s.name), {})
        for p in self.key["pictures"]:
            if p["answer"] == "B": continue
            y = np.array(self.light[p["picture"]]["light"]); low = int(np.argmin(y))
            # The noise in these reports is at most 3%, and the light is back within 2% for five measurements on both sides of the lowest one.
            five = [np.median(y[i:i + 5]) for i in range(len(y) - 4)]
            self.assertGreater(min(max(five[:max(low - 4, 1)]), max(five[low + 1:], default=0)), 0.97, p["what"])

    def test_the_answer_is_the_shape_that_was_made(self):
        shapes = lambda group: Counter((p["answer"], p["shape"]) for p in self.key["pictures"] if p["origin"] == "SIMULATED" and p["group"] == group)
        self.assertEqual(shapes("test"), {("A", "even"): 7, ("B", "pulsating"): 15, ("C", "fast_then_slow"): 5, ("C", "slow_then_fast"): 5, ("C", "two_bottoms"): 5})
        self.assertEqual(shapes("explain"), {("A", "even"): 1, ("B", "pulsating"): 1, ("C", "fast_then_slow"): 1, ("C", "two_bottoms"): 1})

    def test_a_picture_shows_the_numbers_that_stand_under_its_name(self):
        for p in self.key["pictures"][:5] + self.key["pictures"][-2:]:
            where, said = ("explain", pictures.EXPLAINED[p["origin"]]) if p["group"] == "explain" else ("upload", pictures.SAID)
            pictures.draw({"light": self.light[p["picture"]]}, f"{self.d}/again.png", said)
            with Image.open(f"{self.d}/again.png") as a, Image.open(f"{self.d}/one/{where}/{p['picture']}.png") as b:
                self.assertEqual(a.convert("RGB").tobytes(), b.convert("RGB").tobytes(), p["picture"])
                # What is published is the SHA-256 of the pixels, and not of the file.
                self.assertEqual(hashlib.sha256(b.convert("RGB").tobytes()).hexdigest(), p["sha256_of_pixels"])

    def test_only_the_examples_say_what_they_are(self):
        # The line at the bottom left, below everything else.
        said = {}
        for p in self.key["pictures"]:
            with Image.open(f"{self.d}/one/{'explain' if p['group'] == 'explain' else 'upload'}/{p['picture']}.png") as image: strip = image.convert("RGB").crop((0, 660, 700, 700)).tobytes()
            said.setdefault(strip, set()).add(p["origin"] if p["group"] == "explain" else "for Zooniverse")
        self.assertEqual(sorted(map(sorted, said.values())), [["Real"], ["SIMULATED"], ["for Zooniverse"]])

    def test_the_order_tells_nothing(self):
        # The mean place of 15 out of 120 by chance is 60.5, give or take 34.6 / sqrt(15) = 9, and of more pictures it is closer.
        place = {}
        for p in self.key["pictures"]:
            if p["group"] == "explain": continue
            for what in (p["group"], p["answer"], p["origin"], p.get("shape")): place.setdefault(what, []).append(int(p["picture"]))
        for what, some in place.items():
            if len(some) >= 15: self.assertLess(abs(np.mean(some) - 60.5), 3 * 34.6 / len(some) ** 0.5, what)

    def test_a_simulated_picture_has_the_gaps_the_errors_and_the_scatter_of_the_star_that_it_copies(self):
        # Without that the ordinary star would show: in these reports stars with a dip have 1.3 times its errors and 1.5 times its scatter.
        open_dips, errors, scatter = {s.name: s for s in self.stars[0]}, [], []
        steps = lambda h, y, far: np.median(abs(np.diff(y))[far(h[1:]) & far(h[:-1])])
        for p in self.key["pictures"]:
            if p["origin"] == "Real": continue
            star, (h, y, e) = open_dips[p["like"]], (np.array(self.light[p["picture"]][k]) for k in ("hours", "light", "error"))
            there = np.isfinite(star.light); far = lambda x: (x < star.dip[0] - 1.5) | (x > star.dip[1] + 1.5)
            self.assertLessEqual(set(h.round(3)), set(star.hours[there].round(3)), "measured where the star was not")
            if p["answer"] == "B": continue
            errors.append(np.median(e[far(h)]) / np.nanmedian(star.err[far(star.hours)])); scatter.append(steps(h, y, far) / steps(star.hours[there], star.light[there], far))
        self.assertAlmostEqual(np.median(errors), 1, delta=0.03); self.assertAlmostEqual(np.median(scatter), 1, delta=0.12)

    def test_a_star_for_b_swings_as_much_as_the_open_dip_is_deep(self):
        # By itself it swings by 40%, and that would be too easy.
        open_dips, ratio = {s.name: s for s in self.stars[0]}, []
        for p in self.key["pictures"]:
            if p.get("shape") != "pulsating": continue
            star, y = open_dips[p["like"]], pictures.fives(np.array(self.light[p["picture"]]["light"]))
            ratio.append((y.max() - y.min()) / (1 - pictures.fives(star.light[np.isfinite(star.light)]).min()))
        self.assertAlmostEqual(np.median(ratio), 1, delta=0.15); self.assertLess(max(ratio), 1.5)

    def test_the_level_of_the_exposures_is_taken_out(self):
        # Here it jumps by up to 10% from one exposure to the next. What is left are steps of sqrt(2) times the scatter that the report gives, in the middle case 0.954 of that.
        scatter = {}
        for path in self.reports:
            with open(path) as f: d = json.load(f)
            for t, dip in zip(d["report"]["detections"], d["stars"]["dips"]): scatter[f"{t['target']['name']}, detector {d['detector']}"] = dip["light"]["scatter"]
        ratio = [np.nanmedian(abs(np.diff(s.light[s.hours > s.dip[1] + 1.5]))) / (0.954 * scatter[s.name]) for s in self.stars[0] if s.dip[1] < 12]
        self.assertGreater(len(ratio), 50); self.assertAlmostEqual(np.median(ratio), 1, delta=0.1)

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

    def test_no_number_has_digits_that_differ_from_system_to_system(self):
        # Two systems agree in about 15 digits. The key keeps 6, and the light 9.
        def numbers(x): return [x] if isinstance(x, float) else [n for y in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()) for n in numbers(y)]
        for some, digits in ((self.key, 6), (self.light, 9)):
            self.assertGreater(len(numbers(some)), 100)
            self.assertEqual([n for n in numbers(some) if n != float(f"{n:.{digits}g}")], [])

    def test_a_run_that_ends_early_says_only_why(self):
        # Whoever knew the seed, or the state of the random numbers, could make the key.
        with open(self.reports[0]) as f: d = json.load(f)
        d["stars"]["ordinary"] = d["stars"]["ordinary"][:60] + d["stars"]["ordinary"][-60:]     # none of AB 20.2 to 21.8
        with open(f"{self.d}/few.json", "w") as f: json.dump(d, f)
        with contextlib.redirect_stdout(io.StringIO()) as said, contextlib.redirect_stderr(said), self.assertRaises(SystemExit) as end:
            pictures.main(f"{self.d}/one.txt", [f"{self.d}/few.json"], f"{self.d}/early")
        self.assertRegex(str(end.exception), r"^no ordinary star is left of AB \d\d\.\d\. Nothing was drawn\. Take another seed$")
        self.assertRegex(said.getvalue(), r"^\d+ open dips and \d+ at pairs of stars, whole and without a second one, \d+ RR Lyrae stars that swing, 120 ordinary stars\n$")
        self.assertFalse(os.path.exists(f"{self.d}/early"))

    def test_no_dip_is_made_with_a_side_missing_or_with_a_second_one(self):
        opened, _, _, ordinary = pictures.read(self.reports)
        make, donor = pictures.Maker(1, ordinary), min(opened, key=lambda s: abs(s.ab - 21))
        def made():
            return [make.dip(shape, donor, False) is not None for shape in (pictures.even, pictures.fast_then_slow, pictures.slow_then_fast, pictures.two_bottoms) for _ in range(3)]
        self.assertGreaterEqual(sum(made()), 10)
        # The same ordinary stars, but each has a dip of its own, of 10%, far from the other.
        own = 15 if donor.dip[1] < 10 else 3
        for o in ordinary: o.light = o.light * (1 - 0.1 * pictures.even((o.hours - own) / 2))
        make = pictures.Maker(1, ordinary)
        self.assertEqual(sum(made()), 0)
        make = pictures.Maker(1, pictures.read(self.reports)[3])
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
        pictures_of = lambda key: [p["sha256_of_pixels"] for p in key["pictures"]]
        # Drawing is slow and no chance is in it. So here a "picture" is a row of pixels that holds the light.
        def draw(p, path, said=""): Image.frombytes("RGB", (len(p["light"]["light"]) * 4, 2), np.array(p["light"]["light"] * 3).tobytes()).save(path)
        self.addCleanup(setattr, pictures, "draw", pictures.draw); pictures.draw = draw
        first = pictures_of(self.make("first", self.secret))
        self.assertEqual(pictures_of(self.make("salts", [self.secret[0], "d8" * 32, "e9" * 32])), first)
        # Some open dips are shown with both seeds, but nearly never under the same number.
        same = [a == b for a, b in zip(pictures_of(self.make("seed", ["fa" * 32] + self.secret[1:])), first)]
        self.assertLess(sum(same), 5)


class ByHand(unittest.TestCase):
    def test_a_file_that_holds_no_secret_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            for text in ("1 2 3", "\n".join(["a5" * 32] * 2), "\n".join(["a5" * 32, "b6" * 32, "c7" * 31])):
                with open(f"{d}/s.txt", "w") as f: f.write(text)
                with self.assertRaisesRegex(SystemExit, "three lines of 64"): pictures.main(f"{d}/s.txt", [], f"{d}/out")

    def test_less_light_scatters_as_much_as_a_fainter_star(self):
        # Error and scatter grow by 10^(0.2 m) here, as when the light itself is the noise. A quarter of the light is 1.505 magnitudes less, so both double
        # against what is left: half of what they were against the whole. Without new noise the scatter would be a quarter.
        random, hours = np.random.default_rng(4), 0.145 * np.arange(20000)
        def star(ab, n=145):
            of = 0.01 * 10 ** (0.2 * (ab - 20))
            return SimpleNamespace(ab=ab, njy=10 ** (0.4 * (31.4 - ab)), noise=of, hours=hours[:n], light=1 + of * random.normal(size=n), err=np.full(n, of))
        one = star(20.0, 20000)
        host = SimpleNamespace(star=one, light=one.light, err=one.err, fresh=random.normal(size=20000), stretch=[1, 1, 1])
        light, err = pictures.Fainter([star(ab) for ab in np.linspace(19, 23, 200)]).dim(host, np.full(20000, 0.25))
        self.assertAlmostEqual(np.mean(light), 0.25, 3); self.assertAlmostEqual(np.std(light) / 0.005, 1, delta=0.05); self.assertAlmostEqual(np.median(err) / 0.005, 1, delta=0.05)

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
            off.append([abs(x - 10.03) for x in (middle, pictures.mirror(hours, light, middle, half), pictures.panel(hours, light)[0])])
        old, new, shown = np.median(off, axis=0)
        self.assertLess(new, 0.05); self.assertLess(new, 0.8 * old)
        self.assertEqual(shown, new, "the panel has its middle at this line")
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
