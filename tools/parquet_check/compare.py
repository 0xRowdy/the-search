"""Compares every value the Blood `parquet` package reads with what pyarrow reads.

    blood build parquet_check.main -o bin/parquet_check
    uv run --no-project --with pyarrow --with numpy python -I tools/parquet_check/compare.py bin/parquet_check FILE...

Nulls, NaNs (bit for bit), null and empty lists, and the order of values all have to agree.
"""

import io
import subprocess
import sys

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROW = np.dtype([("none", "u1"), ("slots", "<u8")])


def expected(column):
    """One column as rows (no list?, slots), null flags and values."""
    a = column.combine_chunks()
    if isinstance(a, pa.ChunkedArray):
        a = a.chunk(0) if a.num_chunks else pa.array([], a.type)
    rows = np.zeros(len(a), ROW)
    rows["slots"] = 1
    while pa.types.is_struct(a.type) or pa.types.is_list(a.type) or pa.types.is_large_list(a.type):
        if pa.types.is_struct(a.type):
            a = a.flatten()[0]
        else:
            rows["none"] = a.is_null()
            rows["slots"] = pc.fill_null(pc.list_value_length(a), 0)
            a = a.flatten()
    nulls = np.asarray(a.is_null()).astype("u1")
    if pa.types.is_boolean(a.type):
        return rows, nulls, np.asarray(a.fill_null(False)).astype("u1").tobytes()
    if pa.types.is_integer(a.type):
        return rows, nulls, np.asarray(a.fill_null(0)).astype("<i8").tobytes()
    if pa.types.is_floating(a.type):
        return rows, nulls, np.asarray(a.fill_null(0)).astype("<f8").tobytes()
    out = io.BytesIO()
    for s in a.to_pylist():
        s = (s or "").encode()
        out.write(len(s).to_bytes(4, "little") + s)
    return rows, nulls, out.getvalue()


def check(program, path):
    f = pq.ParquetFile(path)
    run = subprocess.Popen([program, path], stdout=subprocess.PIPE)
    values = nulls = nans = columns = skipped = 0
    for g in range(f.num_row_groups):
        for i in range(f.metadata.num_columns):
            name, kind, rows, slots = run.stdout.readline().decode().rstrip("\n").split("\t")
            assert name == f.schema.column(i).path, (name, f.schema.column(i).path)
            if kind.startswith("Other"):
                skipped += 1
                print("  not read:", name, kind)
                continue
            want_rows, want_nulls, want = expected(f.read_row_group(g, columns=[name]).column(0))
            got_rows = np.frombuffer(run.stdout.read(9 * int(rows)), ROW)
            got_nulls = np.frombuffer(run.stdout.read(int(slots)), "u1")
            got = run.stdout.read(len(want))
            assert np.array_equal(got_rows, want_rows), f"{name}: rows differ"
            assert np.array_equal(got_nulls, want_nulls), f"{name}: nulls differ"
            assert got == want, f"{name}: values differ"
            columns += 1
            values += int(slots)
            nulls += int(want_nulls.sum())
            if kind in ("Kind.F32", "Kind.F64"):
                nans += int(np.isnan(np.frombuffer(want, "<f8")).sum())
    assert run.stdout.read() == b"" and run.wait() == 0
    print(f"same  {path}: {values:,} values in {columns} column chunks, {nulls:,} nulls, {nans:,} NaNs, {skipped} not read")


for path in sys.argv[2:]:
    check(sys.argv[1], path)
