# Writes synthetic_catalogue.parquet, the same with its columns in reverse, the same without rows, and two exposures of 60
# stars, synthetic_field.parquet and synthetic_gap.parquet: SYNTHETIC. Made-up sources in the layout of a Roman level-4
# catalogue: the same column names, types, order, compression and footer notes, but not all columns.
# Run from the repository root: uv run --no-project --with pyarrow==27.0.0 python roman/testdata/make_catalogue.py
import pyarrow as pa
import pyarrow.parquet as pq

nan, inf = float("nan"), float("inf")
f64, f32, i32 = pa.float64(), pa.float32(), pa.int32()
# The middle of the light, which every row of a real catalogue has. Here the tenth has none.
ra = [80.1, 80.2, 80.3, 80.4, 80.5, 80.6, 80.7, 80.8, 80.9, nan, 81.1, 81.2, 81.3, 81.4]
dec = [-69.1, -69.6, -69.3, -69.4, -69.9, -69.2, -69.7, -69.8, -69.5, -70.0, -70.1, -70.2, -70.3, -70.4]
# Pixels across and up. RA 80.4001, Dec -69.4 is 2048, 256, which synthetic_segm.asdf gives to label 7.
across = [2048 + 2000 * (a - 80.4001) + 300 * (d + 69.4) for a, d in zip(ra, dec)]
up = [256 + 500 * (a - 80.4001) - 3000 * (d + 69.4) for a, d in zip(ra, dec)]
columns = [
    ("label", i32, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]),
    ("x_centroid", f32, across),
    ("y_centroid", f32, up),
    ("ra", f64, ra),
    ("dec", f64, dec),
    ("ra_psf", f64, [80.41302732, nan, 80.5, 80.6, 80.7, 359.999, 0.0, 360.0, 80.8, 80.8, 80.8, 80.8, -0.1, 80.8]),
    ("dec_psf", f64, [-69.49338359, -69.4, -69.5, -69.6, -69.7, -90.0, 90.0, -69.8, -69.8, -69.8, -69.8, -69.8, -69.8, 90.1]),
    ("fwhm", f32, [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1]),
    ("psf_flux", f32, [734290.25, 100.0, nan, -5.0, 2500.0, 3631.0, 1.0, 1.0, 0.0, 1.0, inf, 1.0, 1.0, 1.0]),
    ("psf_flux_err", f32, [1017.3791, 1.0, 1.0, 1.0, nan, 36.31, 1.0, 1.0, 1.0, 0.0, 1.0, inf, 1.0, 1.0]),
    ("kron_abmag", f32, [16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 22.0, 22.0, 22.0, 22.0, 22.0, 22.0, 22.0]),
    ("warning_flags", i32, [0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("image_flags", i32, [1073745926, 4, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("image_flags2", i32, [0] * 14),
    ("psf_flags", i32, [0, 1681, 1, 0, 0, 8, 0, 0, 0, 0, 0, 0, 0, 0]),
]
notes = {
    "roman.meta.telescope": "ROMAN",
    "roman.meta.exposure.type": "WFI_IMAGE",
    "roman.meta.exposure.engineering_quality": "OK",
    "roman.meta.exposure.start_time": "2026-11-17T16:13:25.276",
    "roman.meta.exposure.end_time": "2026-11-17T16:14:34.851",
    "roman.meta.observation.program": "1018",
    "roman.meta.instrument.detector": "WFI01",
    "roman.meta.instrument.optical_element": "F146",
    # As in visit 0101801003001001001, with the two spaces that all real ones have.
    "roman.meta.wcsinfo.s_region": "POLYGON ICRS  80.313466772 -69.558686724 80.664446041 -69.566228796 80.686278965 -69.440987170 80.337479154 -69.434162509",
    "synthetic": "made by make_catalogue.py; no telescope saw this",
}
empty = [(n, t, []) for n, t, _ in columns]


# 60 stars of AB 20.6 in five lines of twelve. In the second exposure every other one is 2% brighter and the rest 2% fainter,
# and the 31st is not listed. By the same rule as above it falls on the pixel of label 7, which there is the seventh star.
def field(gap):
    k = [i for i in range(60) if not (gap and i == 30)]
    a, d = [80.4 + 0.003 * (i % 12) for i in k], [-69.52 + 0.01 * (i // 12) for i in k]
    flux = [(50000.0 + 100 * i) * ((1.02 if i % 2 else 0.98) if gap else 1.0) for i in k]
    values = {
        "label": range(1, len(k) + 1), "ra": a, "dec": d, "ra_psf": a, "dec_psf": d, "psf_flux": flux, "psf_flux_err": [100.0] * len(k),
        "x_centroid": [2048 + 2000 * (x - 80.418) + 300 * (y + 69.5) for x, y in zip(a, d)],
        "y_centroid": [256 + 500 * (x - 80.418) - 3000 * (y + 69.5) for x, y in zip(a, d)],
    }
    return [(n, t, list(values.get(n, [0] * len(k)))) for n, t, _ in columns]


files = [("catalogue", columns), ("reversed", columns[::-1]), ("empty", empty), ("field", field(False)), ("gap", field(True))]
for name, cols in files:
    table = pa.table(
        [pa.array(v, t) for _, t, v in cols],
        schema=pa.schema([(n, t) for n, t, _ in cols], metadata=notes),
    )
    pq.write_table(table, f"roman/testdata/synthetic_{name}.parquet", compression="none", data_page_version="1.0")
