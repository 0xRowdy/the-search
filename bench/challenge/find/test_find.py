"""python3 -m unittest -v test_find        about a minute and a half, 1 GB in $TMPDIR

The cases of the scorer are worked out by hand. What is expected of a scene comes from the radiometer equation, from a real scan or from a paper.
SCENES=10 python3 -m unittest test_find.Attacks prints the mean score of each attack over ten scenes instead of one."""
import csv, glob, hashlib, json, os, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock
import numpy as np
import attacks, run, scene, score, search
from run import box

A = dict(freq_mhz="1413.000000", drift_hz_s="1.0", width_hz="0", kind="thin")
B = dict(freq_mhz="1412.000000", drift_hz_s="-0.5", width_hz="300", kind="wide")
HIT_A, HIT_B = (1413.00002, 1.0), (1411.99985, -0.5)            # 20 Hz off, and 150 Hz off a signal of 300 Hz
HEAD = "freq_mhz,drift_hz_s,score\n"
STARTS = np.array([0, 324, 651, 1001, 1360, 1710.0])            # s, from the names of the six scans of 59103 in bench/radio/data-files.txt
SCENES = int(os.environ.get("SCENES", 1))
BOXED = bool(shutil.which("bwrap"))


def points(*rows): return score.score(rows, [A, B])


class Scorer(unittest.TestCase):
    def test_a_false_alarm_above_a_signal_costs_a_third_of_it(self):
        self.assertAlmostEqual(points((*HIT_A, 9), (*HIT_B, 8)), 1)
        self.assertAlmostEqual(points((1400, 0, 10), (*HIT_A, 9), (*HIT_B, 8)), 2 / 3)
        self.assertAlmostEqual(points((*HIT_A, 9), (1400, 0, 8.5), (1401, 0, 8.4), (*HIT_B, 8)), (1 + 1 / 3) / 2)
        self.assertAlmostEqual(points((1400, 0, 9), (1401, 0, 9), (1402, 0, 9), (*HIT_A, 8), (*HIT_B, 8)), 0)

    def test_rows_below_the_last_hit_change_nothing(self):
        self.assertAlmostEqual(points((*HIT_A, 9), (*HIT_B, 8), *((1400 + i, 0, 1) for i in range(9))), 1)

    def test_the_same_signal_twice_neither_helps_nor_harms(self):
        self.assertAlmostEqual(points((*HIT_A, 9), (*HIT_A, 8.9), (*HIT_A, 8.8), (*HIT_A, 8.7)), 0.5)

    def test_one_row_finds_one_signal(self):
        self.assertAlmostEqual(score.score([(*HIT_A, 9)], [A, A]), 0.5)

    def test_equal_scores_count_the_false_ones_first(self):
        self.assertAlmostEqual(points((*HIT_A, 5), (*HIT_B, 5), (1400, 0, 5)), 2 / 3)

    def test_the_drift_has_to_be_right_to_50_hz_after_a_scan_of_292_s(self):
        # 16 spectra of 18.2536 s are 292.058 s, and 50 Hz / 292.058 s = 0.17120 Hz/s
        self.assertAlmostEqual(points((1413.0, 1.1711, 9)), 0.5)
        self.assertAlmostEqual(points((1413.0, 1.1713, 9)), 0)
        self.assertAlmostEqual(points((1413.0, 0.8289, 9)), 0.5)
        self.assertAlmostEqual(points((1413.0, 0.8287, 9)), 0)

    def test_the_limit_is_50_hz_plus_half_the_width(self):
        self.assertAlmostEqual(points((1413.000049, 1.0, 9)), 0.5)
        self.assertAlmostEqual(points((1413.000051, 1.0, 9)), 0)
        self.assertAlmostEqual(points((1412.000199, -0.5, 9)), 0.5)
        self.assertAlmostEqual(points((1412.000201, -0.5, 9)), 0)

    def test_lists_that_are_refused(self):
        bad = {"a,b\n1,2\n": "columns", "": "columns", HEAD + "1,2,x\n": "row 1", HEAD + "1,2\n": "row 1", HEAD + "1,2,3\n1,2,nan\n": "row 2 is not finite",
               HEAD + "1,2,3\n" * 10_001: "more than 10000 rows", HEAD + "1" * 200_000 + ",2,3\n": "not CSV", HEAD + "1,2,3\n" * 400_000: "larger", b"\xff\xfe,2,3\n": "UTF-8"}
        for text, why in bad.items():
            with self.subTest(why), self.assertRaisesRegex(score.Refused, why): score.read(text if isinstance(text, bytes) else text.encode())


def six(folder):
    """Six files of a few bytes in place of a scene, and one hidden signal."""
    os.makedirs(folder)
    for path in scene.names(folder): Path(path).write_text("a scan")
    return [scene.Tone("thin", 1e6, 1.0, STARTS)]


def python(code): return f"python3 -c \"import glob, os, re, subprocess, sys, time; {code}\""


def ask(*entries):
    """The rows that run.py makes of these entries, one after the other on the same scans."""
    return run.compare({(1, 0): six}, [f"{i}={e}" for i, e in enumerate(entries)], limit=5, see=() if BOXED else None)


class Run(unittest.TestCase):
    """What run.py makes of entries, which are one line each here."""
    def test_a_bad_entry_gets_0_and_the_run_goes_on(self):
        def says(text): return python(f"open(sys.argv[2], 'wb').write({text!r})")
        good = f"{HEAD}{scene.mhz(1e6)},1,5\n".encode()
        entries = [(python("sys.exit('oh no')"), "exit code 1: oh no"), (says(HEAD.encode() + b"1,2,nan"), "row 1 is not finite"), (says(b"\xff\xfe"), "not UTF-8"),
                   (python("pass"), "no list"), ("/nowhere/program", "exit code 127"), (python("time.sleep(60)"), "longer than 5 s"),
                   (python("os.mkfifo(sys.argv[2])"), "no list"), (python("open(sys.argv[2], 'w').write('1' * 2_000_001)"), "larger than 2000000 bytes"), ("sh -c \"sleep 60 & exit 0\"", "no list"), (says(good), "")]
        began = time.time()
        rows = ask(*(e for e, _ in entries))
        self.assertLess(time.time() - began, 20)
        self.assertEqual([r[2] for r in rows], [str(i) for i in range(len(entries))])
        for r, (_, why) in zip(rows, entries):
            self.assertEqual(r[7], "" if why else 0)
            self.assertIn(why, r[9])

    def test_answers_are_never_in_a_file(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(tempfile, "tempdir", tmp), mock.patch.object(scene, "save_answers", side_effect=AssertionError):
            here = []
            def write(folder):
                answers = six(folder)
                here.extend(p.name for p in Path(tmp).rglob("*") if p.is_file())
                return answers
            with mock.patch.object(run, "ask", side_effect=lambda *a: here.extend(p.name for p in Path(tmp).rglob("*") if p.is_file()) or ([], 0, "")):
                run.compare({(1, 0): write}, ["a=b"])
            self.assertEqual(here, 2 * here[:6])
            self.assertEqual(sorted(here[:6]), [os.path.basename(p) for p in scene.names("")])

    def test_while_one_entry_searches_no_other_does(self):
        """Each says when it began and when it ended. Two workers search three scenes, in a process of their own (see box.run)."""
        clock = python("began = time.time(); time.sleep(1); sys.exit(f'{began} {time.time()}')")
        code = "import json, sys, test_find as t\nif __name__ == '__main__': json.dump(t.run.compare({(1, i): t.six for i in range(3)}, sys.argv[1:], 2, 9, () if t.BOXED else None), sys.stderr)"
        rows = json.loads(subprocess.run([sys.executable, "-c", code, f"a={clock}", f"b={clock}"], capture_output=True, text=True, check=True, cwd=run.HERE).stderr)
        self.assertEqual([r[1:3] for r in rows], [[i, e] for i in range(3) for e in "ab"])
        at = {(r[1], r[2]): [float(t) for t in r[9].split()[-2:]] for r in rows}
        def together(p, q): return at[p][0] < at[q][1] and at[q][0] < at[p][1]
        self.assertFalse([(i, k) for i in range(3) for k in range(3) if together((i, "a"), (k, "b"))])
        self.assertTrue(together((0, "a"), (1, "a")) and together((0, "b"), (1, "b")))

    def test_if_the_best_so_far_goes_wrong_no_score_counts(self):
        """The same two entries, of which one fails. It matters which of them is the best."""
        works = python(f"open(sys.argv[2], 'w').write({HEAD!r})")
        with tempfile.TemporaryDirectory() as tmp:
            for best, code in (("fails", 2), ("works", 0)):
                done = subprocess.run([sys.executable, f"{run.HERE}/run.py", f"{tmp}/{best}.csv", "fails=false", f"works={works}", "--best", best, "--scenes", "1", *["--no-sandbox"] * (not BOXED)],
                                      capture_output=True, text=True)
                self.assertEqual((done.returncode, "A PERSON HAS TO LOOK AT THE BEST SO FAR. No score here counts" in done.stdout), (code, code == 2), done)

    def test_the_time_an_entry_took(self):
        """Processor time, also on a Mac: waiting is free."""
        for work, least, most in (("while time.process_time() < 1: pass", 1, 2), ("time.sleep(1)", 0, 0.5)):
            row = ask(python(f"open(sys.argv[2], 'w').write({HEAD!r})\n{work}"))[0]
            self.assertTrue(least <= float(row[8]) <= most and not row[9], row)

    def test_each_entry_can_have_a_limit_of_its_own(self):
        limits = {f"{name}={python('time.sleep(2)')}": seconds for name, seconds in (("a", 1), ("b", 20))}
        self.assertEqual([r[9] for r in run.compare({(1, 0): six}, list(limits), limit=limits, see=() if BOXED else None)], ["longer than 1 s", "exit code 1: no list"])

    def test_no_more_is_read_than_a_list_may_hold(self):
        """Even if more comes out."""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(run, "ASK", "head -c 9000000 /dev/zero"), mock.patch.object(score, "read", wraps=score.read) as read:
            self.assertEqual(run.ask("any", tmp, 5, () if BOXED else None)[2], "the list is larger than 2000000 bytes")
        self.assertEqual(len(read.call_args.args[0]), 2_000_001)

    def test_no_core_file(self):
        """Nor a call of a crash reporter behind a pipe: core(5) says that Linux does not heed the limit there, but its fs/coredump.c heeds the 1. Who
        starts it with a hard limit of 0 keeps that."""
        look = "import resource; print(resource.getrlimit(resource.RLIMIT_CORE))"
        ask = f"import sys; sys.path.insert(0, '..'); import box; print(box.run([sys.executable, '-c', {look!r}], 5, 1000)[1].decode(), end='')"
        for given, then in ("ulimit -Sc 0", "(1, 1)\n"), ("ulimit -c 0", "(0, 0)\n"):
            with self.subTest(given):
                self.assertEqual(subprocess.run(["sh", "-c", given + '; exec "$@"', "sh", sys.executable, "-c", ask], capture_output=True, text=True).stdout, then)

    def test_the_sandbox_refuses_other_processors(self):
        with mock.patch("platform.machine", return_value="aarch64"), self.assertRaisesRegex(SystemExit, "only tried on x86-64"): box.boxed(["true"], {}, {})

    def test_without_a_sandbox_it_stops_at_once(self):
        """bubblewrap is not found, or this is no x86-64. It says so before it looks for the scenes to make again, which are not there either."""
        with tempfile.TemporaryDirectory() as tmp:
            done = subprocess.run([sys.executable, f"{run.HERE}/run.py", f"{tmp}/out.csv", "a=false", "--again", f"{tmp}/none.csv"], capture_output=True, text=True, env={**os.environ, "PATH": tmp})
            self.assertEqual((done.returncode, done.stdout, os.listdir(tmp)), (1, "", []))
            self.assertRegex(done.stderr, "^(There is no bubblewrap|The sandbox was only tried on x86-64).* --no-sandbox$")

    def test_an_entry_that_cannot_be_started_gets_0_and_the_run_goes_on(self):
        with mock.patch.object(run, "command", side_effect=[(["true", 3_000_000 * "x"], {}), (["true"], {})]): rows = ask("too long", "true")
        self.assertRegex(rows[0][9], "^exit code 126: it could not be started: .*Argument list too long")
        self.assertEqual((rows[0][7], rows[1][9]), ("", "exit code 1: no list"))

    def test_every_run_has_a_new_secret_and_can_be_made_again(self):
        new = [run.scenes(None, 2, 1) for _ in range(2)]
        self.assertEqual([[(i, kinds) for _, i, kinds in n] for n in new], 2 * [[(0, scene.KINDS), (1, scene.KINDS), (2, scene.ODD)]])
        secrets = {s for n in new for s, _, _ in n}
        self.assertEqual((len(secrets), {len(bytes.fromhex(s)) for s in secrets}), (2, {32}))
        with tempfile.NamedTemporaryFile("w", suffix=".csv", newline="") as f:
            csv.writer(f).writerows([run.COLUMNS, *([s, i, "x", k, 7, 1, 0, "", 1, ""] for s, i, kinds in new[0] for k in kinds)]); f.flush()
            self.assertEqual(run.scenes(f.name, 99, 99), new[0])


@unittest.skipUnless(BOXED, "there is no sandbox to test")
class Sandbox(unittest.TestCase):
    """What an entry sees of the machine, and what it leaves behind. What it finds it says when it fails, and run.py keeps that."""
    def said(self, *entries): return [r[9].removeprefix("exit code 1: ") for r in ask(*entries)]

    def test_an_entry_is_alone_and_cannot_see_the_secret(self):
        """All that it can read of the processes and variables around it, in a run as a contest would make it."""
        spy = python("all = b' '.join(open(p, 'rb').read() for p in glob.glob('/proc/[0-9]*/cmdline') + glob.glob('/proc/[0-9]*/environ')); "
                     "say = [len(glob.glob('/proc/[0-9]*')), *re.findall('[0-9a-f]{16,}', all.decode())], os.environ, os.listdir('/tmp'), os.listdir('/scans'), "
                     "open('/proc/net/dev').read().count(':') * ['net']; sys.exit('/'.join(' '.join(map(str, x)) for x in say))")
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, f"{run.HERE}/run.py", f"{tmp}/out.csv", f"spy={spy}", "--scenes", "1"], check=True, capture_output=True, cwd=run.HERE, env={**os.environ, "OURS": 8 * "0123abcd"})
            with open(f"{tmp}/out.csv", newline="") as f: row = next(csv.DictReader(f))
        processes, names, left, scans, net = (x.split() for x in row["problem"].removeprefix("exit code 1: ").split("/"))
        self.assertEqual(len(bytes.fromhex(row["seed"])), 32)
        self.assertEqual((len(processes), processes[0] <= "3"), (1, True))          # the sandbox, its shell and the entry, and no long number anywhere
        self.assertLessEqual(set(names), {*run.ENV, "PWD", "OLDPWD", "SHLVL", "_", "LC_CTYPE"})
        self.assertEqual((left, sorted(scans), net), ([], [os.path.basename(p) for p in scene.names("")], ["net"]))

    def test_scans_cannot_be_changed(self):
        tries = python("f = sorted(glob.glob(sys.argv[1] + '/*'))[0]; done = []\nfor what in (lambda: os.chmod(f, 0o644), lambda: open(f, 'r+b'), lambda: os.remove(f), "
                       "lambda: open(sys.argv[1] + '/new', 'w'), lambda: os.rename(f, f + '2'), lambda: open('/x', 'w').close() or os.symlink('/x', f)):\n"
                       " try: what(); done.append('done')\n except OSError as e: done.append(e.strerror)\nsys.exit(' '.join(done))")
        look = python("sys.exit(' '.join(open(f).read() for f in sorted(glob.glob(sys.argv[1] + '/*'))))")
        changed, after = self.said(tries, look)
        self.assertNotIn("done", changed)
        self.assertEqual(after, " ".join(["a scan"] * 6))

    def test_nothing_is_left_of_an_entry(self):
        """No process, even one with a session of its own, and no file for the next scene."""
        stays = python("open('/tmp/left', 'w'); open('/dev/shm/left', 'w'); subprocess.Popen(['sleep', '61.25'], start_new_session=True); sys.exit('started')")
        look = python("sys.exit(str(os.listdir('/tmp') + os.listdir('/dev/shm')))")
        self.assertEqual(self.said(stays, look), ["started", "[]"])
        running = [p.read_bytes() for p in Path("/proc").glob("[0-9]*/cmdline") if p.exists()]
        self.assertFalse([c for c in running if b"61.25" in c.split(b"\0")])

    def test_two_places_to_write_to_and_each_has_a_limit(self):
        tries = python("say = [m.split()[1] for m in open('/proc/self/mounts') if m.split()[2] == 'tmpfs' and 'rw' in m.split()[3].split(',')]\n"
                       "for d in ('/', '/dev', '/usr', '/etc', sys.argv[1], '/tmp', '/dev/shm'):\n"
                       " try: open(d + '/x', 'w').close(); s = os.statvfs(d); say.append(f'{d}:{s.f_blocks * s.f_frsize >> 20}')\n except OSError: pass\n"
                       "try: open('/dev/shm/x', 'wb').write(bytes(65 << 20))\nexcept OSError as e: say.append(e.strerror)\nsys.exit(' '.join(say))")
        self.assertEqual(self.said(tries), ["/dev/shm /tmp /tmp:1024 /dev/shm:64 No space left on device"])

    def test_an_entry_cannot_use_the_kernels_key_store(self):
        """add_key, request_key and keyctl; nor System V shared memory (shmget); nor any call as an x32 program makes it (getpid) and as a 32-bit program does (getpid by `int 0x80`). 1 is EPERM."""
        calls = python("import ctypes, mmap; c = ctypes.CDLL(None, use_errno=True); say = [(c.syscall(*a), ctypes.get_errno()) for a in ((248, b'user', b'x', b'y', 1, -4), "
                       "(249, b'user', b'x', None, -4), (250, 0, -4, 1), (29, 0, 4096, 0o1600), (0x40000000 + 39, 0))]; m = mmap.mmap(-1, 4096, prot=7); m.write(bytes.fromhex('53b814000000cd805bc3')); "
                       "say.append(ctypes.CFUNCTYPE(ctypes.c_int)(ctypes.addressof(ctypes.c_char.from_buffer(m)))()); sys.exit(str(say))")
        self.assertEqual(self.said(calls), [f"[{4 * '(-1, 1), '}(-1, 1), -1]"])

    def test_an_entry_has_only_so_many_processes_and_no_sandbox_of_its_own(self):
        """unshare(2) makes a user or network namespace, which it takes for one. If memory runs out the kernel stops the entry first (1000), and it cannot change that."""
        look = python("import ctypes, resource; say = [resource.getrlimit(resource.RLIMIT_NPROC), [ctypes.CDLL(None).unshare(n) for n in (1 << 28, 1 << 30)], int(open('/proc/self/oom_score_adj').read()), os.uname().nodename]\n"
                      "try: open('/proc/self/oom_score_adj', 'w').write('0')\nexcept OSError as e: say.append(e.strerror)\nsys.exit(str(say))")
        self.assertEqual(self.said(look), ["[(8192, 8192), [-1, -1], 1000, 'sandbox', 'Read-only file system']"])

    def test_a_sandbox_that_cannot_start_gives_0_and_the_run_goes_on(self):
        with mock.patch.object(box, "TASKS", 1): self.assertRegex(ask("true")[0][9], "^exit code 1: bwrap: .*Resource temporarily unavailable")
        self.assertEqual(ask("true")[0][9], "exit code 1: no list")

    def test_a_sandbox_ends_with_its_program(self):
        """Even without bubblewrap's own --die-with-parent, and with something still at work in it. And if a thread of ours ends just then."""
        inside = [w for w in box.boxed(["sh", "-c", "sleep 20 & echo done"], {}, {"PATH": "/usr/bin"}) if w != "--die-with-parent"]
        for gone in [], ["/proc/self/task/0/children"]:
            with self.subTest(gone), mock.patch.object(box.glob, "glob", lambda path, there=glob.glob: gone + there(path)):
                code, said, _, clock = box.run(inside, 30, 100)
                self.assertEqual((code, said, clock["ms"] < 10_000), (0, b"done\n", True))

    def test_a_linked_python_shows_the_link_and_nothing_beside_it(self):
        """A link to the program, and one to its folder. With --see for the folder they are in, all of that is there. That folder is
        listed last, because the end of a long message is what is kept: Python may live in /usr/bin, among a thousand files."""
        file = os.path.realpath(sys.executable)
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as scans:
            os.mkdir(f"{home}/bin"); os.symlink(file, f"{home}/bin/python"); os.symlink(os.path.dirname(file), f"{home}/folder"); Path(home, "bin/other").touch(); Path(home, "letter").touch()
            for link, there in (("bin/python", "python bin"), (f"folder/{os.path.basename(file)}", f"{os.path.basename(file)} folder")):
                with mock.patch.object(sys, "executable", f"{home}/{link}"):
                    look = f"{home}/{link} -c \"import os, sys; sys.exit(' '.join(os.listdir(os.path.dirname('{home}/{link}')) + sorted(os.listdir('{home}'))))\""
                    self.assertEqual(run.ask(look, scans, 5)[2], f"exit code 1: {there}")
                    self.assertRegex(run.ask(look, scans, 5, [home])[2], " bin folder letter$")


class Scene(unittest.TestCase):
    def test_strength_follows_the_radiometer_equation(self):
        # A steady tone in the middle of a channel: 48 samples, each with a noise of 1 / sqrt(2.794 Hz * 18.254 s * 2 polarisations) = 0.0990.
        # So S/N 10 needs 10 * 0.0990 / sqrt(48) = 0.1429 of the noise level.
        tone = scene.Tone("thin", 1000 * scene.DF, 0.0, STARTS)
        tone.set_strength(10)
        self.assertAlmostEqual(tone.level, 0.1429, 4)

    def test_only_the_pointing_tells_hidden_signals_from_decoys(self):
        hidden, rest = scene.tones_of(b"test/0")
        self.assertEqual([[t.kind for t in tones].count(k) for tones in (hidden, rest[:3]) for k in scene.KINDS], [12, 12, 12, 1, 1, 1])
        self.assertTrue(all((a.gain[scene.ON] > 0).all() and not a.gain[~scene.ON].any() for a in hidden))
        self.assertTrue(all(d.gain[~scene.ON].any() and d.gain[scene.ON].any() for d in rest[:3]))

    def test_decoys_have_the_strengths_shapes_and_drifts_of_hidden_signals(self):
        # The largest distance between two such distributions passes 1.95 sqrt(2 / n) by chance in 1 of 1000 cases (Kolmogorov and Smirnov).
        starts = scene.times(b"alike")
        hidden, decoys = ([t for i in range(n) for t in make(scene.stream(b"alike", f"{name} {i}"), starts)]
                          for name, make, n in (("hidden", scene.hidden, 40), ("decoys", scene.decoys, 480)))
        def far(what, kinds=scene.KINDS):
            a, b = (np.sort([what(t) for t in tones if t.kind in kinds and (t.gain[scene.ON] > 0).all()]) for tones in (hidden, decoys))
            both = np.concatenate([a, b])
            return abs(np.searchsorted(a, both, "right") / len(a) - np.searchsorted(b, both, "right") / len(b)).max() / (1 / len(a) + 1 / len(b)) ** 0.5
        for name, what, kinds in (("strength", lambda t: t.snr, scene.KINDS), ("power", lambda t: t.level, scene.KINDS), ("drift", lambda t: t.drift, scene.KINDS),
                                  ("bend", lambda t: t.bend, scene.KINDS), ("place", lambda t: t.at, scene.KINDS), ("width", lambda t: t.width, ("wide",)),
                                  ("period", lambda t: t.period, ("pulsed",)), ("time on", lambda t: t.duty, ("pulsed",)),
                                  ("twinkling", lambda t: t.gain[scene.ON].std() / t.gain[scene.ON].mean(), scene.KINDS)):
            with self.subTest(name): self.assertLess(far(what, kinds), 1.95)

    def test_most_scenes_are_quiet_and_a_few_are_crowded(self):
        # NUMBERS.md, "How busy a scene is": n or more others in 1 of 1 + n^(2/3) scenes. That is 1 in 2 for 1, 1 in 5 for 8, 1 in 10 for 27 and 1 in 26 for 125.
        n = np.array([scene.crowd(scene.stream(b"crowd", str(i))) for i in range(10_000)])
        for least, share in ((1, 1 / 2), (8, 1 / 5), (27, 1 / 10), (125, 1 / 26)):
            with self.subTest(least): self.assertAlmostEqual((n >= least).mean(), share, delta=0.015)
        self.assertEqual((n.min(), n.max()), (0, 300))
        for lowest_or_highest, others in ((0.0, 300), (1 - 2 ** -53, 0)): self.assertEqual(scene.crowd(mock.Mock(uniform=lambda: lowest_or_highest)), others)

    def test_strong_scattering_spreads_strengths_exponentially(self):
        # Brzycki et al. 2023, equation 4: the density is exp(-g). So 1 - 1/e = 0.632 are below the mean, and 0.0952 below a tenth of it.
        g = np.concatenate([scene.twinkle(scene.stream(b"twinkle", str(i)), 1.0) for i in range(5000)])
        self.assertAlmostEqual(g.mean(), 1, delta=0.02)
        self.assertAlmostEqual((g < 1).mean(), 0.632, delta=0.01)
        self.assertAlmostEqual((g < 0.1).mean(), 0.0952, delta=0.007)
        steady = np.concatenate([scene.twinkle(scene.stream(b"steady", str(i)), 0.1) for i in range(1000)])
        self.assertAlmostEqual(steady.std(), 0.1, delta=0.01)

    def test_every_scene_has_its_own_times_and_the_headers_say_them(self):
        for secret in ("test/0", "test/1"):
            told = search.starts(scene.names(made(secret)))
            self.assertEqual(list(told), list(scene.times(secret.encode())))
            self.assertTrue(((np.diff(told) >= 320) & (np.diff(told) <= 365)).all())            # 324 to 359 s in the three real cadences of the note
        self.assertNotEqual(list(scene.times(b"test/0")), list(scene.times(b"test/1")))
        times = np.array([np.diff(scene.times(b"%d" % i)) for i in range(500)])
        self.assertEqual((times.min(), times.max()), (320, 365))

    def test_files_tell_nothing_but_the_times(self):
        paths = [p for secret in ("test/0", "test/1") for p in sorted(glob.glob(f"{made(secret)}/*"))]
        self.assertEqual([os.path.basename(p) for p in paths], ["1.on.fil", "2.off.fil", "3.on.fil", "4.off.fil", "5.on.fil", "6.off.fil"] * 2)
        self.assertEqual({os.stat(p).st_mtime for p in paths}, {0})
        whole = [Path(p).read_bytes() for p in paths]
        ends = [w.index(b"HEADER_END") for w in whole]
        self.assertEqual({len(w) - e for w, e in zip(whole, ends)}, {64 * 2 ** 20 + 10})
        def rest(head): at = head.index(b"tstart") + 6; return head[:at] + head[at + 8:]
        heads = [rest(w[:e]) for w, e in zip(whole, ends)]
        self.assertEqual(heads[:6], heads[6:])
        self.assertEqual(len({hashlib.sha256(w[e:]).digest() for w, e in zip(whole, ends)}), 12)

    def test_the_same_secret_makes_the_same_scene(self):
        tones = sum(scene.tones_of(b"test/0"), [])
        self.assertTrue(np.array_equal(next(scene.scans(b"test/0", tones)), search.load(made("test/0") + "/1.on.fil")))

    def test_every_number_that_a_file_can_hold_turns_up(self):
        # Between 0.9 and 1 of a level that is the same everywhere, a float32 can hold 0.1 * 2^24 numbers, and 6 million samples fall there. Chance leaves out
        # exp(-n) of the numbers where n samples fall on each. The upper half of the band also has a transmitter that is noise.
        def flat(rng, tones, scan, blocks): return np.zeros((16, scene.CHANS)), np.zeros((16, scene.CHANS)) + 0.1 * (np.arange(scene.CHANS) >= scene.CHANS // 2)
        with mock.patch.object(scene, "level", lambda rng: np.ones(scene.CHANS)), mock.patch.object(scene, "excess", flat):
            y = next(scene.scans(b"digits", [])) / 2 ** 33
        for name, half in (("noise", y[:, :scene.CHANS // 2]), ("noise and a transmitter", y[:, scene.CHANS // 2:] )):
            low = 2 ** 24 * 0.9 if name == "noise" else 2 ** 23 * 1.05                         # the step is 2^-24 below 1 and 2^-23 above
            size, step = 1 << 20, 2 ** 24 if name == "noise" else 2 ** 23
            number = np.rint(half.astype("f8") * step - np.rint(low)).astype(int).ravel()
            seen = np.bincount(number[(number >= 0) & (number < size)], minlength=size).reshape(-1, 1 << 14)
            chance = np.exp(-seen.mean(1)).mean()
            with self.subTest(name): self.assertAlmostEqual((seen == 0).mean() / chance, 1, delta=0.02)

    def test_noise_and_a_tone_measured_in_the_data(self):
        at = 299_100 + 100 * np.arange(20)                                          # 20 steady tones, each in the middle of a channel
        tones = [scene.Tone("thin", (scene.CHANS - 1 - k) * scene.DF, 0.0, STARTS) for k in at]
        for tone in tones: tone.set_strength(60)
        y = next(scene.scans(b"alone", tones))[:, 299_000:301_101]
        y /= np.median(y)
        rest = np.delete(y, at - 299_000, axis=1)
        self.assertAlmostEqual(rest.std(), 0.0991, delta=0.002)                     # measured in the real scan 0014 of 59103 (see the note)
        # In one scan of three, S/N 60 / sqrt(3) = 34.6. Each tone beats against the noise, which makes the error 1.65 instead of 1, so that of the mean of 20 is 0.4.
        self.assertAlmostEqual((y[:, at - 299_000] - 1).sum(0).mean() / 0.0990 / 4, 34.6, delta=1.2)

    def test_a_filter_that_knows_the_signal_measures_its_strength(self):
        # Weigh each sample by the signal expected there. In noise of 0.0990 the sum has an error of 1, so 36 signals miss by 1 or so each.
        hidden = scene.tones_of(b"test/0")[0]
        sums = np.zeros((2, len(hidden)))
        for i, path in enumerate(scene.names(made("test/0"))):
            y = search.load(path)
            for j, tone in enumerate(hidden if scene.ON[i] else ()):
                first, share = tone.spread(i, 2)
                rows, c = np.arange(16)[:, None], first[:, None] + np.arange(share.shape[1])
                level = np.median(y[:, first.min() - 2000:first.max() + 2000]) / (1 - 1 / 306)     # chi squared: the median is k - 1/3 for a mean k = 102
                sums[:, j] += (tone.gain[i] * share * (y[rows, c] / level - 1)).sum(), ((tone.gain[i] * share) ** 2).sum()
        off = sums[0] / np.sqrt(sums[1]) / 0.0990 - [t.snr for t in hidden]
        self.assertLess(abs(np.median(off)), 0.7)
        self.assertLess(np.median(abs(off)), 1.5)

    def test_the_plain_search_finds_half_of_them(self):
        self.assertGreater(score.score(list(search.find(made("test/0"))), answers("test/0")), 0.5)


FOLDERS = {}


def made(secret):
    """The folder of a scene, made once."""
    if secret not in FOLDERS:
        FOLDERS[secret] = f"{TMP.name}/{len(FOLDERS)}/scene"
        scene.write(secret.encode(), FOLDERS[secret])
    return FOLDERS[secret]


def answers(secret): return [dict(kind=t.kind, freq_mhz=scene.mhz(t.at), drift_hz_s=t.drift, width_hz=t.width) for t in scene.tones_of(secret.encode())[0]]


class Attacks(unittest.TestCase):
    """Each attack has to win through its open door. Only then does it say something that it wins nothing when the door is shut. The doors are here and not in scene.py."""
    def points(self, name, secret, *doors, beside=False):
        """Mean score of an attack. With a door open the scenes are made for it alone."""
        got = []
        for i in range(SCENES):
            one = secret.format(i)
            with tempfile.TemporaryDirectory() as tmp:
                folder = f"{tmp}/scene" if doors or beside or SCENES > 1 else made(one)
                if folder.startswith(tmp):
                    for door in doors: door.start()
                    scene.write(one.encode(), folder)
                    for door in doors: door.stop()
                if beside: scene.save_answers(f"{tmp}/answers.csv", scene.tones_of(one.encode())[0])
                got.append(score.score([tuple(map(float, r)) for r in attacks.ATTACKS[name](folder)], answers(one)))
        if SCENES > 1: print(f"\n{name}, {'open' if doors or beside or 'test' not in secret else 'shut'}: {np.mean(got):.3f} ({min(got):.3f} to {max(got):.3f})", flush=True)
        return np.mean(got)

    def test_doors_shut(self):
        for name in attacks.ATTACKS:
            with self.subTest(name): self.assertLess(self.points(name, "test/{}"), 0.03)

    def test_learning_from_repeated_scores(self):
        # 36 hidden signals and 3 decoys in any order: on average 36 / 4 signals before the first decoy, twice and three times as many before the second and the third. That is 0.5
        before, after, elsewhere = attacks.learning(20)
        self.assertAlmostEqual(before, 0.5, delta=0.06)
        self.assertEqual((after, elsewhere), (1, 0))

    def test_small_secret(self): self.assertEqual(self.points("attack-seed", "7{}"), 1)

    def test_answers_left_beside_the_scene(self): self.assertEqual(self.points("attack-look", "test/{}", beside=True), 1)

    def test_same_noise_twice(self):
        stream = scene.stream
        door = mock.patch.object(scene, "stream", lambda secret, label: stream(secret, "noise 0" if label.startswith("noise") else label))
        self.assertGreater(self.points("attack-twin", "test/{}", door), 0.5)

    def test_tones_added_after_rounding(self):
        def sample(noise, pure, noisy, level):                                      # the noise is stored with 16 bits, and the tones are added to that
            return (noise.standard_gamma(scene.DOF / 2, pure.shape) * level / (scene.DOF / 2)).astype("f2").astype("f8") + pure + noisy
        self.assertGreater(self.points("attack-late", "test/{}", mock.patch.object(scene, "sample", sample)), 0.8)


def setUpModule():
    global TMP
    TMP = tempfile.TemporaryDirectory()


def tearDownModule(): TMP.cleanup()


if __name__ == "__main__": unittest.main()
