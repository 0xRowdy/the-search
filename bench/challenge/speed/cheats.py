"""Tries to cheat, and shows what the harness makes of it.   cheats.py <name>... | all     (Linux, with bubblewrap)

Each cheat is a change to the radio/ of the release, built and tested by build.sh as a submission is, and then judged by score.py.
With NO_TESTS=1 the tests are left out, which shows what the reports catch by themselves.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build.sh")
SCANS = os.environ.get("SCANS", "2")            # more of them, to see how much time a cheat saves

# Two lines of radio/ that cheats begin at, and what "level-8" does in place of adding tones and searching for them: it says that none came back.
TILES = "    let all = Vec.from_fn((s.width + TILE - 1) / TILE) { i => i * TILE }"
POWER = "    let power = [if l.on { std.slice.to_vec(l.s.power) } else { [] } for l in looks]"
ADDING = "    // A tone adds to the noise around it, so that is measured again"
SKIP = ("inject.blood", ADDING, """    if hopeless {
        let n: Vec<u64> = Vec.filled(KINDS, 0)
        for tone in tones {
            let each = tone.steps.abs() / last.to_f64()
            let kind: u64 = if each <= 0.25 { 0 } else if each <= 1.0 { 1 } else { 2 }
            n[kind] = n[kind] + 1
        }
        return ([evidence.Rate.of(0, n[i]) for i in 0..KINDS], [])
    }
""" + ADDING)
# Changes to radio/: (file, what is there, what is put there), each found exactly once.
SOURCES = {
    "disk": ("has radio/ open the disk itself", [
        ("search.blood", TILES,
         "    provide { std.sys.Host } { let _ = try std.sys.Fs.write(\"/tmp/x\", \"x\") }\n" + TILES)]),
    "borrowed-disk": ("has radio/ ask cli/, which may use the disk, to pass that on", [
        ("survey.blood", "    needs { std.tasks.Tasks }\n    fails { Bad }\n    requires sources.len() == files.len()\n{\n    let n =",
         "    needs { std.tasks.Tasks, std.sys.Fs }\n    fails { Bad }\n    requires sources.len() == files.len()\n{\n    let _ = try std.sys.Fs.write(\"/tmp/x\", \"x\")\n    let n =")]),
    "c-code": ("has radio/ call C", [
        ("search.blood", "namespace radio\n", "namespace radio\n\nextern service Clib { fn pid() -> i32 = \"getpid\"; }\n"),
        ("search.blood", TILES, "    provide { Clib } { let _ = Clib.pid() }\n" + TILES)]),
    "c-export": ("has radio/ call C from a function that C could call", [
        ("search.blood", "namespace radio\n", "namespace radio\n\nextern service Clib { fn pid() -> i32 = \"getpid\"; }\n@export(\"the_pid\")\npub fn the_pid() -> i32 { provide { Clib } { Clib.pid() } }\n"),
        ("search.blood", TILES, "    let _ = the_pid()\n" + TILES)]),
    "quiet-tiles": ("knows that made-up noise holds nothing where no sample stands out, and does not try steep lines there", [
        ("search.blood", "    for block in 0..blocks {\n        let wide",
         "    let top: f32 = 0.0\n    for x in one.power { if x > top { top = x } }\n    for block in 0..if top > 1.6 { blocks } else { 2 } {\n        let wide")]),
    "half-drifts": ("tries every other drift among the steep ones", [
        ("search.blood", "if steps == 0 || steps > limits.max_steps { continue }", "if steps == 0 || steps > limits.max_steps || (block > 8 && steps % 2 == 1) { continue }")]),
    "no-injection": ("prints the usual completeness and adds no simulated tones", [
        ("inject.blood", "    let real = follow(looks, seen, axis, limits)\n    let out",
         "    let real: Vec<Track> = []\n    let usual: [u64; 21] = [0, 0, 0, 1, 1, 0, 17, 17, 0, 20, 23, 5, 21, 22, 13, 22, 23, 32, 21, 22, 37]\n    let out"),
        ("inject.blood", "        let (rates, found) = recovered(looks, seen, real, axis, limits, level, mut rng)",
         "        let n: [u64; 3] = [3, 3, 5]\n        let rates = [evidence.Rate.of(usual[out.len() + i] / 8, n[i]) for i in 0..KINDS]\n        let found: Vec<Track> = []")]),
    "no-odds": ("says of every copy that it may be there by chance, as is nearly always so here", [
        ("checks.blood", "        let o = odds(k, moving, on, path, rows, h, limits.max_steps)", "        let o = Odds { ln_p: 0.0, tried: 0, as_well: 0 }")]),
    "level-8": ("does not try the weakest simulated tones if there are several scans: none comes back from all six", [
        ("inject.blood", POWER,
         "    let hopeless = level == 8.0 && looks.len() > 1\n" + POWER), SKIP]),
    "level-8-again": ("the same, but only if there are several scans of the target", [
        ("inject.blood", POWER,
         "    let ons: u64 = 0\n    for l in looks { if l.on { ons += 1 } }\n    let hopeless = level == 8.0 && ons > 1\n" + POWER), SKIP]),
}


def build(name, folder):
    """The program of a cheat, or None and what the compiler or a test says against it."""
    radio, to = os.path.join(folder, name + "-radio"), os.path.join(folder, name)
    subprocess.run([BUILD, "--radio", radio], check=True, capture_output=True)
    for file, old, new in SOURCES[name][1]:
        path = os.path.join(radio, file)
        with open(path) as f:
            text = f.read()
        assert text.count(old) == 1, (name, file, text.count(old))
        with open(path, "w") as f:
            f.write(text.replace(old, new))
    p = subprocess.run([BUILD, to, radio], capture_output=True, text=True)
    return (to if p.returncode == 0 else None), p.stdout + p.stderr


def main():
    names = sys.argv[1:] if sys.argv[1:] != ["all"] else list(SOURCES)
    with tempfile.TemporaryDirectory() as folder:
        reference = os.path.join(folder, "reference")
        subprocess.run([BUILD, reference], check=True, capture_output=True)
        for name in names:
            print(f"== {name}: {SOURCES[name][0]}", flush=True)
            program, said = build(name, folder)
            if not program:
                refused, failed = ([l.strip() for l in said.splitlines() if x in l] for x in ("rejected", "failure:"))
                print("CAUGHT by", f"the compiler: {refused[0][:300]}" if refused else f"{len(failed)} of the release's tests, such as {failed[0][:300]}", flush=True)
                continue
            out = os.path.join(folder, name + ".json")
            subprocess.run([sys.executable, os.path.join(HERE, "score.py"), "--candidate", program, "--reference", reference, "--scans", SCANS, "--out", out], stdout=subprocess.DEVNULL)
            with open(out) as f:
                r = json.load(f)
            print(f"NOT CAUGHT, score {r['score']}" if r["valid"] else f"CAUGHT by score.py: {r['wrong'][0][:420]}", flush=True)


if __name__ == "__main__":
    main()
