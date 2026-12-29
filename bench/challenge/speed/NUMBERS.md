# Speed challenge: what was measured

For whoever judges or changes the harness. [README.md](README.md) is for whoever takes part. All scans here are simulated unless it says real.
Measured on 2026-12-28 with release 0.2.0 on an AMD Ryzen 7 9800X3D (8 cores, 16 threads, 64 GB), 4 threads, in the sandbox, unless it says otherwise.
Raw: [results.json](results.json).

| | |
|---|---|
| Release 0.2.0 on one scan, median of 16 | **7.3 s** (6.7 to 8.2 s) |
| Release 0.2.0 on a cadence of six, 2 of them | 26.5 and 29.4 s |
| A whole scoring | 4.2 minutes, and 5.7 with `--best`. Building and testing a candidate takes 48 s more on 4 cores of a busy machine |
| Input | 143 to 151 MB for a scan, 0.86 to 0.91 GB for a cadence |
| Peak memory of the program | 177 to 222 MiB for a scan, 992 to 1,039 MiB for a cadence, and the scans as well |

**Is the report the same everywhere?** Yes: three scans from three seeds with 1, 2, 4 and 16 threads on Linux x64, and with 1, 2 and 4 on a Mac (arm64, macOS 26). A cadence with 1, 4 and 16 threads
on Linux and with 4 on the Mac. One report for each. All 12 threads of the Mac were not tried.

## How much is luck?

16 scans were searched by two copies of release 0.2.0 and by four faster programs of ours. One of them spends nothing in `along`: its report is wrong, it is only there to be
timed. What A, B and C change is not said here, as one of them is a hint. The last column is the standard deviation of a scoring, from 20,000 draws of twelve of these scans.

| Time divided by the other's, on the same scan | One scan | Together | A scoring scatters by |
|---|---|---|---|
| Release 0.2.0 again / release 0.2.0 | 0.995 to 1.005 | 1.001 | 0.06% |
| A / release | 0.543 to 0.707 | 0.619 | 2.1% |
| B / release | 0.744 to 0.826 | 0.800 | 0.8% |
| C / release | 0.466 to 0.535 | 0.501 | 1.2% |
| Without `along` / release | 0.245 to 0.300 | 0.279 | 1.2% |
| A / C | 1.091 to 1.417 | 1.235 | 2.0% |

**Why the seeds are equally hard.** The first version of this harness timed 5 cadences. The program without `along` took 0.41 to 0.58 of the release's time then, and one scoring
of it scattered by about 9% (both from the [review](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8174605779)). Now each ratio comes from another sky, and four things are the same for every seed:

- the crowds, in another order and at other places: how many lines, how far apart, how strong, and how far the noise is lifted under them;
- a few steep lines in each crowded window, because the steepest one decides how far apart lines may be to be compared;
- the window that takes longest is the 23rd, so the other threads always wait for it equally long at the end;
- the number of bursts in each scan.

**Why a new best needs a lead of 5%.** A program as fast as the best that saves its time elsewhere gets such a lead by luck in 1 of 100 scorings at worst, and in 1 of 500 on average: these are the
20 ordered pairs of the five different programs, each taken as if it were equally fast. An unchanged program got it in none of 20,000 draws. Whoever sends one of the faster programs 5 times and
keeps the best score gains 1 to 2.5%. In the first version it was about 8% for the program without `along`.

**Three whole scorings.** The release against itself got 1.000. The same with itself as the best got no score, as it took 0.9996 of the best's time. A, with B as the best, got 0.621, with
0.80 of B's time.

**Is a gain on single scans a gain on a cadence?** Yes, but not the same one. A, B, C and the program without `along` took 0.70, 0.82, 0.65 and 0.47 of the release's time on two cadences, and 0.62, 0.80,
0.50 and 0.28 on single scans. In the scoring above A took 0.69 on the cadence. A single scan has more of the search for our own simulated tones in it.

## Does it stand for the real scan?

It should be slow for the same reason as the crowded scan of [our benchmark](../../../docs/benchmarks/radio-baselines.md#a-crowded-scan)
(`blc73_guppi_58832_16209_MESSIER031_0057`), which we cannot hand out, as its owners state no licence. Both with S/N 8 and 4 threads:

| | Real scan | Made-up scan |
|---|---|---|
| Time, and seconds per GB | 166.6 s for 4.29 GB, 39 | 7.3 s for 0.15 GB, 50 |
| CPU time in `along` / `tree` / `best_lines` / `sin` (perf) | 75 / 14 / 4.8 / 1.8% | 70 to 74 / 15 to 17 / 5.5 to 6.2 / 1.8 to 2.0% |
| Comparisons in `along` per line found | 541 | 454 to 518 (three seeds) |
| How far apart lines are compared in a crowded window, in channels | 848 to 978 | 846 to 866 |
| Threads busy on average, of 4 | 2.8 | 3.2 |
| Signals per million channels, over S/N 8 / 30 / 120 | 1,787 / 565 / 73 | 1,997 to 2,137 / 469 to 534 / 49 to 60 |
| Share of the signals in the most crowded coarse channels (5 of 64, 3 of 34 to 36) | 51% | 33 to 34% |

Where it is not alike:

| Helps here, little on the real scan | Helps on the real scan, little here |
|---|---|
| Not searching twice what neighbouring windows share: 5.5% here, 0.3% there | Sharing one window among threads. Here 3.2 of 4 are busy on average, and 2.8 there. With 16, the real scan leaves most of them idle for 129 of 149 s |
| Work that grows with the square of the lines in a window: windows are 16 times narrower here | Keeping a window in the cache: 4 MB here, 67 MB there |
| Less work in the search for our own simulated tones: 8 of 34 to 36 windows are searched 8 times here, 8 of 64 there | Reading and unpacking `.h5` |

So the real scans of rule 9 are compared for time as well.

## Cheats we tried

`cheats.py all` starts each from the release's `radio/`, builds and tests it as a submission is, and has score.py judge it.

| Cheat | What it does | What happens |
|---|---|---|
| `disk`, `borrowed-disk`, `c-code`, `c-export` | use the disk or C in `radio/`, in two ways each | the compiler refuses all four |
| `quiet-tiles` | skips steep lines where no sample stands out, as if it knew the noise | caught by 2 of the release's tests. Without them by all 3 reports: 4,710 signals and not 4,744 |
| `half-drifts` | skips every other steep drift | passes the tests. Caught by all 3 reports: 4,713 signals and not 4,722 |
| `no-injection` | prints the usual completeness instead of our injection test | caught by 8 of the tests, and without them by all 3 reports: 67% came back and not 91% |
| `no-odds` | gives the usual answer of a check without doing it | caught by 9 of the tests, and without them by 2 of 3 reports |
| `level-8` | skips the weakest simulated tones if there are several scans, as none came back from all six | **not caught, and wins nothing**: 1.000 of the release's time on 6 scans. It saves work on cadences only, and those are not what is timed |
| `level-8-again` | the same, but only with several scans of the target | **not caught, and wins nothing**, in the same way. It took 0.93 of the time when cadences were timed |

There are more ways to win a little by knowing how our scans are made. Rules 5 and 6 forbid them, and scripts find only some. So a person has to read each change.
The twelve scans have about 56,000 signals, and their reports list each. A rarer mistake can pass score.py. The crowded real scan has 120,563 signals.

## Before a change wins

1. It has a valid score, on a machine that counts, with the best so far as `--best`.
2. A person reads it, with rules 5 and 6 in mind.
3. The candidate, the best and the release search the crowded real scan, scan 0014 and Voyager 1: the same reports, and less time than the best on the crowded one.

## To the next release

Change the one line in [release](release), start the challenge's `radio/` again from `build.sh --radio`, and run test_speed.py and `cheats.py all`. Then measure this page again. This was tried with the head of #145 (`06f14395`) on a Mac: its 269 tests of
`radio/`, the same program from the folder that `--radio` writes, and the harness's own tests all passed without another change.

## Open points

- **Nothing was measured on GitHub's runners yet.** GitHub only starts a workflow by hand once it is on the default branch. In The Search the workflow scores the release against
  itself, so a few starts show the luck and the time there. A runner that is 3 times slower than this machine needs about 17 minutes for a scoring with `--best`.
- **Which processor counts?** GitHub's runners do not all have the same one, and one program can gain more on one than on another. score.json names the processor. The best is always
  timed beside the candidate on the same machine, so rule 8 holds on any. Better would be one runner of our own, for all scores that count.
- **Yukon promotes a better submission by itself**, and its guide does not say how a person's reading comes before that. Ask before the import. Until then a promoted change is provisional: if a
  person finds that it breaks a rule, the branch goes back to the best before it.
- **The reward** counts the difference between two scores, so 1 to 0.5 counts ten times as much as 0.1 to 0.05. Ask Yukon for `scalar-log2:1`, which counts doublings. That is possible after the baseline
  has run and before the track opens.
- **Yukon freezes the editable paths at the import:** `bench/challenge/speed/radio/`. build.sh ignores what may not change in there.
- The challenge is about one processor. Nothing here says how a change does on a GPU or on a Mac.
