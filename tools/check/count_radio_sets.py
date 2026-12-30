"""Counts the complete sets of six scans in Breakthrough Listen's open archive. For "What is counted, and what is not" in docs/research/20-volunteer-pilot.md.

    python3 -I count_radio_sets.py ANSWERS

Reads the answers of the archive's index from the folder ANSWERS, and asks nobody for anything. How we got ours, and why nobody should repeat that without asking Breakthrough
Listen first, is in the note under "How to get these numbers again". Each answer is a JSON file with the files under "data": the address, the size and the middle of the band of each.
Prints for each band how many sets hold the whole band in one file, and how many observations are in pieces, one file for each computer of the recorder."""
import collections, glob, json, re, sys

FULL, GAP = 10000, 1800  # files in an answer at most; seconds from the start of one scan to that of the next

def files(folder):
    paths = sorted(glob.glob(folder + "/*.json"))
    if not paths: sys.exit("no answers in " + folder)
    for path in paths:
        rows = json.load(open(path))["data"]
        if len(rows) >= FULL: sys.exit(path + " is full, so files are missing from it")
        yield from rows

def band(mhz): return "L" if mhz < 2000 else "S" if mhz < 3000 else "C" if mhz < 8000 else "X" if mhz < 12500 else "other"

def complete(scans):
    """Six in a row by time: the same target at 1, 3 and 5, and another one at 2, 4 and 6. An empty place beside a star is called ..._OFF and is no target: without
    this, a star whose first scan is missing would count, and use up the first scan of the next star."""
    scans, found, i = sorted(scans), [], 0
    while i + 5 < len(scans):
        six = scans[i:i + 6]
        names = [s[1] for s in six]
        good = names[0] == names[2] == names[4] and names[0] not in names[1::2] and not names[0].upper().endswith("OFF")
        good = good and all(b[0] - a[0] < GAP for a, b in zip(six, six[1:]))
        if good: found.append(six)
        i += 6 if good else 1
    return found

scans = collections.defaultdict(dict)
for row in files(sys.argv[1]):
    name = re.match(r"(.*?)_?guppi_(\d+)_(\d+)_(.+?)_(\d{4})[._].*0000\.h5$", row["url"].rsplit("/", 1)[1])
    if not name: continue
    computer = "" if name[1].startswith("spliced") else name[1]
    group, scan = (band(row["center_freq"]), int(name[2]), computer), (int(name[3]), name[4], int(name[5]))
    scans[group][scan] = max(row["size"], scans[group].get(scan, 0))  # a file that is listed twice counts once
whole, pieces, size = collections.Counter(), collections.defaultdict(set), collections.Counter()
for (where, day, computer), found in scans.items():
    for six in complete([(*scan, bytes) for scan, bytes in found.items()]):
        size[where, bool(computer)] += sum(s[3] for s in six)
        if computer: pieces[where].add((day, six[0][0], six[0][1]))
        else: whole[where] += 1
for where in "LSCX":
    print(f"{where}: {whole[where]} sets with the whole band, {size[where, False] / 1e12:.1f} TB; {len(pieces[where])} observations in pieces, {size[where, True] / 1e12:.1f} TB")
