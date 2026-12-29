# Find more hidden signals, without more false alarms

A prototype of a contest: a generator that hides signals in made-up scans, a scorer, a search to beat, and programs that try to cheat. Why it is built like this, and
what it found, is in [note 19](../../../docs/research/19-scoring-a-search-for-hidden-signals.md). **Every scan it makes is SIMULATED.**

It needs Python 3.11 or later and NumPy, nothing else.

## Try it

    python3 scene.py my-seed /tmp/scene           # six scans (0.4 GB), and their answers in /tmp/scene.csv
    python3 example.py /tmp/scene my-list.csv     # a small entry of 10 lines. Change it, or write your own in any language
    python3 score.py /tmp/scene.csv my-list.csv   # the score of the list

One scene says little: scores vary by about 7 points from one to the next. So compare programs on the same 20 scenes or more:

    python3 run.py /tmp/mine.csv "mine=python3 example.py" search --scenes 20

That runs your command, with the folder and the path of the list put at its end, and `search`, the program to beat: [`search.py`](search.py). It gets 0.66,
and takes half a minute for a scene on one core. The most that any search can get is about 0.94.

## What an entry gets and gives

- **In:** a folder with `1.on.fil`, `2.off.fil`, `3.on.fil`, `4.off.fil`, `5.on.fil` and `6.off.fil`. These are filterbank files of 2^20 channels of
  2.794 Hz and 16 spectra of 18.25 s, 32-bit floats. ON scans point at the target, OFF scans beside it.
- **The scans start at other times in every scene.** Read them from the headers: `tstart`, in days. A signal that drifts moves on between two scans, so a program with fixed
  times in it finds little.
- **Out:** a CSV file with the columns `freq_mhz,drift_hz_s,score` and at most 10,000 rows: where the middle of a signal is when the first scan starts, how fast
  it moves then, and how sure the entry is. Only the order of the scores counts.
- **Found** means: within 50 Hz, plus half the signal's width, both at the start and at the end of the first scan.
- **Score of a scene:** the share of the hidden signals found before the first false alarm, before the second and before the third, averaged. Thin, wide and pulsed
  signals count the same. A signal listed twice counts once and is no false alarm the second time.
- **If something goes wrong** the entry gets 0 for that scene, and `run.py` says why: it crashed, took too long, wrote no list, or one that is not UTF-8, larger than 2 MB,
  or has a row that is not three finite numbers. Its other scenes count as usual, and so do all other entries.

`--odd 4` adds four scenes with signals from outside the usual ranges: ten times stronger, five times slower, or there in one scan and almost gone in the next. Their score is
shown and does not count. If it falls while the other one rises, a program has learned the generator and not the sky.

## Files

| File | What it does |
|---|---|
| `scene.py` | makes a scene from a secret |
| `score.py` | scores a list; needs nothing but Python |
| `search.py` | the search to beat |
| `example.py` | a small entry to start from |
| `run.py` | makes scenes, runs entries on them, writes one row for each hidden signal |
| `entries.py` | makes The Search 0.2.0 and turboSETI 2.3.2 answer as an entry does |
| `attacks.py` | programs that try to win without searching |
| `test_find.py` | tests of all of this: `python3 -m unittest -v test_find`, about a minute |
| `study/` | how the numbers of the note were made; a contest does not need it |

The same seed gives the same scans only with the same NumPy: its
[random numbers may change from one version to the next](https://numpy.org/doc/stable/reference/random/compatibility.html).

## Repeat the numbers of the note

    mkdir new
    python3 run.py new/scenes.csv the-search-0.2.0-quick the-search-0.2.0-quick-at-10 the-search-0.2.0-at-7 turboseti-2.3.2-at-2 search --seeds 1,2,3,4,5 --scenes 20 --odd 4
    python3 run.py new/loose.csv the-search-0.2.0-at-6 turboseti-2.3.2-one-scan --seeds 1 --scenes 20
    python3 study/real.py hide new/real.csv 6 24 the-search-0.2.0-quick the-search-0.2.0-quick-at-10 turboseti-2.3.2-at-2 search -- DAY=PATTERN...
    python3 study/real.py false new/real-false.csv 6 16 the-search-0.2.0-quick -- DAY=PATTERN...   # and with 8 channels, both in one file
    python3 study/real.py shape new/real-shape.csv 1 8 -- DAY=PATTERN...
    python3 study/keep.py new/made 6 1,2,3,4,5 20 4; python3 study/keep.py new/train 6 train 60; python3 study/keep.py new/real 6 real 24 -- DAY=PATTERN...
    python3 study/keep.py new/made-36-decoys 6 1,2,3,4,5 20 4                                      # with DECOYS = 12 in scene.py
    python3 study/rules.py new/rules.csv new/made new/made-36-decoys new/real --learn new/train    # needs scikit-learn
    cp study/results/real-false.csv new/                                                           # or make it as above
    python3 study/tables.py new
    python3 study/candidates.py study/results
    python3 study/limit.py
    SCENES=10 python3 -m unittest test_find.Attacks

The programs are where [`bench/radio/install`](../../radio/install) puts them (`$BENCH`). The quick build is the release without its own test of completeness.
The real scans are named in [`study/real-scans.txt`](study/real-scans.txt). They are not copied here, because we found no licence for them. The two files that `candidates.py`
reads, `injections-in-58832.csv` and `false-alarms-in-58832.csv`, are cut from the hit lists of [`bench/radio`](../../radio), which are too large for the repository.
