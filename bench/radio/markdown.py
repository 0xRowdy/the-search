"""Tables of docs/benchmarks/radio-baselines.md, built from the committed CSV files.

    markdown.py bench/radio/results            print every table
    markdown.py bench/radio/results in out     replace @NAME@ lines of a template
"""
import csv, re, sys

root = sys.argv[1]
read = lambda n: list(csv.DictReader(open(f"{root}/{n}")))
ORDER = ["seticore", "seticore2", "hyperseti", "turboseti-rs-gpu", "turboseti-rs-cpu", "turboseti-rs-compat-gpu", "turboseti-rs-compat-cpu",
         "turboseti-gpu", "turboseti-cpu", "bliss", "bliss-nofilter", "the-search", "the-search-noinj", "the-search-hash", "the-search-cadence"]
rank = lambda t: ORDER.index(t)


def md(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(out + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])


timing = {r["label"]: r for r in read("timing_summary.csv")}
sens = read("sensitivity.csv")
again = {r["label"]: r for r in read("timing_summary-kernel-7.3.11.csv")}
comp = read("completeness.csv")
checks = {(r["tag"], r["tool"]): r for r in read("checks.csv")}
snr = {(r["tag"], r["tool"]): r["snr"] for r in read("threshold_runs.csv")}
total = {(r["tag"], r["tool"], r["region"]): r for r in comp if r["binned_by"] == "total"}
# The run that stands for "matched" per tool. bliss: lowest threshold run, still under the limit. bliss-nofilter: lowest run under it.
MTAG = {"bliss": "low4", "bliss-nofilter": "matched80"}
mtag = lambda t: MTAG.get(t, "matched")
RULE = {"bliss": "lowest run, limit not reached", "bliss-nofilter": "lowest run under the limit"}
ci = lambda r: f"{float(r['fraction']):.3f} ({float(r['ci95_lo']):.3f} to {float(r['ci95_hi']):.3f})"
frac = lambda r: f"{r['recovered']}/{r['total']} = {float(r['fraction']):.3f} ({float(r['ci95_lo']):.3f} to {float(r['ci95_hi']):.3f})"
# Same hit list on CPU and GPU, and with or without The Search's own injection test.
gpu_name = lambda t: t.replace("-cpu", "-gpu") if t.startswith("turboseti") else t.replace("-noinj", "")


def binned(by, matched):
    sel = [r for r in comp if r["region"] == "quiet" and r["binned_by"] == by and r["tag"] == (mtag(r["tool"]) if matched else "snr10")]
    bins = list(dict.fromkeys((r["lo"], r["hi"]) for r in sel))
    rows = {}
    for r in sel:
        rows.setdefault((r["tag"], r["tool"]), []).append(f"{r['recovered']}/{r['total']}")
    keys = sorted(rows, key=lambda k: (rank(k[1]), k[0]))
    return md(["Tool", "S/N threshold"] + [f"{a} to {b}" for a, b in bins],
              [[t, snr[g, t], *rows[g, t]] for g, t in keys])


def totals(region):
    keys = sorted((k[:2] for k in total if k[2] == region and k[0] in ("snr10", "shipped", mtag(k[1]))), key=lambda k: (rank(k[1]), -float(snr[k])))
    return md(["Tool", "S/N threshold", "Rule", "Recovered = completeness (95%)", "False alarms, quiet", "Hits, injected / control scan"],
              [[t, snr[g, t], {"snr10": "S/N 10", "shipped": "as shipped"}.get(g, RULE.get(t, "matched")), frac(total[g, t, region]),
                checks[g, t]["false_alarms_quiet"], f"{checks[g, t]['hits_injected']} / {checks[g, t]['hits_control']}"] for g, t in keys])


def headline():
    rows = []
    for t in (t for t in ORDER if t + ":h5" in timing and t != "the-search-hash"):
        r, k, busy = timing[t + ":h5"], gpu_name(t), timing.get(t + ":busy")
        g = mtag(k)
        fa = checks[g, k]["false_alarms_quiet"]
        assert int(fa) <= 14, (k, fa)
        rows.append([t, r["wall_median_s"], f"{r['wall_min_s']} to {r['wall_max_s']}", r["max_other_cpu_cores"], busy["wall_median_s"] if busy else "not measured", r["cpu_cores_mean"], r["peak_rss_mib"],
                     r["gpu_peak_minus_idle_mib"] or "n/a", ci(total["snr10", k, "quiet"]),
                     ci(total[g, k, "quiet"]), f"{snr[g, k]} / {fa}" + (f", {RULE[k]}" if k in RULE else "")])
    return md(["Tool", "Median, s", "Range, s", "Load from others, cores", "Median on the crowded scan, s", "CPU cores used", "Peak RSS, MiB", "Peak GPU memory, MiB", "Completeness at S/N 10 (95%)",
               "Completeness, matched (95%)", "Matched threshold / false alarms"], rows)


INPUT = {"h5": "0014 `.h5`", "fil": "0014 `.fil`", "busy": "crowded `.h5`"}


def times(sel):
    return md(["Tool", "Input", "S/N", "Median, s", "Range, s", "Runs", "Load from others, cores", "Repeated", "CPU cores used", "Peak RSS, MiB", "Peak GPU memory, MiB"],
              [[l.split(":")[0], "a file of zeros" if "-hash" in l else "six scans, `.fil`" if "-cadence" in l else INPUT[l.split(":")[1]], "n/a" if "-hash" in l else (l + ":10").split(":")[2], r["wall_median_s"], f"{r['wall_min_s']} to {r['wall_max_s']}",
                r["runs"], r["max_other_cpu_cores"], r["disturbed_and_repeated"], r["cpu_cores_mean"], r["peak_rss_mib"], r["gpu_peak_minus_idle_mib"] or "n/a"]
               for l, r in sorted(timing.items(), key=lambda x: (rank(x[0].split(":")[0]), x[0])) if sel(l)])


T = {
    "HEADLINE": headline(),
    "HASHES": md(["File", "Kind", "Bytes", "SHA-256"], [[f"`{r['file']}`", "simulated" if r["file"].startswith("gbt") else
                 "real + injected" if r["file"].startswith("power") else "real", f"{int(r['bytes']):,}", f"`{r['sha256']}`"] for r in read("hashes.csv")]),
    "TIMING": times(lambda l: ":busy" not in l), "BUSY": times(lambda l: ":busy" in l),
    "KERNEL": md(["Tool", "Median before, s", "Median after, s", "Range after, s", "Runs after", "Load from others, cores", "Change"],
                 [[l.split(":")[0], timing[l]["wall_median_s"], r["wall_median_s"], f"{r['wall_min_s']} to {r['wall_max_s']}", r["runs"], r["max_other_cpu_cores"],
                   f"{100 * (float(r['wall_median_s']) / float(timing[l]['wall_median_s']) - 1):+.1f}%"] for l, r in again.items()]),
    "PHASES": md(["Tool", "Runs", "Start-up, s", "Reading, s", "Rest, s", "Total, s", "Load from others, cores"],
                 [[r["tool"], r["runs"], r["startup_s"] or "not measured", r["read_s"], r["rest_s"], r["total_s"], r["max_other_cpu_cores"]] for r in sorted(read("phases.csv"), key=lambda r: rank(r["tool"]))]),
    "CONVENTION": md(["Tool", "Fitted slope, s", "Convention"], [[t, f"{r['track_position_s'].replace('-0.0', '0.0')} ± {r['track_position_err_s']}",
                     "start of the scan" if float(r["track_position_s"]) < 5 else "middle of the first spectrum" if float(r["track_position_s"]) < 50 else "middle of the scan"] for (g, t), r in sorted(checks.items(), key=lambda x: rank(x[0][1])) if g == "snr10"]),
    "MATCHED": md(["Tool", "Matched threshold", "False alarms there", "False alarms at S/N 10", "Reported S/N ÷ `snr_1ch`"],
                  [[t, snr[mtag(t), t] + (f" ({RULE[t]})" if t in RULE else ""), checks[mtag(t), t]["false_alarms_quiet"], checks["snr10", t]["false_alarms_quiet"],
                    checks["snr10", t]["reported_snr_over_snr_1ch_slow"]] for t in ORDER if (mtag(t), t) in checks]),
    "BLISSFA": md(["Threshold of the run", "False alarms, 14 quiet channels", "Recovered, quiet"],
                  [[snr[k], checks[k]["false_alarms_quiet"], frac(total[(*k, "quiet")])] for k in sorted((k for k in checks if k[1] == "bliss-nofilter"), key=lambda k: float(snr[k]))]),
    "SENS": md(["Tool"] + [v if v.startswith("up to") else f"{v}, {a} allowed" for v, a in dict.fromkeys((r["variant"], r["allowed"]) for r in sens)],
               [[t] + [f"{r['recovered']}/{r['total']} = {int(r['recovered']) / int(r['total']):.3f}" + ("" if r["limit_reached"] == "1" else " (limit not reached)") for r in sens if r["tool"] == t]
                for t in sorted({r["tool"] for r in sens}, key=rank)]),
    "SENSPAIR": md(["Rule", "The Search", "hyperseti", "Only The Search", "Only hyperseti", "p, sign test", "Thresholds, both above"],
                   [[a["variant"], f"{a['recovered']}/{a['total']}", f"{b['recovered']}/{b['total']}", b["only_first_tool"], b["only_this_tool"], b["p_sign_test"], f"{a['threshold']} and {b['threshold']}"]
                    for a, b in zip([r for r in sens if r["tool"] == "the-search"], [r for r in sens if r["tool"] == "hyperseti"])]),
    "PAIRED": md(["Other tool", "Both", "Only The Search", "Only the other", "Neither", "p, sign test"],
                 [[r["other"], r["both"], r["only_tool"], r["only_other"], r["neither"], r["p_sign_test"]] for r in read("paired.csv")]),
    "QTOTALS": totals("quiet"), "ATOTALS": totals("all"),
    "Z10": binned("zscore", False), "ZM": binned("zscore", True), "D10": binned("abs_drift", False), "DM": binned("abs_drift", True),
    "B10": binned("snr_box", False), "BM": binned("snr_box", True),
    "CHIRP": md(["Tool", "Hits", "Recovered of 80", "of 8 at up to 1 Hz/s", "of 40 above 5 Hz/s", "Median S/N, up to 1 Hz/s", "Median S/N, above 5 Hz/s"],
                [[r["tool"], r["hits"], r["recovered"], r["recovered_abs_drift_le_1"], r["recovered_gt_5"], r["median_snr_le_1"], r["median_snr_gt_5"] or "n/a"]
                 for r in sorted(read("multichirp.csv"), key=lambda r: rank(r["tool"]))]),
}
if len(sys.argv) == 4:
    text = re.sub(r"^@(\w+)@$", lambda m: T[m[1]], open(sys.argv[2]).read(), flags=re.M)
    open(sys.argv[3], "w").write(text)
else:
    print("\n\n".join(f"{k}\n{v}" for k, v in T.items()))
