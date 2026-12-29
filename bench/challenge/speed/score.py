"""Times a program on fresh made-up scans, checks every report against the pinned program, and writes score.json.

    score.py --candidate PROGRAM --reference PROGRAM [--out score.json] [--runs 5] [--threads 4] [--seeds HEX,HEX,...]

For each run: draw a seed, make its scans (make_scans.py), time the candidate, then time the reference on the same scans, and compare
the two reports. The reference runs last, so until the candidate has ended its answer does not exist anywhere. At the end both also
search one scan alone, and the same with one of another place, which is not timed. The first report lists every signal. In both, some of
the weakest simulated tones nearly always come back, which never happened with six scans.

The score is the median, over the runs, of the candidate's wall time / the reference's on the same scans: 1 is as fast as the release, 0.5
is twice as fast. The time in ms is there too, but it depends on the seeds and on the machine much more than this ratio does (README.md).
If any run is wrong or fails, there is no score, and the exit code is 1.
"""
import argparse, ctypes, json, os, re, resource, shutil, signal, statistics, subprocess, sys, tempfile, threading, time

import make_scans

LIMIT = 900                              # seconds that one run may take
BIGGEST = 1 << 26                        # bytes that a program may print: ten times what a scan alone gives
# The day, in UTC, and the version of the program, at the very end of a report. Everything else has to be the same.
MADE = re.compile(rb',"made":\{"on":"\d{4}-\d\d-\d\d","version":"[^"\\]{1,40}"\}\}\n\Z')


def answer(report):
    """A report without its last field, which says when it was made and by which version."""
    end = MADE.search(report[-200:])
    if not end:
        raise ValueError(f"no report: {len(report)} bytes, {report[:300]!r}")
    return report[:len(report) - len(end[0])]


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


def score(candidate, reference, seeds, threads, sandbox, folder=None, say=print):
    """Scores a program. Gives what score.json holds."""
    runs, wrong = [], []

    def compare(what, scans, clocks):
        try:
            got, clocks["candidate"] = run(candidate, scans, threads, sandbox)
        except RuntimeError as e:
            got, clocks["candidate"] = b"", {"failed": str(e)}
        want, clocks["reference"] = run(reference, scans, threads, sandbox)
        why = clocks["candidate"].get("failed") or difference(got, want)
        if why:
            wrong.append(f"{what}: {why}")
        say(f"{what}: " + (f"WRONG, {why}" if why else f"the same report, {len(got)} bytes") + f"; {clocks['candidate'].get('ms')} ms, reference {clocks['reference']['ms']} ms", flush=True)

    with tempfile.TemporaryDirectory(dir=folder) as work:
        for i, seed in enumerate(seeds):
            start = time.monotonic()
            scans = make_scans.make(seed, os.path.join(work, f"run{i + 1}"), threads)
            runs.append({"seed": seed.hex(), "made_in_s": round(time.monotonic() - start, 1)})
            compare(f"run {i + 1} of {len(seeds)}", scans, runs[-1])
            if i + 1 < len(seeds):
                shutil.rmtree(os.path.dirname(scans[0]))
        untimed = {"one scan": {}, "two scans": {}}
        first = 2 * (seeds[-1][0] % 3)                # one of the target
        for n, (what, clocks) in enumerate(untimed.items(), 1):
            compare(what, scans[first:first + n], clocks)
    good = not wrong
    middle = lambda of: statistics.median(of(r) for r in runs)
    return {
        "score": round(middle(lambda r: r["candidate"]["ms"] / r["reference"]["ms"]), 4) if good else None,
        "unit": "median of wall time / the pinned program's on the same scans, lower is better", "valid": good, "wrong": wrong,
        "candidate_ms": middle(lambda r: r["candidate"]["ms"]) if good else None, "reference_ms": middle(lambda r: r["reference"]["ms"]),
        "threads": threads, "sandbox": sandbox, "machine": machine(), "runs": runs, "untimed": untimed,
    }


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
    p.add_argument("--out", default="score.json")
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--seeds", help="repeat a scoring with the seeds in its score.json. A score that counts draws its own")
    p.add_argument("--folder", help="where to put the scans, 0.9 GB. In memory (/dev/shm) if there is such a place, so that no disk is timed")
    p.add_argument("--no-sandbox", action="store_true", help="for a Mac, or to try something. Such a score does not count")
    a = p.parse_args()
    seeds = [bytes.fromhex(s) for s in a.seeds.split(",")] if a.seeds else [os.urandom(32) for _ in range(a.runs)]
    folder = a.folder or ("/dev/shm" if os.path.isdir("/dev/shm") else None)
    start = time.monotonic()
    result = score(a.candidate, a.reference, seeds, a.threads, not a.no_sandbox, folder)
    result["took_s"] = round(time.monotonic() - start)
    with open(a.out, "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: v for k, v in result.items() if k != "runs"}, indent=1))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
