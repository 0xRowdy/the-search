"""Runs a program that nobody has to trust, once and with a clock, in a sandbox (bubblewrap). Both contests here use it: speed/ and find/."""
import contextlib, ctypes, glob, os, platform, resource, shutil, signal, struct, subprocess, sys, tempfile, threading, time

TMP, SHM = 1 << 30, 64 << 20           # bytes. 64 MiB is what Docker gives /dev/shm, too: https://docs.docker.com/engine/containers/run/
TASKS = 8192                            # processes and threads in a sandbox. When it starts, all that its user runs have to be fewer, too

# What a sandbox may not ask of the kernel, because no search needs it: its key store (add_key, request_key, keyctl) and System V shared memory (shmget).
# These are the numbers of the calls in <asm/unistd_64.h>. The filter is a program for seccomp(2), made of (operation, lines to skip if the comparison
# holds, lines if not, number) as in <linux/filter.h>, with numbers from <linux/audit.h> and <linux/seccomp.h>. 32-bit and x32 programs have other
# numbers for the same calls, so theirs are all refused.
REFUSED = 248, 249, 250, 29
LOAD, EQUAL, AT_LEAST, RETURN = 0x20, 0x15, 0x35, 0x06
FILTER = b"".join(struct.pack("=HBBI", *line) for line in (
    (LOAD, 0, 0, 4), (EQUAL, 0, len(REFUSED) + 3, 0xC000003E),              # the kind of program: to the last line, unless it is x86-64
    (LOAD, 0, 0, 0), (AT_LEAST, len(REFUSED) + 1, 0, 0x40000000),           # the number of the call: to the last line, if it is one of x32
    *((EQUAL, len(REFUSED) - i, 0, number) for i, number in enumerate(REFUSED)),       # or one of these
    (RETURN, 0, 0, 0x7FFF0000),                                             # allowed
    (RETURN, 0, 0, 0x00050000 | 1)))                                        # refused: it fails with EPERM, "Operation not permitted"


def ready():
    """Stops with the reason if there can be no sandbox here."""
    other = platform.machine() != "x86_64"
    if other or not shutil.which("bwrap"):
        raise SystemExit(("The sandbox was only tried on x86-64" if other else "There is no bubblewrap here") + ". To try something without a sandbox: --no-sandbox")


def boxed(command, see, env, folder="/tmp", links={}):
    """The command in a sandbox. There it sees the system's libraries, what `see` names, {its path there: its path here}, and `links`, {path: where it
    leads}, and can change none of it. It can write to /tmp and /dev/shm, up to their size, and nowhere else. It has no network, nothing it writes
    outlives it, and when it ends, everything it started is stopped. It can make no sandbox of its own (--disable-userns, from bubblewrap 0.8)."""
    ready()
    libs = [x for d in ("/usr", "/lib", "/lib64") if os.path.exists(d) for x in ("--ro-bind", d, d)]
    return ["bwrap", "--unshare-all", "--unshare-user", "--disable-userns", "--hostname", "sandbox", "--die-with-parent", "--new-session", "--clearenv",
            *(x for k, v in env.items() for x in ("--setenv", k, v)), *libs,
            "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev", "--size", str(SHM), "--tmpfs", "/dev/shm", "--size", str(TMP), "--tmpfs", "/tmp",
            *(x for there, here in see.items() for x in ("--ro-bind", here, there)), *(x for link, to in links.items() for x in ("--symlink", to, link)),
            "--remount-ro", "/dev", "--remount-ro", "/proc", "--remount-ro", "/", "--chdir", folder, *command]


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
    all it started are gone. If it cannot be started the exit code is 126, as in a shell, and the reason is on stderr. A sandbox gets nothing from our
    environment, and no core file is written. This waits for all children of the process that calls it, so there may be no others, such as those of a
    ProcessPoolExecutor."""
    try: return run_or_fail(command, limit, biggest, biggest if most is None else most)
    except (OSError, subprocess.SubprocessError) as e:         # no process, memory or room is left, or the command is too long
        return 126, b"", f"it could not be started: {e}", {"ms": 0, "cpu_s": 0.0, "peak_mib": 0, "others_cores": None}


def run_or_fail(command, limit, biggest, most):
    sandbox = command[0] == "bwrap"
    if sandbox:                                                # bwrap ends without waiting for the sandbox it made. Then that is ours to wait for, and to count
        ctypes.CDLL(None).prctl(36, 1)                         # PR_SET_CHILD_SUBREAPER

    def before_it_starts():
        with contextlib.suppress(ValueError):                  # the caller may not have a core file either: then the limit is 0 and stays there
            resource.setrlimit(resource.RLIMIT_CORE, (1, 1))   # at 0, Linux still calls a crash reporter behind a pipe, core(5), and a desktop warns. Not at 1:
                                                               # fs/coredump.c. One behind a socket (core_pattern "@...") is always called
        resource.setrlimit(resource.RLIMIT_FSIZE, (biggest, biggest))
        if sandbox:
            tasks = [n for n in (TASKS, resource.getrlimit(resource.RLIMIT_NPROC)[1]) if n != resource.RLIM_INFINITY]
            resource.setrlimit(resource.RLIMIT_NPROC, (min(tasks), min(tasks)))
            with open("/proc/self/oom_score_adj", "w") as f: f.write("1000")      # if memory runs out, the kernel stops this first

    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as rules:
        rules.write(FILTER); rules.seek(0)
        how = dict(executable=shutil.which("bwrap"), env={}, pass_fds=[rules.fileno()]) if sandbox else {}
        before, start = busy(), time.monotonic()
        p = subprocess.Popen([command[0], *["--seccomp", str(rules.fileno())] * sandbox, *command[1:]], stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                             start_new_session=True, preexec_fn=before_it_starts, **how)
        clock = threading.Timer(limit, os.killpg, (p.pid, signal.SIGKILL))
        try: clock.start()
        except RuntimeError: os.killpg(p.pid, signal.SIGKILL)  # no thread is left for the clock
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
                for file in glob.glob("/proc/self/task/*/children") * sandbox:
                    with contextlib.suppress(OSError), open(file) as f:                  # the thread of the clock may just have ended
                        for left in f.read().split(): os.kill(int(left), signal.SIGKILL)       # with one, the sandbox itself, should it still be there
        wall = time.monotonic() - start
        clock.cancel()
        out.seek(0); err.seek(max(0, err.seek(0, os.SEEK_END) - 2000))
        report, said = out.read(most), err.read().decode(errors="replace").strip()
    others = None if before is None else round(max(0.0, busy() - before - cpu) / wall, 2)
    return p.returncode, report, said, {"ms": round(1000 * wall), "cpu_s": round(cpu, 1), "peak_mib": peak // (1024 if sys.platform == "linux" else 1 << 20), "others_cores": others}
