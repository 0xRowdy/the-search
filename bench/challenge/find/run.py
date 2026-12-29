"""Makes new scenes, lets programs search them and scores their lists.

    python3 run.py OUT.csv ENTRY... [--scenes 20] [--odd 0] [--again FILE] [--see PATH] [--workers 4] [--limit 900] [--no-sandbox]

ENTRY is a name in entries.py or attacks.py, or any command of yours. The folder with the scans and the path of the list are put at its end. What stands before
a "=" is its name in the results:

    python3 run.py mine.csv "mine=python3 example.py" search
    python3 run.py new.csv "the-search-new=the-search:/path/to/the-search" search

Each run draws a new secret, and OUT.csv names it when all is over. --again makes the scenes of an earlier OUT.csv once more; such a score does not count.

Each worker takes one scene at a time: write, search, score, delete (0.4 GB, in $TMPDIR). The answers are kept in memory only. Every entry gets a sandbox of
its own for every scene (../box.py, Linux with bubblewrap). It can read the scans, this folder, the Python that runs this, and what --see names. It can change
none of it, has no network, and nothing it writes or starts is left when it ends. On a Mac there is --no-sandbox, and such a score does not count.

An entry that crashes, takes longer than the limit or writes a list that `score.py` refuses gets 0 for that scene, and the reason is printed and kept. The run
goes on.

OUT.csv has a row for each hidden signal and entry: `rank` is the number of false alarms listed above it, empty if there are 10 or more or it is not listed.
After the scenes that count, --odd makes some with signals from outside the usual ranges. Their score is shown and does not count."""
import argparse, csv, os, shlex, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import entries as known, scene, score
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import box

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = 10                                           # false alarms to go on for
COLUMNS = "seed,scene,entry,kind,snr,drift_hz_s,width_hz,rank,seconds,problem".split(",")
# Every program here works with one thread
ENV = {"PATH": f"{os.path.dirname(sys.executable)}:/usr/bin:/bin", "HOME": "/tmp", "BENCH": known.BENCH, "PYTHONDONTWRITEBYTECODE": "1",
       **dict.fromkeys(("OMP_NUM_THREADS", "NUMBA_NUM_THREADS", "BLOOD_THREADS"), "1")}
# Runs an entry and prints its list: the only thing that leaves the sandbox. What the entry itself prints goes to stderr.
ASK = f'''list=$1; shift; "$@" "$list" >&2 || exit; [ -f "$list" ] || {{ echo no list >&2; exit 1; }}; exec head -c {score.LARGEST + 1} "$list"'''


def python():
    """The folders of the Python that runs this: its own, that of the Python it was made from, and those that links lead through."""
    path, found = sys.executable, [sys.prefix, sys.base_prefix]
    while os.path.islink(path):
        path = os.path.join(os.path.dirname(path), os.readlink(path))
        found.append(os.path.dirname(os.path.dirname(path)))
    return [os.path.abspath(p) for p in found if not os.path.abspath(p).startswith("/usr")]


def command(entry):
    """The words of its command, and what it may read besides the scans, this folder and Python."""
    what = entry.split("=", 1)[-1]
    if what.startswith("attack-"): return [sys.executable, f"{HERE}/attacks.py", what], []
    if what.startswith("the-search:"): return [sys.executable, f"{HERE}/entries.py", what], [os.path.abspath(what.split(":", 1)[1])]
    if what in known.ENTRIES: return [sys.executable, f"{HERE}/entries.py", what], [known.BENCH] * os.path.exists(known.BENCH)
    return shlex.split(what), []


def ask(entry, folder, limit, see=()):
    """The list an entry makes of the scans in a folder, the seconds of processor time it took, and what went wrong, if anything did. `see` is what it may
    read besides; None is no sandbox."""
    words, more = command(entry)
    if see is None:
        with tempfile.TemporaryDirectory() as tmp:
            code, text, said, clock = box.run(["env", "-i", *(f"{k}={v}" for k, v in ENV.items()), "sh", "-c", ASK, "sh", f"{tmp}/list.csv", *words, folder], limit, 1 << 30)
    else:
        seen = [HERE, *python(), *more, *map(os.path.abspath, see)]
        here = os.getcwd() if any(os.path.commonpath([os.getcwd(), p]) == p for p in seen) else "/tmp"
        inside = box.boxed(["sh", "-c", ASK, "sh", "/tmp/list.csv", *words, "/scans"], {**{p: p for p in seen}, "/scans": folder}, ENV, here)
        code, text, said, clock = box.run(inside, limit, 1 << 30)
    if clock["ms"] >= 1000 * limit: return [], clock["cpu_s"], f"longer than {limit} s"
    if code: return [], clock["cpu_s"], f"exit code {code}: {said[-300:]}"
    try: return score.read(text), clock["cpu_s"], ""
    except score.Refused as e: return [], clock["cpu_s"], str(e)


def search(label, write, entries, limit, see=()):
    """write(folder) makes the six files and returns the hidden signals. These stay in memory."""
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        rows = scene.rows(write(f"{tmp}/scene"))
        for entry in entries:
            tones, took, problem = ask(entry, f"{tmp}/scene", limit, see)
            ranks, name = score.walk(tones, rows, KEEP), entry.split("=")[0]
            out += [[*label, name, r["kind"], r["snr"], r["drift_hz_s"], r["width_hz"], "" if k is None else k, f"{took:.1f}", " ".join(problem.split())]
                    for r, k in zip(rows, ranks)]
            by_kind = score.shares(ranks, rows).values()
            print(label[1], f"{name}: {len(tones)} tones, score {sum(by_kind) / len(by_kind):.3f}, {took:.0f} s", problem and f"0 BECAUSE {problem}", flush=True)
    return out


def one(seed, i, kinds, entries, limit, see):
    return search((seed, i), lambda folder: scene.write(f"{seed}/{i}".encode(), folder, kinds), entries, limit, see)


def save(path, workers, jobs):
    """Runs the jobs, each a function and its arguments, and writes their rows in order when all are done."""
    with ProcessPoolExecutor(workers) as pool: rows = [row for job in [pool.submit(*j) for j in jobs] for row in job.result()]
    with open(path, "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])
    return rows


def scenes(again, count, odd):
    """The secret, number and kinds of signal of every scene: new ones, or those of an earlier OUT.csv."""
    if again:
        with open(again, newline="") as f: old = {(r["seed"], int(r["scene"])): scene.KINDS if r["kind"] in scene.KINDS else scene.ODD for r in csv.DictReader(f)}
        return [(*k, kinds) for k, kinds in old.items()]
    secret = os.urandom(32).hex()
    return [(secret, i, scene.KINDS if i < count else scene.ODD) for i in range(count + odd)]


def summary(rows):
    """The score of each entry: of the scenes that count, and of those with odd signals."""
    got = {}
    for r in rows: got.setdefault((r[2], r[3]), []).append(max(0, score.ALLOWED - r[7]) / score.ALLOWED if r[7] != "" else 0)
    for entry in dict.fromkeys(e for e, _ in got):
        for kinds, what in ((scene.KINDS, "score"), (scene.ODD, "odd signals, not counted:")):
            by_kind = {k: sum(got[entry, k]) / len(got[entry, k]) for k in kinds if (entry, k) in got}
            if by_kind: print(entry, what, f"{sum(by_kind.values()) / len(by_kind):.3f}", {k: round(v, 3) for k, v in by_kind.items()})
        lost = {(r[0], r[1]) for r in rows if r[2] == entry and r[9]}
        if lost: print(entry, f"got 0 for {len(lost)} scenes because something went wrong")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out"); a.add_argument("entries", nargs="+")
    a.add_argument("--scenes", type=int, default=20); a.add_argument("--odd", type=int, default=0); a.add_argument("--again", metavar="FILE")
    a.add_argument("--see", action="append", default=[], metavar="PATH", help="may be read by every entry, and may be given more than once")
    a.add_argument("--workers", type=int, default=4); a.add_argument("--limit", type=float, default=900, help="seconds for one scene")
    a.add_argument("--no-sandbox", action="store_true")
    a = a.parse_args()
    if not a.no_sandbox and not shutil.which("bwrap"): sys.exit("There is no bubblewrap here, so no sandbox. To try something without one: --no-sandbox")
    see = None if a.no_sandbox else a.see
    summary(save(a.out, a.workers, [(one, *s, a.entries, a.limit, see) for s in scenes(a.again, a.scenes, a.odd)]))
    if a.no_sandbox or a.again: print("This score does not count:", "there was no sandbox" if a.no_sandbox else "the scenes were known before")
