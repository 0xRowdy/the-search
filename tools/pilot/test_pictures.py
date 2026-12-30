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
    """130 stars with an open dip, 20 pairs, 25 that pulsate and 200 ordinary ones."""
    level = random.uniform(0.98, 1.02, len(MJD))
    def light(ab, share, ratio=1.0):
        flux = 10 ** (0.4 * (31.4 - ab)); err = 0.004 * 10 ** (0.2 * (ab - 20)); scatter = 1.4 * err * ratio
        y = flux * level * share * (1 + random.normal(size=len(MJD)) * scatter)
        missing = random.random(len(MJD)) < 0.01
        return {"ra": 80 + random.random(), "dec": -69 - random.random(), "ab_mag": ab, "scatter": scatter, "ratio": ratio,
                "flux_njy": [None if m else float(v) for v, m in zip(y, missing)], "err_njy": [None if m else float(flux * l * err) for l, m in zip(level, missing)]}
    def dip(ab, known, status):
        half, middle, deep = random.uniform(1, 2.5), random.uniform(4, 17), random.uniform(0.12, 0.3)
        seen = np.flatnonzero(abs(HOURS - middle) < 0.75 * half)
        detections.append({"target": {"name": f"star {len(detections)}"}, "checks": [{"name": "known variable star", "detail": known, "outcome": "Survived"}, {"name": "pulsating star or pair of stars", "detail": "", "outcome": "Survived"}]})
        statuses.append(status)
        dips.append({"first_mjd_utc": MJD[seen[0]], "last_mjd_utc": MJD[seen[-1]], "start_cut_off": False, "end_cut_off": False, "light": light(ab, 1 - deep * np.cos(np.pi / 2 * np.clip((HOURS - middle) / half, -1, 1)) ** 2, 1.2)})
    detections, statuses, dips = [], [], []
    for _ in range(130): dip(random.uniform(20.5, 22), "not listed", "Unvetted")
    for k in range(20): dip(19.5 if k < 6 else 20.5, f"OGLE-LMC-ECL-{k}, NC, 3 days", "Rejected")
    pulsating = [{"listed": f"OGLE-LMC-RRLYR-{k}, RRab", "light": light(19.5, 1 + 0.2 * np.sin(2 * np.pi * HOURS / random.uniform(6, 10)))} for k in range(25)]
    ordinary = [light(ab, 1.0) for ab in np.linspace(19, 23, 200)]
    return {"detector": detector, "exposures": [{"mjd_utc": m, "level": float(l)} for m, l in zip(MJD, level)], "report": {"detections": detections}, "statuses": statuses,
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
        self.assertEqual(Counter((p["group"], p["answer"], p["simulated"]) for p in self.key["pictures"]), {
            ("test", "A", False): 8, ("test", "A", True): 7, ("test", "B", True): 15, ("test", "C", True): 15, ("open", None, False): 75,
            ("explain", "A", False): 1, ("explain", "A", True): 1, ("explain", "B", False): 1, ("explain", "B", True): 1, ("explain", "C", True): 2})
        self.assertEqual({p["simulated"] for p in self.key["pictures"] if "SIMULATED" in p["what"]}, {True})
        self.assertEqual({p["simulated"] for p in self.key["pictures"] if "SIMULATED" not in p["what"]}, {False})

    def test_no_open_dip_is_used_twice(self):
        used = [p["like"] for p in self.key["pictures"] if p["simulated"]] + [p["what"].split(": ")[1] for p in self.key["pictures"] if p["group"] == "open"]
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
        hours, light = np.arange(10.0), np.ones(10)
        light[[1, 2, 3]] = 0.8
        self.assertFalse(pictures.faint_row(hours, light, 0.05, 1, 3))
        light[[6, 8]] = 0.8
        self.assertFalse(pictures.faint_row(hours, light, 0.05, 1, 3))
        light[7] = np.nan       # not measured, so the row goes on
        self.assertFalse(pictures.faint_row(hours, light, 0.05, 1, 3))
        light[9] = 0.8
        self.assertTrue(pictures.faint_row(hours, light, 0.05, 1, 3))

    def test_the_longest_run(self):
        self.assertEqual(pictures.longest_run([5.0, 1.0, 1.1, 5.2, 5.1]), [0, 4, 3])


if __name__ == "__main__": unittest.main()
