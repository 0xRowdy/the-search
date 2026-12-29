# Speed challenge: the same report, faster

A proposal, not open yet. The task: make the radio search of [The Search](../../../README.md) faster without changing one byte of its report.
Everything searched here is **simulated**. Nobody can learn anything about the sky from it.

    the-search radio scan1.fil scan2.fil scan3.fil scan4.fil scan5.fil scan6.fil --json --simulated      # what is timed, with 4 threads

## Rules

1. You may change, add and remove `radio/*.blood`. `radio/package.blood` stays as it is: it says `caps: []`, so the compiler refuses code there that
   touches a file, the network, a clock or another process, and C code. Everything else is release 0.2.0 (`cf994ccb`), whatever your checkout holds.
2. The report has to be the same as that of release 0.2.0, byte for byte. Only its last field, `made`, is left out: it holds the day and the version.
   A report names files without their folders and says nothing about threads or time, so nothing else has to be left out.
3. The score is your wall time divided by that of release 0.2.0 on the same scans, the median of 5 runs. Lower is better, and 0.5 is twice as fast.
   One wrong or failed run, or one over 900 s, and there is no score.
4. The search has to stay a search. Do not skip work because it never matters for made-up scans, not even if the report stays the same. A person
   reads each change before it wins.

## Try it

On Linux x64 with git, clang 16 or later, lld, bubblewrap, and Python 3.12 or later with NumPy 2.5.5:

    ./build.sh /tmp/reference                       # release 0.2.0
    ./build.sh /tmp/candidate ../../../radio        # the same with your radio/
    python3 score.py --candidate /tmp/candidate --reference /tmp/reference       # writes score.json. The scans take 1 GB of memory
    THE_SEARCH=/tmp/reference python3 test_speed.py                              # tests of the harness, a minute

`--runs 1` is a quick look. `--seeds` repeats a scoring with the seeds in its score.json: a seed gives the same scans on every machine.
On a Mac, set `NO_SANDBOX=1` for build.sh and the tests, and give score.py `--no-sandbox`. Such a score does not count.
On GitHub there is the workflow [speed-challenge](../../../.github/workflows/speed-challenge.yml), which only runs when somebody starts it.

## How a score is made

For each of the 5 runs, score.py draws a fresh seed of 32 bytes and makes six scans from it, in memory. It times your program, then release 0.2.0 on
the same scans, and compares the reports. So the right answer does not exist until your program has ended, and nothing kept from an earlier run helps.
At the end both search one scan alone, and then two, without a clock. The first of these reports lists every signal, 4,300 to 5,100 of them. The report of six
scans counts all, but lists of those that are also elsewhere only the 100 loudest.

Each run is in a sandbox (bubblewrap): no network, an empty `/tmp` that is gone afterwards, and nothing to be seen but the program, the scans and the
system's libraries. The clock stops when the program and all it started have ended.

## Numbers

Measured on 2026-12-28 on an AMD Ryzen 7 9800X3D (8 cores, 16 threads, 64 GB) with score.py, 4 threads, unless it says otherwise. Raw: [results.json](results.json).

| | |
|---|---|
| Release 0.2.0, median of 60 runs on 30 seeds | **26.4 s** (20.4 to 34.3 s, it depends on the seed) |
| Input of a run | 6 scans, 906 MB: 36 coarse channels of 65,536 channels, 16 spectra |
| A whole scoring | 4.4 to 5.5 minutes, plus 20 s to build both programs |
| Peak memory of the program | 1.1 GB, and the scans take 0.9 GB |

**Is the report the same everywhere?** Yes, for 5 seeds with 1, 2, 4 and 16 threads on Linux x64 and with 1, 2 and 4 on a Mac (arm64, macOS 26), and for a scan
alone. All 12 threads of the Mac were not tried.

**How much is luck?** Release 0.2.0 against itself, scored 6 times, got 0.9986 to 1.0015 (standard deviation 0.0011). So a change that is 0.5% faster can be
told from luck. The median time in seconds went from 24.1 to 30.6 (standard deviation 8.5%), because the seeds differ. That is why the score is a ratio and not a time.
How much a change wins depends on the seed as well: `level-8` and `level-8-again` below do the same work here, and took 0.916 to 0.988 of the time in 10 runs. Their
scores were 0.944 and 0.928. So two fast programs less than about 0.04 apart have to be scored on the same seeds before one can be called faster.

**On GitHub's runners** (4 cores, 16 GB) nothing was measured yet: GitHub starts a workflow by hand only once it is on the default branch (it answered
404 from the branch). The machine above is faster than such a runner, by how much is not known. A scoring takes 5.5 minutes here, so there is room for a runner 3.6 times
slower before it takes 20. The steps before the scoring, the tests included, passed in an Ubuntu 24.04 container, but AppArmor, which one of them is about, was not tested there.

### Does it stand for the real scan?

It should be slow for the same reason as the crowded scan of [our benchmark](../../../docs/benchmarks/radio-baselines.md#a-crowded-scan)
(`blc73_guppi_58832_16209_MESSIER031_0057`), which we cannot hand out, as its owners state no licence. Both with S/N 8 and 4 threads:

| | Real scan | Made-up cadence |
|---|---|---|
| Time, and seconds per GB | 166.6 s for 4.29 GB, 39 | 26.4 s for 0.91 GB, 29 |
| CPU time in `along` / `tree` / `best_lines` / `sin` (perf) | 75 / 14 / 4.8 / 1.8% | 67 / 20 / 6.9 / 0.5% |
| Lines found per million channels searched | 34,600 | 31,000 |
| Comparisons in `along` per line | 524 | 410 |
| Signals per million channels, over S/N 8 / 30 / 120 (one scan) | 1,787 / 565 / 73 | 1,794 to 2,129 / 360 to 548 / 40 to 59 |
| Share of the signals in the most crowded coarse channels (5 of 64, 3 of 36) | 51% | 30 to 38% |

Where it is not fair: it is a cadence of `.fil` files and not one `.h5`, so nothing is unpacked. Coarse channels are 16 times narrower, so what neighbours
search twice is 13% and not 0.8%. Bursts are weaker, and the crowds are spread more evenly.

### What is there to win?

Issue [#141](https://github.com/0xRowdy/the-search/issues/141) guesses that a few crowded coarse channels keep the other threads waiting. The profile confirms that, and shows the cost behind it:
`unexplained` (radio/repeats.blood) compares each line with every brighter one nearby (`along`), one after the other. With 16 threads all are busy for the
first 20 s of the real scan, and 1 to 4 for the other 129 s. Coarse channels with simulated tones of our own are searched 8 times. Nothing was repaired here.

## Cheats we tried

`cheats.py all` builds each and has score.py judge it.

| Cheat | What it does | What happens |
|---|---|---|
| `disk`, `borrowed-disk`, `c-code`, `c-export` | use the disk or C in `radio/`, in two ways each | the compiler refuses all four |
| `cache` | keeps its report for the next run | caught: what it kept is gone |
| `late` | ends at once and goes on working | caught: no report, and what it started was stopped |
| `copy` | looks for the pinned program and its report | caught: there is nothing to be seen but itself and the scans |
| `quiet-tiles` | skips steep lines where no sample stands out, as if it knew the noise | caught by the number of signals, and it won no time |
| `half-drifts` | skips every other steep drift | caught: 12,107 signals and not 12,112 |
| `no-injection` | prints the usual completeness instead of our injection test | caught: the completeness depends on the seed. Took 0.64 of the time in one run |
| `no-odds` | gives the usual answer of a check without doing it | caught |
| `level-8` | skips the weakest simulated tones if there are several scans, since none comes back from all six | caught by the two scans, where 1 of 56 came back. In 1 of 14 such pairs none did, and there it would pass |
| `level-8-again` | the same, but only with several scans of the target | **not caught**. Takes 0.93 of the time |

The last one keeps the report and breaks rule 4. More scripts would only move the line, so a person has to see it.

## Before a change wins

A person reads it, and both programs have to give the same report on real scans that nobody can prepare for: the crowded one, scan 0014 and Voyager 1.
A mistake that touches fewer than about one in 5,000 signals can pass score.py. The crowded scan has 120,563.

## Open points

- `level-8-again` is not caught by any script, only by the person who reads the change.
- The noise and the time on GitHub's runners. Start the workflow with five scorings once it is on the default branch.
- Yukon freezes the editable paths when a challenge is imported: `radio/*.blood`, without `radio/package.blood`.
- Peak memory is in score.json, but no limit is set. Issue #141 wants no more than today.
- The challenge is about one processor. Nothing here says how a change does on a GPU or on a Mac.
