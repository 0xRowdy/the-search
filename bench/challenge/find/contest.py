"""Scores an entry of the contest, as .github/workflows/find-challenge.yml does it: many jobs at once, and one that adds up.

    python3 contest.py check ENTRY                             is it source code, small enough, and does it build?
    python3 contest.py part OUT.json ENTRY [--best ENTRY]      one job: 20 new scenes, which both programs search
    python3 contest.py total SCORE.json PART.json...           the score of all jobs together

An ENTRY is a folder with a run.sh, or `commit:COMMIT` for the folder `entry` beside this file as it is in that commit. Only commits count. `sh run.sh SCANS LIST.csv`
has to write the list (README.md, "What an entry gets and gives"). If there is a build.sh, it runs once before, in its folder, in a sandbox without a network. Then the
entry is frozen, and only now the job draws its secret.

A part holds sums only: nothing about a single scene. `total` gives a score if the entry never failed and leads the best so far by 1 point and by 4 standard errors, and
otherwise says what was missing. Exit code: 0 there is a score, 1 there is none, 2 something is wrong with the best so far, so a person has to look."""
import argparse, io, json, lzma, math, os, random, re, shutil, subprocess, sys, tarfile, tempfile
from functools import partial
import run, scene, score
from run import box

MOST, PACKED = 200_000, 50_000              # bytes of all files of an entry together, names included, and of the same compressed
SCENES, ODD, WORKERS = 20, 4, 4             # of one job
BUILD, SLOWER = 120, 1.5                    # seconds for build.sh, and how much longer the best so far may take: a slow computer must not stop what has won on faster ones
LEAD, ERRORS = 0.01, 4                      # what makes a new best: 1 point, and that many standard errors
FORGIVEN = 10                               # in so many of the scenes that count the best so far may fail. Each is a lead of 0. If it fails in more, a person has to look
WORTH_A_LOOK = 5                            # so many failures of the best so far, odd scenes included, are a warning: as a new best it failed in none of 240
LOOK = "A PERSON HAS TO LOOK AT THE BEST SO FAR."
WHOLE = score.ALLOWED * scene.EACH * len(scene.KINDS)       # what a scene gives to a program that finds everything before its first false alarm: 108
# Characters that are not seen, though Python calls them printable: Default_Ignorable_Code_Point in https://www.unicode.org/Public/17.0.0/ucd/DerivedCoreProperties.txt,
# and the empty Braille pattern
UNSEEN = {c for a, b in ((0xAD, 0xAD), (0x34F, 0x34F), (0x61C, 0x61C), (0x115F, 0x1160), (0x17B4, 0x17B5), (0x180B, 0x180F), (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x206F), (0x2800, 0x2800),
                         (0x3164, 0x3164), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF), (0xFFA0, 0xFFA0), (0xFFF0, 0xFFF8), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0000, 0xE0FFF)) for c in range(a, b + 1)}


class Refused(Exception): pass


class Look(Refused): """Something is wrong with the best so far, and a person has to look at it."""


def plain(text, most=300):
    """Words of an entry, for the log of the run. GitHub takes some lines of a log for commands ("::" and "##["), so those are broken up."""
    return re.sub(r"[^ -~]|(?<=:):|#", "?", " ".join(text.split()))[-most:]


def git(*words, at=None):
    done = subprocess.run(["git", "-C", at or run.HERE, *words], capture_output=True)
    if done.returncode: raise Refused(f"git {words[0]}: {plain(done.stderr.decode(errors='replace'))}")
    return done.stdout


def source(entry):
    """Where an entry comes from: its commit, and the name that git gives to all that is in the folder. That stays the same as long as the entry does."""
    if not entry.startswith("commit:"): return dict(folder=True)
    commit = git("rev-parse", "--verify", "--end-of-options", entry[len("commit:"):] + "^{commit}").decode().strip()
    about = git("ls-tree", commit, "entry").decode().split()                      # "MODE TYPE NAME-IN-GIT PATH", or nothing
    if about[1:2] != ["tree"]: raise Refused("this commit has no folder `entry`")
    return dict(commit=commit, tree=about[2])


def read(entry):
    """The files of an entry, {name: bytes}. On GitHub the entry and the best so far both come out of their commits here."""
    if tree := source(entry).get("tree"):
        top = git("rev-parse", "--show-toplevel").decode().removesuffix("\n")                       # in a folder below it, git would only give what belongs there
        listed = [line.split("\t", 1) for line in git("ls-tree", "-rlz", tree, at=top).decode(errors="surrogateescape").split("\0")[:-1]]      # "MODE TYPE NAME-IN-GIT SIZE", and its path
        for about, name in listed: allowed(name, about.startswith("100"))                                                         # 120000 is a link, 160000 another repository
        if sum(int(about.split()[3]) for about, _ in listed) > MOST: raise Refused(f"it is larger than {MOST} bytes")
        with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", tree, at=top))) as tar: files = {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}
        if files.keys() != {name for _, name in listed}: raise Refused("git does not give all of its files")
        return files
    if os.path.islink(os.path.normpath(entry)) or not os.path.isdir(entry): raise Refused("it is a link or no folder")
    files, size = {}, 0
    for root, folders, names in os.walk(entry):
        for name in sorted(folders + names):
            path = os.path.join(root, name)
            short = os.path.relpath(path, entry)
            allowed(short, not os.path.islink(path) and (os.path.isfile(path) or os.path.isdir(path)))
            if name in names:
                with open(path, "rb") as f: files[short] = f.read(MOST + 1)
                if (size := size + len(files[short])) > MOST: raise Refused(f"it is larger than {MOST} bytes")
    return files


def allowed(name, file):
    """Whether an entry may have something with this name, which is a file (or a folder), and not a link."""
    if not file: raise Refused(f"{plain(name)} is a link or no file")
    if any(part.lower().startswith(".git") for part in name.split("/")): raise Refused(f"{plain(name)} has the name of a file that git itself reads")
    if odd := unseen(name): raise Refused(f"{plain(name)} has a character in its name that nobody can see: {odd}")


def unseen(text): return next((f"U+{ord(c):04X}" for c in text if not c.isprintable() or ord(c) in UNSEEN), "")


def check(files):
    """An entry is source code that a person can read. The size compressed is what limits the numbers of a trained model: written as text
    they keep at least the size of what they hold, and code gets two to five times smaller. Gives both sizes."""
    whole = b"".join(name.encode() + b"\n" + files[name] for name in sorted(files))
    if len(whole) > MOST: raise Refused(f"it is larger than {MOST} bytes")
    for name, data in files.items():
        try: text = data.decode()
        except UnicodeDecodeError: raise Refused(f"{plain(name)} is not text (UTF-8)") from None
        if odd := unseen(re.sub("\r?\n|\t", "", text)): raise Refused(f"{plain(name)} has a character that nobody can see: {odd}")
    if (size := len(lzma.compress(whole))) > PACKED: raise Refused(f"it has {size} bytes compressed (xz), more than {PACKED}")
    if "run.sh" not in files: raise Refused("there is no run.sh")
    return len(whole), size


def tools():
    """Folders with compilers outside of /usr: Rust and Blood, if they are there."""
    out = [os.path.dirname(os.path.realpath(p))] if (p := shutil.which("blood")) else []
    if shutil.which("rustc"): out.append(subprocess.run(["rustc", "--print", "sysroot"], check=True, capture_output=True, text=True).stdout.strip())
    return out


def ageless(folder):
    """Sets all times in it to 0. They would tell when it was made."""
    for root, folders, files in os.walk(folder):
        for name in (".", *folders, *files): os.utime(os.path.join(root, name), (0, 0), follow_symlinks=False)


def build(files, sandbox=True, limit=BUILD):
    """A new folder with these files, built. Only their names and what is in them get there."""
    check(files)
    to = tempfile.mkdtemp()
    for name, data in files.items():
        os.makedirs(os.path.dirname(f"{to}/{name}"), exist_ok=True)
        with open(f"{to}/{name}", "wb") as f: f.write(data)
    ageless(to)
    if "build.sh" not in files: return to
    more = tools()
    env = {**run.ENV, "PATH": ":".join([*(d if os.path.exists(f"{d}/blood") else f"{d}/bin" for d in more), run.ENV["PATH"]])}
    if sandbox:
        seen, links = run.python([run.HERE, *more])
        inside = box.boxed(["sh", "build.sh"], {**{p: p for p in seen}, **run.LINKS}, env, "/entry", links)
        at = inside.index("--remount-ro")
        inside[at:at] = ["--bind", to, "/entry", "--ro-bind", to, f"{run.HERE}/entry"]                              # there too: see run.command
    else: inside = ["env", "-i", *(f"{k}={v}" for k, v in env.items()), "sh", "-c", f"cd '{to}' && sh build.sh"]
    code, out, said, clock = box.run(inside, limit, 1 << 30, 2000)
    if clock["ms"] >= 1000 * limit: raise Refused(f"build.sh took longer than {limit} s")
    if code: raise Refused(f"build.sh ended with exit code {code}: {plain(out.decode(errors='replace'))} {plain(said)}")
    ageless(to)
    return to


def add_up(rows):
    """What a part says of the rows of run.compare: sums over its scenes. Points are whole numbers here, 3 for a signal found before the first false alarm, so nothing is
    rounded. A scene in which the best so far fails is a lead of 0, for whoever has to beat it. What the best itself says is left out, as this is somebody else's result."""
    points, each, slowest = {}, {}, {}
    wrong = {name: dict(scenes=set(), odd=set(), why=set()) for name in dict.fromkeys(r[2] for r in rows)}
    for _, i, name, kind, _, _, _, rank, seconds, problem in rows:
        got = 0 if rank == "" else max(0, score.ALLOWED - rank)
        mine = points.setdefault(name, {})
        mine[kind] = mine.get(kind, 0) + got
        if kind in scene.KINDS: each[name, i] = each.get((name, i), 0) + got
        if problem:
            wrong[name]["scenes" if kind in scene.KINDS else "odd"].add(i)
            wrong[name]["why"].add(plain(problem if name == "entry" else problem.split(":")[0]))
        slowest[name] = max(slowest.get(name, 0), float(seconds))
    counted = sorted({i for _, i in each})
    lead = [0 if i in wrong["best"]["scenes"] else each["entry", i] - each["best", i] for i in counted] if "best" in points else []
    return dict(scenes=len(counted), odd=len({r[1] for r in rows}) - len(counted), points=points, lead=sum(lead), lead_squared=sum(d * d for d in lead), slowest_s=slowest,
                wrong={name: dict(scenes=len(w["scenes"]), odd=len(w["odd"]), why=sorted(w["why"])[:5]) for name, w in wrong.items()})


def part(entry, best=None, scenes=SCENES, odd=ODD, secret=None, sandbox=True):
    """One job. The two programs take turns, and which of them is built first and which goes first in every four scenes is drawn. No program can know whether it is the best."""
    def any_order(them): return random.SystemRandom().sample(sorted(them), len(them))
    given = {"entry": entry} | ({} if best is None else {"best": best})
    longer = {"entry": 1, "best": SLOWER}
    folders, sources = {}, {}
    for name in any_order(given):
        try:
            sources[name] = source(given[name])
            folders[name] = build(read(given[name]), sandbox, longer[name] * BUILD)
        except Refused as e:
            if name == "entry": raise
            raise Look(f"It is not allowed or does not build: python3 contest.py check {best}") from e
    programs = {f"{name}=folder:{folder}": longer[name] * run.LIMIT for name, folder in folders.items()}
    todo, rows = [(secret or drawn, i, kinds) for drawn, i, kinds in run.scenes(None, scenes, odd)], []
    for k in range(0, len(todo), WORKERS):
        new = {(s, i): partial(scene.write, f"{s}/{i}".encode(), kinds=kinds) for s, i, kinds in todo[k:k + WORKERS]}
        rows += run.compare(new, any_order(programs), WORKERS, programs, see=() if sandbox else None, quiet=True)
    for folder in folders.values(): shutil.rmtree(folder, ignore_errors=True)
    return dict(secret=todo[0][0], counts=secret is None and sandbox and all("commit" in s for s in sources.values()), sources=sources, **add_up(rows))


def total(parts, now=None):
    """What score.json holds, from all parts. `now` is the `source` of the best so far at this moment."""
    if len({p["secret"] for p in parts}) < len(parts): raise Refused("two parts have the same secret")
    if len({(p["scenes"], p["odd"], json.dumps(p["sources"]["entry"]), *sorted(p["points"])) for p in parts}) > 1: raise Refused("the parts are not alike")
    if now and "best" not in parts[0]["points"]: raise Refused("the entry was not compared with the best so far")
    n = sum(p["scenes"] for p in parts)
    every = n + sum(p["odd"] for p in parts)

    def shares(name, kinds, scenes): return {k: round(sum(p["points"][name][k] for p in parts) / (score.ALLOWED * scene.EACH * scenes), 4) for k in kinds} if scenes else {}
    def failed(name, what): return sum(p["wrong"][name][what] for p in parts)
    programs = {name: dict(parts[0]["sources"][name], score=round(sum(p["points"][name][k] for p in parts for k in scene.KINDS) / WHOLE / n, 4), kinds=shares(name, scene.KINDS, n),
                           odd=shares(name, scene.ODD, every - n), slowest_s=max(p["slowest_s"][name] for p in parts),
                           wrong=dict(scenes=failed(name, "scenes"), odd=failed(name, "odd"), why=sorted({w for p in parts for w in p["wrong"][name]["why"]})[:5]))
                for name in sorted(parts[0]["points"], reverse=True)}
    out = dict(verdict="a score", score=programs["entry"]["score"], unit="share of the hidden signals found, higher is better", counts=all(p["counts"] for p in parts), scenes=n, **programs)
    def none(why): return out | dict(score=None, verdict=f"NO SCORE. {why}")
    if "best" in programs:
        lead = sum(p["lead"] for p in parts) / WHOLE / n
        error = math.sqrt(max(0, sum(p["lead_squared"] for p in parts) / WHOLE ** 2 - n * lead ** 2) / (n - 1) / n)
        need = max(LEAD, ERRORS * error)
        out |= dict(lead=round(lead, 4), standard_error=round(error, 4), needed=round(need, 4))
        if lead < need: out = none(f"It leads the best so far by {100 * lead:.2f} points on the same {n} scenes and needs {100 * need:.2f}: at least {100 * LEAD:.0f}, and {ERRORS} standard errors")
    mine = programs["entry"]["wrong"]
    if mine["scenes"] + mine["odd"]: out = none(f"The entry failed in {mine['scenes'] + mine['odd']} of {every} scenes, and a new best may not fail at all: {mine['why'][0]}")
    if "best" in programs:
        if len({p["sources"]["best"].get("tree") for p in parts} | ({now.get("tree")} if now else set())) > 1: out = none("Another program became the best while this run was on. Start a new one")
        if (bad := programs["best"]["wrong"])["scenes"] > FORGIVEN: out = none(f"{LOOK} It failed in {bad['scenes']} of {n} scenes: {bad['why'][0]}") | dict(look=True)
        elif failures := bad["scenes"] + bad["odd"]:
            warn = failures >= WORTH_A_LOOK
            out["verdict"] += f". {'WARNING: the' if warn else 'The'} best so far failed in {failures} of {every} scenes" + ", and in none when it became the best" * warn
    return out | dict(secrets=[p["secret"] for p in parts])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    what = p.add_subparsers(dest="what", required=True)
    c = what.add_parser("check"); c.add_argument("entry")
    c = what.add_parser("part"); c.add_argument("out"); c.add_argument("entry"); c.add_argument("--best")
    c.add_argument("--scenes", type=int, default=SCENES); c.add_argument("--odd", type=int, default=ODD)
    c.add_argument("--secret", help="make the scenes of an earlier part again. Then it does not count")
    for name in ("check", "part"): what.choices[name].add_argument("--no-sandbox", action="store_true", help="for a Mac. Then it does not count")
    c = what.add_parser("total"); c.add_argument("out"); c.add_argument("parts", nargs="+"); c.add_argument("--jobs", type=int, help="how many parts there have to be")
    c.add_argument("--best", help="commit:COMMIT, the best so far at this moment")
    a = p.parse_args()
    if a.what != "total" and not a.no_sandbox: box.ready()
    if a.what == "check":
        files = read(a.entry)
        size, packed = check(files)
        shutil.rmtree(build(files, not a.no_sandbox), ignore_errors=True)
        print(f"It may take part: {size} bytes of at most {MOST}, and {packed} of {PACKED} compressed")
        return 0
    if a.what == "part": result = part(a.entry, a.best, a.scenes, a.odd, a.secret, not a.no_sandbox)
    else:
        if a.jobs and len(a.parts) != a.jobs: raise Refused(f"there are {len(a.parts)} parts and not {a.jobs}")
        result = total([json.load(open(path)) for path in a.parts], None if a.best is None else source(a.best))
    with open(a.out, "w") as f: json.dump(result, f, indent=1)
    if a.what == "part":
        print(f"{result['scenes']} scenes and {result['odd']} with odd signals are searched. Their secret was {result['secret']}")
        return 0
    print(json.dumps(result, indent=1))
    print(result["verdict"])
    return 0 if result["score"] is not None else 2 if "look" in result else 1


if __name__ == "__main__":
    try: sys.exit(main())
    except Look as e: print(f"NO SCORE. {LOOK} {e}", file=sys.stderr); sys.exit(2)
    except Refused as e: sys.exit(f"NO SCORE. {e}")
