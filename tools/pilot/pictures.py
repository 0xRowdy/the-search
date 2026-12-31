"""Draws the 120 pictures of the first volunteer pilot, and six that explain the choices (docs/adr/0008, docs/research/20-volunteer-pilot.md).

  uv run --no-project --with numpy==2.4.0 --with matplotlib==3.10.8 python3 -I tools/pilot/pictures.py SECRET roman-1.json roman-2.json OUT

SECRET is a file with three lines of 32 random bytes each: the seed, a salt for the file itself, and a salt that goes into key.json. Make it once, with
  python3 -c "import secrets; [print(secrets.token_hex(32)) for _ in range(3)]" > SECRET

The reports are those of `the-search roman 1018 --detector 1 --exposures 200 --json` and of detector 2. OUT must not exist. It gets
  upload/     001.png to 120.png and manifest.csv, for Zooniverse. Nothing in there says what a picture is
  explain/    the six with answers. Each says in the picture whether it is Real or SIMULATED
  key.json    what each picture is, what every SIMULATED one was made of, and the SHA-256 of its pixels. PRIVATE until the round is over
  light.json  the numbers in each picture. PRIVATE until then as well

Whoever has SECRET and the reports can make the key. So it is PRIVATE too. Before the round only `shasum -a 256` of SECRET and of key.json is published.
key.json comes out the same on macOS and on Linux with these versions. The PNG files do not, but their pixels do.
SIMULATED pictures are real light of one star into which this script multiplies a dip, or the swing of another star."""
import csv, hashlib, json, os, re, sys, warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image      # comes with matplotlib

RUN_GAP = 0.25          # days. A longer wait ends a run of exposures, as in roman/dips.blood
FAINT = 3.0             # a point is faint this many times the noise below the median, as sky.PEAK
SIDE = 5                # measurements in a row that show the usual light before and after a dip
STRAY = 5.0             # a single point that lies this many times the scatter from both of its neighbours does not stretch the axis
ALIKE = 0.15            # magnitudes between an open dip and the ordinary star that takes its place
OPEN, EACH = 75, 15     # open dips, and test pictures for each choice
REAL_A = 8              # of the 15 for A
HALF = 0.25             # the second panel holds where at least this share of the largest loss is gone,
PANEL = 2.2             # and it reaches this many times as far to both sides
CHOICES = {"A": "One dip with one bottom, the same on both sides", "B": "It goes up and down all the time", "C": "One dip of another shape: lopsided, or with two bottoms"}
SAID = "Some pictures here are SIMULATED. This may be one."
EXPLAINED = {"Real": "Real: the light of a star, as it was measured.", "SIMULATED": "SIMULATED: made by us, from the light of real stars."}

INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e4e4e4", "#257de0", "#9c9c9c"


# ---- the light curves of the reports

class Star:
    """The light of one star in the longest run: hours since the run began, the share of its usual light, and the error of that."""
    def __init__(s, name, light, exposures, run):
        s.name, s.ab = name, light["ab_mag"]
        level = np.array([exposures[i]["level"] or np.nan for i in run])
        flux = np.array([light["flux_njy"][i] if light["flux_njy"][i] is not None else np.nan for i in run]) / level
        err = np.array([light["err_njy"][i] if light["err_njy"][i] is not None else np.nan for i in run]) / level
        s.hours = np.array([24 * (exposures[i]["mjd_utc"] - exposures[run[0]]["mjd_utc"]) for i in run])
        s.njy = float(np.nanmedian(flux))
        s.light, s.err = flux / s.njy, err / s.njy
        s.peers = light["scatter"] / light["ratio"]
        # As dips.blood: the larger of its own scatter and that of stars as bright.
        s.noise = max(s.peers, 1.4826 * np.nanmedian(abs(s.light - 1)))


def longest_run(mjd):
    order = sorted(range(len(mjd)), key=lambda i: mjd[i])
    runs = [[order[0]]]
    for a, b in zip(order, order[1:]):
        runs.append([b]) if mjd[b] - mjd[a] > RUN_GAP else runs[-1].append(b)
    return max(runs, key=len)


def read(paths):
    """Open dips and pairs of stars that OGLE lists, each with one dip in the longest run that is seen whole, and no second one, pulsating
    stars, ordinary stars."""
    opened, pairs, pulsating, ordinary = [], [], [], []
    for path in paths:
        with open(path) as f: d = json.load(f)
        if d["origin"] != "Real": sys.exit(f"{path} is not a report on real data")
        ex, kept = d["exposures"], d["stars"]
        mjd = [e["mjd_utc"] for e in ex]
        run = longest_run(mjd)
        first, last = mjd[run[0]], mjd[run[-1]]
        where = f"detector {d['detector']}"
        for det, status, dip in zip(d["report"]["detections"], d["statuses"], kept["dips"], strict=True):
            if dip["first_mjd_utc"] < first or dip["last_mjd_utc"] > last or dip["start_cut_off"] or dip["end_cut_off"]: continue
            s = Star(f"{det['target']['name']}, {where}", dip["light"], ex, run)
            s.dip = tuple(24 * (dip[k] - first) for k in ("first_mjd_utc", "last_mjd_utc"))
            inside = s.light[(s.hours >= s.dip[0] - 1e-6) & (s.hours <= s.dip[1] + 1e-6)]
            s.loss, s.most = 1 - np.nanmedian(inside), 1 - np.nanmin(inside)
            if second_dip(s.hours, s.light, s.noise, s.peers, *s.dip) or not seen_whole(s.hours, s.light, s.peers, *s.dip): continue
            checks = {c["name"]: c for c in det["checks"]}
            known = checks["known variable star"]["detail"]
            if status == "Unvetted": opened.append(s)
            elif "-ECL-" in known and ", NC, " in known and checks["pulsating star or pair of stars"]["outcome"] != "Explained":
                s.name += f", {known}"
                pairs.append(s)
        for p in kept["pulsating"] or []:
            if "-RRLYR-" not in p["listed"]: continue
            s = Star(f"{p['listed']}, {where}", p["light"], ex, run)
            if swings(s): pulsating.append(s)
        ordinary += [Star(f"Roman {o['ra']:.5f} {o['dec']:.5f}, {where}", o, ex, run) for o in kept["ordinary"]]
    return opened, pairs, pulsating, ordinary


def fives(light):
    """The median of each measurement and the two before and after it, so that a single stray one changes nothing."""
    ends = lambda some: [np.median(light[max(0, i - 2):i + 3]) for i in some]
    if len(light) < 5: return np.array(ends(range(len(light))))
    inner = np.median(np.lib.stride_tricks.sliding_window_view(light, 5), axis=1)
    return np.concatenate([ends((0, 1)), inner, ends((len(light) - 2, len(light) - 1))])


def second_dip(hours, light, noise, peers, start, end):
    """Whether there is a second dip besides that from `start` to `end`: three faint measurements in a row, as the search counts them, or a weaker one. For
    that the light comes back to the usual and is then low again, by more than `HALF` of the largest loss and twice the scatter of stars as bright."""
    there = np.isfinite(light); hours, light = hours[there], light[there]
    row = 0
    for h, x in zip(hours, light):
        row = row + 1 if x < 1 - FAINT * noise and not start - 1e-6 <= h <= end + 1e-6 else 0
        if row == 3: return True
    five = fives(light)
    middle, half, loss = lowest_part(hours, light)
    low, back = five < 1 - max(HALF * loss, 2 * peers), five >= 1 - peers
    for side in (np.flatnonzero(hours < middle - half - 1e-6)[::-1], np.flatnonzero(hours > middle + half + 1e-6)):
        came = np.flatnonzero(back[side])
        if len(came) and low[side][came[0]:].any(): return True
    return False


def usual(light, peers):
    """Where the light of `SIDE` measurements in a row is the usual one: their median is at most the scatter of stars as bright below it. The star's own
    scatter would not do, because a long dip makes it larger."""
    if len(light) < SIDE: return np.zeros(0, bool)
    return np.median(np.lib.stride_tricks.sliding_window_view(light, SIDE), axis=1) >= 1 - peers


def seen_whole(hours, light, peers, start, end):
    """Whether the light is the usual one some time before the dip from `start` to `end`, and some time after it, and no long gap is in its lowest part. If not,
    a side or the bottom is missing, and no answer is right (docs/research/20-volunteer-pilot.md)."""
    there = np.isfinite(light)
    return not gap(hours[there], light[there]) and all(usual(light[there & side], peers).any() for side in (hours < start - 1e-6, hours > end + 1e-6))


def gap(hours, light):
    """Whether measurements are missing for more than a quarter of the lowest part. The hill between two bottoms could hide there."""
    middle, half, _ = lowest_part(hours, light)
    waits = np.diff(hours[abs(hours - middle) <= half + 1e-6])
    return len(waits) == 0 or waits.max() > max(half / 2, 1.5 * np.median(np.diff(hours)))


def explains(hours, light, peers):
    """Whether a picture is good enough to explain A or C: the light is the usual one at the very beginning and at the very end, and the second panel ends
    before the measurements do."""
    there = np.isfinite(light)
    calm_ends = usual(light[there], peers)
    return bool(calm_ends[0] and calm_ends[-1]) and panel_fits(hours[there], light[there])


def panel_fits(hours, light):
    """Whether the second panel is as wide as it should be, and shows nothing but hours in which the star was measured."""
    middle, half, _ = lowest_part(hours, light)
    middle = mirror(hours, light, middle, half)
    return hours[0] <= middle - PANEL * half and middle + PANEL * half <= hours[-1]


def drift(s):
    """How much the light rises and falls slowly beside the dip, more than an hour away from it."""
    far = calm(s.light)[(s.hours < s.dip[0] - 1) | (s.hours > s.dip[1] + 1)]
    return np.nanmax(far) - np.nanmin(far)


def swings(s):
    """Whether a pulsating star shows in this run what B says: it passes the middle between its top and its bottom three times or more, and its swing is ten
    times what lies between one measurement and the next. Some have too long a period for that, and some jump."""
    there = s.light[np.isfinite(s.light)]
    if len(there) < 0.9 * len(s.light): return False
    five = fives(there)
    above = five > (five.max() + five.min()) / 2
    return np.count_nonzero(above[1:] != above[:-1]) >= 3 and five.max() - five.min() > 10 * np.median(abs(np.diff(there)))


# ---- what a star shows when it is fainter

class Fainter:
    """How error and scatter change with brightness, from the ordinary stars themselves."""
    def __init__(s, ordinary):
        ordinary = sorted(ordinary, key=lambda o: o.njy)
        groups = [ordinary[i:i + 20] for i in range(0, len(ordinary), 20)]
        s.njy = np.array([np.median([o.njy for o in g]) for g in groups])
        s.err = np.array([np.median([np.nanmedian(o.err) * o.njy for o in g]) for g in groups])
        s.scatter = np.array([np.median([o.noise * o.njy for o in g]) for g in groups])
    def at(s, what, njy): return np.exp(np.interp(np.log(njy), np.log(s.njy), np.log(what)))

    def dim(s, host, left):
        """The light and the errors of a host of which only the share `left` shines in each exposure."""
        star, now = host.star, host.star.njy * left
        light, err = host.light * left, host.err * s.at(s.err, now) / s.at(s.err, star.njy)
        # The sky does not dim, so the noise does not shrink with the light. Fresh noise makes up for what is scaled away.
        lacks = s.at(s.scatter, now) ** 2 - (left * s.at(s.scatter, star.njy)) ** 2
        return light + host.fresh * host.stretch[1] * np.sqrt(np.maximum(lacks, 0)) / star.njy, err


class Host:
    """An ordinary star that takes the place of the star of an open dip. Stars with open dips are less steady than ordinary ones: they wobble more within hours.
    So the slow and the fast part of its scatter and its errors are each stretched to what that star has outside of its dip. And it has the gaps of that star."""
    def __init__(s, star, donor, random):
        s.star = star
        s.stretch = np.array(restless(donor, donor)) / restless(star, donor)
        slow = calm(star.light)
        s.light = np.where(np.isfinite(donor.light), 1 + s.stretch[0] * (slow - 1) + s.stretch[1] * (star.light - slow), np.nan)
        s.err, s.fresh = star.err * s.stretch[2], random.normal(size=len(star.hours))


def calm(light, reach=4):
    """The median of each measurement and the four before and after it: the light without its fast scatter."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")     # nine without a measurement: there is no light then
        return np.array([np.nanmedian(light[max(0, i - reach):i + reach + 1]) for i in range(len(light))])


def restless(star, donor):
    """How much `star` wobbles slowly and scatters fast, and its error, more than half an hour before and after the dip of `donor`."""
    far = (star.hours < donor.dip[0] - 0.5) | (star.hours > donor.dip[1] + 0.5)
    slow = calm(star.light)
    spread = lambda x: 1.4826 * np.nanmedian(abs(x - np.nanmedian(x)))
    return spread(slow[far]), spread((star.light - slow)[far]), np.nanmedian(star.err[far])


# ---- the shapes. Each gives the share of the largest loss, from 0 to 1, over -1 to 1

def even(x): return np.where(abs(x) < 1, np.cos(np.pi * np.clip(x, -1, 1) / 2) ** 2, 0.0)
def fast_then_slow(x): return even(np.where(x < -0.6, (x + 0.6) / 0.4, (x + 0.6) / 1.6))
def slow_then_fast(x): return fast_then_slow(-x)
def two_bottoms(x):
    side = even((abs(x) - 0.5) / 0.5)
    return np.where(abs(x) < 0.5, 0.5 + 0.5 * side, side)


def like(shape, donor):
    """How deep and how wide a shape has to be, so that the program would measure the length and the loss of `donor` if there were no noise."""
    x = np.linspace(-1, 1, 4001)
    share, limit = shape(x), FAINT * donor.noise
    length = donor.dip[1] - donor.dip[0]
    low, high = limit * 1.001, 1.0
    for _ in range(60):
        deep = (low + high) / 2
        faint = np.flatnonzero(deep * share > limit)
        inside = deep * share[faint[0]:faint[-1] + 1]
        low, high = (deep, high) if np.median(inside) < donor.loss else (low, deep)
    faint = np.flatnonzero(deep * share > limit)
    half = length / (x[faint[-1]] - x[faint[0]])
    middle = sum(donor.dip) / 2 - half * (x[faint[-1]] + x[faint[0]]) / 2
    return deep, half, middle


class Maker:
    def __init__(s, seed, ordinary):
        s.random, s.fainter, s.ordinary = np.random.default_rng(seed), Fainter(ordinary), list(ordinary)

    def take(s, stars):
        """One of them by chance, which nobody gets again."""
        return stars.pop(int(s.random.integers(len(stars))))

    def host(s, donor):
        near = [o for o in s.ordinary if abs(o.ab - donor.ab) < ALIKE]
        if not near: sys.exit(f"no ordinary star is left of AB {donor.ab:.1f}. Nothing was drawn. Take another seed")
        # Its own gaps come on top. So only the quarter with the fewest of them.
        near.sort(key=lambda o: np.sum(np.isfinite(donor.light) & ~np.isfinite(o.light)))
        o = near[int(s.random.integers(len(near) // 4 + 1))]
        s.ordinary.remove(o)
        return Host(o, donor, s.random)

    def dipped(s, shape, donors, explain=False):
        """A dip of this shape, as long and as deep as that of one of the `donors`, in the light of an ordinary star."""
        while True:
            donor = s.take(donors)
            for _ in range(5):
                made = s.dip(shape, donor, explain)
                if made: return made

    def dip(s, shape, donor, explain):
        """None if the noise of the ordinary star hides the dip or looks like a second one, or if one side of the dip is missing."""
        host = s.host(donor)
        o, (deep, half, middle), best = host.star, like(shape, donor), None
        # The noise moves what is measured. So measure both in the same way, as the picture shows them, correct the dip, and keep the try that comes closest.
        length, loss = size(donor.hours, donor.light)
        for _ in range(30):
            light, err = s.fainter.dim(host, 1 - deep * shape((o.hours - middle) / half))
            faint = o.hours[(light < 1 - FAINT * donor.noise) & (abs(o.hours - middle) < half)]
            if len(faint) < 2: break
            longer, deeper = np.array([length, loss]) / size(o.hours, light)
            off = abs(np.log(longer)) + abs(np.log(deeper))
            if best is None or off < best[0]: best = off, light, err, deep, half, faint
            half, deep = half * np.clip(longer, 0.8, 1.25) ** 0.5, min(deep * np.clip(deeper, 0.8, 1.25) ** 0.5, 0.95)
        if best is None: return None
        off, light, err, deep, half, faint = best
        as_usual = light / np.nanmedian(light)
        if second_dip(o.hours, as_usual, donor.noise, donor.peers, middle - half, middle + half) or not seen_whole(o.hours, as_usual, donor.peers, faint[0], faint[-1]): return None
        if explain:
            there = o.hours[np.isfinite(light)]
            if not explains(o.hours, as_usual, donor.peers) or middle - half <= there[SIDE - 1] or middle + half >= there[-SIDE]: return None
        return picture(o.hours, light, err, "SIMULATED", f"a dip in the light of {o.name}", shape=shape.__name__, like=donor.name, **made_of(deep, host, lasts_hours=2 * half, middle_at_hour=middle))

    def swung(s, pulsating, donors):
        """One for B whose second panel shows nothing but hours in which the star was measured."""
        while True:
            made = s.swinging(s.take(pulsating), s.take(donors))
            if panel_fits(np.array(made["light"]["hours"]), np.array(made["light"]["light"])): return made

    def swinging(s, pulsating, donor):
        host = s.host(donor)
        o, there = host.star, np.isfinite(pulsating.light)
        swing = np.interp(pulsating.hours, pulsating.hours[there], pulsating.light[there])
        deep, _, _ = like(even, donor)
        # From the bottom to the top as much as the dip is deep. The best and the worst measurement are left out.
        shrunk = deep / (np.percentile(swing, 98) - np.percentile(swing, 2))
        light, err = s.fainter.dim(host, 1 + shrunk * (swing - 1))
        return picture(o.hours, light, err, "SIMULATED", f"the swing of {pulsating.name}, times {shrunk:.2f}, in the light of {o.name}", shape="pulsating", like=donor.name, **made_of(deep, host))


def rounded(some, digits):
    """The last digits of a number are not the same on every system."""
    return [float(f"{x:.{digits}g}") for x in some]


def made_of(deep, host, **more):
    """The numbers of a SIMULATED picture that go into the key."""
    return {**{k: rounded([x], 6)[0] for k, x in {"largest_loss": deep, **more}.items()}, "stretched": rounded(host.stretch, 6)}


def picture(hours, light, err, origin, what, **more):
    """What a picture shows. Its `origin` is "Real" or "SIMULATED", as in the reports, and goes with the numbers into each file."""
    there = np.isfinite(light) & np.isfinite(err)
    level = np.median(light[there])
    return {"origin": origin, "what": f"{origin}: {what}", **more, "light": {"origin": origin, **{k: rounded(x, 9) for k, x in (("hours", hours[there]), ("light", light[there] / level), ("error", err[there] / level))}}}


def real(s, what): return picture(s.hours, s.light, s.err, "Real", f"{what}: {s.name}")


# ---- drawing

def lowest_part(hours, light):
    """The middle and half the length of the stretch around the lowest light in which at least `HALF` of the largest loss is gone, and that loss. Five
    measurements together count as one, so that a single bad one is no bottom."""
    five = fives(light)
    k = int(np.argmin(five))
    return *around(hours, five, k), 1 - five[k]


def around(hours, five, k):
    """The middle and half the length of the stretch around measurement `k` in which at least `HALF` of the largest loss is gone."""
    level = 1 - HALF * (1 - five.min())
    a = b = k
    while a > 0 and five[a - 1] < level: a -= 1
    while b < len(five) - 1 and five[b + 1] < level: b += 1
    return (hours[a] + hours[b]) / 2, max((hours[b] - hours[a]) / 2, 0.25)


def mirror(hours, light, middle, half):
    """Where the light and its mirror image fit each other best, at most a quarter of the length from `middle`. The middle between both ends would hang on
    single points there: it is twice as far off, and then an even dip looks lopsided."""
    def apart(at):
        there = (abs(hours - at) <= PANEL * half) & (2 * at - hours >= hours[0]) & (2 * at - hours <= hours[-1])
        return np.mean(abs(light[there] - np.interp(2 * at - hours[there], hours, light)))
    tries = np.linspace(middle - half / 2, middle + half / 2, 81)
    return tries[np.argmin([apart(at) for at in tries])]


def panel(hours, light):
    """The middle of the second panel, and how far it reaches to both sides. A star that goes up and down has several low parts. The panel shows the lowest
    of those that are at least three quarters as deep and whose surroundings were measured. If there is none, it is narrower, but it always shows the low part and a
    quarter more. So a few still reach past the first or the last measurement."""
    five, parts = fives(light), []
    left = five.copy()
    while 1 - left.min() >= 0.75 * (1 - five.min()):
        middle, half = around(hours, five, int(np.argmin(left)))
        at = mirror(hours, light, middle, half)
        parts.append((at, half, min(at - hours[0], hours[-1] - at)))
        left[abs(hours - middle) <= half + 1e-6] = 1
    for at, half, room in parts:
        if room >= PANEL * half: return at, PANEL * half
    at, half, room = parts[0]
    return at, max(room, 1.25 * half)


def size(hours, light):
    """How long and how deep a dip looks."""
    there = np.isfinite(light)
    _, half, loss = lowest_part(hours[there], light[there] / np.median(light[there]))
    return 2 * half, loss


def limits(hours, light, err):
    """From where to where the axis goes, in percent: all points with their errors, but for stray ones outside of the lowest part. Else one of these could
    squeeze the picture. A small arrow at the edge shows each point that lies outside."""
    step = np.diff(light)
    before, after = np.r_[np.nan, step], np.r_[-step, np.nan]
    before[0], after[-1] = after[0], before[-1]
    scatter = 1.4826 * np.median(abs(step)) / 2 ** 0.5
    middle, half, _ = lowest_part(hours, light)
    stray = (np.sign(before) == np.sign(after)) & (np.minimum(abs(before), abs(after)) > STRAY * scatter) & (abs(hours - middle) > half + 1e-6)
    low, high = min((light - err)[~stray].min(), 0.99), max((light + err)[~stray].max(), 1.01)
    return 100 * (low - 0.04 * (high - low)), 100 * (high + 0.04 * (high - low))


def draw(p, path, said=SAID):
    h, y, e = (np.array(p["light"][k]) for k in ("hours", "light", "error"))
    middle, reach = panel(h, y)
    low, high = limits(h, y, e)
    y, e = 100 * y, 100 * e
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "axes.edgecolor": SOFT, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.titlesize": 16, "axes.titlecolor": INK, "axes.titlelocation": "left"})
    fig, (whole, part) = plt.subplots(1, 2, figsize=(14, 7), dpi=100, width_ratios=[1.75, 1], sharey=True)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.93, bottom=0.185, wspace=0.05)
    marks = dict(fmt="o", ms=5, color=BLUE, ecolor=BLUE, elinewidth=1.2, capsize=0, zorder=3)
    whole.errorbar(h, y, e, **marks)
    near = abs(h - middle) <= reach * 1.05
    for ax, x in ((whole, h), (part, np.where(near, h - middle, np.nan))):
        for out, mark, edge in ((y > high, "^", 0.985), (y < low, "v", 0.015)):
            ax.plot(x[out], np.full(out.sum(), edge), mark, ms=9, color=BLUE, transform=ax.get_xaxis_transform(), zorder=4)
    whole.set(xlim=(-0.4, 21.4), xticks=range(0, 22, 3), xlabel="Hours", ylabel="Light of the star, in % of its usual light", title="All 21 hours")
    part.plot((2 * middle - h - middle)[near], y[near], "o", ms=7, mfc="white", mec=GREY, mew=1.6, zorder=2, label="the light, mirrored")
    part.errorbar((h - middle)[near], y[near], e[near], label="the light", **marks)
    part.set(xlim=(-reach * 1.08, reach * 1.08), xlabel="Hours before and after its middle", title="A low part, and its mirror image")
    part.legend(loc="upper center", bbox_to_anchor=(0.5, -0.115), ncols=2, frameon=False, handletextpad=0.2, columnspacing=1.2, labelcolor=INK, fontsize=14)
    whole.set_ylim(low, high)
    for ax in (whole, part):
        ax.grid(color=GRID, lw=1); ax.set_axisbelow(True); ax.tick_params(length=0)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.075, 0.028, said, color=INK, fontsize=15)
    # No program, version or date in the file.
    fig.savefig(path, metadata={"Software": None})
    plt.close(fig)


def digest(path):
    with open(path, "rb") as f: return hashlib.sha256(f.read()).hexdigest()


def pixels(path):
    """The SHA-256 of a picture itself: red, green and blue of each pixel, row after row. The bytes of the file hang on how the system packs them."""
    with Image.open(path) as image: return hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()


def main(secret, reports, out):
    with open(secret) as f: lines = f.read().split()
    if len(lines) != 3 or not all(re.fullmatch("[0-9a-f]{64}", x) for x in lines): sys.exit(f"{secret} has to hold three lines of 64 hexadecimal digits")
    seed, _, salt = lines
    opened, pairs, pulsating, ordinary = read(reports)
    print(f"{len(opened)} open dips and {len(pairs)} at pairs of stars, whole and without a second one, {len(pulsating)} RR Lyrae stars that swing, {len(ordinary)} ordinary stars")
    # Pairs as shallow as most of the open dips, and of these the ten faintest. OGLE lists hardly any that are as faint as an open dip.
    faint = sorted((s for s in pairs if 19.5 <= s.ab < 21.0 and 0.07 <= s.most <= 0.31), key=lambda s: -s.ab)[:10]
    make = Maker(int.from_bytes(hashlib.sha256(seed.encode()).digest()[:16], "big"), ordinary)
    shown = [make.take(opened) for _ in range(OPEN)]
    test = [("A", real(make.take(faint), "a pair of stars that OGLE lists")) for _ in range(REAL_A)]
    test += [("A", make.dipped(even, opened)) for _ in range(EACH - REAL_A)]
    test += [("B", make.swinging(make.take(pulsating), make.take(opened))) for _ in range(EACH)]
    test += [("C", make.dipped(shape, opened)) for shape in (fast_then_slow, slow_then_fast, two_bottoms) for _ in range(EACH // 3)]

    # What explains a choice is easy to see: like one of the quarter of the open dips that stand out most. And nothing of it is missing.
    clear = sorted(opened, key=lambda s: -s.loss / s.noise)[:len(opened) // 4]
    fits = lambda s: panel_fits(*(x[np.isfinite(s.light)] for x in (s.hours, s.light)))
    swung = [s for s in pulsating if fits(s)]
    # A light may also drift beside one clear dip. This shows the bright pair that does it most, against its loss.
    drifting = max((s for s in pairs if s.ab < 19.5 and s.loss > 10 * s.peers and fits(s)), key=lambda s: drift(s) / s.loss)
    explain = [("A1", "A", make.dipped(even, clear, explain=True)), ("A2", "A", real(drifting, "a pair of stars that OGLE lists")),
               ("B1", "B", real(make.take(swung), "a pulsating star that OGLE lists")), ("B2", "B", make.swung(swung, clear)),
               ("C1", "C", make.dipped(fast_then_slow, clear, explain=True)), ("C2", "C", make.dipped(two_bottoms, clear, explain=True))]

    all_ = [{"answer": a, "group": "test", **p} for a, p in test] + [{"answer": None, "group": "open", **real(s, "an open dip")} for s in shown]
    order = make.random.permutation(len(all_))
    all_ = [{"picture": f"{i + 1:03}", **all_[k]} for i, k in enumerate(order)]
    os.makedirs(f"{out}/upload"); os.makedirs(f"{out}/explain")
    for p in all_: draw(p, f"{out}/upload/{p['picture']}.png")
    for name, _, p in explain: draw(p, f"{out}/explain/{name}.png", EXPLAINED[p["origin"]])
    with open(f"{out}/upload/manifest.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["picture", "image"]); w.writerows([p["picture"], f"{p['picture']}.png"] for p in all_)
    for root, _, names in os.walk(out):
        for n in names: os.utime(os.path.join(root, n), (946684800, 946684800))
    drawn = [{"picture": name, "answer": a, "group": "explain", **p} for name, a, p in explain]
    sums = {p["picture"]: pixels(f"{out}/{'explain' if p['group'] == 'explain' else 'upload'}/{p['picture']}.png") for p in all_ + drawn}
    key = {"salt": salt, "reports": [digest(r) for r in reports], "numpy": np.__version__, "matplotlib": matplotlib.__version__, "choices": CHOICES,
           "pictures": [{**{k: v for k, v in p.items() if k != "light"}, "sha256_of_pixels": sums[p["picture"]]} for p in all_ + drawn]}
    for name, what in (("key", key), ("light", {p["picture"]: p["light"] for p in all_ + drawn})):
        with open(f"{out}/{name}.json", "w") as f: json.dump(what, f, indent=1)
    for p in (secret, f"{out}/key.json"): print(f"SHA-256 of {os.path.basename(p)}:", digest(p))


if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:-1], sys.argv[-1])
