"""Runs a program that nobody has to trust, once and with a clock, in a sandbox (bubblewrap). Both contests here use it: speed/ and find/."""
import contextlib, ctypes, os, platform, resource, shutil, signal, subprocess, sys, tempfile, threading, time

TMP, SHM = 1 << 30, 64 << 20           # bytes. 64 MiB is what Docker gives /dev/shm, too: https://docs.docker.com/engine/containers/run/


def boxed(command, see, env, folder="/tmp", links={}):
    """The command in a sandbox. There it sees the system's libraries, what `see` names, {its path there: its path here}, and `links`, {path: where it
    leads}, and can change none of it. It can write to /tmp and /dev/shm, up to their size, and nowhere else. It has no network, nothing it writes
    outlives it, and when it ends, everything it started is stopped."""
    if platform.machine() != "x86_64":
        raise SystemExit(f"The sandbox was only tried on x86-64, and this is {platform.machine()}.")
    libs = [x for d in ("/usr", "/lib", "/lib64") if os.path.exists(d) for x in ("--ro-bind", d, d)]
    return ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", *(x for k, v in env.items() for x in ("--setenv", k, v)), *libs,
            "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev", "--size", str(SHM), "--tmpfs", "/dev/shm", "--size", str(TMP), "--tmpfs", "/tmp",
            *(x for there, here in see.items() for x in ("--ro-bind", here, there)), *(x for link, to in links.items() for x in ("--symlink", to, link)),
            "--remount-ro", "/dev", "--remount-ro", "/", "--chdir", folder, *command]


def busy():
    """CPU seconds the whole machine has used since it started. None where that cannot be read (macOS)."""
    if not os.path.exists("/proc/stat"):
        return None
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:8]]
    return (sum(v[:3]) + v[5] + v[6]) / os.sysconf("SC_CLK_TCK")


def run(command, limit, biggest, most=None):
    """Runs a command once, for `limit` seconds at most, and no file it writes gets larger than `biggest` bytes. Gives its exit code, the first `most`
    bytes of what it printed (`biggest` if not given), the end of what it said on stderr, and what the clock says, from before its start until it and
    all it started are gone. A sandbox gets a session keyring of its own and nothing from our environment, and no core file is written. This waits for all
    children of the process that calls it, so there may be no others, such as those of a ProcessPoolExecutor."""
    libc, sandbox = ctypes.CDLL(None), command[0] == "bwrap"
    if sandbox:                                                # bwrap ends without waiting for the sandbox it made. Then that is ours to wait for, and to count
        libc.prctl(36, 1)                                      # PR_SET_CHILD_SUBREAPER

    def before_it_starts():
        if sandbox and libc.syscall(250, 1, None) < 0:         # keyctl(KEYCTL_JOIN_SESSION_KEYRING, NULL) on x86-64, see `boxed`
            raise OSError("no new session keyring")
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (biggest, biggest))

    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        before, start = busy(), time.monotonic()
        p = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True, preexec_fn=before_it_starts,
                             **(dict(executable=shutil.which("bwrap"), env={}) if sandbox else {}))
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
        report, said = out.read(biggest if most is None else most), err.read().decode(errors="replace").strip()
    others = None if before is None else round(max(0.0, busy() - before - cpu) / wall, 2)
    return p.returncode, report, said, {"ms": round(1000 * wall), "cpu_s": round(cpu, 1), "peak_mib": peak // (1024 if sys.platform == "linux" else 1 << 20), "others_cores": others}
