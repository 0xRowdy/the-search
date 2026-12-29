"""Keeps what search.py finds loud in a scene, with the answers, so that rules can be compared without searching again. Prints nothing about single signals.

    python3 study/keep.py FOLDER WORKERS SEED SCENES [ODD]                    made-up scenes, SEED may be a list
    python3 study/keep.py FOLDER WORKERS real CHANNELS -- DAY=PATTERN...      real scans with the same made-up signals, see real.py"""
import csv, glob, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scene, score, search


def keep(path, write):
    if os.path.exists(path): return
    with tempfile.TemporaryDirectory() as tmp:
        scene.save_answers(f"{tmp}/a.csv", write(f"{tmp}/scene"))
        with open(f"{tmp}/a.csv", newline="") as f: answers = list(csv.DictReader(f))
        found, each, start = search.candidates(f"{tmp}/scene")
    label = np.full(len(found), -1)
    for i, row in enumerate(search.rows(found, scene.FCH1)): label[i] = next((j for j, a in enumerate(answers) if score.right(row, a)), -1)
    np.savez_compressed(path, found=found, each=each, start=start, label=label, kinds=[a["kind"] for a in answers], snr=[float(a["snr"]) for a in answers],
                        drift=[float(a["drift_hz_s"]) for a in answers], width=[float(a["width_hz"]) for a in answers])
    print(path, len(found), len(set(label) - {-1}), flush=True)


def made(folder, seed, i, kinds): keep(f"{folder}/{seed}-{i}.npz", lambda to: scene.write(f"{seed}/{i}".encode(), to, kinds))


def hide(folder, day, paths, channel):
    import real
    keep(f"{folder}/{day}-{channel}.npz", lambda to: real.write(paths, channel, to, f"real {day}/{channel}".encode()))


if __name__ == "__main__":
    folder, workers, seeds, scenes, *rest = sys.argv[1:]
    os.makedirs(folder, exist_ok=True)
    with ProcessPoolExecutor(int(workers)) as pool:
        if seeds == "real":
            import real
            jobs = [pool.submit(hide, folder, *j) for j in real.channels(rest[1:], int(scenes))]
        else:
            jobs = [pool.submit(made, folder, s, i, scene.KINDS) for s in seeds.split(",") for i in range(int(scenes))]
            jobs += [pool.submit(made, folder, s, int(scenes) + i, scene.ODD) for s in seeds.split(",") for i in range(int(rest[0]) if rest else 0)]
        for j in jobs: j.result()
