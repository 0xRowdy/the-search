"""A small entry, to change and try:  python3 example.py FOLDER LIST.csv

search.py finds everything that is loud on the target. What is left to an entry is to say which of it is a hidden signal, and how sure it is. This one asks for
two things only. The same function in search.py asks for more."""
import csv, sys
import search

folder, out = sys.argv[1:]
found, each, start = search.candidates(folder)      # found[track] = S/N, channel, drift, width; each[track, scan, spectrum] = S/N along the track
scan = each.sum(2) / 4                              # S/N in each scan: 0, 2 and 4 on the target, 1, 3 and 5 beside it
good = (scan[:, 1::2].max(1) < 3) & (scan[:, ::2].min(1) > 1)
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("freq_mhz", "drift_hz_s", "score"))
    w.writerows(search.rows(found[good], search.header(f"{folder}/1.on.fil")[1]))
