"""Counts the complete sets of six scans in Breakthrough Listen's open archive. For "What is counted, and what is not" in docs/research/20-volunteer-pilot.md.

    python3 -I count_radio_sets.py ANSWERS

Asks the archive's index for all HDF5 files of Green Bank, one question at a time, and keeps the answers in the folder ANSWERS: 28 questions, about 5 MB to load and 45 MB on disk. What is there
already is not asked again. An answer holds 10,000 files at most and not in order of time, so a stretch of time with a full answer is halved. Prints for each band how many sets hold
the whole band in one file, and how many observations are in pieces, one file for each computer of the recorder."""
import collections, json, os, re, subprocess, sys

ASK = "http://seti.berkeley.edu/opendata/api/query-files?target=&telescopes=GBT&file-types=HDF5&pos-ra=0&pos-dec=0&pos-rad=360&time-start=%s&time-end=%s"
FULL, GAP = 10000, 1800  # rows in an answer; seconds from the start of one scan to that of the next
DAYS = [57000, *range(57400, 60001, 100), 62000]  # MJD. There is nothing before 57404 and nothing after 59903

def files(folder, start, end):
    path = f"{folder}/GBT-{start}-{end}.json"
    if not os.path.exists(path):
        subprocess.run(["curl", "-q", "-sS", "--fail", "--compressed", "--max-time", "300", "-o", path + ".part", ASK % (start, end)], check=True)
        os.rename(path + ".part", path)
    rows = json.load(open(path)).get("data", [])
    if len(rows) < FULL: return rows
    middle = round((start + end) / 2, 3)
    return files(folder, start, middle) + files(folder, middle, end)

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
for row in [f for start, end in zip(DAYS, DAYS[1:]) for f in files(sys.argv[1], start, end)]:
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
