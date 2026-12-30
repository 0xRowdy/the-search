"""Counts the votes of the first volunteer pilot (docs/adr/0008) from the file that Zooniverse calls "classification export".

  python3 -I tools/pilot/count.py EXPORT.csv WORKFLOW START
      how many votes are in and which pictures lack some. It says nothing about the answers, so anybody may see it during the round
  python3 -I tools/pilot/count.py EXPORT.csv WORKFLOW START KEY.json LIGHT.json OUT
      the result, when the round is over. OUT must not exist. It gets
        result.md, votes.csv, judged.json    to publish
        kept-back.json                       PRIVATE: half of the judged pictures, to test a new check on

WORKFLOW is the number of the workflow and START when the round began, in UTC, as 2027-01-15T18:00. What came before was a trial.
A vote counts if it has an account and is the first of that person for that picture. The first five for a picture count, and it is settled if four of
them choose the same of A, B and C. Nothing that this script writes holds a name, a number of a person or a time of a vote."""
import csv, json, os, random, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

PICTURES, VOTES, SAME = 120, 5, 4
RIGHT, SETTLED = 10, 45                 # of 15 test pictures for each choice, and of 75 open dips
ANSWERS = {"A. One dip with one bottom, the same on both sides": "A", "B. It goes up and down all the time": "B",
           "C. One dip of another shape: lopsided, or with two bottoms": "C", "I cannot tell": "?"}


def when(text):
    """A time in UTC, as Zooniverse writes it (2027-01-15 18:00:00 UTC, or 2027-01-15T18:00:00.000Z) or as on the command line."""
    t = datetime.fromisoformat(text.strip().replace(" UTC", "+00:00").replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def answer(row):
    """What a person chose. Zooniverse writes the text of the answer (lib/formatter/csv/annotation_for_csv.rb in zooniverse/panoptes)."""
    said = json.loads(row["annotations"])
    if len(said) != 1 or said[0]["value"] not in ANSWERS:
        raise ValueError(f"classification {row['classification_id']} has an answer that is not one of the four: {[s.get('value') for s in said]}")
    return ANSWERS[said[0]["value"]]


def read(rows, workflow, start):
    """The votes that count, for each picture the first five in the order in which they came, why others do not count, and how long a look took."""
    votes, seen, left_out, seconds = defaultdict(list), set(), Counter(), []
    for row in sorted(rows, key=lambda r: (when(r["created_at"]), int(r["classification_id"]))):
        if row["workflow_id"] != workflow: left_out["in another workflow"] += 1; continue
        if when(row["created_at"]) < when(start): left_out["before the round began"] += 1; continue
        if not row["user_id"]: left_out["without an account"] += 1; continue
        (subject,) = json.loads(row["subject_data"]).values()
        picture = str(subject["picture"]).zfill(3)
        if (row["user_id"], picture) in seen: left_out["again by the same person"] += 1; continue
        seen.add((row["user_id"], picture))
        said = answer(row)
        if len(votes[picture]) == VOTES: left_out["after the fifth for that picture"] += 1; continue
        votes[picture].append(said)
        meta = json.loads(row["metadata"])
        if "started_at" in meta and "finished_at" in meta: seconds.append((when(meta["finished_at"]) - when(meta["started_at"])).total_seconds())
    return dict(votes), left_out, seconds, len({u for u, _ in seen})


def settled(votes):
    """The choice of at least four of the first five, or None. That most cannot tell settles nothing."""
    if len(votes) < VOTES: return None
    said, n = Counter(votes).most_common(1)[0]
    return said if n >= SAME and said != "?" else None


def progress(votes, left_out, people):
    names = [f"{i + 1:03}" for i in range(PICTURES)]
    lack = [p for p in names if len(votes.get(p, [])) < VOTES]
    out = [f"{sum(map(len, votes.values()))} of {PICTURES * VOTES} votes are in, from {people} people. {PICTURES - len(lack)} of {PICTURES} pictures have {VOTES}."]
    if left_out: out.append("Not counted: " + ", ".join(f"{n} {why}" for why, n in sorted(left_out.items())) + ".")
    if lack: out.append(f"Pictures that lack votes: {', '.join(lack)}")
    return "\n".join(out)


def kind(p):
    if p["group"] == "open": return "Open dips"
    if p["answer"] == "A": return "A, SIMULATED" if p["simulated"] else "A, real eclipses"
    if p["answer"] == "C": return "C, two bottoms" if p["shape"] == "two_bottoms" else "C, lopsided"
    return "B, SIMULATED"


def result(votes, key, seconds, people, left_out):
    pictures = {p["picture"]: p for p in key["pictures"] if p["group"] != "explain"}
    unknown = sorted(set(votes) - set(pictures))
    if unknown: raise ValueError(f"the key does not know the pictures {unknown}")
    end = {p: settled(votes.get(p, [])) for p in pictures}
    out = ["# What people said about 120 pictures", "", progress(votes, left_out, people), ""]
    if seconds: out += [f"Half of the looks took less than {statistics.median(seconds):.0f} seconds.", ""]

    out += ["## What was shown, and what was said", "", "| Shown | Pictures | Votes A | B | C | I cannot tell | Settled as A | B | C | Not settled |", "|---|" + "---:|" * 9]
    for k in ["A, real eclipses", "A, SIMULATED", "B, SIMULATED", "C, lopsided", "C, two bottoms", "Open dips"]:
        mine = [p for p in pictures if kind(pictures[p]) == k]
        said, ended = Counter(v for p in mine for v in votes.get(p, [])), Counter(end[p] for p in mine)
        out.append(f"| {k} | {len(mine)} | " + " | ".join(str(said[v]) for v in "ABC?") + " | " + " | ".join(str(ended[v]) for v in ["A", "B", "C", None]) + " |")

    out += ["", "## Has it worked?", "", "| | Needed | Reached | |", "|---|---:|---:|---|"]
    lines = [("Pictures with five votes", PICTURES, sum(len(votes.get(p, [])) >= VOTES for p in pictures))]
    for c in "ABC": lines.append((f"Test pictures of {c} that are settled, and rightly", RIGHT, sum(end[p] == c for p in pictures if pictures[p]["answer"] == c)))
    lines.append(("Open dips that are settled", SETTLED, sum(end[p] is not None for p in pictures if pictures[p]["group"] == "open")))
    out += [f"| {what} | {need} | {got} | {'yes' if got >= need else '**no**'} |" for what, need, got in lines]
    out += ["", "A settled open dip is a judged picture. It says what the light looks like, and not what the star is. No vote changes a report or a status.", ""]
    return "\n".join(out), end, pictures


def halves(end, pictures, seed):
    """The judged pictures in two halves, each choice by itself, so that a rare one is in both. Of an odd number the public half has one more."""
    public, back, rng = [], [], random.Random(seed)
    for c in "ABC":
        mine = sorted(p for p in pictures if pictures[p]["group"] == "open" and end[p] == c)
        rng.shuffle(mine)
        public += mine[::2]; back += mine[1::2]
    return sorted(public), sorted(back)


def load(path):
    with open(path, encoding="utf-8") as f: return json.load(f)


def main(args):
    if len(args) not in (3, 6): sys.exit(__doc__)
    with open(args[0], newline="", encoding="utf-8") as f: votes, left_out, seconds, people = read(csv.DictReader(f), args[1], args[2])
    if len(args) == 3: return print(progress(votes, left_out, people))
    key, light = load(args[3]), load(args[4])
    text, end, pictures = result(votes, key, seconds, people, left_out)
    public, back = halves(end, pictures, key["salt"])
    os.makedirs(args[5])
    def write(name, what):
        with open(os.path.join(args[5], name), "w", newline="") as f: f.write(what)
    write("result.md", text)
    # Sorted, so that nobody can tell who voted first.
    write("votes.csv", "picture,votes,settled\n" + "".join(f"{p},{'kept back,' if p in back else ''.join(sorted(votes.get(p, []))) + ',' + (end[p] or 'no')}\n" for p in sorted(pictures)))
    for name, some in (("judged.json", public), ("kept-back.json", back)):
        write(name, json.dumps([{"picture": p, "star": pictures[p]["what"], "votes": "".join(sorted(votes[p])), "settled": end[p], "light": light[p]} for p in some], indent=1))
    print(text)


if __name__ == "__main__": main(sys.argv[1:])
