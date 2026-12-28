"""Phase logs -> CSV, median of the runs.   phases.py <log-dir>

startup_s  process start to the first read of the data
read_s     time inside HDF5 reads: page cache copy plus bitshuffle/LZ4 decompression. seticore, seticore2, bliss: H5Dread
           (h5read_shim.c). turboSETI, hyperseti: h5py (phases_py.py). turboSETI-rs GPU: its own "lue en" lines, which
           include assembling the matrix. turboSETI-rs CPU: its search time minus its own per-block compute times.
           Reads that overlap each other on several threads are counted once.
rest_s     total - startup - read. turboSETI and hyperseti read ahead on other threads while they search, so for them rest is
           a lower bound on the search time.
others     most CPU cores that other processes used during any of the runs (runs.csv of phases.sh)
"""
import csv, glob, json, os, re, statistics as st, sys

UNIT = {"ns": 1e-9, "µs": 1e-6, "ms": 1e-3, "s": 1.0}
dur = lambda s: float(re.match(r"[\d.]+", s)[0]) * UNIT[re.search(r"[a-zµ]+$", s)[0]]


def one(path):
    text = open(path, encoding="utf8", errors="replace").read()
    m = re.search(r"BENCH_PHASES (\{.*\})", text)
    if m:
        p = json.loads(m[1])
        return p["startup_s"], p["read_s"], p["end_s"], ",".join(p.get("read_threads", ["main"]))
    total = dur(re.search(r"analyse complète en ([\d.]+[a-zµ]+)", text)[1])
    if "-gpu" in path:
        read = sum(map(dur, re.findall(r"(?:lue en|lecture) ([\d.]+[a-zµ]+)", text)))
    else:
        read = total - sum(map(dur, re.findall(r"\[profil\] phase [^\n]*? : ([\d.]+[a-zµ]+)", text)))
    return None, read, total, "tool log"


load, accepted = {}, {}
for r in csv.DictReader(open(sys.argv[1] + "/runs.csv")):
    if r["kind"] == "timed":
        load[r["label"]] = max(load.get(r["label"], 0), float(r["other_cpu_cores"]))
        accepted[r["label"]] = accepted.get(r["label"], 0) + 1
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow("tool,runs,startup_s,read_s,rest_s,total_s,read_thread,max_other_cpu_cores".split(","))
for tool in sorted({os.path.basename(p).split(".")[0] for p in glob.glob(sys.argv[1] + "/*.log")}):
    logs = sorted(glob.glob(f"{sys.argv[1]}/{tool}.*.log"))
    if accepted.get(tool, 0) < len(logs):        # a disturbed run that was not repeated leaves its log behind
        print(f"{tool}: left out, {len(logs)} logs but {accepted.get(tool, 0)} accepted runs", file=sys.stderr)
        continue
    r = [one(p) for p in logs]
    s = None if r[0][0] is None else st.median(x[0] for x in r)
    rd, tot = st.median(x[1] for x in r), st.median(x[2] for x in r)
    w.writerow([tool, len(r), "" if s is None else f"{s:.2f}", f"{rd:.2f}", f"{tot - rd - (s or 0):.2f}", f"{tot:.2f}", r[0][3], load[tool]])
