# Writes synthetic_catalogue.parquet, the same with its columns in reverse, and the same without rows: SYNTHETIC. Made-up sources in the layout of a Roman level-4
# catalogue: the same column names, types, order, compression and footer notes, but not all columns.
# Run from the repository root: uv run --no-project --with pyarrow==27.0.0 python roman/testdata/make_catalogue.py
import pyarrow as pa
import pyarrow.parquet as pq

nan, inf = float("nan"), float("inf")
f64, f32, i32 = pa.float64(), pa.float32(), pa.int32()
columns = [
    ("label", i32, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]),
    # The middle of the light, which every row of a real catalogue has. Here the tenth has none.
    ("ra", f64, [80.1, 80.2, 80.3, 80.4, 80.5, 80.6, 80.7, 80.8, 80.9, nan, 81.1, 81.2, 81.3, 81.4]),
    ("dec", f64, [-69.1, -69.2, -69.3, -69.4, -69.5, -69.6, -69.7, -69.8, -69.9, -70.0, -70.1, -70.2, -70.3, -70.4]),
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
for name, cols in [("catalogue", columns), ("reversed", columns[::-1]), ("empty", empty)]:
    table = pa.table(
        [pa.array(v, t) for _, t, v in cols],
        schema=pa.schema([(n, t) for n, t, _ in cols], metadata=notes),
    )
    pq.write_table(table, f"roman/testdata/synthetic_{name}.parquet", compression="none", data_page_version="1.0")
