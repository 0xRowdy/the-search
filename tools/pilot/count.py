"""Counts the votes of the first volunteer pilot (docs/adr/0008) from the file that Zooniverse calls "classification export".

  python3 -I tools/pilot/count.py EXPORT.csv WORKFLOW START
      how many votes are in and which pictures lack some. It says nothing about the answers, so anybody may see it during the round
  python3 -I tools/pilot/count.py EXPORT.csv WORKFLOW START KEY.json LIGHT.json OUT
      the result, when the round is over. OUT must not exist. It gets
        result.md, votes.csv, judged.json    to publish
        kept-back.json                       PRIVATE: half of the judged pictures, to test a new check on

WORKFLOW is the number of the workflow that was copied for the round, and START when the round began, in UTC, as 2027-01-15T18:00.
What came before was a trial, and what comes more than four weeks after it is too late.
A vote counts if it has an account and is the first of that person for that picture, the trial included. The first five for a picture count, and it is settled if four of
them choose the same of A, B and C. Nothing that this script writes holds a name, a number of a person or a time of a vote.
A row that is broken does not count. The script says which rows these are, and the result says how many and why. A file that is cut off stops it."""
import contextlib, csv, json, os, random, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

PICTURES, VOTES, SAME = 120, 5, 4
NAMES = [f"{i + 1:03}" for i in range(PICTURES)]
ROUND = timedelta(days=28)              # docs/adr/0008: four weeks after the start
RIGHT, SETTLED = 10, 45                 # of 15 test pictures for each choice, and of 75 open dips
ANSWERS = {"A. One dip with one bottom, the same on both sides": "A", "B. It goes up and down all the time": "B",
           "C. One dip of another shape: lopsided, or with two bottoms": "C", "I cannot tell": "?"}
# The words that Zooniverse asks for (https://help.zooniverse.org/getting-started/lab-policies/, read on 2026-12-30).
THANKS = ("This publication uses data generated via the Zooniverse.org platform, development of which is funded by generous support, including from the National Science Foundation, "
          "NASA, the Institute of Museum and Library Services, UKRI, a Global Impact Award from Google, and the Alfred P. Sloan Foundation.")


def when(text):
    """A time in UTC, as Zooniverse writes it (2027-01-15 18:00:00 UTC, or 2027-01-15T18:00:00.000Z) or as on the command line."""
    t = datetime.fromisoformat(text.strip().replace(" UTC", "+00:00").replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


class Broken(ValueError):
    """Why a row cannot be counted, in words of ours. It never repeats what somebody sent."""


# What Python says to a row that is not as it should be: a column or a field is missing, a number is none, the JSON has no end or is too deep.
UNREADABLE = (KeyError, TypeError, ValueError, AttributeError, RecursionError)


def picture_of(row):
    subject, = json.loads(row["subject_data"]).values()
    if "picture" not in subject: raise Broken("no number of a picture, so perhaps manifest.csv was not uploaded with the pictures")
    picture = str(subject["picture"]).strip().zfill(3)
    if picture not in NAMES: raise Broken("a picture that is none of the 120")
    return picture


def answer(row):
    """What a person chose. Zooniverse writes the text of the answer (lib/formatter/csv/annotation_for_csv.rb in zooniverse/panoptes)."""
    said = json.loads(row["annotations"])
    text = said[0]["value"].strip() if len(said) == 1 and isinstance(said[0]["value"], str) else None
    if text not in ANSWERS: raise Broken("an answer that is none of the four")
    return ANSWERS[text]


def seconds_of(row):
    """How long a look took, or None. A browser says that, so it can be missing or nonsense."""
    try:
        meta = json.loads(row["metadata"])
        return (when(meta["finished_at"]) - when(meta["started_at"])).total_seconds()
    except (*UNREADABLE, OverflowError): return None


def read(rows, workflow, start, tell=lambda row, why: None):
    """The votes that count, for each picture the first five in the order in which they came, why others do not count, and how long a look took.
    A broken row is left out, counted, and named to `tell`. Rows have the numbers that a spreadsheet shows: the names of the columns are row 1."""
    votes, seen, tried, left_out, seconds, looks = defaultdict(list), set(), set(), Counter(), [], []
    begin = when(start)
    def broken(n, e):
        why = str(e) if isinstance(e, Broken) else "cannot be read"
        left_out[f"broken ({why})"] += 1; tell(n, why)
    for n, row in enumerate(rows, 2):
        try: looks.append((when(row["created_at"]), int(row["classification_id"]), n, row))
        except UNREADABLE as e: broken(n, e)
    for at, _, n, row in sorted(looks, key=lambda look: look[:3]):
        person = row["user_id"]
        early = "in another workflow" if row["workflow_id"] != workflow else "before the round began" if at < begin else None
        if early:
            left_out[early] += 1
            with contextlib.suppress(*UNREADABLE): tried.add((person, picture_of(row)))
            continue
        if not person: left_out["without an account"] += 1; continue
        if at >= begin + ROUND: left_out["after the four weeks"] += 1; continue
        try: picture, said = picture_of(row), answer(row)
        except UNREADABLE as e: broken(n, e); continue
        if (person, picture) in tried: left_out["by somebody who saw that picture in the trial"] += 1; continue
        if (person, picture) in seen: left_out["again by the same person"] += 1; continue
        seen.add((person, picture))
        if len(votes[picture]) == VOTES: left_out["after the fifth for that picture"] += 1; continue
        votes[picture].append(said)
        took = seconds_of(row)
        if took is not None: seconds.append(took)
    return dict(votes), left_out, seconds, len({u for u, _ in seen})


def settled(votes):
    """The choice of at least four of the first five, or None. That most cannot tell settles nothing."""
    if len(votes) < VOTES: return None
    said, n = Counter(votes).most_common(1)[0]
    return said if n >= SAME and said != "?" else None


def progress(votes, left_out, people):
    lack = [p for p in NAMES if len(votes.get(p, [])) < VOTES]
    out = [f"{sum(map(len, votes.values()))} of {PICTURES * VOTES} votes are in, from {people} people. {PICTURES - len(lack)} of {PICTURES} pictures have {VOTES}."]
    if left_out: out.append("Not counted: " + ", ".join(f"{n} {why}" for why, n in sorted(left_out.items())) + ".")
    if lack: out.append(f"Pictures that lack votes: {', '.join(lack)}")
    return "\n".join(out)


def kind(p):
    if p["group"] == "open": return "Open dips"
    if p["answer"] == "A": return "A, SIMULATED" if p["origin"] == "SIMULATED" else "A, real eclipses"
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
    out += ["", "A settled open dip is a judged picture. It says what the light looks like, and not what the star is. No vote changes a report or a status.", "", THANKS, ""]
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
    csv.field_size_limit(10 ** 7)       # Python stops at 131,072 characters, and anybody can send more
    with open(args[0], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # What is behind the cut would be missing, and only one broken row would be named.
    if rows and None in rows[-1].values(): sys.exit("The file ends in the middle of a row, so a part of it is missing. Get it again.")
    votes, left_out, seconds, people = read(rows, args[1], args[2], lambda row, why: print(f"Row {row} is left out: {why}.", file=sys.stderr))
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
