"""Read any tool's hit list into one convention: frequency at the middle of the track (MHz), drift (Hz/s), S/N."""
import csv, json, re
import numpy as np

FCH1, FOFF, NF, NT, DT = 1688.9648423530161, -2.7939677238464355e-06, 1 << 20, 16, 18.253611008

# Where each tool puts its frequency. Read from source and checked by report.py ("track position" column).
MID = {"seticore2", "bliss", "bliss-nofilter"}


def load(path, tool, t_half=(NT - 1) * DT / 2):
    """-> structured array f_mid, drift, snr, coarse. t_half: seconds from the first spectrum to mid-track."""
    rows = []
    if path.endswith(".json"):       # The Search. With one scan it lists every signal; its text rounds to 1 Hz, 0.001 Hz/s and 0.1.
        with open(path) as f:
            for d in json.load(f)["report"]["detections"]:
                rows.append([float(x) for x in re.match(r"A tone at (\S+) MHz drifting by (\S+) Hz/s, S/N ([\d.]+)", d["summary"]).groups()])
    elif path.endswith(".csv"):
        with open(path) as f:
            for r in csv.DictReader(f):
                rows.append((float(r["f_start"]), float(r["drift_rate"]), float(r["snr"])))
    else:
        with open(path) as f:
            for line in f:
                if not line.startswith("#") and line.strip():
                    c = line.split("\t")
                    rows.append((float(c[3]), float(c[1]), float(c[2])))
    a = np.array(rows, dtype=float).reshape(-1, 3)
    out = np.zeros(len(a), dtype=[("f_mid", "f8"), ("f_raw", "f8"), ("drift", "f8"), ("snr", "f8"), ("coarse", "i4"), ("chan", "f8")])
    out["f_raw"], out["drift"], out["snr"] = a[:, 0], a[:, 1], a[:, 2]
    out["f_mid"] = a[:, 0] + (0 if tool in MID else a[:, 1] * t_half / 1e6)
    k = (out["f_mid"] - FCH1) / FOFF
    out["coarse"] = np.clip(k // NF, 0, None)
    out["chan"] = k - out["coarse"] * NF
    return out
