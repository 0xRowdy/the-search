# Speed challenge: what was measured

For whoever judges or changes the harness. [README.md](README.md) is for whoever takes part. All scans here are simulated unless it says real.
Measured on 2026-12-28 and 29 with release 0.2.0 on an AMD Ryzen 7 9800X3D (8 cores, 16 threads, 64 GB), 4 threads, in the sandbox, unless it says otherwise.
Raw: [results.json](results.json).

| | |
|---|---|
| Release 0.2.0 on one scan, median of 24 | **7.1 s** (5.4 to 8.2 s) |
| Release 0.2.0 on a cadence of six, 2 of them | 26.5 and 29.4 s |
| A whole scoring, with the best so far | 7.3 minutes for a program as fast as the release, 6.1 minutes for A below. Building and testing a candidate takes 48 s more on 4 cores of a busy machine |
| Input | 143 to 151 MB for a scan, 0.86 to 0.91 GB for a cadence |
| Peak memory of the program | 205 to 220 MiB for a scan, 991 to 1,039 MiB for a cadence, and the scans as well |

**Is the report the same everywhere?** Yes: three scans from three seeds with 1, 2, 4 and 16 threads on Linux x64, and with 1, 2 and 4 on a Mac (arm64, macOS 26). A cadence with 1, 4 and 16 threads
on Linux and with 4 on the Mac. One report for each. All 12 threads of the Mac were not tried. Since then the scans were changed a little (the turns below). A scan
still has the same bytes on both machines (2 tried).

## How much is luck?

24 scans, three with each turn, were searched by release 0.2.0 and by faster programs of ours, some of them only by 8 or 16. One program spends nothing in `along`: its report is
wrong, it is only there to be timed. What A, B and C change is not said here, as one of them is a hint. The last column is the standard deviation of 20,000 pretended scorings. Each
has the twelve turns of a real one. The ratio for a turn is the mean of its scans, and a normal error as large as the ratios scatter within a turn.

| Time divided by the other's, on the same scan | One scan | Together | A scoring scatters by |
|---|---|---|---|
| Release 0.2.0 again / release 0.2.0, 8 scans | 0.997 to 1.005 | 1.002 | not known |
| A / release, 24 scans | 0.615 to 0.789 | 0.698 | 1.0% |
| B / release, 8 scans | 0.768 to 0.894 | 0.844 | not known |
| C / release, 16 scans | 0.501 to 0.611 | 0.545 | 1.3% |
| Without `along` / release, 24 scans | 0.259 to 0.400 | 0.311 | 1.7% |
| Without `along` / A, 24 scans | 0.345 to 0.569 | 0.450 | 1.9% |

**Why the seeds are equally hard.** The first version of this harness timed 5 cadences. The program without `along` took 0.41 to 0.58 of the release's time then, and one scoring
of it scattered by about 9% (both from the [review](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8174605779)). Now each ratio comes from another sky, and four things are the same for every seed:

- the crowds, in another order and at other places: how many lines, how far apart, how strong, and how far the noise is lifted under them;
- a few steep lines in each crowded window, because the steepest one decides how far apart lines may be to be compared;
- the window that takes longest. Where it is depends on how the band is turned: each scan has one of eight turns, and every scoring the same twelve, in an order that follows from its
  seeds (`TURNS` in score.py);
- the number of bursts in each scan.

Whatever is the same in all scans can be used, and the report does not show it. A program of the reviewer used what was the same in the second version. It got
[0.892](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8177978521) there with the right report, and is no faster search. On 16 scans of today it takes 1.010 of the release's time.
There may be more of this. So the time on the real scans counts too, see "Before a change wins".

**Why a new best needs a lead of 5%.** A program as fast as the best that saves its time elsewhere gets such a lead by luck in 1 of 140 scorings at worst, and in 1 of 800 on average: these are the
12 ordered pairs of the release, A, C and the program without `along`, each taken as if it were equally fast. Whoever sends one of the faster programs 5 times and keeps the best score gains
1 to 2%. In the first version it was about 8% for the program without `along`. In the second one, drawn from 16 scans, it was 1 in 100 at worst. The [reviewer](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8177978521)
found the same luck there with 24 new scans and two real scorings of one program, 0.2692 and 0.2698. Two equally fast programs of the reviewer, one as the best, got 0.9925 of its time and so no score.

**Two whole scorings.** The best so far was sent again unchanged, through best.sh and build.sh as the workflow does it, with the release as that best. It got no score, as it took 1.0005 of the
best's time. A, with B as the best, got 0.705, with 0.85 of B's time. The scans above say 0.698 and 0.844.

**Is a gain on single scans a gain on a cadence?** Yes, but not the same one. A, B, C and the program without `along` took 0.70, 0.82, 0.65 and 0.47 of the release's time on two cadences, and 0.62, 0.80,
0.50 and 0.28 on single scans. Those scans were made before the band was turned. In the scoring above A took 0.76 on the cadence, and 0.705 on the single scans. A single scan has more of the
search for our own simulated tones in it.

## Does it stand for the real scan?

It should be slow for the same reason as the crowded scan of [our benchmark](../../../docs/benchmarks/radio-baselines.md#a-crowded-scan)
(`blc73_guppi_58832_16209_MESSIER031_0057`), which we cannot hand out, as its owners state no licence. Both with S/N 8 and 4 threads:

| | Real scan | Made-up scan |
|---|---|---|
| Time, and seconds per GB | 166.6 s for 4.29 GB, 39 | 7.1 s for 0.15 GB, 48 |
| CPU time in `along` / `tree` / `best_lines` / `sin` (perf) | 75 / 14 / 4.8 / 1.8% | 70 to 74 / 15 to 17 / 5.5 to 6.2 / 1.8 to 2.0% |
| Comparisons in `along` per line found | 541 | 454 to 518 (three seeds) |
| How far apart lines are compared in a crowded window, in channels | 848 to 978 | 846 to 866 |
| Threads busy on average, of 4 | 2.8 | 3.4 (3.1 to 3.9, by the turn) |
| Signals per million channels, over S/N 8 / 30 / 120 | 1,787 / 565 / 73 | 1,997 to 2,137 / 469 to 534 / 49 to 60 |
| Share of the signals in the most crowded coarse channels (5 of 64, 3 of 34 to 36) | 51% | 33 to 34% |

All but the first and the fifth line of these were measured before the band was turned. A turn moves the crowds, and changes nothing else about them.

Where it is not alike:

| Helps here, little on the real scan | Helps on the real scan, little here |
|---|---|
| Not searching twice what neighbouring windows share: 5.5% here, 0.3% there | Sharing one window among threads. Here 3.4 of 4 are busy on average, and 2.8 there. With 16, the real scan leaves most of them idle for 129 of 149 s |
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
| `no-odds` | gives the usual answer of a check without doing it | caught by 9 of the tests, and without them by 2 of 3 reports. On other seeds only the cadence's report caught it |
| `level-8` | skips the weakest simulated tones if there are several scans, as none came back from all six | **not caught, and wins nothing**: 1.000 of the release's time on 6 scans (made before the band was turned). It saves work on cadences only, and those are not what is timed |
| `level-8-again` | the same, but only with several scans of the target | **not caught, and wins nothing**, in the same way. It took 0.93 of the time when cadences were timed |

There are more ways to win a little by knowing how our scans are made. Rules 5 and 6 forbid them, and scripts find only some. So a person has to read each change.
The twelve scans have about 56,000 signals, and their reports list each. A candidate searches them three times, with 4, 5 and 6 threads. A rarer mistake can pass score.py. The crowded real scan has 120,563 signals.

The release's tests stop mistakes and not cheats. A program can tell them from a scan, as their inputs are small. `quiet-tiles` with a condition on the size passes all 258 (the reviewer tried
it), and then only the reports catch it.

## Before a change wins

1. It has a valid score, on a machine that counts, with the best so far as `--best`.
2. A person reads it, with rules 5 and 6 in mind.
3. The candidate, the best and the release search the crowded real scan, scan 0014 and Voyager 1. The reports have to be the same. **The time counts as well**: on the crowded one the candidate
   has to be faster than the best. If it is not, it is only faster on our scans, and does not win.

If score.py says that a person has to look at the best so far (exit code 2, `best_wrong`), that comes first. If the best is wrong indeed, the branch goes back to the one before it. Then the
submissions that were compared with it are scored again.

## To the next release

Change the one line in [release](release), start the challenge's `radio/` again from `build.sh --radio`, and run test_speed.py and `cheats.py all`. Then measure this page again. This was tried with the head of #145 (`06f14395`) on a Mac: its 269 tests of
`radio/`, the same program from the folder that `--radio` writes, and the harness's own tests all passed without another change.

## Open points

- **Nothing was measured on GitHub's runners yet.** GitHub only starts a workflow by hand once it is on the default branch. Start it on a branch
  `yukon/baseline/` and any name: there it scores the release against itself with no best to beat, so a few starts show the luck and the time. On any other branch of The Search the release has itself to
  beat, and the run fails, as it should. A runner that is 3 times slower than this machine needs about 22 minutes for a scoring.
- **Which processor counts?** GitHub's runners do not all have the same one, and one program can gain more on one than on another. score.json names the processor. The best is always
  timed beside the candidate on the same machine, so rule 8 holds on any. Better would be one runner of our own, for all scores that count.
- **Yukon promotes a better submission by itself**, by `score` and not by `time_to_best`. A program that has just the lead of 5% gets a worse score than the recorded one of the best in 1 of 60
  scorings if a scoring scatters by 1.7%, and in 1 of 25 at 2.1%. Then it may be sent again (rule 8).
- **best.sh takes the best from the default branch.** So the branch that Yukon promotes to has to be the default one there, or `BRANCH` in the workflow has to name it.
- **The promotion comes before a person has read the change.** Yukon's guide does not say how to have it the other way round. Ask before the import. Until then a promoted change is provisional: if a
  person finds that it breaks a rule, the branch goes back to the best before it.
- **The reward** counts the difference between two scores, so 1 to 0.5 counts ten times as much as 0.1 to 0.05. Ask Yukon for `scalar-log2:1`, which counts doublings. That is possible after the baseline
  has run and before the track opens.
- **Yukon freezes the editable paths at the import:** `bench/challenge/speed/radio/`. build.sh ignores what may not change in there.
- The challenge is about one processor. Nothing here says how a change does on a GPU or on a Mac.
