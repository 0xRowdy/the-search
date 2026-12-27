"""Writes heat/testdata/survey_made_up.fits, which heat/survey_tests.blood reads.

    uv run --no-project --with astropy==7.1.0 --with numpy==2.3.1 python -I heat/testdata/make_survey.py

Nothing in it is real. It has the columns that read_survey needs, in the formats of data release 11 of the DESI
Legacy Surveys, between others of every kind the real table has. astropy writes it.
"""
from pathlib import Path

import numpy as np
from astropy.io import fits

STAR = 2660349163149053824
# Gaia id or 0, listed as primary, maskbits, type, arcseconds east and north of (10, 20), z magnitude, z weight.
ROWS = [
    (STAR + 1, True, 0, "PSF", 9.0, 9.0, 15.0, 1.0),
    (STAR, True, 2048, "PSF", 0.0, 0.0, 16.5, 1.0),
    (0, True, 0, "SER", 1.0, 1.5, 20.0, 1.0),
    (0, False, 0, "SER", 1.0, 1.5, 20.0, 1.0),
    (0, True, 0, "PSF", -2.0, 0.0, 19.0, 1.0),
    (0, True, 0, "DUP", 0.5, 0.0, 18.0, 1.0),
    (0, True, 0, "REX", 0.0, -4.0, None, 1.0),
    (3, True, 2, "PSF", 5.0, 5.0, 12.0, 1.0),
    (4, True, 4096, "PSF", 5.0, 6.0, 12.0, 1.0),
    (5, True, 8192, "PSF", 5.0, 7.0, 12.0, 1.0),
    (6, True, 0, "PSF", 5.0, 8.0, 16.0, 0.0),
    (7, True, 16, "PSF", 6.0, 8.0, 14.0, 1.0),
    (8, True, 128, "PSF", 7.0, 8.0, 13.0, 1.0),
    (0, True, 0, "REX", -4.0, 0.0, None, 2000.0),
    (0, True, 0, "REX", -5.0, 0.0, None, 1000.0),
    (0, True, 0, "REX", -6.0, 0.0, None, 800.0),
]
ref_id, primary, mask, kind, east, north, z, weight = zip(*ROWS)
n = len(ROWS)
columns = [
    ("release", "I", np.full(n, 11000)),
    ("brickname", "8A", ["made up"] * n),
    ("brick_primary", "L", primary),
    ("maskbits", "J", mask),
    ("type", "3A", kind),
    ("ra", "D", 10 + np.array(east) / 3600 / np.cos(np.radians(20))),
    ("dec", "D", 20 + np.array(north) / 3600),
    ("dchisq", "5E", np.zeros((n, 5))),
    ("ref_id", "K", np.array(ref_id, dtype=np.int64)),
    ("wisemask_w1", "B", np.zeros(n)),
    ("flux_z", "E", [-0.1 if m is None else 10 ** (0.4 * (22.5 - m)) for m in z]),
    ("flux_ivar_z", "E", weight),
    ("lc_mjd_w1", "25D", np.zeros((n, 25))),
]
table = fits.BinTableHDU.from_columns([fits.Column(name, form, array=np.asarray(a)) for name, form, a in columns])
table.writeto(Path(__file__).with_name("survey_made_up.fits"), overwrite=True)
