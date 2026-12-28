"""Time one command. Standard library only, so it runs on the host and inside the container.

    time_tool.py --label L --input FILE... --out timing.csv --log F [--runs 5] [--no-warmup] [--gpu] -- CMD...

Order: load every FILE into the page cache, 1 warm-up run (recorded as "warmup"), N timed runs, and with --gpu one more run
("gpumem") that samples nvidia-smi every 50 ms. Sampling is kept out of the timed runs.

The machine is shared. Before each run other processes must use under 0.3 CPU cores and the GPU must be at or below 3%.
If not, this stops, or waits up to --wait seconds.
During each run it measures the CPU time of everything else (/proc/stat minus the command's own). A timed run during which
others used more than 0.5 cores is recorded as "disturbed" and repeated. The decision never looks at the wall time.
"""
import argparse, csv, os, subprocess, sys, threading, time

FIELDS = ["label", "input", "kind", "run", "wall_s", "user_s", "sys_s", "other_cpu_cores", "max_rss_mib", "gpu_idle_mib",
          "gpu_peak_mib", "cached_fraction", "exit_code", "started", "command"]
MAX_OTHER = 0.5
HZ = os.sysconf("SC_CLK_TCK")


def cache(path):
    with open(path, "rb", buffering=0) as f:
        buf = bytearray(1 << 24)
        while f.readinto(buf):
            pass
    out = subprocess.run(["fincore", "-nb", "-o", "RES,SIZE", path], capture_output=True, text=True).stdout.split()
    return round(int(out[0]) / int(out[1]), 4) if len(out) == 2 else ""


def busy():
    """CPU seconds used by the whole machine since boot (user, nice, system, irq, softirq)."""
    v = [int(x) for x in open("/proc/stat").readline().split()[1:8]]
    return (v[0] + v[1] + v[2] + v[5] + v[6]) / HZ


def smi(query):
    out = subprocess.run(["nvidia-smi", f"--query-gpu={query}", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True, check=True).stdout
    return [int(x) for x in out.replace("\n", ",").split(",") if x.strip()]


def wait_idle(limit, gpu):
    """5 consecutive samples, 0.4 s apart, with a quiet CPU and GPU. Returns GPU memory in use.

    With limit 0 it looks once, for 2 s, and stops the program if the machine is busy."""
    good, end, mem = 0, time.monotonic() + limit, ""
    while True:
        b, t = busy(), time.monotonic()
        time.sleep(0.4)
        other = (busy() - b) / (time.monotonic() - t)
        util = 0
        if gpu:
            util, mem = smi("utilization.gpu,memory.used")
        good = good + 1 if other < 0.3 and util <= 3 else 0
        if good == 5:
            return mem
        if good == 0 and time.monotonic() > end:
            sys.exit(f"busy: others use {other:.1f} cores, GPU {util}%; not timed")


def once(cmd, log):
    b, t0 = busy(), time.monotonic()
    with open(log, "wb") as f:                       # the log keeps the last run only
        p = subprocess.Popen(cmd, stdout=f, stderr=f, env=dict(os.environ, BENCH_T0=repr(t0)))
        _, status, ru = os.wait4(p.pid, 0)
    wall = time.monotonic() - t0
    other = max(0.0, busy() - b - ru.ru_utime - ru.ru_stime) / wall
    p.returncode = os.waitstatus_to_exitcode(status)
    return wall, ru, p.returncode, other


class Sampler:
    def __enter__(self):
        self.peak = 0
        self.p = subprocess.Popen(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-lms", "50"],
                                  stdout=subprocess.PIPE, text=True)
        self.t = threading.Thread(target=self.read, daemon=True)
        self.t.start()
        return self

    def read(self):
        for line in self.p.stdout:
            self.peak = max(self.peak, int(line))

    def __exit__(self, *a):
        self.p.terminate()
        self.t.join()


def main():
    split = sys.argv.index("--")
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, nargs="+")
    for a in ("label", "out", "log"):
        ap.add_argument("--" + a, required=True)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--wait", type=float, default=0, help="seconds to wait for a quiet machine; 0 looks once")
    ap.add_argument("--no-gpu", action="store_true", help="the program uses no GPU, so its state does not matter")
    ap.add_argument("--tries", type=int, default=3, help="disturbed runs to allow before giving up")
    ap.add_argument("--no-warmup", action="store_true")
    ap.add_argument("--gpu", action="store_true")
    a = ap.parse_args(sys.argv[1:split])
    cmd = sys.argv[split + 1:]
    new = not os.path.exists(a.out)
    todo = [("warmup", 0)] * (not a.no_warmup) + [("timed", i) for i in range(1, a.runs + 1)] + [("gpumem", 0)] * a.gpu
    tries = 0
    with open(a.out, "a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        while todo:
            kind, i = todo[0]
            frac = min(cache(p) for p in a.input)
            idle, peak = wait_idle(a.wait, not a.no_gpu), ""
            started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            if kind == "gpumem":
                with Sampler() as s:
                    wall, ru, code, other = once(cmd, a.log)
                peak = s.peak
            else:
                wall, ru, code, other = once(cmd, a.log)
            if kind == "timed" and other > MAX_OTHER:
                kind, tries = "disturbed", tries + 1
            else:
                todo.pop(0)
            w.writerow(dict(label=a.label, input=os.path.basename(a.input[0]) + (f" +{len(a.input) - 1}" if a.input[1:] else ""), kind=kind, run=i, wall_s=round(wall, 3),
                            user_s=round(ru.ru_utime, 2), sys_s=round(ru.ru_stime, 2), other_cpu_cores=round(other, 2),
                            max_rss_mib=ru.ru_maxrss // 1024, gpu_idle_mib=idle, gpu_peak_mib=peak, cached_fraction=frac,
                            exit_code=code, started=started, command=" ".join(cmd)))
            f.flush()
            print(f"{a.label} {kind} {i}: {wall:.2f} s, others {other:.2f} cores, exit {code}", flush=True)
            if code or tries > a.tries:
                sys.exit(f"{a.label}: giving up, see {a.log}")


main()
