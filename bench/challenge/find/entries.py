"""Existing programs, made to answer as an entry has to:  python3 entries.py NAME FOLDER LIST.csv

An entry gets a folder with 1.on.fil to 6.off.fil and writes a list of tones. Each function here only translates. NAME is one of ENTRIES, or
the-search:PATH for any build of The Search."""
import csv, glob, json, os, re, subprocess, sys, tempfile
import search


def the_search(folder, program):
    """Every tone it followed through the scans of the target, or found in all of them added up, that no check explains. That is what its report calls Unvetted or
    FollowUp. `off-source` has to be sure of a followed tone. Of one that only the sum shows it seldom can be, as that is too faint to be missed in the scans elsewhere."""
    files = sorted(glob.glob(f"{folder}/*.fil"))
    report = json.loads(subprocess.run([program, "radio", *files, "--simulated", "--json"], check=True, capture_output=True).stdout)["report"]
    for d in report["detections"]:
        said = {c["name"]: c["outcome"] for c in d["checks"]}
        added = d["summary"].startswith("Only in three scans added up")
        if said["off-source"] != "Survived" and not added or any(isinstance(o, str) and o == "Explained" for o in said.values()): continue
        yield re.search(r"[Aa] tone at (\S+) MHz drifting by (\S+) Hz/s, S/N ([\d.]+)", d["summary"]).groups()


def turboseti(folder, program, least="3", compare=True):
    """turboSETI at a low threshold on each scan, then its own comparison of ON and OFF scans at its strictest level (3)."""
    with tempfile.TemporaryDirectory() as tmp:
        for path in sorted(glob.glob(f"{folder}/*.fil")):
            subprocess.run([program, os.path.abspath(path), "-M", "4", "-s", least, "-g", "n", "-o", tmp, "-l", "warning"], check=True, capture_output=True, cwd=tmp)
        dats = sorted(glob.glob(f"{tmp}/*.dat"))
        with open(f"{tmp}/dats.lst", "w") as f: f.write("\n".join(dats) + "\n")
        if not compare:
            with open(dats[0]) as f: rows = [x.split("\t") for x in f if x[0] != "#" and x.strip()]
            yield from ((float(r[3]) - float(r[1]) * 9.13e-6, r[1], r[2]) for r in rows)
            return
        from turbo_seti.find_event.find_event_pipeline import find_event_pipeline
        find_event_pipeline(f"{tmp}/dats.lst", SNR_cut=float(least), filter_threshold=3, number_in_cadence=6, csv_name=f"{tmp}/events.csv", saving=True)
        if not os.path.exists(f"{tmp}/events.csv"): return
        with open(f"{tmp}/events.csv", newline="") as f: rows = list(csv.DictReader(f))
        events = {}
        for r in rows: events.setdefault(r["Hit_ID"], []).append(r)
        for rows in events.values():
            first = min(rows, key=lambda r: r["status"])                    # ON_table_1. Its frequency is that of the middle of the first spectrum
            yield float(first["Freq"]) - float(first["DriftRate"]) * 9.13e-6, first["DriftRate"], sum(float(r["SNR"]) for r in rows)


BENCH = os.environ.get("BENCH", os.path.expanduser("~/dev/bench-seti"))     # where bench/radio/install put the programs
ENTRIES = {
    "search": search.find,                                                  # the plain search here, the one to beat
    "the-search-0.2.0": lambda d: the_search(d, f"{BENCH}/envs/the-search-v0.2.0/the-search-8.0"),
    # the same program without its own test of completeness, which takes 5 of 6 parts of the time; and with other thresholds than S/N 8
    "the-search-0.2.0-quick": lambda d: the_search(d, f"{BENCH}/envs/the-search-v0.2.0/the-search-noinj-8.0"),
    "the-search-0.2.0-quick-at-10": lambda d: the_search(d, f"{BENCH}/envs/the-search-v0.2.0/the-search-noinj-10"),
    "the-search-0.2.0-at-7": lambda d: the_search(d, f"{BENCH}/envs/the-search-v0.2.0/the-search-7.0"),
    "the-search-0.2.0-at-6": lambda d: the_search(d, f"{BENCH}/envs/the-search-v0.2.0/the-search-6.0"),
    # an entry that does not look where the telescope points
    "turboseti-2.3.2-one-scan": lambda d: turboseti(d, f"{BENCH}/envs/turboseti/bin/turboSETI", "2", compare=False),
}
for snr in ("1.5", "2", "2.5", "3"):
    ENTRIES[f"turboseti-2.3.2-at-{snr}"] = lambda d, snr=snr: turboseti(d, f"{BENCH}/envs/turboseti/bin/turboSETI", snr)


if __name__ == "__main__":
    name, folder, out = sys.argv[1:]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("freq_mhz", "drift_hz_s", "score"))
        w.writerows(the_search(folder, name.split(":", 1)[1]) if name.startswith("the-search:") else ENTRIES[name](folder))
