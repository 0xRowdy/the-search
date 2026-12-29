"""Runs a program that nobody has to trust, once and with a clock, in a sandbox (bubblewrap). Both contests here use it: speed/ and find/."""
import contextlib, ctypes, os, resource, signal, subprocess, sys, tempfile, threading, time


def boxed(command, see, env, folder="/tmp"):
    """The command in a sandbox. There it sees the system's libraries and what `see` names, {its path there: its path here}, and can change none of
    it. It has no network, nothing it may write to outlives it, and when it ends, everything it started is stopped."""
    libs = [x for d in ("/usr", "/lib", "/lib64") if os.path.exists(d) for x in ("--ro-bind", d, d)]
    return ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", *(x for k, v in env.items() for x in ("--setenv", k, v)), *libs,
            "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev", "--size", str(1 << 30), "--tmpfs", "/tmp",
            *(x for there, here in see.items() for x in ("--ro-bind", here, there)), "--chdir", folder, *command]


def busy():
    """CPU seconds the whole machine has used since it started. None where that cannot be read (macOS)."""
    if not os.path.exists("/proc/stat"):
        return None
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:8]]
    return (sum(v[:3]) + v[5] + v[6]) / os.sysconf("SC_CLK_TCK")


def run(command, limit, biggest):
    """Runs a command once, for `limit` seconds at most, and no file it writes gets larger than `biggest` bytes. Gives its exit code, what it printed,
    the end of what it said on stderr, and what the clock says, from before its start until it and all it started are gone."""
    if sys.platform == "linux" and command[0] == "bwrap":      # it ends without waiting for the sandbox it made. Then that is ours to wait for, and to count
        ctypes.CDLL(None).prctl(36, 1)                         # PR_SET_CHILD_SUBREAPER
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        before, start = busy(), time.monotonic()
        p = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True,
                             preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (biggest, biggest)))
        clock = threading.Timer(limit, os.killpg, (p.pid, signal.SIGKILL))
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
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    os.killpg(p.pid, signal.SIGKILL)           # without a sandbox, what it left behind
        wall = time.monotonic() - start
        clock.cancel()
        out.seek(0); err.seek(max(0, err.seek(0, os.SEEK_END) - 2000))
        report, said = out.read(), err.read().decode(errors="replace").strip()
    others = None if before is None else round(max(0.0, busy() - before - cpu) / wall, 2)
    return p.returncode, report, said, {"ms": round(1000 * wall), "cpu_s": round(cpu, 1), "peak_mib": peak // (1024 if sys.platform == "linux" else 1 << 20), "others_cores": others}
