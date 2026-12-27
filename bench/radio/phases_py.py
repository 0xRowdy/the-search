"""Run a Python tool's entry point and report start-up, time inside h5py reads, and total.

    python phases_py.py module:function [tool arguments...]

read_s is the time during which at least one read was in progress, so reads that overlap on several threads count once
(read_sum_s adds them up). turboSETI and hyperseti read ahead on other threads, so reading also overlaps the search.
"""
import importlib, json, os, sys, threading, time

mod, func = sys.argv[1].split(":")
sys.argv = [func] + sys.argv[2:]
t0 = float(os.environ["BENCH_T0"])

import h5py

stats = {"spans": [], "threads": set()}


def timed(name):
    real = getattr(h5py.Dataset, name)

    def wrapper(self, *a, **k):
        big = self.name == "/data"
        t = time.monotonic()
        try:
            return real(self, *a, **k)
        finally:
            if big:
                stats["spans"].append((t, time.monotonic()))
                stats["threads"].add(threading.current_thread().name)
    setattr(h5py.Dataset, name, wrapper)


for n in ("__getitem__", "read_direct"):
    timed(n)


def union(spans):
    total, end = 0.0, 0.0
    for a, b in sorted(spans):
        total += max(0.0, b - max(a, end))
        end = max(end, b)
    return total


entry = getattr(importlib.import_module(mod), func)
imported = time.monotonic()
try:
    entry()
finally:
    end = time.monotonic()
    spans = stats["spans"]
    print("BENCH_PHASES " + json.dumps({
        "startup_s": round(min([a for a, _ in spans] or [end]) - t0, 4), "imports_s": round(imported - t0, 4),
        "read_s": round(union(spans), 4), "read_sum_s": round(sum(b - a for a, b in spans), 4), "read_calls": len(spans),
        "read_threads": sorted(stats["threads"]), "end_s": round(end - t0, 4)}), file=sys.stderr)
