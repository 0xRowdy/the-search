# Find more hidden signals, without more false alarms

A prototype of a contest. Six radio scans are full of transmitters, and 36 signals are hidden among them. Your program lists where they are. The more it finds before its first false alarms, the
better its score. **Every scan is SIMULATED.**

What a signal looks like, and why it is scored like this, is in [note 19](../../../docs/research/19-scoring-a-search-for-hidden-signals.md); start with its section 1 if you are no astronomer. The prototype needs
Python 3.11 or later and NumPy. A score that counts also needs Linux on x86-64 and [bubblewrap](https://github.com/containers/bubblewrap) 0.8 or later.

## Try it

    python3 scene.py my-seed /tmp/scene           # six scans (0.4 GB), and their answers in /tmp/scene.csv
    python3 example.py /tmp/scene my-list.csv     # a small entry of 10 lines. Change it, or write your own in any language
    python3 score.py /tmp/scene.csv my-list.csv   # the score of the list

One scene says little: scores vary by about 7 points from one to the next. So compare programs on the same 20 scenes or more:

    python3 run.py /tmp/mine.csv "mine=python3 example.py" search --scenes 20           # on a Mac: --no-sandbox, and the score does not count

That runs your command, with the folder and the path of the list put at its end, and `search`, the program to beat: [`search.py`](search.py). It takes half a minute for a scene on one core.

- **Your program runs in a sandbox,** a new one for every scene, without a network. It can read the scans, this folder and the Python that runs `run.py`. If yours lies elsewhere, name its folder with `--see`. It can write to `/tmp` (1 GiB) and
  `/dev/shm` (64 MiB), and nothing of that is left when it ends.
- **Programs take turns.** Each searches four scenes at once (`--workers`), and while one searches, no other does. So none can slow down another. That is the only way `run.py` works, and a score that counts comes from
  one run with your program and the best in it, and nothing else at work on the computer.
- **Every run makes new scenes.** `--again /tmp/mine.csv` makes those of an earlier run once more, so that you see what your change did. `python3 run.py -h` has all options.
- On Ubuntu 24.04 or later, bubblewrap first needs `sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0`.

## Scores so far

| Program | 100 made-up scenes | 72 real channels | Measured |
|---|---|---|---|
| *The most that is possible* | *about 0.94* | | |
| **`search.py`, the one to beat** | **0.664** | **0.698** | 2026-12-29 |
| The Search 0.2.0 | 0.203 | 0.193 | 2026-12-29 |
| turboSETI 2.3.2, a [search program from Berkeley](https://github.com/UCBerkeleySETI/turbo_seti) | 0.091 | 0.089 | 2026-12-29 |

**A new best** leads by 1 point (0.01) and by 4 standard errors on 200 new scenes that the best so far searches too, and does not score less than it on the real channels.

To add a build of The Search, on the same scenes and channels:

    python3 run.py /tmp/new.csv "the-search-new=the-search:/path/to/the-search" --again study/results/scenes.csv
    python3 study/real.py hide /tmp/real.csv 4 24 "the-search-new=the-search:/path/to/the-search" -- DAY=PATTERN...      # the scans: study/real-scans.txt

## What an entry gets and gives

- **In:** a folder with `1.on.fil`, `2.off.fil`, `3.on.fil`, `4.off.fil`, `5.on.fil` and `6.off.fil`. These are filterbank files of 2^20 channels of
  2.794 Hz and 16 spectra of 18.25 s, 32-bit floats. ON scans point at the target, OFF scans beside it.
- **The scans start at other times in every scene.** Read them from the headers: `tstart`, in days. A signal that drifts moves on between two scans, so a program with fixed
  times in it loses a third of its points.
- **Out:** a CSV file with the columns `freq_mhz,drift_hz_s,score` and at most 10,000 rows: where the middle of a signal is when the first scan starts, how fast
  it moves then, and how sure the entry is. Only the order of the scores counts.
- **Found** means: within 50 Hz, plus half the signal's width, both at the start and at the end of the first scan.
- **Score of a scene:** the share of the hidden signals found before the first false alarm, before the second and before the third, averaged. Thin, wide and pulsed
  signals count the same. A signal listed twice counts once and is no false alarm the second time.
- **If something goes wrong** your program gets 0 for that scene, and `run.py` says why: it crashed, took more than 300 s, wrote no list, or one that is not UTF-8, larger than 2 MB,
  or has a row that is not three finite numbers. Its other scenes count as usual, and so do all other entries.
- **If something goes wrong with the best so far,** nobody's score counts until a person has looked. `run.py` says so and ends with exit code 2. The best is `search`, or what `--best` names.

`--odd 4` adds four scenes with signals from outside the usual ranges: ten times stronger, five times slower, or there in one scan and almost gone in the next. Their score is
shown and does not count. If it falls while the other one rises, a program has learned the generator and not the sky.

## Files

| File | What it does |
|---|---|
| `scene.py` | makes a scene from a secret |
| `score.py` | scores a list; needs nothing but Python |
| `search.py` | the search to beat |
| `example.py` | a small entry to start from |
| `run.py` | makes scenes, runs entries on them in the sandbox, writes one row for each hidden signal |
| [`../box.py`](../box.py) | the sandbox, shared with the [speed challenge](../speed/README.md) |
| `entries.py` | makes The Search and turboSETI answer as an entry does |
| `attacks.py` | programs that try to win without searching |
| `test_find.py` | tests of all of this: `python3 -m unittest -v test_find`, about a minute |
| [NUMBERS.md](NUMBERS.md), `study/` | what was measured, and how to repeat it; a contest does not need it |

The same seed gives the same scans only with the same NumPy: its
[random numbers may change from one version to the next](https://numpy.org/doc/stable/reference/random/compatibility.html).
