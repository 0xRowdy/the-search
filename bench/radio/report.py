"""Completeness and false alarms from the hit lists.

    report.py thresholds <out/completeness>            lowest threshold per tool with <= 1 false alarm per quiet coarse channel
    report.py tables     <out/completeness> <tag>...   CSV of recovered/total for the runs in each tag, and the matching checks
    report.py paired     <out/completeness> tool=tag... CSV of the quiet-channel injections that only the first tool, or only another, recovered
    report.py sensitivity <out/completeness> tool=tag... the same count with other sets of quiet channels and other limits on false alarms

False alarm: a hit in the control scan (no injections) inside a quiet coarse channel (quiet.csv).
Recovered:   a hit in the injected scan within TOL_F of the injection at mid-track and TOL_D in drift, that is not also in
             the control scan (same frequency within 3 Hz, same drift within 1e-4 Hz/s, S/N within 1%).
"""
import csv, glob, math, os, sys
import numpy as np
import hits

TOL_F, TOL_D = 20 * 2.7939677238464355e-06, 0.2      # MHz (20 channels, 56 Hz), Hz/s
Z = [10, 12.5, 15, 20, 30, 50, 100, 1000]
D = [0, 0.153, 0.5, 1.0, 1.5, 2.0]
A = [0, 5, 7, 10, 15, 25, 50, 1000]


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p, q = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / q, z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / q
    return max(0, c - h), min(1, c + h)


def table(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def find(root, tag, tool, which):
    return hits.load(glob.glob(f"{root}/{tag}/{tool}.{which}.*")[0], tool)


def tools(root, tag):
    return sorted({os.path.basename(p).split(".")[0] for p in glob.glob(f"{root}/{tag}/*.inj.*")})


def in_control(h, ctl):
    """True for hits that appear unchanged in the control scan."""
    order = np.argsort(ctl["f_raw"])
    c = ctl[order]
    out = np.zeros(len(h), bool)
    lo = np.searchsorted(c["f_raw"], h["f_raw"] - 3e-6)
    hi = np.searchsorted(c["f_raw"], h["f_raw"] + 3e-6)
    for i in np.flatnonzero(hi > lo):
        w = c[lo[i]:hi[i]]
        out[i] = np.any((abs(w["drift"] - h["drift"][i]) < 1e-4) & (abs(w["snr"] / h["snr"][i] - 1) < 0.01))
    return out


def match(h, f_mid, drift, tol_f=TOL_F, tol_d=TOL_D):
    """Index of the highest-S/N hit matching each injection, or -1."""
    order = np.argsort(h["f_mid"])
    s = h[order]
    lo, hi = np.searchsorted(s["f_mid"], f_mid - tol_f), np.searchsorted(s["f_mid"], f_mid + tol_f)
    out = np.full(len(f_mid), -1)
    for i in np.flatnonzero(hi > lo):
        w = np.arange(lo[i], hi[i])[abs(s["drift"][lo[i]:hi[i]] - drift[i]) <= tol_d]
        if len(w):
            out[i] = order[w[np.argmax(s["snr"][w])]]
    return out


def quiet(root):
    q = table(f"{root}/quiet.csv")
    return q["coarse"][q["quiet"] == 1].astype(int)


def thresholds(root, tag="low"):
    q = quiet(root)
    w = csv.writer(sys.stdout)
    w.writerow(["tool", "lowest_snr_run", "false_alarms_there", "matched_snr", "false_alarms_at_matched", "false_alarms_at_10"])
    for t in tools(root, tag):
        h = find(root, tag, t, "ctl")
        s = np.sort(h["snr"][np.isin(h["coarse"], q)])[::-1]
        n = len(q)
        cut = np.floor(s[n] * 100 + 1) / 100 if len(s) > n else float("nan")     # just above the (n+1)th loudest
        if t == "the-search":
            cut = round(s[n] + 0.05, 2) if len(s) > n else float("nan")          # its report rounds S/N to 0.1
        w.writerow([t, round(h["snr"].min(), 2), len(s), cut, int((s >= cut).sum()), int((s >= 10).sum())])


def recovered(root, tag, tool, tr):
    h, c = find(root, tag, tool, "inj"), find(root, tag, tool, "ctl")
    f_mid = tr["f_start_mhz"] + tr["drift_hz_s"] * hits.NT * hits.DT / 2 / 1e6
    return match(h[~in_control(h, c)], f_mid, tr["drift_hz_s"]) >= 0


def sign_test(x, y):
    n = x + y
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def paired(root, runs):
    """Every tool saw the same injections, so two tools are compared injection by injection. p: exact two-sided sign test
    (McNemar) on those that only one of the two recovered."""
    tr, q = table(f"{root}/truth.csv"), quiet(root)
    in_q = np.isin(tr["coarse"], q)
    got = [(*r.split("="), recovered(root, r.split("=")[1], r.split("=")[0], tr)[in_q]) for r in runs]
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("tool,tag,other,other_tag,both,only_tool,only_other,neither,p_sign_test".split(","))
    first, tag, a = got[0]
    for other, other_tag, b in got[1:]:
        x, y = int((a & ~b).sum()), int((b & ~a).sum())
        w.writerow([first, tag, other, other_tag, int((a & b).sum()), x, y, int((~a & ~b).sum()), f"{sign_test(x, y):.2g}"])


# (name, coarse channels left out, false alarms allowed, share of each channel left out on either side). Chosen after the scores
# were known: they show how much the matched numbers depend on the rule, and are no better rule.
VARIANTS = [("rule set beforehand", [], 14, 0), ("up to 20 false alarms", [], 20, 0), ("up to 28 false alarms", [], 28, 0),
            ("without channel 34", [34], 13, 0), ("without channels 27 and 34", [27, 34], 12, 0), ("without the outer 5% of each channel", [], 14, 0.05)]


def sensitivity(root, runs):
    """One run per tool at a low threshold, cut afterwards at the lowest S/N that keeps to the limit. A fresh run at that threshold
    can differ by 1 or 2 injections, because tools join or drop hits near brighter ones. The last columns compare with the first tool."""
    tr, q = table(f"{root}/truth.csv"), quiet(root)
    f_mid = tr["f_start_mhz"] + tr["drift_hz_s"] * hits.NT * hits.DT / 2 / 1e6
    chan = (f_mid - hits.FCH1) / hits.FOFF % hits.NF
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("variant,tool,tag,allowed,limit_reached,threshold,false_alarms,recovered,total,fraction,only_first_tool,only_this_tool,p_sign_test".split(","))
    loaded = []
    for run in runs:
        tool, tag = run.split("=")
        h, c = find(root, tag, tool, "inj"), find(root, tag, tool, "ctl")
        loaded.append((tool, tag, h[~in_control(h, c)], c))
    for name, out, allowed, edge in VARIANTS:
        keep = [c for c in q if c not in out]
        inside = lambda coarse, ch: np.isin(coarse, keep) & (ch >= edge * hits.NF) & (ch < (1 - edge) * hits.NF)
        sel = inside(tr["coarse"], chan)
        first = None
        for tool, tag, h, c in loaded:
            s = np.sort(c["snr"][inside(c["coarse"], c["chan"])])[::-1]
            reached = len(s) > allowed
            cut = s[allowed] + 1e-6 if reached else min(h["snr"].min(), c["snr"].min())
            got = (match(h[h["snr"] >= cut], f_mid, tr["drift_hz_s"]) >= 0)[sel]
            first = got if first is None else first
            x, y = int((first & ~got).sum()), int((got & ~first).sum())
            w.writerow([name, tool, tag, allowed, int(reached), f"{cut:.2f}", int((s >= cut).sum()), int(got.sum()), int(sel.sum()), f"{got.mean():.4f}", x, y, f"{sign_test(x, y):.2g}"])


def tables(root, tags):
    tr, q = table(f"{root}/truth.csv"), quiet(root)
    f_mid = tr["f_start_mhz"] + tr["drift_hz_s"] * hits.NT * hits.DT / 2 / 1e6
    in_q = np.isin(tr["coarse"], q)
    out = csv.writer(open(f"{root}/completeness.csv", "w", newline=""))
    out.writerow("tag,tool,region,binned_by,lo,hi,recovered,total,fraction,ci95_lo,ci95_hi".split(","))
    chk = csv.writer(open(f"{root}/checks.csv", "w", newline=""))
    chk.writerow(("tag,tool,hits_injected,hits_control,false_alarms_quiet,recovered,recovered_half_tol,recovered_double_tol,"
                  "chance_matches,extra_quiet,track_position_s,track_position_err_s,reported_snr_over_snr_1ch_slow,recovered_quiet,total_quiet").split(","))
    for tag in tags:
        for t in tools(root, tag):
            h, c = find(root, tag, t, "inj"), find(root, tag, t, "ctl")
            new = h[~in_control(h, c)]
            m = match(new, f_mid, tr["drift_hz_s"])
            ok = m >= 0
            for region, sel in (("quiet", in_q), ("all", np.ones(len(ok), bool))):
                out.writerow([tag, t, region, "total", "", "", int(ok[sel].sum()), int(sel.sum()), f"{ok[sel].mean():.4f}",
                              *(f"{v:.4f}" for v in wilson(ok[sel].sum(), sel.sum()))])
                for name, x, edges in (("zscore", tr["zscore"], Z), ("abs_drift", abs(tr["drift_hz_s"]), D), ("snr_box", tr["snr_box"], A)):
                    for a, b in zip(edges, edges[1:]):
                        s = sel & (x >= a) & (x < b)
                        k, n = int(ok[s].sum()), int(s.sum())
                        out.writerow([tag, t, region, name, a, b, k, n, f"{k / n if n else float('nan'):.4f}", *(f"{v:.4f}" for v in wilson(k, n))])
            # Checks. Chance: hits of the control scan that would match an injection. Extra: new hits in quiet channels
            # that match no injection. Track position: slope of (reported frequency - true start frequency) on drift.
            chance = int((match(c, f_mid, tr["drift_hz_s"]) >= 0).sum())
            used = np.zeros(len(new), bool)
            near = np.searchsorted(np.sort(f_mid), new["f_mid"])
            fs, ds = np.sort(f_mid), tr["drift_hz_s"][np.argsort(f_mid)]
            for j in (near - 1, near):
                j = np.clip(j, 0, len(fs) - 1)
                used |= (abs(fs[j] - new["f_mid"]) <= TOL_F) & (abs(ds[j] - new["drift"]) <= TOL_D)
            extra = int((~used & np.isin(new["coarse"], q)).sum())
            slope = err = ratio = float("nan")
            if ok.sum() > 10:
                x, y = tr["drift_hz_s"][ok], (new["f_raw"][m[ok]] - tr["f_start_mhz"][ok]) * 1e6
                p, cov = np.polyfit(x, y, 1, cov=True)
                slope, err = p[0], cov[0, 0] ** 0.5
                slow = ok & (abs(tr["drift_hz_s"]) < 0.153) & (tr["snr_1ch"] > 20)
                if slow.sum():
                    ratio = np.median(new["snr"][m[slow]] / tr["snr_1ch"][slow])
            alt = [int((match(new, f_mid, tr["drift_hz_s"], TOL_F * k, TOL_D * k) >= 0).sum()) for k in (0.5, 2)]
            chk.writerow([tag, t, len(h), len(c), int(np.isin(c["coarse"], q).sum()), int(ok.sum()), *alt, chance, extra,
                          f"{slope:.1f}", f"{err:.1f}", f"{ratio:.3f}", int(ok[in_q].sum()), int(in_q.sum())])


if __name__ == "__main__":
    {"thresholds": lambda: thresholds(*sys.argv[2:]), "tables": lambda: tables(sys.argv[2], sys.argv[3:]),
     "paired": lambda: paired(sys.argv[2], sys.argv[3:]), "sensitivity": lambda: sensitivity(sys.argv[2], sys.argv[3:])}[sys.argv[1]]()
