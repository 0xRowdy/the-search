"""Makes scenes from seeds, lets programs search them and scores their lists.

    python3 run.py OUT.csv ENTRY... [--seeds 1,2] [--scenes 20] [--odd 0] [--workers 4] [--limit 900]

ENTRY is a name in entries.py or attacks.py, or any command of yours, as name=command. The folder with the scans and the path of the list are put at its end:

    python3 run.py mine.csv "mine=python3 example.py" search

Each worker takes one scene at a time: write, search, score, delete (0.4 GB, in $TMPDIR). An entry that crashes, takes longer than the limit or writes a list
that `score.py` refuses gets 0 for that scene, and the reason is printed and kept. The run goes on.

OUT.csv has a row for each hidden signal and entry: `rank` is the number of false alarms listed above it, empty if there are 10 or more or it is not listed.
After the scenes that count, --odd makes some with signals from outside the usual ranges. Their score is shown and does not count.
A real scoring run takes its seeds from os.urandom(32) after the entry is frozen, and runs the entry in a sandbox without a network."""
import argparse, csv, os, resource, shlex, signal, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import scene, score

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = 10                                           # false alarms to go on for
COLUMNS = "seed,scene,entry,kind,snr,drift_hz_s,width_hz,rank,seconds,problem".split(",")


def command(entry):
    if "=" in entry: return shlex.split(entry.split("=", 1)[1])
    return [sys.executable, f"{HERE}/{'attacks' if entry.startswith('attack-') else 'entries'}.py", entry]


def ask(entry, folder, limit):
    """The list an entry makes of the scans in a folder, the seconds of processor time it took, and what went wrong, if anything did."""
    def used(): u = resource.getrusage(resource.RUSAGE_CHILDREN); return u.ru_utime + u.ru_stime
    before, rows, problem = used(), [], ""
    with tempfile.TemporaryDirectory() as tmp, open(f"{tmp}/said", "w+b") as said:     # a file: a pipe would stay open as long as anything the entry started
        try:
            p = subprocess.Popen([*command(entry), folder, f"{tmp}/list.csv"], stdin=subprocess.DEVNULL, stdout=said, stderr=said, start_new_session=True)
            try:
                if p.wait(limit): said.seek(0); problem = f"exit code {p.returncode}: " + said.read()[-300:].decode("utf-8", "replace").strip()
                else: rows = score.read(f"{tmp}/list.csv")
            finally:
                try: os.killpg(p.pid, signal.SIGKILL)                                  # with all it started
                except ProcessLookupError: pass
                p.wait()
        except subprocess.TimeoutExpired: problem = f"longer than {limit} s"
        except (score.Refused, OSError) as e: problem = str(e)
    return rows, used() - before, problem


def search(label, write, entries, limit):
    """write(folder) makes the six files and returns the hidden signals. These are kept in memory while an entry runs."""
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        answers = write(f"{tmp}/scene")
        scene.save_answers(f"{tmp}/answers.csv", answers)
        with open(f"{tmp}/answers.csv", newline="") as f: rows = list(csv.DictReader(f))
        os.remove(f"{tmp}/answers.csv")
        for path in (*scene.names(f"{tmp}/scene"), f"{tmp}/scene"): os.chmod(path, 0o555)      # one entry must not change what the next one reads
        for entry in entries:
            tones, took, problem = ask(entry, f"{tmp}/scene", limit)
            ranks, name = score.walk(tones, rows, KEEP), entry.split("=")[0]
            out += [[*label, name, r["kind"], r["snr"], r["drift_hz_s"], r["width_hz"], "" if k is None else k, f"{took:.1f}", " ".join(problem.split())]
                    for r, k in zip(rows, ranks)]
            by_kind = score.shares(ranks, rows).values()
            print(*label, f"{name}: {len(tones)} tones, score {sum(by_kind) / len(by_kind):.3f}, {took:.0f} s", problem and f"0 BECAUSE {problem}", flush=True)
    return out


def one(seed, i, kinds, entries, limit):
    return search((seed, i), lambda folder: scene.write(f"{seed}/{i}".encode(), folder, kinds), entries, limit)


def save(path, workers, jobs):
    """Runs the jobs, each a function and its arguments, and writes their rows in order."""
    with open(path, "w", newline="") as f, ProcessPoolExecutor(workers) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        rows = []
        for job in [pool.submit(*j) for j in jobs]: rows += job.result(); w.writerows(job.result()); f.flush()
    return rows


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
    a.add_argument("--seeds", default="1"); a.add_argument("--scenes", type=int, default=20); a.add_argument("--odd", type=int, default=0)
    a.add_argument("--workers", type=int, default=4); a.add_argument("--limit", type=float, default=900, help="seconds for one scene")
    a = a.parse_args()
    summary(save(a.out, a.workers, [(one, s, i, scene.KINDS if i < a.scenes else scene.ODD, a.entries, a.limit)
                                    for s in a.seeds.split(",") for i in range(a.scenes + a.odd)]))
