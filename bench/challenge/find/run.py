"""Makes new scenes, lets programs search them and scores their lists.

    python3 run.py OUT.csv ENTRY... [--scenes 20] [--odd 0] [--again FILE] [--see PATH] [--best search] [--workers 4] [--limit 200] [--no-sandbox]

ENTRY is a name in entries.py or attacks.py, or any command of yours. The folder with the scans and the path of the list are put at its end. What stands before
a "=" is its name in the results:

    python3 run.py mine.csv "mine=python3 example.py" search
    python3 run.py new.csv "the-search-new=the-search:/path/to/the-search" search
    python3 run.py entry.csv "entry=folder:entry" search            a folder with a run.sh, as the contest gets it (contest.py)

Each run draws a new secret, and OUT.csv names it when all is over. --again makes the scenes of an earlier OUT.csv once more; such a score does not count.

The entries take turns, so that none can slow down another: --workers scenes are made (0.4 GB each, in $TMPDIR), the first entry searches all of them at once,
then the next one does, and they are deleted. The answers are kept in memory only. Every entry gets a sandbox of its own for every scene (../box.py, Linux on x86-64
with bubblewrap). It can read the scans, this folder, the Python that runs this, and what --see names. It can change none of it, has no network, and nothing
it writes or starts is left when it ends. On a Mac there is --no-sandbox, and such a score does not count.

An entry that crashes, takes longer than the limit or writes a list that `score.py` refuses gets 0 for that scene, and the reason is printed and kept. The run
goes on. But if that happens to --best, the best entry so far, no score counts until a person has looked. The exit code is 2 then.

OUT.csv has a row for each hidden signal and entry: `rank` is the number of false alarms listed above it, empty if there are 10 or more or it is not listed.
After the scenes that count, --odd makes some with signals from outside the usual ranges. Their score is shown and does not count."""
import argparse, contextlib, csv, os, shlex, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import repeat
import entries as known, scene, score
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import box

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = 10                                           # false alarms to go on for
LIMIT = 200                                         # seconds for one scene
COLUMNS = "seed,scene,entry,kind,snr,drift_hz_s,width_hz,rank,seconds,problem".split(",")
# Every program here works with one thread
ENV = {"PATH": f"{os.path.dirname(sys.executable)}:/usr/bin:/bin", "HOME": "/tmp", "BENCH": known.BENCH, "PYTHONDONTWRITEBYTECODE": "1",
       **dict.fromkeys(("OMP_NUM_THREADS", "NUMBA_NUM_THREADS", "BLOOD_THREADS"), "1")}
LINKS = {p: p for p in ("/etc/alternatives",) if os.path.exists(p)}               # Ubuntu's awk and cc lead through there
# Runs an entry and prints its list: the only thing that leaves the sandbox. What the entry itself prints goes to stderr. No `exec`: on a Mac it would lose the time
ASK = f'''list=$1; shift; "$@" "$list" >&2 || exit; [ -f "$list" ] || {{ echo no list >&2; exit 1; }}; head -c {score.LARGEST + 1} "$list"; exit $?'''


def within(path, folders): return any(os.path.commonpath([path, f]) == f for f in folders)


def python(seen):
    """These folders and those that the Python that runs this needs, its own and that of the Python it was made from; and {link: file} if a link outside of
    them leads to it."""
    seen = [*seen, *sorted({f(p) for p in (sys.prefix, sys.base_prefix) for f in (os.path.abspath, os.path.realpath) if not within(f(p), ["/usr"])})]
    path = os.path.abspath(sys.executable)
    while (shown := within(path, ["/usr", *seen])) and os.path.islink(path): path = os.path.abspath(os.path.join(os.path.dirname(path), os.readlink(path)))
    return seen, {} if shown else {path: os.path.realpath(path)}


def command(entry, sandbox=True):
    """The words of its command, and what it may read besides the scans, this folder and Python: {its path there: its path here}."""
    what = entry.split("=", 1)[-1]
    if what.startswith("folder:"):                  # a folder with a run.sh, as contest.py makes it
        here = os.path.abspath(what.split(":", 1)[1])
        there = {"/entry": here, f"{HERE}/entry": here, **LINKS} if sandbox else {here: here}      # each finds itself in both places, so none can see whether it is the best
        return ["env", f"PYTHONPATH={HERE}", "sh", f"{next(iter(there))}/run.sh"], there
    if what.startswith("attack-"): return [sys.executable, f"{HERE}/attacks.py", what], {}
    if what.startswith("the-search:"): return [sys.executable, f"{HERE}/entries.py", what], {(p := os.path.abspath(what.split(":", 1)[1])): p}
    if what in known.ENTRIES: return [sys.executable, f"{HERE}/entries.py", what], {known.BENCH: known.BENCH} if os.path.exists(known.BENCH) else {}
    return shlex.split(what), {}


def ask(entry, folder, limit=LIMIT, see=()):
    """The list an entry makes of the scans in a folder, the seconds of processor time it took, and what went wrong, if anything did. `see` is what it may
    read besides; None is no sandbox."""
    words, more = command(entry, see is not None)
    if see is None:
        with tempfile.TemporaryDirectory() as tmp:
            code, text, said, clock = box.run(["env", "-i", *(f"{k}={v}" for k, v in ENV.items()), "sh", "-c", ASK, "sh", f"{tmp}/list.csv", *words, folder], limit, 1 << 30, score.LARGEST + 1)
    else:
        seen, links = python([HERE, *(p for p in more if p == more[p]), *map(os.path.abspath, see)])
        here = os.getcwd() if within(os.getcwd(), seen) else "/tmp"
        inside = box.boxed(["sh", "-c", ASK, "sh", "/tmp/list.csv", *words, "/scans"], {**{p: p for p in seen}, **more, "/scans": folder}, ENV, here, links)
        code, text, said, clock = box.run(inside, limit, 1 << 30, score.LARGEST + 1)
    if clock["ms"] >= 1000 * limit: return [], clock["cpu_s"], f"longer than {limit} s"
    if code: return [], clock["cpu_s"], f"exit code {code}: {said[-300:]}"
    try: return score.read(text), clock["cpu_s"], ""
    except score.Refused as e: return [], clock["cpu_s"], str(e)


def make(write, folder): return scene.rows(write(folder))


def search(entry, label, rows, folder, limit, see, quiet=False):
    """What an entry finds in one scene: a row for each hidden signal. It also prints the score there, unless `quiet`."""
    tones, took, problem = ask(entry, folder, limit, see)
    ranks, name = score.walk(tones, rows, KEEP), entry.split("=")[0]
    by_kind = score.shares(ranks, rows).values()
    if not quiet: print(label[1], f"{name}: {len(tones)} tones, score {sum(by_kind) / len(by_kind):.3f}, {took:.0f} s", problem and f"0 BECAUSE {problem}", flush=True)
    return [[*label, name, r["kind"], r["snr"], r["drift_hz_s"], r["width_hz"], "" if k is None else k, f"{took:.1f}", " ".join(problem.split())] for r, k in zip(rows, ranks)]


def compare(scenes, entries, workers=1, limit=LIMIT, see=(), quiet=False):
    """The rows of all entries for {label: write}, where write(folder) makes the six files and returns the hidden signals. These stay in memory. While one entry
    searches, in as many scenes at once as there are workers, no other does. The limit is one for all, or {entry: seconds}."""
    out, scenes, limits = [], list(scenes.items()), limit if isinstance(limit, dict) else dict.fromkeys(entries, limit)
    with ProcessPoolExecutor(workers) if workers > 1 else contextlib.nullcontext() as pool:      # box.run would wait for a pool of ours
        each = pool.map if pool else map
        for i in range(0, len(scenes), workers):
            labels, writes = zip(*scenes[i:i + workers])
            with tempfile.TemporaryDirectory() as tmp:
                folders = [f"{tmp}/{k}" for k in range(len(labels))]
                rows = list(each(make, writes, folders))
                turns = [list(each(search, repeat(entry), labels, rows, folders, repeat(limits[entry]), repeat(see), repeat(quiet))) for entry in entries]
            out += [row for one_scene in zip(*turns) for found in one_scene for row in found]
    return out


def save(path, rows):
    with open(path, "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])


def scenes(again, count, odd):
    """The secret, number and kinds of signal of every scene: new ones, or those of an earlier OUT.csv."""
    if again:
        with open(again, newline="") as f: old = {(r["seed"], int(r["scene"])): scene.KINDS if r["kind"] in scene.KINDS else scene.ODD for r in csv.DictReader(f)}
        return [(*k, kinds) for k, kinds in old.items()]
    secret = os.urandom(32).hex()
    return [(secret, i, scene.KINDS if i < count else scene.ODD) for i in range(count + odd)]


def summary(rows, best="search"):
    """Prints the score of each entry: of the scenes that count, and of those with odd signals. Gives the exit code: 2 if something went wrong with the best so far."""
    got = {}
    for r in rows: got.setdefault((r[2], r[3]), []).append(max(0, score.ALLOWED - r[7]) / score.ALLOWED if r[7] != "" else 0)
    for entry in dict.fromkeys(e for e, _ in got):
        for kinds, what in ((scene.KINDS, "score"), (scene.ODD, "odd signals, not counted:")):
            by_kind = {k: sum(got[entry, k]) / len(got[entry, k]) for k in kinds if (entry, k) in got}
            if by_kind: print(entry, what, f"{sum(by_kind.values()) / len(by_kind):.3f}", {k: round(v, 3) for k, v in by_kind.items()})
        lost = {(r[0], r[1]) for r in rows if r[2] == entry and r[9]}
        if lost: print(entry, f"got 0 for {len(lost)} scenes because something went wrong")
    wrong = [r for r in rows if r[2] == best and r[9]]
    if wrong: print(f"A PERSON HAS TO LOOK AT THE BEST SO FAR. No score here counts until then. {best}, scene {wrong[0][1]}: {wrong[0][9]}")
    return 2 if wrong else 0


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out"); a.add_argument("entries", nargs="+")
    a.add_argument("--scenes", type=int, default=20); a.add_argument("--odd", type=int, default=0); a.add_argument("--again", metavar="FILE")
    a.add_argument("--see", action="append", default=[], metavar="PATH", help="may be read by every entry, and may be given more than once")
    a.add_argument("--best", default="search", metavar="NAME", help="the entry that is the best so far")
    a.add_argument("--workers", type=int, default=4, help="scenes that an entry searches at once"); a.add_argument("--limit", type=float, default=LIMIT, help="seconds for one scene")
    a.add_argument("--no-sandbox", action="store_true")
    a = a.parse_args()
    if not a.no_sandbox: box.ready()
    new = {(seed, i): partial(scene.write, f"{seed}/{i}".encode(), kinds=kinds) for seed, i, kinds in scenes(a.again, a.scenes, a.odd)}
    rows = compare(new, a.entries, a.workers, a.limit, None if a.no_sandbox else a.see)
    save(a.out, rows)
    code = summary(rows, a.best)
    why = {"there was no sandbox": a.no_sandbox, "the scenes were known before": a.again, f"{a.best}, the best so far, did not search them": a.best not in {r[2] for r in rows}}
    if any(why.values()): print("These scores do not count:", ", and ".join(w for w, so in why.items() if so))
    sys.exit(code)
