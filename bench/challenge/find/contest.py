"""Scores an entry of the contest, as .github/workflows/find-challenge.yml does it: many jobs at once, and one that adds up.

    python3 contest.py check FOLDER                              is it source code, small enough, and does it build?
    python3 contest.py part OUT.json FOLDER [--best FOLDER]      one job: 20 new scenes, which both programs search
    python3 contest.py total SCORE.json PART.json...             the score of all jobs together

An entry is a folder with a run.sh. `sh run.sh SCANS LIST.csv` has to write the list (README.md, "What an entry gets and gives"). If there is a build.sh, it runs
once before, in its folder, in a sandbox without a network. Then the entry is frozen, and only now the job draws its secret.

A part holds sums only: nothing about a single scene. `total` gives a score if the entry leads the best so far by 1 point and by 4 standard errors, and otherwise says
by how much it missed that. Exit code: 0 there is a score, 1 there is none, 2 something went wrong with the best so far, so a person has to look."""
import argparse, json, lzma, math, os, random, re, shutil, subprocess, sys, tempfile
from functools import partial
import run, scene, score
from run import box

MOST, PACKED = 200_000, 50_000              # bytes of all files of an entry together, and of the same compressed
SCENES, ODD, WORKERS = 20, 4, 4             # of one job
BUILD, SLOWER = 120, 1.5                    # seconds for build.sh, and how much longer the best so far may take: a slow computer must not stop what has won on faster ones
LEAD, ERRORS = 0.01, 4                      # what makes a new best: 1 point, and that many standard errors
WHOLE = score.ALLOWED * scene.EACH * len(scene.KINDS)       # what a scene gives to a program that finds everything before its first false alarm: 108


class Refused(Exception): pass


def plain(text, most=300):
    """Words of an entry, for the log of the run. GitHub takes some lines of a log for commands ("::" and "##["), so those are broken up."""
    return re.sub(r"[^ -~]|(?<=:):|#", "?", " ".join(text.split()))[-most:]


def check(folder):
    """An entry is source code that a person can read. The size compressed is what limits the numbers of a trained model: written as text
    they keep at least the size of what they hold, and code gets two to five times smaller."""
    whole = b""
    for root, folders, files in os.walk(folder):
        folders.sort()
        for name in sorted(folders + files):
            path = os.path.join(root, name)
            short = plain(os.path.relpath(path, folder))
            if os.path.islink(path) or not (os.path.isfile(path) or os.path.isdir(path)): raise Refused(f"{short} is a link or no file")
            if name in folders: continue
            with open(path, "rb") as f: data = f.read(MOST + 1)
            whole += name.encode(errors="replace") + b"\n" + data
            if len(whole) > MOST: raise Refused(f"it is larger than {MOST} bytes")
            try: odd = [c for c in data.decode() if not (c.isprintable() or c in "\n\r\t")]
            except UnicodeDecodeError: raise Refused(f"{short} is not text (UTF-8)") from None
            if odd: raise Refused(f"{short} has a character that nobody can see: U+{ord(odd[0]):04X}")
    if (size := len(lzma.compress(whole))) > PACKED: raise Refused(f"it has {size} bytes compressed (xz), more than {PACKED}")
    if not os.path.isfile(f"{folder}/run.sh"): raise Refused("there is no run.sh")
    return len(whole), size


def tools():
    """Folders with compilers outside of /usr: Rust and Blood, if they are there."""
    out = [os.path.dirname(os.path.realpath(p))] if (p := shutil.which("blood")) else []
    if shutil.which("rustc"): out.append(subprocess.run(["rustc", "--print", "sysroot"], check=True, capture_output=True, text=True).stdout.strip())
    return out


def build(folder, sandbox=True, limit=BUILD):
    """A copy of an entry, built. Its name and the times of its files tell nothing about where it came from."""
    check(folder)
    to = tempfile.mkdtemp()
    shutil.copytree(folder, to, copy_function=shutil.copyfile, dirs_exist_ok=True)
    if not os.path.exists(f"{to}/build.sh"): return to
    more = tools()
    env = {**run.ENV, "PATH": ":".join([*(d if os.path.exists(f"{d}/blood") else f"{d}/bin" for d in more), run.ENV["PATH"]])}
    if sandbox:
        seen, links = run.python([run.HERE, *more])
        inside = box.boxed(["sh", "build.sh"], {**{p: p for p in seen}, **run.LINKS}, env, "/entry", links)
        at = inside.index("--remount-ro")
        inside[at:at] = ["--bind", to, "/entry", "--ro-bind", to, f"{run.HERE}/entry"]                              # there too: see run.command
    else: inside = ["env", "-i", *(f"{k}={v}" for k, v in env.items()), "sh", "-c", f"cd '{to}' && sh build.sh"]
    code, out, said, clock = box.run(inside, limit, 1 << 30, 2000)
    print(f"build.sh took {clock['ms'] / 1000:.0f} s.", plain(out.decode(errors="replace")), plain(said), flush=True)
    if clock["ms"] >= 1000 * limit: raise Refused(f"build.sh took longer than {limit} s")
    if code: raise Refused(f"build.sh ended with exit code {code}")
    return to


def add_up(rows):
    """What a part says of the rows of run.compare: sums over its scenes. Points are whole numbers here, 3 for a signal found before the first false alarm, so nothing is
    rounded."""
    points, each, wrong, slowest = {}, {}, {}, {}
    for _, i, name, kind, _, _, _, rank, seconds, problem in rows:
        got = 0 if rank == "" else max(0, score.ALLOWED - rank)
        mine = points.setdefault(name, {})
        mine[kind] = mine.get(kind, 0) + got
        if kind in scene.KINDS: each[name, i] = each.get((name, i), 0) + got
        if problem: wrong.setdefault(name, {})[i] = plain(problem)
        slowest[name] = max(slowest.get(name, 0), float(seconds))
    counted = sorted({i for _, i in each})
    lead = [each["entry", i] - each["best", i] for i in counted] if "best" in points else []
    return dict(scenes=len(counted), odd=len({r[1] for r in rows}) - len(counted), points=points, lead=sum(lead), lead_squared=sum(d * d for d in lead), slowest_s=slowest,
                wrong={name: dict(scenes=len(w), why=sorted(set(w.values()))[:5]) for name, w in wrong.items()})


def part(entry, best=None, scenes=SCENES, odd=ODD, secret=None, sandbox=True):
    """One job. The two programs take turns, and which of them is built first and which goes first in every four scenes is drawn. No program can know whether it is the best."""
    def any_order(them): return random.SystemRandom().sample(sorted(them), len(them))
    given = {"entry": entry} | ({"best": best} if best else {})
    longer = {"entry": 1, "best": SLOWER}
    folders = {}
    for name in any_order(given):
        try: folders[name] = build(given[name], sandbox, longer[name] * BUILD)
        except Refused as e: raise Refused(f"The {name}{' so far' * (name == 'best')}: {e}") from None
    programs = {f"{name}=folder:{folder}": longer[name] * run.LIMIT for name, folder in folders.items()}
    todo, rows = [(secret or drawn, i, kinds) for drawn, i, kinds in run.scenes(None, scenes, odd)], []
    for k in range(0, len(todo), WORKERS):
        new = {(s, i): partial(scene.write, f"{s}/{i}".encode(), kinds=kinds) for s, i, kinds in todo[k:k + WORKERS]}
        rows += run.compare(new, any_order(programs), WORKERS, programs, see=() if sandbox else None, quiet=True)
    for folder in folders.values(): shutil.rmtree(folder)
    return dict(secret=todo[0][0], counts=secret is None and sandbox, **add_up(rows))


def total(parts):
    """What score.json holds, from all parts."""
    if len({p["secret"] for p in parts}) < len(parts): raise Refused("two parts have the same secret")
    if len({(p["scenes"], p["odd"], *sorted(p["points"])) for p in parts}) > 1: raise Refused("the parts are not alike")
    n = sum(p["scenes"] for p in parts)

    def shares(name, kinds, scenes): return {k: round(sum(p["points"][name][k] for p in parts) / (score.ALLOWED * scene.EACH * scenes), 4) for k in kinds} if scenes else {}
    programs = {name: dict(score=round(sum(p["points"][name][k] for p in parts for k in scene.KINDS) / WHOLE / n, 4), kinds=shares(name, scene.KINDS, n),
                           odd=shares(name, scene.ODD, sum(p["odd"] for p in parts)), slowest_s=max(p["slowest_s"][name] for p in parts),
                           wrong=dict(scenes=sum(p["wrong"].get(name, {}).get("scenes", 0) for p in parts), why=sorted({w for p in parts for w in p["wrong"].get(name, {}).get("why", [])})[:5]))
                for name in sorted(parts[0]["points"], reverse=True)}
    out = dict(verdict="a score", score=programs["entry"]["score"], unit="share of the hidden signals found, higher is better", counts=all(p["counts"] for p in parts), scenes=n, **programs)
    if "best" in programs:
        lead = sum(p["lead"] for p in parts) / WHOLE / n
        error = math.sqrt(max(0, sum(p["lead_squared"] for p in parts) / WHOLE ** 2 - n * lead ** 2) / (n - 1) / n)
        need = max(LEAD, ERRORS * error)
        out |= dict(lead=round(lead, 4), standard_error=round(error, 4), needed=round(need, 4))
        if lead < need:
            out |= dict(score=None, verdict=f"NO SCORE. It leads the best so far by {100 * lead:.2f} points on the same {n} scenes and needs {100 * need:.2f}: at least {100 * LEAD:.0f}, and {ERRORS} standard errors")
        if programs["best"]["wrong"]["scenes"]:
            out |= dict(score=None, verdict=f"NO SCORE. A PERSON HAS TO LOOK AT THE BEST SO FAR. Something went wrong with it: {programs['best']['wrong']['why'][0]}")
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
    a = p.parse_args()
    if a.what != "total" and not a.no_sandbox: box.ready()
    if a.what == "check":
        size, packed = check(a.entry)
        shutil.rmtree(build(a.entry, not a.no_sandbox))
        print(f"It may take part: {size} bytes of at most {MOST}, and {packed} of {PACKED} compressed")
        return 0
    if a.what == "part": result = part(a.entry, a.best, a.scenes, a.odd, a.secret, not a.no_sandbox)
    else:
        if a.jobs and len(a.parts) != a.jobs: raise Refused(f"there are {len(a.parts)} parts and not {a.jobs}")
        result = total([json.load(open(path)) for path in a.parts])
    with open(a.out, "w") as f: json.dump(result, f, indent=1)
    if a.what == "part":
        print(f"{result['scenes']} scenes and {result['odd']} with odd signals are searched. Their secret was {result['secret']}")
        return 0
    print(json.dumps(result, indent=1))
    print(result["verdict"])
    return 0 if result["score"] is not None else 2 if "PERSON" in result["verdict"] else 1


if __name__ == "__main__":
    try: sys.exit(main())
    except Refused as e: sys.exit(f"NO SCORE. {e}")
