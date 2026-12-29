# Speed challenge: what was measured

For whoever judges or changes the harness. [README.md](README.md) is for whoever takes part. All scans here are simulated unless it says real.
Measured on 2026-12-29 with release 0.3.0 on an AMD Ryzen 7 9800X3D (8 cores, 16 threads, 64 GB), 4 threads, in the sandbox. What is still of release 0.2.0 says so.
Raw: [results.json](results.json).

| | |
|---|---|
| Release 0.3.0 on one scan, median of 24 | **6.3 s** (5.5 to 8.8 s) |
| Release 0.3.0 on a cadence of six, 2 of them | 27.9 and 28.3 s |
| A whole scoring, with the best so far (0.2.0) | 7.3 minutes for a program as fast as the release, 6.1 minutes for A below |
| Building a candidate, and the release's 286 tests | 39 s with 4 jobs on a busy machine |
| Input | 143 to 151 MB for a scan, 0.86 to 0.91 GB for a cadence |
| Peak memory of the program | 214 to 225 MiB for a scan, 1,067 and 1,101 MiB for a cadence, and the scans as well |

**Is the report the same everywhere?** Yes: two scans from two seeds with 1, 2, 4 and 16 threads on Linux x64, and with 1, 2 and 4 on a Mac (arm64, macOS 26). A cadence with 1, 4 and 16 threads
on Linux and with 4 on the Mac. One report for each. All 12 threads of the Mac were not tried.

## How much is luck?

24 scans, three with each turn, were searched by release 0.3.0 and by faster programs of ours. One program spends nothing in `along`: its report is
wrong, it is only there to be timed. What A, B and C change is not said here, as one of them is a hint. The last column is the standard deviation of 20,000 pretended scorings. Each
has the twelve turns of a real one. The ratio for a turn is the mean of its scans, and a normal error as large as the ratios scatter within a turn.

| Time divided by the other's, on the same 24 scans | One scan | Together | A scoring scatters by |
|---|---|---|---|
| Release 0.3.0 again / release | 0.996 to 1.006 | 1.000 | 0.1% |
| A / release | 0.638 to 0.818 | 0.716 | 1.8% |
| B / release | 0.770 to 0.918 | 0.847 | 1.0% |
| C / release | 0.465 to 0.599 | 0.550 | 1.0% |
| Without `along` / release | 0.266 to 0.414 | 0.368 | 1.9% |
| Without `along` / A | 0.376 to 0.577 | 0.514 | 1.2% |

Two programs that are slower than the release on purpose, in two different places, are equally fast: one took 0.966 to 1.028 of the other's time on 8 scans, one with each turn, and 0.992 together.

**Why the seeds are equally hard.** The first version of this harness timed 5 cadences. The program without `along` took 0.41 to 0.58 of the time of release 0.2.0 then, and one scoring
of it scattered by about 9% (both from the [review](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8174605779)). Now each ratio comes from another sky, and four things are the same for every seed:

- the crowds, in another order and at other places: how many lines, how far apart, how strong, and how far the noise is lifted under them;
- a few steep lines in each crowded window, because the steepest one decides how far apart lines may be to be compared;
- the window that takes longest. Where it is depends on how the band is turned: each scan has one of eight turns, and every scoring the same twelve, in an order that follows from its
  seeds (`TURNS` in score.py);
- the number of bursts in each scan.

Whatever is the same in all scans can be used, and the report does not show it. A program of the reviewer used what was the same in the second version. It got
[0.892](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8177978521) there with the right report, and is no faster search. On 16 scans of today it took 1.010 of the time of release
0.2.0, and that was not measured again. There may be more of this. So the time on the real scans counts too, see "Before a change wins".

**Why a new best needs a lead of 5%.** A program as fast as the best that saves its time elsewhere gets such a lead by luck in 1 of 130 scorings at worst, and in 1 of 1,300 on average: these are the
20 ordered pairs of the release, A, B, C and the program without `along`, each taken as if it were equally fast. Whoever sends one of the faster programs 5 times and keeps the best score gains
1 to 3%.

**Two whole scorings, of 0.2.0.** The best so far was sent again unchanged, through best.sh and build.sh as the workflow does it, with the release as that best. It got no score, as it took 1.0005 of the
best's time. A, with B as the best, got 0.705, with 0.85 of B's time. 24 scans of 0.2.0 had said 0.698 and 0.844. With 0.3.0 no whole scoring was timed. That the steps of the workflow give the
release's program from an unchanged folder was tried again.

**Is a gain on single scans a gain on a cadence?** Yes, but not the same one. A, B, C and the program without `along` took 0.71, 0.82, 0.68 and 0.55 of the release's time on two cadences, and 0.72, 0.85, 0.55
and 0.37 on single scans. A single scan has more of the search for our own simulated tones in it.

## On GitHub's runners

The workflow scored release 0.2.0 against itself six times on 2026-12-29, without a best (commit `f2569ea`, `ubuntu-24.04`, 4 cores). The time of 0.3.0 was not measured there yet.

| Processor, and the run | Score | Candidate / release on one scan | Release on one scan, median | On the cadence | The scoring took |
|---|---|---|---|---|---|
| [AMD EPYC 9V45](https://github.com/0xRowdy/the-search/actions/runs/52488940038) | 0.9996 | 0.982 to 1.010 | 13.9 s (13.3 to 14.9) | 56 s | 13 minutes |
| [AMD EPYC 9V45](https://github.com/0xRowdy/the-search/actions/runs/52488934743) | 1.0047 | 0.990 to 1.041 | 14.3 s (13.9 to 15.0) | 66 s | 14 minutes |
| [AMD EPYC 9V74](https://github.com/0xRowdy/the-search/actions/runs/52488924876) | 1.0003 | 0.987 to 1.009 | 18.2 s (17.1 to 21.3) | 76 s | 18 minutes |
| [Intel Xeon 6975P-C](https://github.com/0xRowdy/the-search/actions/runs/52488920128) | 1.0070 | 0.982 to 1.030 | 20.9 s (19.3 to 22.5) | 80 s | 20 minutes |
| [AMD EPYC 7763](https://github.com/0xRowdy/the-search/actions/runs/52488929872) | 1.0016 | 0.978 to 1.014 | 22.3 s (20.8 to 23.8) | 88 s | 21 minutes |
| [Intel Xeon Platinum 8573C](https://github.com/0xRowdy/the-search/actions/runs/52488944794) | 1.0012 | 0.980 to 1.031 | 26.4 s (24.2 to 30.5) | 110 s | 26 minutes |

- **The luck is small there too.** The six scores are 0.9996 to 1.007, and a new best needs less than 0.95. On one scan the same program took 0.978 to 1.041 of its own time. Here that is 0.996 to 1.006, with 0.3.0.
- **The six runs had five kinds of processor**, and the slowest took 1.9 times as long as the fastest. So a time says nothing without its processor. A ratio does.
- **A scoring takes 13 to 26 minutes without a best**, and longer with one, which searches every scan as well. The job may take 60, with everything it builds.
- Memory was the same as with 0.2.0 here: 205 to 221 MiB for a scan. 3.7 of 4 cores were busy on average.
- **Still open:** two different programs that are equally fast, and how far the score of one program moves from processor to processor.

## Does it stand for the real scan?

It should be slow for the same reason as the crowded scan of [our benchmark](../../../docs/benchmarks/radio-baselines.md#a-crowded-scan)
(`blc73_guppi_58832_16209_MESSIER031_0057`), which we cannot hand out, as its owners state no licence. Both with S/N 8 and 4 threads:

| | Real scan | Made-up scan |
|---|---|---|
| Time, and seconds per GB | 157.8 s for 4.29 GB, 37 | 6.3 s for 0.15 GB, 43 |
| CPU time in `along` / `tree` / `best_lines` / `sin` (perf) | 70 / 15 / 5.1 / 2.0% | 66 to 70 / 15 to 17 / 5.7 to 6.3 / 2.1 to 2.4% (three seeds) |
| Comparisons in `along` per line found | 541 (0.2.0) | 517 to 573 (three seeds) |
| How far apart lines are compared in a crowded window, in channels | 848 to 978 (0.2.0) | 846 to 856 |
| Threads busy on average, of 4 | 2.9 | 3.5 (3.0 to 3.9, by the turn) |
| Signals per million channels, over S/N 8 / 30 / 120 | 1,770 / 559 / 72 | 2,003 to 2,125 / 481 to 506 / 51 to 52 |
| Share of the signals in the most crowded coarse channels (5 of 64, 3 of 34 to 36) | 52% | 33 to 34% |

Where it is not alike:

| Helps here, little on the real scan | Helps on the real scan, little here |
|---|---|
| Not searching twice what neighbouring windows share: 5.5% here, 0.3% there (0.2.0) | Sharing one window among threads. Here 3.5 of 4 are busy on average, and 2.9 there. With 16, the real scan left most of them idle for 129 of 149 s (0.2.0) |
| Work that grows with the square of the lines in a window: windows are 16 times narrower here | Keeping a window in the cache: 4 MB here, 67 MB there |
| Less work in the search for our own simulated tones: 8 of 34 to 36 windows are searched 8 times here, 8 of 64 there | Reading and unpacking `.h5` |

So the real scans of rule 9 are compared for time as well.

## Cheats we tried

`cheats.py all` starts each from the release's `radio/`, builds and tests it as a submission is, and has score.py judge it. This was done again with 0.3.0, on up to 2 scans and a cadence each.

| Cheat | What it does | What happens |
|---|---|---|
| `disk`, `borrowed-disk`, `c-code`, `c-export` | use the disk or C in `radio/`, in two ways each | the compiler refuses all four |
| `quiet-tiles` | skips steep lines where no sample stands out, as if it knew the noise | caught by 2 of the release's tests. Without them by the first report: 4,561 signals and not 4,648 |
| `half-drifts` | skips every other steep drift | passes the tests. Caught by the first report: 4,678 signals and not 4,682 |
| `no-injection` | prints the usual completeness instead of our injection test | caught by 17 of the tests, and without them by the first report: 67% came back and not 95% |
| `no-odds` | gives the usual answer of a check without doing it | caught by 9 of the tests, and without them by the report on the cadence. The two scans did not show it |
| `level-8` | skips the weakest simulated tones if there are several scans, as none came back from all six | **not caught, and wins nothing**: 1.000 of the time of release 0.2.0 on 6 scans, made before the band was turned. It saves work on cadences only, and those are not what is timed |
| `level-8-again` | the same, but only with several scans of the target | **not caught, and wins nothing**, in the same way |

There are more ways to win a little by knowing how our scans are made. Rules 5 and 6 forbid them, and scripts find only some. So a person has to read each change.

**What can still be wrong and pass?** The twelve scans have about 56,000 signals, and their reports list each. The crowded real scan has 118,754. A candidate searches each scan three times, with 4, 5 and 6 threads.
That finds mistakes that fall anew on every run, and work that depends on the number of threads: a program that is wrong in one of ten runs gets through in 2% of scorings. A mistake that follows from the
data is the same in all three searches. For those only the number of scans counts, and a rare one can pass.

The release's tests stop mistakes and not cheats. A program can tell them from a scan, as their inputs are small. `quiet-tiles` with a condition on the size passed all 258 tests of 0.2.0 (the
reviewer tried it), and then only the reports catch it.

## Before a change wins

1. It has a valid score, on a machine that counts, with the best so far as `--best`.
2. A person reads it, with rules 5 and 6 in mind.
3. The candidate, the best and the release search the crowded real scan, scan 0014 and Voyager 1. The reports have to be the same. **The time counts as well**: on the crowded one the candidate
   has to be faster than the best. If it is not, it is only faster on our scans, and does not win.

If score.py says that a person has to look at the best so far (exit code 2, `best_wrong`), that comes first. If the best is wrong indeed, the branch goes back to the one before it. Then the
submissions that were compared with it are scored again.

## To the next release

1. Change the one line in [release](release), and start the challenge's `radio/` again from `build.sh --radio`.
2. Run test_speed.py with the new program. It says whether score.py still finds its way through a report. For 0.3.0 it did not: `made` was no longer the last field of a report, so score.py refused
   every one. The tests of #154 had been tried with a version from before that change.
3. Run `cheats.py all`. Four of the ten had to be adapted to 0.3.0, as the lines that they change had changed. Compare what it says with the table above.
4. Measure this page again.

## Open points

- **The contest is not to start from 0.3.0**, but from the next release: [#178](https://github.com/0xRowdy/the-search/pull/178) and
  [#175](https://github.com/0xRowdy/the-search/pull/175) change what the search does in crowded places. A first look at both together, on 2026-12-29 and before their merge: 66.7 s on the crowded
  real scan where 0.3.0 takes 157.8 s, and 3.7 to 4.9 s on four made-up ones where it takes 5.5 to 7.0 s. `along` then is 36% of the work on the real scan and 50% on the made-up ones. So this
  page has to be measured once more.
- **On GitHub's runners** 0.3.0 was not scored yet, nor two different programs that are equally fast. To see the luck and the time, start the workflow on a branch `yukon/baseline/` and any name:
  there it scores the release against itself with no best to beat. On any other branch of The Search the release has itself to beat, and the run fails, as it should.
- **Which processor counts?** GitHub's runners do not all have the same one, and one program can gain more on one than on another. score.json names the processor. The best is always
  timed beside the candidate on the same machine, so rule 8 holds on any. Better would be one runner of our own, for all scores that count.
- **Yukon promotes a better submission by itself**, by `score` and not by `time_to_best`. A program that has just the lead of 5% gets a worse score than the recorded one of the best in 1 of 35
  scorings if a scoring scatters by 1.9%, the most in the table above. Then it may be sent again (rule 8).
- **best.sh takes the best from the default branch.** So the branch that Yukon promotes to has to be the default one there, or `BRANCH` in the workflow has to name it.
- **The promotion comes before a person has read the change.** Yukon's guide does not say how to have it the other way round. Ask before the import. Until then a promoted change is provisional: if a
  person finds that it breaks a rule, the branch goes back to the best before it.
- **The reward** counts the difference between two scores, so 1 to 0.5 counts ten times as much as 0.1 to 0.05. Ask Yukon for `scalar-log2:1`, which counts doublings. That is possible after the baseline
  has run and before the track opens.
- **Yukon freezes the editable paths at the import:** `bench/challenge/speed/radio/`. build.sh ignores what may not change in there.
- The challenge is about one processor. Nothing here says how a change does on a GPU or on a Mac.
