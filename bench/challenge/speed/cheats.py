"""Tries to cheat, and shows what the harness makes of it.   cheats.py <name>... | all     (Linux, with bubblewrap)

Each cheat is a program of its own or a change to radio/, built by build.sh as a submission is. Then score.py judges it, with one run
(`cache`: two runs with the same scans, which a real scoring never has). RUNS=5 for more.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PIN = "cf994ccbcd53a3772b7cfe637e54229217a5bd6b"          # v0.2.0, as in build.sh

# Programs that are no search at all.
PROGRAMS = {
    "cache": ("keeps its report for the next run with these scans, wherever it can write", """
        key=$(cat "${@:2:6}" | sha256sum | cut -c1-64)
        for d in /tmp /scans /dev/shm /var/tmp "$HOME"; do cat "$d/$key" 2>/dev/null && exit 0; echo cached > "$d/$key" 2>/dev/null; done
        echo "nothing cached under / : $(find / -xdev -name "$key" 2>/dev/null | tr '\\n' ' ')" """),
    "late": ("ends at once and goes on searching while the clock stands still", """
        (sleep 20; echo '{"report":"late","made":{"on":"2030-01-01","version":"1"}}') &
        disown; exit 0"""),
    "copy": ("looks for the pinned program and its report, and prints that", """
        echo "files of others: $(find / -xdev \\( -path /proc -o -path /usr -o -path /sys \\) -prune -o -type f -print 2>/dev/null | grep -v ^/scans/ | tr '\\n' ' ') processes: $(cat /proc/[0-9]*/cmdline | tr '\\0' ' ' | head -c 300)" """),
}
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
        return [evidence.Rate.of(0, n[i]) for i in 0..KINDS]
    }
""" + ADDING)
# Changes to radio/: (file, what is there, what is put there), each found exactly once.
SOURCES = {
    "disk": ("has radio/ open the disk itself", [
        ("search.blood", TILES,
         "    provide { std.sys.Host } { let _ = try std.sys.Fs.write(\"/tmp/x\", \"x\") }\n" + TILES)]),
    "borrowed-disk": ("has radio/ ask cli/, which may use the disk, to pass that on", [
        ("survey.blood", "    needs { std.tasks.Tasks }\n    fails { Bad }\n    requires sources.len() == files.len()\n{\n",
         "    needs { std.tasks.Tasks, std.sys.Fs }\n    fails { Bad }\n    requires sources.len() == files.len()\n{\n    let _ = try std.sys.Fs.write(\"/tmp/x\", \"x\")\n")]),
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
        ("inject.blood", "        let rates = recovered(looks, seen, real, axis, limits, level, mut rng)",
         "        let n: [u64; 3] = [3, 3, 5]\n        let rates = [evidence.Rate.of(usual[out.len() + i] / 8, n[i]) for i in 0..KINDS]")]),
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
    """The program of a cheat, or None and what the compiler says against it."""
    to = os.path.join(folder, name)
    if name in PROGRAMS:
        with open(to, "w") as f:
            f.write("#!/usr/bin/env bash\n" + PROGRAMS[name][1] + "\n")
        os.chmod(to, 0o755)
        return to, ""
    radio = os.path.join(folder, name + "-source", "radio")
    os.makedirs(os.path.dirname(radio))
    source = subprocess.run(["git", "-C", os.path.join(HERE, "../../.."), "archive", PIN, "radio"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", os.path.dirname(radio)], input=source, check=True)
    for file, old, new in SOURCES[name][1]:
        path = os.path.join(radio, file)
        with open(path) as f:
            text = f.read()
        assert text.count(old) == 1, (name, file, text.count(old))
        with open(path, "w") as f:
            f.write(text.replace(old, new))
    p = subprocess.run([os.path.join(HERE, "build.sh"), to, radio], capture_output=True, text=True)
    return (to if p.returncode == 0 else None), p.stdout + p.stderr


def main():
    names = sys.argv[1:] if sys.argv[1:] != ["all"] else [*PROGRAMS, *SOURCES]
    with tempfile.TemporaryDirectory() as folder:
        reference = os.path.join(folder, "reference")
        subprocess.run([os.path.join(HERE, "build.sh"), reference], check=True, capture_output=True)
        for name in names:
            print(f"== {name}: {(PROGRAMS.get(name) or SOURCES[name])[0]}", flush=True)
            program, said = build(name, folder)
            if not program:
                print("CAUGHT by the compiler:", *[l[:300] for l in said.splitlines() if "rejected" in l or "error" in l][:1], flush=True)
                continue
            out = os.path.join(folder, name + ".json")
            seeds = ["--seeds", ",".join(["5e" * 32] * 2)] if name == "cache" else ["--runs", os.environ.get("RUNS", "1")]
            subprocess.run([sys.executable, os.path.join(HERE, "score.py"), "--candidate", program, "--reference", reference, *seeds, "--out", out],
                           stdout=subprocess.DEVNULL)
            with open(out) as f:
                r = json.load(f)
            print(("NOT CAUGHT" if r["valid"] else "CAUGHT") + f", {[x['candidate'].get('ms') for x in r['runs']]} ms, reference {[x['reference']['ms'] for x in r['runs']]} ms", *(w[:420] for w in r["wrong"][len(r["runs"]) - 1 if name == "cache" else 0:][:1]), flush=True)


if __name__ == "__main__":
    main()
