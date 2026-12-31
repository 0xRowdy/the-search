"""A rule that is only a draft: a match counts if the tone could be the line times one factor in every scan. No code of the program."""
import json, math, sys
import numpy as np
KEYS = ["chan", "steps", "low", "high", "wide", "snr"]
FOUND = 8.0   # what the search needs in one scan, so what a line had at most where it was not found
CHI99 = [0, 6.63, 9.21, 11.34, 13.28, 15.09, 16.81, 18.48, 20.09]
def lists(text):
    a = np.array([x.split(",") for x in text.split()], dtype=float).reshape(-1, 6); a = a[np.argsort(a[:, 0], kind="stable")]; return dict(zip(KEYS, a.T))
def med(a, b, c): return np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), c))
def pick(s, m): return {k: v[m] for k, v in s.items()}
def seek(s, g, by, far):
    """S/N of the signal of s closest to each of g moved by `by`; NaN if there is none within `far`."""
    lo = np.searchsorted(s["chan"], g["low"] + by - far, "left"); hi = np.searchsorted(s["chan"], g["high"] + by + far, "right")
    out = np.full(len(lo), np.nan); best = np.full(len(lo), np.inf); live = np.flatnonzero(hi > lo); at = lo[live].copy()
    while len(live):
        d = abs(med(s["chan"][at] - g["chan"][live], s["low"][at] - g["low"][live], s["high"][at] - g["high"][live]) - by[live])
        ok = (d <= far[live]) & (d < best[live]); best[live[ok]] = d[ok]; out[live[ok]] = s["snr"][at[ok]]
        at += 1; more = at < hi[live]; live, at = live[more], at[more]
    return out
def path_of(o, on, starts, t):
    when = [s for s, x in zip(starts, on) if x]; p = []; seen = 0
    for i, x in enumerate(on):
        if x: p.append((o["chan"][seen], o["steps"][seen])); seen += 1; continue
        b = min(seen, len(when) - 1); a = max(seen - 1, 0); rate = o["steps"][a] / t if a == b else (o["chan"][b] - o["chan"][a]) / (when[b] - when[a])
        p.append((o["chan"][a] + rate * (starts[i] - when[a]), rate * t))
    return p
def matches(own, heard, on, path, freq, turns=None):
    """One row for each signal elsewhere that fits: its channel, and the S/N of what fits in each scan (NaN: nothing). As the program counts them.
    `turns`: how many steps over the time in which drifts are counted make one step in each scan, if they are not equally long."""
    wide = own["wide"][0]; others = []; seen = 0
    for i, s in enumerate(heard):
        if on[i]: s = pick(s, (s["high"] < own["low"][seen]) | (s["low"] > own["high"][seen])); seen += 1
        others.append(s)
    rows = []; places = []
    for i, s in enumerate(others):
        if on[i]: continue
        same = freq(s["chan"]) / freq(own["chan"][0]); turn = (1 + wide + s["high"] - s["low"] + s["wide"]) * (turns[i] if turns else 1)
        for r in (np.ones(len(same)), same, -np.ones(len(same)), -same):
            m = np.flatnonzero(abs(s["steps"] - r * path[i][1]) <= turn)
            if not len(m): continue
            g = pick(s, m); far = 2 + wide + g["wide"] + np.minimum((g["high"] - g["low"]) // 8, 8); z = np.ones(len(m)); a = np.full((len(m), len(on)), np.nan); a[:, i] = g["snr"]
            for j in range(len(on)):
                if j != i: a[:, j] = seek(others[j], g, r[m] * (path[j][0] - path[i][0]), far); z += ~np.isnan(seek(others[j], g, np.zeros(len(m)), far))
            n = (~np.isnan(a)).sum(1); ok = (n >= 3) & (n > z); rows.append(a[ok]); places.append(g["chan"][ok])
    return (np.concatenate(places), np.concatenate(rows)) if rows else (np.zeros(0), np.zeros((0, len(on))))
def could_be(tone_on, limit_off, on, a, sigma, power=1, tone_there=None):
    """For each row of `a` whether the tone could be that line, to the given power, times one factor. `limit_off`: the most the tone had elsewhere.
    `tone_there`: the scans in which the tone was heard, if not just those of the star. This is for pairs of real lines."""
    on = np.array(on); t = np.zeros(len(on)); t[on] = tone_on; t[~on] = limit_off; there = ~np.isnan(a); tt = on if tone_there is None else np.array(tone_there); A = np.where(there, a, FOUND)
    x = np.log(t) - power * np.log(A); s2 = sigma ** 2 + power ** 2 / A ** 2 + np.where(tt, 1 / t ** 2, 0)
    # +1: at least this much (the line was not heard, so it was fainter), -1: at most (the tone was not heard), 0: as measured. Neither heard: says nothing.
    kind = np.where(tt & there, 0, np.where(tt, 1, np.where(there, -1, 9)))
    # The sum of squares has one valley only, so of the 241 factors tried only those on the way down to it have to be worked out.
    grid = np.linspace(-6, 6, 241); up, down = kind != -1, kind != 1; says = kind != 9
    def squares(i): d = x - grid[i][:, None]; return np.where(says & np.where(d > 0, up, down), d * d / s2, 0).sum(1)
    lo, hi = np.zeros(len(a), int), np.full(len(a), 240)
    while (lo < hi).any(): m = (lo + hi) // 2; right = squares(np.minimum(m + 1, 240)) < squares(m); lo, hi = np.where(right & (lo < hi), m + 1, lo), np.where(right, hi, np.minimum(m, hi))
    Q = squares(lo)
    k = (kind != 9).sum(1); return Q <= np.array(CHI99)[np.clip(k - 1, 1, 8)]
def load(name):
    j = json.load(open(name)); D = [c["signals"][5:] for c in j["ceilings"] if c["signals"].startswith("DIAG ")]; b = D[0].split(" "); f0, foff, tsamp = map(float, b[1:4])
    starts = [float(x) for x in b[4].split(",")]; rows = [int(x) for x in b[5].split(",")]; heard = [lists(d.split(" ", 2)[2]) for d in D if d.startswith("heard ")]; tones = []; listed = []
    def own(sig): return dict(zip(KEYS, np.array([x.split(",") for x in sig.split()], dtype=float).T))
    def off(text): o, w = text.split(" WOULD "); return [tuple(map(float, x.split(","))) for x in o.split()], [float(x) for x in w.split()]
    for d in D:
        if d.startswith("tone "):
            level, kind, mhz, added, snr, sig, checks, words = d[5:].split(";", 7); words, o = words.rsplit(" OFF ", 1); o, w = off(o)
            tones.append(dict(level=float(level), kind=int(kind), mhz=float(mhz), added=added == "1", snr=float(snr), on=own(sig), checks=dict(x.split("=", 1) for x in checks.split("|")), words=words, off=o, would=w))
        if d.startswith("listed "):
            mhz, added, snr, sig, o = d[7:].split(";", 4); o, w = off(o[4:]); listed.append(dict(mhz=float(mhz), added=added == "1", snr=float(snr), on=own(sig), off=o, would=w))
    return dict(report=j, f0=f0, foff=foff, tsamp=tsamp, starts=starts, rows=rows, heard=heard, tones=tones, listed=listed, on=[i % 2 == 0 for i in range(len(rows))])
