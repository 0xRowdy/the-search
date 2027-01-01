"""Looks beside two open heat stars in Euclid's pictures, for docs/research/28-euclid-beside-two-heat-stars.md.

    python3 -I tools/check/euclid_stars.py fetch  DIR          # 430 MB in 22 pieces, one after the other, and six lists
    python3 -I tools/check/euclid_stars.py search DIR 5 VIS    # what is left when the star is taken away. Stars 5 and 8, bands VIS Y J H
    python3 -I tools/check/euclid_stars.py hidden DIR 5 VIS    # SIMULATED galaxies beside comparison stars, 10 seconds
    python3 -I tools/check/euclid_stars.py share  DIR 5        # how many of the sought galaxies would have been found. Needs all four
    python3 -I tools/check/euclid_stars.py source DIR VIS      # the light of the source 0.8 arcsec from star 8
    python3 -I tools/check/euclid_stars.py chance DIR          # how often a galaxy as bright lies there by chance, and the ratio of the plan
    python3 -I tools/check/euclid_stars.py motion DIR          # does the object beside star 8 move with it?

Needs numpy, scipy and astropy. Every piece of a picture has its SHA-256 here. The pictures are ESA Euclid/Euclid Consortium/NASA/DR1-2026,
not for commercial use (CC BY-NC 3.0 IGO). It shares no code with the program.
"""
import csv, hashlib, math, re, subprocess, sys, time, warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation, gaussian_filter, map_coordinates, maximum_filter
from scipy.signal import fftconvolve

warnings.filterwarnings("ignore")
EUCLID = "https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/"
VIS5 = "MER/102048111/VIS/EUC_MER_BGSUB-MOSAIC-VIS_TILE102048111-A21576_20250816T205240.595690Z_00.00.fits"
VIS8 = "MER/102013156/VIS/EUC_MER_BGSUB-MOSAIC-VIS_TILE102013156-3103FF_20250803T073622.061572Z_00.00.fits"
NIR = "NIR/{0}/EUC_NIR_W-STK-IMAGE_{1}-{0}_{2}Z.fits"
Y5, J5, H5 = NIR.format(3779, "Y", "20250718T110547.186605"), NIR.format(3779, "J", "20250617T133646.542825"), NIR.format(3779, "H", "20250617T133846.259804")
Y8, J8, H8 = NIR.format(2828, "Y", "20250616T224006.240135"), NIR.format(2828, "J", "20250616T223754.408287"), NIR.format(2828, "H", "20250616T223913.516717")
# Star and band: file, last byte of the headers, first and last byte of the rows we read, SHA-256 of both.
# The stacked exposures have a third piece, 71 rows of flags around the star: first row, first and last byte, SHA-256.
PIECES = {
    (5, "VIS"): (VIS5, 14399, 152232000, 290471999, "f6589df79ed94262df3cf8a4d315494468693eb8b9020c3dc67a9d1cfb9e62ca",
                 "5616f2b6fdca5101835ebb85d0d8481c30fea2775e782a5a6174921294906ab2", None),
    (8, "VIS"): (VIS8, 14399, 721320000, 859559999, "4e1e9e53737fb4e9fcaf7a92245cabb2bbf22f35c21bbdaf396938ec0d312a68",
                 "bb78eeeeddd7118fba53bf5c58f1c859a69e9a77167be9069f3305f42997cc18", None),
    (5, "Y"): (Y5, 86399, 149478404, 178736003, "eff1e89fd9f448141d052d4190b4f568de433c4e714e2784ee559fb5ef04586a",
               "bb4fe2550d7de30484148ec3fb79ae17d5d81a17c7167a4c4272080534ec5428",
               (4452, 917168304, 919764915, "f9c1d17222fd4b5c71cc7999077b79c3f2b4af2f35e1c59fc0ee7f5435d442ee")),
    (5, "J"): (J5, 86399, 149262888, 178514087, "2a620887271f40ef71e969f59607937a7146975513d9218dab65f3250cf4a30f",
               "2e7f9aa7a074d589a9ee2585ff16183272ab4273600f87134b395b8b56e17c86",
               (4447, 916713708, 919309751, "661ed08db2ab8f22e2894758818d34d32ddbc6b43a299a58e61696da8557805a")),
    (5, "H"): (H5, 86399, 149396664, 178638263, "cc111a63fa9285ef4a5e01408bd67f1fe6116f777a9f2b94fab4429f56b0c45b",
               "74a6c13ce282c0736397f158f9f719f6d1db12b2d879d20a2d868b8192485610",
               (4452, 916595424, 919190615, "eabccaf3e88fa7edd0613c7e726de8bcaa584bb2e783dc3d693212c17df69ecd")),
    (8, "Y"): (Y8, 86399, 358962820, 376956243, "733060cde217b02d36687bc178292e136a6cc35dd189e3934273d5d33f9f56ec",
               "64b2e367f2b9974674f52089e5dd4633dce15c30443bfd53176c4c3a4d8c8c7b",
               (10180, 1126214960, 1128811571, "c316f113eea3aa7098bc8dff25a2adba6f0588742ef65cd095485dea0cc831b2")),
    (8, "J"): (J8, 86399, 358819200, 377107199, "27786e3a0dbd51fbd08f4c9e84209f11591abc167a4c8b5c6d2a364c4119cffd",
               "ab2d92a373a6fe6b7ade84b5bfc1dd2170ed845652f7016d706cb5ca8db28dd1",
               (10175, 1126372320, 1128969215, "4e80bbc74f0e4a3a734019fdfc887639b17a27aed620fb1e680d69281163799b")),
    (8, "H"): (H8, 86399, 358853104, 377029387, "bac98c053eba044937492a7a0917e0a4616a89ad575fda32c34b55a3995b5902",
               "3391fc21850041efd4c46f7195475113b574f14978f354e63b4f2f3d8454d0e2",
               (10177, 1126249244, 1128845855, "361200c9d60d0c605ff4ac180620231dec8b75447df7505eb316ff892fce9ed2")),
}
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
DR3 = "SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE ra BETWEEN {} AND {} AND dec BETWEEN {} AND {}"
DR4 = ("SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,phot_g_mean_mag FROM gaiadr4.gaia_source "
       "WHERE source_id IN (4679238604089329152,4679238608383643264)")
PAIR = ("SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,phot_g_mean_mag FROM gaiadr4.gaia_source_environment "
        "WHERE parent_source_id=4679238604089329152")
COSMOS = ("SELECT flux_24,splash_4_flux,splash_2_flux,r_mag_auto,ip_mag_auto,y_mag_auto,j_mag_auto,h_mag_auto,flag_hjmcc,flag_peter,flag_cosmos,type "
          "FROM cosmos2015 WHERE flux_24>900")
ORDINARY = "SELECT r_mag_auto,ip_mag_auto,type FROM cosmos2015 WHERE flag_cosmos=1 AND flag_peter=0 AND flag_hjmcc=0 AND ip_mag_auto<23"
CLEAN = 1.38 * 3600  # square arcminutes with these three flags: Table 7 of Laigle et al. 2016, arXiv:1604.02350
LISTS = {"gaia5.csv": (GAIA, DR3.format(78.28, 78.88, -25.27, -24.733)), "gaia8.csv": (GAIA, DR3.format(64.68, 65.69, -57.767, -57.233)),
         "gaia-dr4.csv": (GAIA, DR4), "gaia-pair.csv": (GAIA, PAIR),
         "cosmos.csv": ("https://irsa.ipac.caltech.edu/TAP/sync", COSMOS),
         "cosmos-all.csv": ("https://irsa.ipac.caltech.edu/TAP/sync", ORDINARY)}

ID = {5: "2956570141274256512", 8: "4679238604089329152"}
EPOCH = {5: 2024.708, 8: 2024.565}  # of Euclid's exposures, from IRSA's list of pictures
WITHIN = {"VIS": {5: 1.0, 8: 1.0}, "NIR": {5: 1.0, 8: 1.2}}  # how near in G a comparison star is
# Star 8 in VIS, fitted by hand: where the second object and the star itself are, arcsec east and north of Gaia DR3's place for the star
SECOND, FIRST = (-0.011, -0.587), (0.020, 0.006)
# The same two and the source, from the single exposures (euclid_exposures.py), arcsec from the star itself
SECOND_AGAIN, THIRD, THIRD_VIS = (-0.026, -0.582), (0.305, -0.745), 21.5
# From note 13: shift at 12 and 22 um (arcsec east, north, error), its star's W3 and error, the extra light in errors, W4 and error, W1,
# and the star's motion in mas a year
NOTE13 = {5: ((-.4, .7, .9), (.5, -2.8, 1.9), 11.728, .192, 3.0, 8.498, .243, 12.752, (11.575, -20.615)),
          8: ((.6, -1.9, .9), (.4, -.1, 2.3), 12.364, .189, 2.7, 9.196, .297, 13.312, (3.495, -8.639))}
W2 = {5: 12.680, 8: 13.128}

HALF = 85  # a stamp is 171 pixels of 0.1 arcsec
SIDE = 2 * HALF + 1
ROW, COL = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
R = np.hypot(ROW, COL) / 10
CORE = 25  # half the side of the shape of a faint star
BINS = np.r_[0:2:.2, 2:8.6:.5]
RING = np.digitize(R, BINS)
FOUND = 5.0


def get(url, path, sha256=None, first=None, last=None, query=None):
    if not path.exists() and not url:
        sys.exit(f"{path} is missing. Run fetch first.")
    if not path.exists():
        part = path.with_suffix(".part")
        asked = ["-r", f"{first}-{last}"] if last else ["-G", "-d", "REQUEST=doQuery", "-d", "LANG=ADQL", "-d", "FORMAT=csv", "--data-urlencode", "QUERY=" + query]
        subprocess.run(["curl", "--disable", "-fsSL", "--retry", "6", "--max-time", "300", "-A", "curl", "-o", part, *asked, url], check=True)
        part.rename(path)
        time.sleep(1)
    data = path.read_bytes()
    if (sha256 and hashlib.sha256(data).hexdigest() != sha256) or (query and not data.startswith((b"source_id,", b"flux_24,", b"r_mag_auto,"))):
        sys.exit(f"{path} is not what was asked for, so nothing is concluded. Delete it and run this again.")
    return data


def fetch(folder):
    for (star, band), (url, head, first, last, sha_head, sha_rows, flags) in PIECES.items():
        get(EUCLID + url, folder / f"{star}-{band}.head", sha_head, 0, head)
        get(EUCLID + url, folder / f"{star}-{band}.rows", sha_rows, first, last)
        if flags:
            get(EUCLID + url, folder / f"{star}-{band}.flags", flags[3], flags[1], flags[2])
    for name, (url, query) in LISTS.items():
        get(url, folder / name, query=query)


def table(folder, name):
    """A list in an order that does not depend on the archive."""
    return sorted(csv.DictReader((folder / name).read_text().splitlines()), key=lambda r: list(r.values()))


def scatter(v):
    v = v[np.isfinite(v)]
    return 1.4826 * np.median(abs(v - np.median(v))) if v.size > 5 else np.nan


def circle(star):
    """Where one galaxy would be that gives all the extra light: middle (at Euclid's date) and error along an axis, arcsec; and that light in mJy."""
    at12, at22, w3, e3, extra, w4, _, w1, motion = NOTE13[star]
    share12 = extra * e3 / 1.0857  # the part of the light at 12 um that is extra
    flux12, flux22, own22 = 31.674e3 * 10 ** (-.4 * w3), 8.284e3 * 10 ** (-.4 * w4), 8.284e3 * 10 ** (-.4 * (w1 - .25))
    share22 = 1 - own22 / flux22
    weight = (share12 / at12[2]) ** 2 + (share22 / at22[2]) ** 2
    years = EPOCH[star] - 2010.16
    middle = [(share12 * at12[k] / at12[2] ** 2 + share22 * at22[k] / at22[2] ** 2) / weight - motion[k] * years / 1000 for k in (0, 1)]
    return np.array(middle), 1 / math.sqrt(weight), (flux12 * share12, flux22 * share22)


class Picture:
    """One band around one star."""

    def __init__(self, folder, star, band):
        url, _, first, _, sha_head, sha_rows, flags = PIECES[star, band]
        raw, at = get(None, folder / f"{star}-{band}.head", sha_head), 0
        while True:  # the first header with a picture
            size = at + (re.search(rb"END {77}", raw[at:]).start() // 2880 + 1) * 2880
            head, at = fits.Header.fromstring(raw[at:size].decode("ascii")), size
            if head["NAXIS"]:
                break
        width, light = head["NAXIS1"], np.frombuffer(get(None, folder / f"{star}-{band}.rows", sha_rows), ">f4").astype(float)
        self.top, lead = divmod((first - at) // 4, width)
        light = np.r_[np.zeros(lead), light]
        self.light = light[:len(light) // width * width].reshape(-1, width)
        self.zero, self.wcs, self.star, self.band = head.get("MAGZERO", head.get("ZPAB")), WCS(head), star, band
        self.area = 1.0 if band == "VIS" else 1 / 9  # of our pixel in theirs
        rows = table(folder, f"gaia{star}.csv")
        ra, dec, pmra, pmdec, self.G = (np.array([float(r[k] or 0) for r in rows]) for k in ("ra", "dec", "pmra", "pmdec", "phot_g_mean_mag"))
        years = (EPOCH[star] - 2016) / 3.6e6
        self.dec, self.ra = dec + pmdec * years, ra + pmra * years / np.cos(np.radians(dec))
        x, y = self.wcs.all_world2pix(np.c_[self.ra, self.dec], 0).T
        self.x, self.y = x, y - self.top
        ours = [r["source_id"] for r in rows].index(ID[star])
        if flags:
            self.drop_cosmic_rays(ours, np.frombuffer(get(None, folder / f"{star}-{band}.flags", flags[3]), ">i4").reshape(-1, width), flags[0] - self.top)
        scale = .1 if band == "VIS" else .3
        edge = 11 / scale
        inside = (self.x > edge) & (self.x < width - edge) & (self.y > edge) & (self.y < len(self.light) - edge)
        alone = lambda i, arcsec, mag: np.sum((np.hypot(self.x - self.x[i], self.y - self.y[i]) < arcsec / scale) & (self.G < self.G[i] + mag)) == 1
        faint = [i for i in np.where(inside & (self.G > 18.5) & (self.G < 20.5))[0] if alone(i, 3.3, 3)]
        self.off = np.zeros(2)
        self.off = np.median([self.middle(c) for c in map(lambda i: self.cut(i, 12), faint) if c is not None and np.isfinite(c).all()], 0)
        near = WITHIN["VIS" if band == "VIS" else "NIR"][star]
        self.ids = [ours] + [i for i in np.where(inside & (abs(self.G - self.G[ours]) < near))[0] if i != ours and alone(i, 8, 4)]
        self.shape = self.shape_of(faint)

    def drop_cosmic_rays(self, i, flags, first):
        """Flagged pixels near ours that are far brighter than the star at that distance. Other flagged ones show the same sky as the rest."""
        x, y, h = int(round(self.x[i])), int(round(self.y[i])), 28
        near = self.light[y - h:y + h + 1, x - h:x + h + 1]
        r, at = np.hypot(*np.mgrid[-h:h + 1, -h:h + 1]) * .3, np.arange(0, 13, .3)
        usual = np.interp(r, at, [np.median(near[abs(r - q) < .35]) for q in at])
        hit = (r > 1.2) & (near > 6 * usual + 8 * scatter(self.light)) & ((flags[y - h - first:y + h + 1 - first, x - h:x + h + 1] & 1) > 0)
        near[binary_dilation(hit, structure=np.ones((3, 3)))] = 0

    def cut(self, i, h=HALF):
        """A stamp around star i: north up, east left, 0.1 arcsec a pixel; nan where there is no data."""
        row, col = np.mgrid[-h:h + 1, -h:h + 1]
        dec = self.dec[i] + (row + self.off[1]) / 36000
        ra = self.ra[i] - (col + self.off[0]) / 36000 / np.cos(np.radians(self.dec[i]))
        x, y = self.wcs.all_world2pix(np.c_[ra.ravel(), dec.ravel()], 0).T
        y = y - self.top
        x0, y0, x1, y1 = int(x.min()) - 4, int(y.min()) - 4, int(x.max()) + 6, int(y.max()) + 6
        if x0 < 0 or y0 < 0 or x1 > self.light.shape[1] or y1 > len(self.light):
            return None
        c = self.light[y0:y1, x0:x1]
        bad = c == 0
        got = map_coordinates(np.where(bad, np.median(c), c), [y - y0, x - x0], order=3)
        got[map_coordinates(bad * 1., [y - y0, x - x0], order=1) > .1] = np.nan
        return got.reshape(2 * h + 1, 2 * h + 1) * self.area

    @staticmethod
    def middle(c):
        h = len(c) // 2
        row, col = np.mgrid[-h:h + 1, -h:h + 1]
        near = np.hypot(row, col) < 6
        c = np.where(near, c - np.median(c[~near]), 0)
        return (c * col).sum() / c.sum(), (c * row).sum() / c.sum()

    def shape_of(self, faint):
        """The shape of a point: the median of faint stars."""
        r = np.hypot(*np.mgrid[-CORE:CORE + 1, -CORE:CORE + 1])
        all_ = [c - np.median(c[r > 20]) for c in (self.cut(i, CORE) for i in faint) if c is not None and np.isfinite(c).all()]
        p = np.where(r > 20, 0, np.median([c / c[r <= 6].sum() for c in all_], 0))
        return p / p.sum()


def moved(shape, east, north):
    """The shape on an empty stamp, at a place in arcsec that need not be a whole pixel."""
    f = np.fft.fftfreq(2 * CORE + 1)
    out = np.zeros((SIDE, SIDE))
    part = slice(HALF - CORE, HALF + CORE + 1)
    out[part, part] = np.fft.ifft2(np.fft.fft2(shape) * np.exp(-20j * np.pi * (f[None, :] * -east + f[:, None] * north))).real
    return out


def disc(radius, h):
    """SIMULATED: a round exponential disc with half of its light within the radius, arcsec."""
    g = np.arange(-h * 5 - 2, h * 5 + 3) / 50
    d = np.exp(-1.678 * np.hypot(g[None, :], g[:, None]) / radius)
    return d.reshape(2 * h + 1, 5, 2 * h + 1, 5).sum((1, 3)) / d.sum()


class Beside:
    """What is left beside our star, number 0, and beside each comparison star when its light is taken away."""

    def __init__(self, picture):
        p = self.picture = picture
        cuts = [(i, p.cut(i)) for i in p.ids]
        cuts = [c for i, c in cuts if c is not None]
        hole, ring = np.isnan(cuts[0]), (R > .6) & (R < 1.5)
        cuts = cuts[:1] + [c for c in cuts[1:] if np.mean(~np.isnan(c)[ring & ~hole]) > .5 and np.mean(~np.isnan(c)[R < 6]) > .5]
        self.hole = hole
        self.stars = np.array([c - np.nanmedian(c[R > 7]) for c in cuts])
        self.scale = np.ones(len(cuts))
        for _ in range(4):
            usual = np.nanmedian(self.stars[1:] / self.scale[1:, None, None], 0)
            self.scale = np.array([np.nanmedian((c / usual)[ring]) for c in self.stars])
            self.scale[~(self.scale > 0)] = 1e-3
        rest = self.stars - self.scale[:, None, None] * usual
        self.clean = self.stars.copy()  # without the things beside the comparison stars
        for c, left, k in zip(self.clean, rest, self.scale):
            z = gaussian_filter(np.nan_to_num(left / np.sqrt(scatter(left[R > 5]) ** 2 + (usual * k * .03) ** 2)), 1.2) * 4.2
            spot = binary_dilation(z > 6, iterations=4) & (R > .45) | np.isnan(c)
            c[spot] = (k * usual)[spot]
        self.usual, self.tilt = usual, np.gradient(np.nan_to_num(usual))
        spread = np.array([scatter(rest[:, RING == b]) for b in range(1, len(BINS) + 1)])
        self.weight = 1 / np.interp(R, BINS + .1, np.nan_to_num(spread, nan=1e9))
        self.second = moved(p.shape, *SECOND) if p.star == 8 else None
        self.fits = [self.take_away(i) for i in range(len(cuts))]
        broad = fftconvolve(p.shape, disc(.5, CORE), "same")
        self.filters = [p.shape, broad / broad.sum()]  # a point, and something 0.5 arcsec wide
        self.maps = [self.score(k) for k in self.filters]

    def take_away(self, i):
        """The mix of the other comparison stars that fits this one best from 0.5 to 6 arcsec. The object beside star 8 is fitted with it."""
        mix = [np.nan_to_num(self.clean[j] / self.scale[j]) for j in range(1, len(self.stars)) if j != i]
        mix += [self.tilt[1], self.tilt[0], np.full((SIDE, SIDE), 1e-3 * np.nanmax(self.usual[R > 1]))]
        inner = .5
        if i == 0 and self.second is not None:
            mix, inner = mix + [self.second / self.second.max()], .35
        mix = np.array(mix).reshape(len(mix), -1).T
        good = ~np.isnan(self.stars[i]) & ~self.hole & np.isfinite(self.usual)
        used, w, c = (good & (R > inner) & (R < 6)).ravel(), self.weight.ravel(), np.nan_to_num(self.stars[i]).ravel()
        for last in (False, True):
            a = mix[used] * w[used, None]
            square = a.T @ a
            square[np.diag_indices_from(square)] *= 1 + 1e-4
            solve = np.linalg.solve(square, a.T * w[used])
            left = (c - mix @ (solve @ c[used])).reshape(SIDE, SIDE)
            if not last:  # once more without the bright things that the first round leaves
                spot = binary_dilation(gaussian_filter(left * self.weight * good, 1.2) * 4.2 > 6, iterations=3).ravel()
                used = used & ~spot if (used & ~spot).sum() > .6 * used.sum() else used
        return dict(left=left, good=good, mix=mix.reshape(SIDE, SIDE, -1), solve=solve, used=used)

    def score(self, k):
        """Brightness of a source of shape k at each place, and the same in errors: the scatter at that distance beside the comparison stars."""
        bright, weigh = [], []
        for f in self.fits:
            seen = fftconvolve(f["good"] * 1., (k * k)[::-1, ::-1], "same")
            b = fftconvolve(np.where(f["good"], f["left"], 0), k[::-1, ::-1], "same") / np.maximum(seen, 1e-9 * (k * k).sum())
            b[fftconvolve(f["good"] * 1., k[::-1, ::-1], "same") < .5] = np.nan  # half of the light would fall on holes
            bright.append(b)
            weigh.append(seen)
        far = scatter(np.concatenate([b[(R > 5.5) & (R < 8)] for b in bright[1:]]))
        with_star = np.full(len(BINS) + 1, np.nan)  # the part of the scatter that grows with the star's light
        for b in range(1, len(BINS) + 1):
            v = [(f[RING == b], k) for f, k in zip(bright[1:], self.scale[1:])]
            if sum(np.isfinite(a).sum() for a, _ in v) < 40:
                continue
            low, high = 0., 1e4 * far / np.median(self.scale)
            for _ in range(40):
                mid = (low + high) / 2
                low, high = (mid, high) if scatter(np.concatenate([a / np.hypot(far, mid * k) for a, k in v])) > 1 else (low, mid)
            with_star[b] = high
        error = [np.hypot(far, with_star[RING] * k) for k in self.scale]
        return dict(bright=bright, weigh=weigh, error=error, score=[b / e for b, e in zip(bright, error)], far=far)

    def magnitude(self, light):
        return self.picture.zero - 2.5 * np.log10(light)

    def finds(self, i):
        """What reaches 5 errors: arcsec east and north, errors, magnitude, and which filter shows it best."""
        out = []
        for name, m in zip(("point", "broad"), self.maps):
            s = np.nan_to_num(m["score"][i], nan=-9)
            for r, c in zip(*np.where((s == maximum_filter(s, 9)) & (s >= FOUND) & (R < 7.5) & (R > .45))):
                out.append((-(c - HALF) / 10, (r - HALF) / 10, s[r, c], self.magnitude(m["bright"][i][r, c]), name))
        kept = []
        for f in sorted(out, key=lambda f: -f[2]):
            if all(math.dist(f[:2], k[:2]) > .7 for k in kept):
                kept.append(f)
        return kept

    def faintest(self, places, radii):
        """Magnitude down to which a SIMULATED galaxy is found at each place beside each star, ours first.

        Beside a comparison star the error is that of our star's own glare: in Y, J and H ours is up to 2.2 magnitudes brighter.
        -99: never. nan: something that is really there is found within 0.3 arcsec of the place, so nothing can be said."""
        reach, pad = 3, CORE + 10
        shapes = []
        for radius in radii:
            s = np.pad(self.picture.shape, 10)
            s = fftconvolve(s, disc(radius, pad), "same") if radius else s
            s[np.hypot(*np.mgrid[-pad:pad + 1, -pad:pad + 1]) > CORE + 10 * radius] = 0
            shapes.append(s / s.sum())
        wide = pad + reach
        out = np.full((len(places), len(radii), len(self.fits)), np.nan)
        framed = lambda a, fill: np.pad(a, [(wide, wide), (wide, wide)] + [(0, 0)] * (a.ndim - 2), constant_values=fill)
        for star, f in enumerate(self.fits):
            index = np.full(SIDE * SIDE, -1)
            index[f["used"]] = np.arange(f["used"].sum())
            index, mix, good = framed(index.reshape(SIDE, SIDE), -1), framed(f["mix"], 0), framed(f["good"], False)
            maps = [(framed(m["score"][star], np.nan), framed(m["weigh"][star] * m["error"][0], np.nan)) for m in self.maps]
            for p, (east, north) in enumerate(places):
                r, c = HALF + wide + int(round(north * 10)), HALF + wide - int(round(east * 10))
                if not (wide + reach < r < wide + SIDE - reach and wide + reach < c < wide + SIDE - reach):
                    continue
                near = np.s_[r - reach:r + reach + 1, c - reach:c + reach + 1]
                if any(np.nanmax(np.append(s[near], -9)) >= FOUND for s, _ in maps):
                    continue
                box, core = np.s_[r - pad:r + pad + 1, c - pad:c + pad + 1], np.s_[r - CORE - reach:r + CORE + reach + 1, c - CORE - reach:c + CORE + reach + 1]
                inside = index[box] >= 0
                for g, shape in enumerate(shapes):
                    eaten = f["solve"][:, index[box][inside]] @ shape[inside]  # what the mix of stars takes of it
                    left = (shape[pad - CORE - reach:pad + CORE + reach + 1, pad - CORE - reach:pad + CORE + reach + 1] - mix[core] @ eaten) * good[core]
                    need = np.inf
                    for k, (score, error) in zip(self.filters, maps):
                        seen = np.lib.stride_tricks.sliding_window_view(left, k.shape)
                        gain = np.tensordot(seen, k, 2) / error[near]
                        need = min([need, *((FOUND - score[near]) / gain)[gain > 0]])
                    out[p, g, star] = self.magnitude(need) if np.isfinite(need) else -99
        return out


def search(folder, star, band):
    b = Beside(Picture(folder, star, band))
    middle, error, light = circle(star)
    near = lambda f: math.dist(f[:2], middle) / error
    print(f"star {star} {band}: {len(b.stars) - 1} comparison stars; far from them a point of {b.magnitude(5 * b.maps[0]['far']):.1f} is found. "
          f"The extra light is {light[0]:.2f} mJy at 12 um and {light[1]:.2f} at 22; its middle {middle[0]:+.2f} {middle[1]:+.2f}, "
          f"95% within {error * 5.99 ** .5:.2f} arcsec of it and 99% within {error * 9.21 ** .5:.2f}")
    for f in b.finds(0):
        where = "in the 95% circle" if near(f) < 5.99 ** .5 else "in the 99% circle" if near(f) < 9.21 ** .5 else ""
        print(f"  {f[0]:+.1f} {f[1]:+.1f} ({math.hypot(*f[:2]):.1f} from the star)  {f[2]:5.1f} errors  {f[3]:.1f} as {f[4]}  {where}")
    others = sum(any(near(f) < 5.99 ** .5 for f in b.finds(i)) for i in range(1, len(b.stars)))
    print(f"  {others} of {len(b.stars) - 1} comparison stars have something in the same 95% circle")


DISTANCES, RADII = (.6, .8, 1., 1.25, 1.5, 2., 2.5, 3., 4., 5.), (0, .3, .6, 1.)


def hidden(folder, star, band):
    b = Beside(Picture(folder, star, band))
    around = [(d * np.cos(a), d * np.sin(a)) for d in DISTANCES for a in np.radians(np.arange(20, 380, 45))]
    middle, error, _ = circle(star)
    drawn = np.random.default_rng(1520 + star).normal(size=(120, 2)) * error + middle
    limits = b.faintest(around, RADII)[..., 1:].reshape(len(DISTANCES), 8, len(RADII), -1)
    np.savez(folder / f"hidden-{star}-{band}.npz", places=drawn, limits=b.faintest(drawn, RADII))
    print(f"star {star} {band}: SIMULATED galaxies beside {limits.shape[-1]} comparison stars, found in 50% / 90% of the cases down to")
    for g, radius in enumerate(RADII):
        each = (np.nanpercentile(limits[d, :, g], (50, 10)) for d in range(len(DISTANCES)))
        print(f"  {'point   ' if not radius else f'disc {radius:.1f}'}", "  ".join(f"{d}″ " + "/".join(f"{q:.1f}" if q > 0 else "none" for q in e) for d, e in zip(DISTANCES, each)))


def sought(folder, star):
    """Real galaxies of COSMOS2015 made as faint as the extra light at 22 um, if they add less than 10% at 4.6 um: VIS, Y, J, H,
    and how much brighter each is at 24 than at 8 um."""
    number = lambda r, k: float(r[k]) if r[k] not in ("", "null") else math.nan
    out = []
    for r in table(folder, "cosmos.csv"):
        if (r["flag_cosmos"], r["flag_peter"], r["flag_hjmcc"]) != ("1", "0", "0") or float(r["type"]) == 1:
            continue
        fainter, at45 = circle(star)[2][1] * 1e3 / number(r, "flux_24"), number(r, "splash_2_flux")
        if not 0 < at45 * fainter < .1 * 171.787e6 * 10 ** (-.4 * W2[star]):
            continue
        red, i, y, j, h = (q if 0 < q < 40 else math.nan for q in (number(r, k + "_mag_auto") for k in ("r", "ip", "y", "j", "h")))
        vis = -2.5 * math.log10((10 ** (-.4 * red) + 10 ** (-.4 * i)) / 2)
        if math.isfinite(vis) and math.isfinite(h):
            out.append([m - 2.5 * math.log10(fainter) for m in (vis, y, j, h)] + [number(r, "flux_24") / number(r, "splash_4_flux")])
    return np.array(out)


RED = 20  # times brighter at 24 than at 8 um: the heat itself, 12 to 22 um continued as a power law, has 58 to 61, and 20 to 22 at the end of its errors


def share(folder, star):
    galaxies, bands = sought(folder, star), ("VIS", "Y", "J", "H")
    runs = [np.load(folder / f"hidden-{star}-{b}.npz") for b in bands]
    far, red = np.hypot(*runs[0]["places"].T), galaxies[:, 4] > RED
    print(f"star {star}: {len(galaxies)} sought galaxies, the faintest {np.nanmax(galaxies[:, 0]):.1f} in VIS and {np.nanmax(galaxies[:, 3]):.1f} in H; {red.sum()} are as red as the heat; "
          f"{np.mean(far < 1.5):.0%} of the places lie within 1.5 arcsec of the star")
    for beside, stars, least in (("the comparison stars", np.s_[1:], 4), ("our star itself", np.s_[:1], 1)):
        print(f"  SIMULATED beside {beside}, with the error of our star's own glare. Found in two bands or more:")
        for g, radius in enumerate(RADII):
            rng, found, known = np.random.default_rng(7), [], far >= 0
            for run, mag in zip(runs, galaxies.T):
                limit = np.full((len(far), len(galaxies), 40), -99.)
                for p, row in enumerate(run["limits"][:, g, stars]):
                    free = row[np.isfinite(row)]  # without the stars that have something real at the place
                    if far[p] >= .6 and len(free) >= least:
                        limit[p] = rng.choice(free, size=limit[p].shape)
                    known[p] &= least > 1 or far[p] < .6 or len(free) > 0
                found.append(mag[None, :, None] <= limit)
            n = np.sum(found, 0)[known]
            two, one, near = n >= 2, n >= 1, far[known] < 1.5
            print(f"    {'point   ' if not radius else f'disc {radius:.1f}'} {two.mean():.0%} (within 1.5 arcsec {two[near].mean():.0%}, farther {two[~near].mean():.0%}; as red as the heat {two[:, red].mean():.0%}); "
                  f"in one or more {one.mean():.0%}; " + ", ".join(f"{b} {f[known].mean():.0%}" for b, f in zip(bands, found)) + ("" if known.all() else f"; {(~known).sum()} places left out, where something real is"))


def source(folder, band):
    """Star 8, its second object and the source as a 0.25 arcsec disc, fitted together from 0.35 to 3 arcsec, and the same beside every comparison star."""
    b = Beside(Picture(folder, 8, band))
    wide = fftconvolve(np.pad(b.picture.shape, 10), disc(.25, CORE + 10), "same")[10:-10, 10:-10]
    third, lights = moved(wide / wide.sum(), *np.add(THIRD, FIRST)), []
    for i, (stamp, scale) in enumerate(zip(b.stars, b.scale)):
        mix = [np.nan_to_num(b.clean[j] / b.scale[j]) for j in range(1, len(b.stars)) if j != i]
        mix += [b.tilt[1], b.tilt[0], np.full((SIDE, SIDE), 1e-3 * np.nanmax(b.usual[R > 1])), b.second / b.second.max(), third / b.second.max()]
        good = ~np.isnan(stamp) & ~b.hole & np.isfinite(b.usual) & (R > .35) & (R < 3)
        a = np.array(mix)[:, good].T * b.weight[good, None]
        square = a.T @ a
        square[np.diag_indices_from(square)] *= 1 + 1e-5
        lights.append(np.linalg.solve(square, a.T @ (stamp[good] * b.weight[good]))[-1] / b.second.max() * b.scale[0] / scale)
    light, others = lights[0], np.array(lights[1:])
    error = scatter(others)
    print(f"star 8 {band}: the source has {b.magnitude(light):.2f} with {light / error:.1f} errors; {np.sum(others >= light)} of {len(others)} comparison stars show as much, as a share of their light. "
          f"Light and 2 errors: {b.magnitude(light + 2 * error):.1f}; 5 errors: {b.magnitude(5 * error):.1f}")


def chance(folder):
    """The two numbers of the plan for the source beside star 8, in VIS, as H cannot be measured there. VIS is the mean of r and i."""
    middle, error, _ = circle(8)
    away = math.dist(np.add(THIRD, FIRST), middle) / error
    there, area = math.exp(-away ** 2 / 2) / (2 * math.pi * error ** 2), math.pi * error ** 2 * 5.99
    light = lambda r, k: 10 ** (-.4 * float(r[k])) if r[k] not in ("", "null") and 0 < float(r[k]) < 40 else math.nan
    galaxies = np.array([-2.5 * math.log10((light(r, "r_mag_auto") + light(r, "ip_mag_auto")) / 2) for r in table(folder, "cosmos-all.csv") if r["type"] != "1"])
    vis = sought(folder, 8)[:, 0]
    print(f"the source lies {away:.2f} errors from the middle of the circle, whose 95% have {area:.1f} square arcsec")
    for mag in (THIRD_VIS - .1, THIRD_VIS, THIRD_VIS + .1):
        usual = np.sum(galaxies < mag) / CLEAN
        ratios = [np.mean(abs(vis - mag) < w) * there / (np.sum(abs(galaxies - mag) < w) / CLEAN / 3600) for w in (.5, .75, 1)]
        print(f"  VIS {mag:.1f}: {usual:.2f} galaxies as bright in a square arcminute, so {usual * area / 3600:.3f} in the circle by chance; ratio {ratios[0]:.1f}, {ratios[1]:.1f}, {ratios[2]:.1f} "
              f"when counted within 0.5, 0.75, 1 magnitude ({np.sum(abs(vis - mag) < .5)} of {len(vis)} sought galaxies within 0.5); {np.mean(vis < mag):.0%} of the sought are brighter")


def motion(folder):
    """Gaia DR4 is of 2017.5. Where should the object beside star 8 be for Euclid, if it stands still and if it moves with the star?"""
    one, two = ({r["source_id"]: {k: float(v) for k, v in r.items() if v} for r in table(folder, name)} for name in ("gaia-dr4.csv", "gaia-pair.csv"))
    years = EPOCH[8] - 2017.5
    for name, star, other in (("usual", one[ID[8]], one["4679238608383643264"]), ("for close pairs", two["4679238604089329153"], two["4679238604089329155"])):
        then = ((other["ra"] - star["ra"]) * 3600 * math.cos(math.radians(star["dec"])), (other["dec"] - star["dec"]) * 3600)
        still = [a - star[k] * years / 1000 for a, k in zip(then, ("pmra", "pmdec"))]
        apart = abs(star["parallax"] - other["parallax"]) / math.hypot(star["parallax_error"], other["parallax_error"])
        print(f"Gaia's {name} solution, 2017.5: {then[0]:+.3f} {then[1]:+.3f}, {math.hypot(*then):.3f} arcsec from the star, G {other['phot_g_mean_mag']:.2f}; the parallaxes are {apart:.1f} errors apart")
        for who, r in (("star", star), ("other", other)):
            print(f"  {who}: {r['pmra']:+.2f} ± {r['pmra_error']:.2f} and {r['pmdec']:+.2f} ± {r['pmdec_error']:.2f} mas a year, parallax {r['parallax']:.2f} ± {r['parallax_error']:.2f}")
        for how, seen in (("without the source", np.subtract(SECOND, FIRST)), ("with the source fitted too", SECOND_AGAIN)):
            print(f"  {EPOCH[8]}: Euclid, fitted {how}, sees it at {seen[0]:+.3f} {seen[1]:+.3f}, {math.dist(seen, still):.3f} arcsec from where it would be if it stood still, and {math.dist(seen, then):.3f} from where it would be if it moved with the star")
        print(f"  as far away as the star, {1000 / star['parallax']:.0f} pc, it has an absolute G of {other['phot_g_mean_mag'] + 5 * math.log10(star['parallax'] / 100):.1f} "
              f"and is {math.hypot(*then) * 1000 / star['parallax']:.0f} au from it")


if __name__ == "__main__":
    what, folder, *rest = sys.argv[1:]
    folder = Path(folder)
    {"fetch": fetch, "search": search, "hidden": hidden, "share": share, "source": source, "chance": chance, "motion": motion}[what](folder, *(int(a) if a.isdigit() else a for a in rest))
