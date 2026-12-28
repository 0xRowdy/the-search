"""timing.csv -> one row per label: median and range of wall time, CPU use, peak RSS, peak GPU memory.   timing_summary.py timing.csv"""
import csv, statistics as st, sys

rows = {}
for r in csv.DictReader(open(sys.argv[1])):
    rows.setdefault(r["label"], []).append(r)
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow("label,runs,wall_median_s,wall_min_s,wall_max_s,warmup_s,cpu_cores_mean,peak_rss_mib,gpu_peak_minus_idle_mib,min_cached_fraction,max_other_cpu_cores,disturbed_and_repeated".split(","))
for label, rs in rows.items():
    t = [r for r in rs if r["kind"] == "timed" and r["exit_code"] == "0"]
    wall = [float(r["wall_s"]) for r in t]
    warm = [r["wall_s"] for r in rs if r["kind"] == "warmup"]
    gpu = [int(r["gpu_peak_mib"]) - int(r["gpu_idle_mib"]) for r in rs if r["kind"] == "gpumem"]
    w.writerow([label, len(t), f"{st.median(wall):.2f}", f"{min(wall):.2f}", f"{max(wall):.2f}", warm[0] if warm else "",
                f"{st.median((float(r['user_s']) + float(r['sys_s'])) / float(r['wall_s']) for r in t):.1f}",
                max(int(r["max_rss_mib"]) for r in t), gpu[0] if gpu else "", min(r["cached_fraction"] for r in t),
                max(float(r["other_cpu_cores"]) for r in t), sum(r["kind"] == "disturbed" for r in rs)])
