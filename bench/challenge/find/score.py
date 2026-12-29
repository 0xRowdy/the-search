"""Scores a list of tones against the hidden ones.

    python3 -I score.py ANSWERS.csv LIST.csv

The score of a scene: go down the list from the highest `score`. Note the share of the hidden signals found before the first false alarm,
before the second, and so on up to ALLOWED. The mean of these shares is the score, each kind of signal counting the same."""
import csv, math, os, sys

ALLOWED = 3             # false alarms in one scene
T = 292.057776          # s, one scan
REACH = 50.0            # Hz. A tone has to be this near at the start and at the end of the first scan, plus half its width
MOST = 10_000           # rows
LARGEST = 2_000_000     # bytes: 200 for each row
FIELDS = ("freq_mhz", "drift_hz_s", "score")


class Refused(Exception): pass


def read(path):
    """freq_mhz: where the middle of the tone is when the first scan starts. drift_hz_s: how fast it moves then. Whatever is wrong with the file, this
    raises Refused and nothing else."""
    try:
        if not os.path.isfile(path): raise Refused("no list")
        if os.path.getsize(path) > LARGEST: raise Refused(f"the list is larger than {LARGEST} bytes")
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not set(FIELDS) <= set(reader.fieldnames or ()): raise Refused(f"the columns have to be {','.join(FIELDS)}")
            out = []
            for row in reader:
                if len(out) == MOST: raise Refused(f"more than {MOST} rows")
                try: v = tuple(float(row[k]) for k in FIELDS)
                except (TypeError, ValueError): raise Refused(f"row {len(out) + 1} is not three numbers") from None
                if not all(map(math.isfinite, v)): raise Refused(f"row {len(out) + 1} is not finite")
                out.append(v)
        return out
    except UnicodeDecodeError: raise Refused("the list is not UTF-8") from None
    except csv.Error as e: raise Refused(f"the list is not CSV: {e}") from None
    except OSError as e: raise Refused(f"the list cannot be read: {e.strerror}") from None


def right(row, answer):
    off = (row[0] - float(answer["freq_mhz"])) * 1e6
    reach = REACH + float(answer["width_hz"]) / 2
    return abs(off) <= reach and abs(off + (row[1] - float(answer["drift_hz_s"])) * T) <= reach


def walk(rows, answers, allowed=ALLOWED):
    """For each answer the number of false alarms ranked above it, or None if it is not found within those allowed. A second row for a signal
    that is already found changes nothing. Of rows with the same score the false ones count first."""
    near = sorted(range(len(answers)), key=lambda j: float(answers[j]["freq_mhz"]))
    hits = [[j for j in near if right(r, answers[j])] for r in rows]
    found, false = {}, 0
    for i in sorted(range(len(rows)), key=lambda i: (-rows[i][2], bool(hits[i]))):
        if not hits[i]:
            false += 1
            if false == allowed: break
        else:
            new = [j for j in hits[i] if j not in found]
            if new: found[new[0]] = false                   # one row finds one signal
    return [found.get(j) for j in range(len(answers))]


def shares(ranks, answers, allowed=ALLOWED):
    """The score of each kind of signal: the mean, over 0 to allowed - 1 false alarms, of the share found by then."""
    out = {}
    for kind in dict.fromkeys(a["kind"] for a in answers):
        mine = [r for r, a in zip(ranks, answers) if a["kind"] == kind]
        out[kind] = sum(max(0, allowed - r) for r in mine if r is not None) / allowed / len(mine)
    return out


def score(rows, answers):
    by_kind = shares(walk(rows, answers), answers)
    return sum(by_kind.values()) / len(by_kind)


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f: answers = list(csv.DictReader(f))
    rows = read(sys.argv[2])
    print(f"score {score(rows, answers):.4f}", {k: round(v, 4) for k, v in shares(walk(rows, answers), answers).items()})
