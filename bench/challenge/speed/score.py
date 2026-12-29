"""Scores a program: its time divided by the release's on fresh made-up scans, if every report is the same. Writes score.json.

    score.py --candidate PROGRAM --reference PROGRAM [--best PROGRAM] [--out score.json] [--scans 12] [--threads 4] [--seeds HEX,HEX,...]

For each scan: draw a seed, make a scan from it (make_scans.py), time the candidate and then the reference, and compare the reports.
The reference runs last, so until the candidate has ended its answer does not exist anywhere. Then the candidate searches the scan AGAIN,
without a clock, so that one that is wrong now and then is found. At the end both search a whole cadence. Its report has to be the
same too, but only that of a scan alone lists every signal and shows what the weakest simulated tones do.

The score is the candidate's wall time / the reference's, the geometric mean over the scans without the highest and the lowest:
1 is as fast as the release, 0.5 is twice as fast.
With --best, the best program so far searches the same scans. Then there is a score only if the candidate takes less than BETTER of
its time. If anything is wrong with the candidate, there is no score, `wrong` in score.json says why, and the exit code is 1.
If the best is wrong, `best_wrong` says why. That is not the candidate's fault: its score is against the release alone, the exit code is 2,
and a person has to look before anything counts. `verdict` says in words which of the three it is.
"""
import argparse, ctypes, json, os, re, resource, shutil, signal, statistics, subprocess, sys, tempfile, threading, time

import make_scans

LIMIT = 900                              # seconds that one run may take
BIGGEST = 1 << 26                        # bytes that a program may print: ten times what a scan alone gives
MEMORY, SLOWER = 1.5, 1.1                # how much more memory a program may take than the release, and how much longer for a cadence
BETTER = 0.95                            # of the best's time, for a new best. NUMBERS.md says how that was measured
AGAIN = 2                                # more searches of each scan by the candidate, with one thread more each time: its report may not depend on that
# How far the band of each scan is turned (make_scans.py), in an order that follows from the seeds. How much faster a program is depends on it,
# so every scoring has the same ones, and no single one decides, as the lowest ratio is left out.
TURNS = 0, 1, 1, 2, 3, 4, 5, 5, 6, 6, 7, 7
# The day, in UTC, and the version of the program. Everything before and after it has to be the same. No text in a report can look like
# this, as a quote in a text has a backslash before it.
MADE = re.compile(rb',"made":\{"on":"\d{4}-\d\d-\d\d","version":"[^"\\]{1,40}"\}')


def answer(report):
    """A report without the day it was made and the version that made it."""
    rest, n = MADE.subn(b',"made":{}', report)
    if n != 1:
        raise ValueError(f"no report: {len(report)} bytes, `made` is in it {n} times, {report[:300]!r}")
    return rest


def difference(got, want):
    """None if two reports are the same, or else where they first differ."""
    try:
        got = answer(got)
    except ValueError as e:
        return str(e)
    want = answer(want)
    if got == want:
        return None
    at = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
    return f"byte {at} of {len(want)}: {got[max(at - 40, 0):at + 40]!r} and not {want[max(at - 40, 0):at + 40]!r}"


def boxed(program, scans, threads, sandbox):
    """The command. In the sandbox a program sees itself, the scans and the system's libraries. It has no network, nothing it may write
    to outlives it, and when it ends, everything it started is stopped."""
    search = ["radio", *(f"/scans/{os.path.basename(s)}" if sandbox else s for s in scans), "--json", "--simulated"]
    if not sandbox:
        return ["env", "-i", f"BLOOD_THREADS={threads}", program, *search]
    libs = [x for d in ("/usr", "/lib", "/lib64") if os.path.exists(d) for x in ("--ro-bind", d, d)]
    return ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "BLOOD_THREADS", str(threads), *libs,
            "--proc", "/proc", "--dev", "/dev", "--size", str(1 << 30), "--tmpfs", "/tmp", "--ro-bind", os.path.dirname(scans[0]), "/scans",
            "--ro-bind", program, "/program", "--chdir", "/tmp", "/program", *search]


def busy():
    """CPU seconds the whole machine has used since it started. None where that cannot be read (macOS)."""
    if not os.path.exists("/proc/stat"):
        return None
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:8]]
    return (sum(v[:3]) + v[5] + v[6]) / os.sysconf("SC_CLK_TCK")


def run(program, scans, threads, sandbox):
    """Runs a program once. Gives its report and what the clock says, from before its start until it and all it started are gone."""
    if sys.platform == "linux":              # bubblewrap ends without waiting for the sandbox it made. Then that is ours to wait for, and to count
        ctypes.CDLL(None).prctl(36, 1)       # PR_SET_CHILD_SUBREAPER
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        before, start = busy(), time.monotonic()
        p = subprocess.Popen(boxed(program, scans, threads, sandbox), stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True,
                             preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (BIGGEST, BIGGEST)))
        clock = threading.Timer(LIMIT, os.killpg, (p.pid, signal.SIGKILL))
        clock.start()
        cpu, peak = 0.0, 0
        while True:
            try:
                pid, status, used = os.wait3(0)
            except ChildProcessError:
                break
            cpu, peak = cpu + used.ru_utime + used.ru_stime, max(peak, used.ru_maxrss)
            if pid == p.pid:
                p.returncode = os.waitstatus_to_exitcode(status)
        wall = time.monotonic() - start
        clock.cancel()
        out.seek(0); err.seek(0)
        report, said = out.read(), err.read(2000).decode(errors="replace").strip()
    if p.returncode:
        raise RuntimeError(f"exit {p.returncode} after {wall:.1f} s: {said[-500:]}")
    others = None if before is None else round(max(0.0, busy() - before - cpu) / wall, 2)
    return report, {"ms": round(1000 * wall), "cpu_s": round(cpu, 1), "peak_mib": peak // (1024 if sys.platform == "linux" else 1 << 20), "others_cores": others}


def together(ratios):
    """The geometric mean of some ratios, without the highest and the lowest if there are more than four: one disturbed run is no luck."""
    return round(statistics.geometric_mean(sorted(ratios)[1:-1] if len(ratios) > 4 else ratios), 4)


def score(candidate, reference, seeds, threads, sandbox, best=None, folder=None, say=print):
    """Scores a program on one scan from each seed but the last, and on the cadence of the last. Gives what score.json holds."""
    runs, wrong, best_wrong = [], [], []

    def compare(what, seed, which, turn, programs):
        scans = make_scans.make(seed, os.path.join(work, str(len(runs))), threads, which, turn)
        faults = {name: [] for name in programs}

        def search(name, threads):
            """A program's report and clocks, or None if it fails."""
            try:
                return run(programs[name], scans, threads, sandbox)
            except RuntimeError as e:
                if name == "reference":
                    raise
                faults[name].append(str(e))

        def check(name, got):
            why = got and difference(got[0], done["reference"][0])
            if why:
                faults[name].append(why)

        done = {name: search(name, threads) for name in programs}
        for name in programs:
            check(name, done[name])
        for more in range(1, AGAIN + 1):
            if len(scans) == 1 and not faults["candidate"]:
                check("candidate", search("candidate", threads + more))
        shutil.rmtree(os.path.dirname(scans[0]))
        clocks = {name: got[1] for name, got in done.items() if got}
        c, r = clocks.get("candidate"), clocks["reference"]
        if c and c["peak_mib"] > MEMORY * r["peak_mib"] + 20:
            faults["candidate"].append(f"it takes {c['peak_mib']} MiB of memory, more than {MEMORY} times the release's {r['peak_mib']}")
        if c and len(scans) > 1 and c["ms"] > SLOWER * r["ms"] + 500:
            faults["candidate"].append(f"a cadence takes {c['ms']} ms, more than {SLOWER} times the release's {r['ms']}")
        wrong.extend(f"{what}: {f}" for f in faults["candidate"])
        best_wrong.extend(f"{what}: {f}" for f in faults.get("best", []))
        said = [f"{name}: {f}" for name in programs for f in faults[name]]
        say(f"{what}:", *said or ["the same report"], *(f"{name} {clock['ms']} ms" for name, clock in clocks.items()), sep="  ", flush=True)
        return {"seed": seed.hex(), "turn": turn, **clocks}

    order = make_scans.stream(b"".join(seeds), "turns").permutation(len(seeds) - 1)
    with tempfile.TemporaryDirectory(dir=folder) as work:
        for i, seed in enumerate(seeds[:-1]):
            three = {"candidate": candidate, **({"best": best} if best and not best_wrong else {}), "reference": reference}
            runs.append(compare(f"scan {i + 1} of {len(seeds) - 1}", seed, [seed[0] % make_scans.SCANS], TURNS[order[i] % len(TURNS)], three))
        cadence = compare("a cadence", seeds[-1], range(make_scans.SCANS), None, {"candidate": candidate, "reference": reference})
    share = lambda a, b: together([r[a]["ms"] / r[b]["ms"] for r in runs])
    to_best = share("candidate", "best") if best and not wrong and not best_wrong else None
    if to_best and to_best >= BETTER:
        wrong.append(f"no new best: it takes {to_best} of the time of the best so far on the same scans, and less than {BETTER} is needed")
    verdict = f"NO SCORE. {wrong[0]}" if wrong else "a score"
    if best_wrong:
        verdict = f"A PERSON HAS TO LOOK AT THE BEST SO FAR, it is wrong. {best_wrong[0]}. The candidate " + (
            f"is wrong too. {wrong[0]}" if wrong else "is not. Its score is against the release alone, and does not count before the best is taken back")
    return {
        "verdict": verdict, "score": None if wrong else share("candidate", "reference"), "unit": "wall time / the release's on the same scans, lower is better",
        "valid": not wrong and not best_wrong, "wrong": wrong, "best_wrong": best_wrong, "time_to_best": to_best, "release": release(), "threads": threads,
        "sandbox": sandbox, "machine": machine(), "runs": runs, "cadence": cadence,
    }


def release():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "release")) as f:
        return f.read().split()[0]


def machine():
    """What it ran on, without the machine's name."""
    try:
        with open("/proc/cpuinfo") as f:
            cpu = next(l.split(":")[1].strip() for l in f if l.startswith("model name"))
    except (OSError, StopIteration):
        cpu = os.uname().machine
    return {"cpu": cpu, "cores": os.cpu_count(), "system": f"{os.uname().sysname} {os.uname().release}"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--candidate", required=True, type=os.path.abspath)
    p.add_argument("--reference", required=True, type=os.path.abspath)
    p.add_argument("--best", type=os.path.abspath, help="the best program so far, which the candidate has to beat on the same scans")
    p.add_argument("--out", default="score.json")
    p.add_argument("--scans", type=int, default=12)
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--seeds", help="repeat a scoring with the seeds in its score.json. A score that counts draws its own")
    p.add_argument("--folder", help="where to put the scans, 0.9 GB at most. In memory (/dev/shm) if there is such a place, so that no disk is timed")
    p.add_argument("--no-sandbox", action="store_true", help="for a Mac, or to try something. Such a score does not count")
    a = p.parse_args()
    seeds = [bytes.fromhex(s) for s in a.seeds.split(",")] if a.seeds else [os.urandom(32) for _ in range(a.scans + 1)]
    folder = a.folder or ("/dev/shm" if os.path.isdir("/dev/shm") else None)
    start = time.monotonic()
    result = score(a.candidate, a.reference, seeds, a.threads, not a.no_sandbox, a.best, folder)
    result["took_s"] = round(time.monotonic() - start)
    with open(a.out, "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: v for k, v in result.items() if k != "runs"}, indent=1))
    print(result["verdict"])
    return 1 if result["wrong"] else 2 if result["best_wrong"] else 0


if __name__ == "__main__":
    sys.exit(main())
