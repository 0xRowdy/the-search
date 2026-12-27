"""Makes the SYNTHETIC files the parquet tests read. No value in them was measured by anything.

    uv run --no-project --with pyarrow==27.0.0 python -I parquet/testdata/make_parquet.py parquet/testdata

pyarrow writes them and reads them back, so the tests hold our reader against an independent one:
pyarrow.txt has the digest of every column chunk as pyarrow reads it. Some formulas below are also
repeated in parquet_tests.blood.
"""

import datetime
import hashlib
import math
import struct
import sys

import pyarrow as pa
import pyarrow.parquet as pq

out = sys.argv[1]
ROWS = 300


def table():
    """300 rows of every type. Every column but `row` has nulls."""

    def column(null_at, value, kind):
        return pa.array([None if i % 7 == null_at else value(i) for i in range(ROWS)], kind)

    def odd_float(i):
        return {10: math.nan, 11: -0.0, 12: math.inf}.get(i, i / 8 - 20)

    return pa.table(
        {
            "row": pa.array(range(ROWS), pa.int32()),
            # Past 2^53, where a 64-bit float can no longer hold every integer.
            "id": column(3, lambda i: 2**62 + 7 * i * i, pa.int64()),
            "small": column(0, lambda i: 5 - i, pa.int16()),
            "byte": column(1, lambda i: i % 256, pa.uint8()),
            "flux": column(2, odd_float, pa.float32()),
            "ra": column(4, odd_float, pa.float64()),
            "seen": column(5, lambda i: i % 3 == 0, pa.bool_()),
            # Few different values, so a dictionary is worth it.
            "band": column(6, lambda i: ["g", "r", "", "a name of more than 23 bytes, é"][i % 4], pa.string()),
            # The first pages of a chunk have no nulls, and the last does.
            "late": pa.array([None if i % 100 == 99 else i for i in range(ROWS)], pa.int32()),
        }
    )


def nested():
    """Light curves as Rubin stores them: a struct of lists."""
    kind = pa.struct([("flux", pa.list_(pa.float32())), ("id", pa.list_(pa.int64()))])
    rows = [
        {"flux": [1.5, None, 2.5], "id": [2**60 + 1, 2**60 + 2, 2**60 + 3]},
        {"flux": [], "id": []},
        {"flux": None, "id": [7]},
        None,
        {"flux": [math.nan], "id": None},
        {"flux": [None], "id": [None, 9]},
    ]
    return pa.table({"object": pa.array(range(6), pa.int64()), "source": pa.array(rows, kind)})


def uneven():
    """Lists of 0 to 6 items and nulls that come and go, so that no two pages look alike.

    507 rows, because pyarrow packs at most 504 numbers in one run: the last run holds 3.
    """
    n = range(507)
    words = ["a", "bb", "", "dddd", "e"]
    lists = [
        None if i % 11 == 3 else [None if (i + j) % 4 == 1 else 100 * i + j for j in range(i % 7)] for i in n
    ]
    return pa.table(
        {
            "lists": pa.array(lists, pa.list_(pa.int32())),
            "object": pa.array(
                [None if i % 13 == 6 else {"flux": None if i % 5 == 2 else [j / 8 for j in range(i % 4)]} for i in n],
                pa.struct([("flux", pa.list_(pa.float32()))]),
            ),
            "words": pa.array([[words[(i * j + i) % 5] for j in range(i % 3)] for i in n], pa.list_(pa.string())),
            "pairs": pa.array(
                [None if i % 9 == 4 else [(words[j], None if j == i % 3 else i - j) for j in range(i % 4)] for i in n],
                pa.map_(pa.string(), pa.int64()),
            ),
            # Pages with nulls, then some without, then with nulls again.
            "gap": pa.array([None if 90 <= i < 130 and i % 3 else None if i == 400 else i for i in n], pa.int32()),
            "code": pa.array([words[(i * i * 7 + i // 3) % 5] for i in n]),
            "flag": pa.array([None if i * i % 7 == 2 else i * i % 11 < 5 for i in n], pa.bool_()),
        }
    )


# Small pages, so that chunks have several. The page version is always given: pyarrow's default changed.
COMMON = {"row_group_size": 100, "data_page_size": 200, "write_batch_size": 40}
SPLIT = {
    "row": "DELTA_BINARY_PACKED", "id": "DELTA_BINARY_PACKED", "small": "DELTA_BINARY_PACKED",
    "byte": "BYTE_STREAM_SPLIT", "flux": "BYTE_STREAM_SPLIT", "ra": "BYTE_STREAM_SPLIT",
    "seen": "RLE", "band": "PLAIN", "late": "PLAIN",
}  # fmt: skip
ways = {
    "plain": {"use_dictionary": False, "compression": "NONE", "data_page_version": "1.0"},
    "old_dictionary": {"version": "1.0", "compression": "SNAPPY", "data_page_version": "1.0"},
    "dictionary": {"data_page_version": "2.0", "compression": "ZSTD"},
    "split": {
        "use_dictionary": False, "column_encoding": SPLIT, "compression": "SNAPPY", "data_page_version": "1.0",
    },
    "split_v2": {
        "use_dictionary": False, "column_encoding": SPLIT, "compression": "ZSTD", "data_page_version": "2.0",
        "write_page_checksum": True,
    },
}  # fmt: skip
for name, options in ways.items():
    pq.write_table(table(), f"{out}/synthetic_{name}.parquet", **COMMON, **options)
for name in ("plain", "split_v2"):
    options = {k: v for k, v in ways[name].items() if k != "column_encoding"}
    pq.write_table(nested(), f"{out}/synthetic_nested_{name}.parquet", row_group_size=4, **options)

# Each column chunk in one page, and in many: 17 rows are written at a time, wherever a page ends.
small = {"data_page_size": 100, "write_batch_size": 17}
for name, options in {
    "uneven": {"compression": "SNAPPY", "data_page_version": "1.0"},
    "uneven_pages": {"use_dictionary": False, "compression": "NONE", "data_page_version": "1.0", **small},
    "uneven_pages_v2": {"compression": "ZSTD", "data_page_version": "2.0", **small},
}.items():
    pq.write_table(uneven(), f"{out}/synthetic_{name}.parquet", **options)

# A group without rows between two that have some.
some = uneven().select(["lists", "gap", "code"])
with pq.ParquetWriter(f"{out}/synthetic_empty_group.parquet", some.schema, data_page_version="1.0") as w:
    for rows in (some.slice(0, 20), some.slice(0, 0), some.slice(90, 20)):
        w.write_table(rows)

# More than one block of 128 differences: some that wrap around 64 bits, and some of 62 bits, which
# start in the middle of a byte and end 9 bytes later.
numbers = {
    "jump": [(-1) ** i * (2**63 - 1 - i) for i in range(1000)],
    "mixed": [i * i * 0x9E3779B97F4A7C15 % 2**61 for i in range(1000)],
}
pq.write_table(
    pa.table({k: pa.array(v, pa.int64()) for k, v in numbers.items()}), f"{out}/synthetic_jumps.parquet",
    use_dictionary=False, column_encoding="DELTA_BINARY_PACKED", compression="ZSTD", data_page_version="2.0",
)  # fmt: skip

# Little on disk, a lot in memory: 2 million zeros, and 1,000 copies of one 100,000-byte name.
big = {"zeros": pa.repeat(pa.scalar(0, pa.int64()), 2_000_000), "long_name": pa.repeat("x" * 100_000, 1000)}
for name, values in big.items():
    pq.write_table(pa.table({"big": values}), f"{out}/synthetic_{name}.parquet", compression="ZSTD")

# Things the reader must refuse by name, next to a column it can read.
when = datetime.datetime(2026, 11, 17)
pq.write_table(
    pa.table(
        {
            "fine": pa.array([1, 2], pa.int32()),
            "when": pa.array([when, when], pa.timestamp("us")),
            "wide": pa.array([1, 2**32 - 1], pa.uint32()),
            "raw": pa.array([b"\xff", b""], pa.binary()),
            "lists": pa.array([[[1]], [[2], [3]]], pa.list_(pa.list_(pa.int32()))),
            "delta_text": pa.array(["a", "b"]),
            "gzip": pa.array([1.0, 2.0], pa.float64()),
        }
    ),
    f"{out}/synthetic_unsupported.parquet",
    use_dictionary=False,
    data_page_version="1.0",
    compression={"gzip": "GZIP"},
    column_encoding={"delta_text": "DELTA_LENGTH_BYTE_ARRAY"},
)


def text(v, path):
    """What one row holds at the end of `path`: `-` is a null value, `~` a list that is null."""
    if not path:
        if isinstance(v, float):
            return struct.pack(">d", v).hex()
        return "-" if v is None else f'"{v}"' if isinstance(v, str) else str(v).lower()
    if v is None:
        return "~" if "list" in path or "key_value" in path else "-"
    if path[0] == "list":
        return "[" + " ".join(text(x, path[2:]) for x in v) + "]"
    if path[0] == "key_value":
        return "[" + " ".join(text(x[path[1] == "value"], []) for x in v) + "]"
    return text(v[path[0]], path[1:])


read = [*ways, "nested_plain", "nested_split_v2", "jumps", "uneven", "uneven_pages", "uneven_pages_v2", "empty_group"]
with open(f"{out}/pyarrow.txt", "w") as f:
    for name in read:
        file = pq.ParquetFile(f"{out}/synthetic_{name}.parquet")
        for g in range(file.num_row_groups):
            rows = file.read_row_group(g).to_pylist(maps_as_pydicts=None)
            for i in range(len(file.schema)):
                path = file.schema.column(i).path
                chunk = "\n".join(text(row, path.split(".")) for row in rows)
                print(name, g, path, len(rows), hashlib.sha256(chunk.encode()).hexdigest(), file=f)
