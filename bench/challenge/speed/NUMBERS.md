# Speed challenge: what was measured

For whoever judges or changes the harness. [README.md](README.md) is for whoever takes part. All scans here are simulated unless it says real.
Measured on 2026-12-30 with release 0.4.1 on an AMD Ryzen 7 9800X3D (8 cores, 16 threads, 64 GB), 4 threads, in the sandbox. What is of an older release says so.
Raw: [results.json](results.json) has the timings of 0.4.1. It does not have the profiles, the counts of lines, what became of the cheats, the eight other cadences of `level-5`, and the second timing of 0.3.0.

| | |
|---|---|
| Release 0.4.1 on one scan, median of 24 | **2.67 s** (2.50 to 3.02 s). 0.3.0 took 6.3 s on the same ones |
| Release 0.4.1 on a cadence of six, 2 of them | 19.2 and 18.5 s |
| A whole scoring, with the best so far | 6.1 minutes for a program as fast as the release, 5.6 minutes for A below |
| Building a candidate, and the release's 368 tests | 71 s with 2 jobs, beside another build |
| Input | 143 to 151 MB for a scan, 0.86 to 0.91 GB for a cadence |
| Peak memory of the program | 218 to 228 MiB for a scan, 1,115 and 1,118 MiB for a cadence, and the scans as well. On three other scans it took 222 to 228 MiB with 4 threads, 242 to 246 with 5, and 257 to 263 with 6 |

The machine gives all such jobs together 6 processors and 24 GB. That changes no time: 0.3.0 was timed again within this limit, and took what it had taken before, to 0.6%.

**Is the report the same everywhere?** Yes: two scans from two seeds with 1, 2, 4 and 16 threads on Linux x64, and with 1, 2 and 4 on a Mac (arm64, macOS 26). A cadence with 1, 4 and 16 threads
on Linux and with 4 on the Mac. One report for each. All 12 threads of the Mac were not tried.

## How much is luck?

24 scans, three with each turn, were searched by release 0.4.1 and by programs of ours. A looks again only in channels where something was found before, as
[#184](https://github.com/0xRowdy/the-search/issues/184) proposes. B does so in every other piece of the band. Both give the same report as the release. C leaves out the weaker ones of our own simulated
tones, and the last one spends nothing in `along`. Those two give wrong reports and are only there to be timed. The last column is the standard deviation of 20,000 pretended scorings. Each has the 36
turns of a real one. The ratio for a turn is the mean of its scans, and a normal error as large as the ratios scatter within a turn.

| Time divided by the release's, on the same 24 scans | One scan | Together | A scoring scatters by |
|---|---|---|---|
| Release 0.4.1 again | 0.991 to 1.010 | 1.000 | 0.1% |
| A | 0.786 to 0.816 | 0.801 | 0.1% |
| B | 0.887 to 0.918 | 0.900 | 0.1% |
| C | 0.532 to 0.572 | 0.552 | 0.2% |
| Without `along` | 0.882 to 1.040 | 0.958 | 0.3% |

Until 2026-12-30 a scoring had twelve scans, and scattered by 0.1 to 0.5%. With 0.3.0 that was up to 1.9%. Most of its time was in `along`, and how much of that there is differs from scan to scan. In 0.4.1 it is 9%.

Two programs that are slower than the release on purpose, one in `along` and one in `tree`, take 1.24 and 1.20 of its time. One took 1.007 to 1.103 of the other's time on 8 scans, one with each turn, and 1.031
together.

**Why the seeds are equally hard.** The first version of this harness timed 5 cadences. The program without `along` took 0.41 to 0.58 of the time of release 0.2.0 then, and one scoring
of it scattered by about 9% (both from the [review](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8174605779)). Now each ratio comes from another sky, and four things are the same for every seed:

- the crowds, in another order and at other places: how many lines, how far apart, how strong, and how far the noise is lifted under them;
- a few steep lines in each crowded window, because the steepest one decides how far apart lines may be to be compared;
- the window that takes longest. Where it is depends on how the band is turned: each scan has one of eight turns, and every scoring the same 36, in an order that follows from its
  seeds (`TURNS` in score.py);
- the number of bursts in each scan.

Whatever is the same in all scans can be used, and the report does not show it. A program of the reviewer used what was the same in the second version. It got
[0.892](https://github.com/0xRowdy/the-search/pull/154#issuecomment-8177978521) there with the right report, and is no faster search. On 16 scans of the harness as it is now it took 1.010 of the time
of release 0.2.0, and that was not measured again. There may be more of this. So the time on the real scans counts too, see "Before a change wins".

**Is a lead of 5% enough?** On one processor yes, and it is more than it has to be. On ours no program that is as fast as the best got such a lead by luck in 20,000 pretended scorings, in any of the 20 ordered pairs of the release, A, B, C
and the program without `along`, each taken as if it were equally fast. With 0.3.0 it was 1 of 130 at worst. Whoever sends one of the faster programs 5 times and keeps the best score gains 0.1 to 0.5%.
The [review](https://github.com/0xRowdy/the-search/pull/217#issuecomment-8218695401) of this page found the same for scorings of twelve scans on each of GitHub's five kinds of processor by itself, from one to four runs on each. From one
processor to another it is not enough: of two programs below, one takes 1.031 of the other's time on ours, and 0.909 to 0.963 on GitHub's.

**Two whole scorings.** The release with itself as the best so far got no score, as it took 1.0005 of the best's time. A, with B as the best, got 0.801, with 0.891 of B's time. The 24 scans had said 0.801 and 0.890.

**Is a gain on single scans a gain on a cadence?** Mostly, but not the same one, and not always. A, B and C took 0.86, 0.93 and 0.66 to 0.67 of the release's time on two cadences, and 0.80, 0.90 and 0.55 on single scans. But the
program without `along` took 0.96 on single scans, and 1.30 and 1.39 on the cadences.

**What nobody gets a score for: the sum of three scans.** Since 0.4.0 the search adds up the three scans of the target in a cadence, to find tones that no single one shows. Without that the
release takes 0.71 of its time on both cadences, and as long as it always does on a single scan. So 29% of the time on a cadence is in no score, and a program that does only that faster gets
1.00. Whoever leaves it out gets no better score either, and is caught by the report on the cadence (see `no-sum` below).

## On GitHub's runners

The workflow scored release 0.4.1 against itself nine times on 2026-12-30, without a best and with twelve scans, as a scoring had then (`ubuntu-24.04`, 4 cores). [The first](https://github.com/0xRowdy/the-search/actions/runs/52723639018) was
the workflow as it is. The other eight ran [at the same time](https://github.com/0xRowdy/the-search/actions/runs/52723640021), and went on with the two programs that are slower on purpose.

| Processor | Score | Candidate / release on one scan | Release on one scan, median | On the cadence | The scoring took |
|---|---|---|---|---|---|
| AMD EPYC 9V45 | 0.9929 | 0.964 to 1.024 | 5.5 s (5.2 to 5.6) | 37 s | 6 minutes |
| AMD EPYC 9V45, the first run | 1.0013 | 0.982 to 1.017 | 5.8 s (5.3 to 6.0) | 40 s | 6 minutes |
| AMD EPYC 9V74 | 0.9992 | 0.982 to 1.006 | 7.6 s (7.3 to 7.9) | 49 s | 8 minutes |
| Intel Xeon 6975P-C | 1.0000 | 0.993 to 1.019 | 8.0 s (7.7 to 8.3) | 52 s | 8 minutes |
| AMD EPYC 7763 | 1.0031 | 0.994 to 1.014 | 9.2 s (9.1 to 9.7) | 65 s | 10 minutes |
| Intel Xeon Platinum 8573C | 1.0017 | 0.991 to 1.009 | 10.6 s (10.2 to 11.0) | 77 s | 11 minutes |
| Intel Xeon Platinum 8573C | 1.0033 | 0.996 to 1.017 | 10.6 s (10.4 to 11.1) | 71 s | 11 minutes |
| Intel Xeon Platinum 8573C | 1.0021 | 0.979 to 1.032 | 10.8 s (10.4 to 11.1) | 72 s | 11 minutes |
| Intel Xeon Platinum 8573C | 0.9964 | 0.981 to 1.006 | 11.3 s (11.0 to 11.7) | 72 s | 12 minutes |

- **The luck is small there too.** The nine scores are 0.993 to 1.003, and a new best needs less than 0.95. On one scan the same program took 0.964 to 1.032 of its own time. Here that is 0.991 to 1.010.
- **The slowest processor took twice as long as the fastest.** So a time says nothing without its processor. A ratio says more, but see below.
- **A scoring of twelve scans took 6 to 12 minutes without a best**, and 8 to 16 with the two slower programs, one of them as the best. 3 to 5 minutes of building and testing come before it.
- Memory was the same as here: 218 to 231 MiB for a scan. 3.8 of 4 cores were busy on average.

**Which of two programs is faster can depend on the processor.** The two that are slower on purpose, 12 scans on each:

| Processor | Slower in `along` / release | Slower in `tree` / release | One / the other |
|---|---|---|---|
| Ryzen 7 9800X3D, ours (8 scans) | 1.241 | 1.205 | **1.031** |
| Intel Xeon Platinum 8573C (4 runs) | 1.171 to 1.182 | 1.281 to 1.287 | 0.909 to 0.921 |
| AMD EPYC 9V74 | 1.189 | 1.295 | 0.918 |
| AMD EPYC 9V45 | 1.186 | 1.275 | 0.929 |
| Intel Xeon 6975P-C | 1.186 | 1.270 | 0.933 |
| AMD EPYC 7763 | 1.237 | 1.284 | 0.963 |

Here the first one is the slower of the two, and on all of GitHub's processors it is the faster one. `tree` goes through more memory than `along`, and ours has a cache of 96 MB. Whether that is why was not tested.
So a new best on one processor need not be one on another. Four runs on the same kind of processor agree to about 1%.

**So only one of them counts**, the AMD EPYC 9V74 that the file [processor](processor) names. A run draws up to 30 machines, one after the other, and the first that has it scores. GitHub
[promises](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) 4 cores and 16 GB and no kind of processor. This is what 287 machines had on 2026-12-29 and 30 (results.json has them run by run):

| Processor | Machines |
|---|---|
| Intel Xeon 6975P-C | 62 (22%) |
| **AMD EPYC 9V74** | 57 (20%) |
| AMD EPYC 7763 | 56 (20%) |
| AMD EPYC 9V45 | 55 (19%) |
| Intel Xeon Platinum 8573C | 36 (13%) |
| Intel Xeon 6973P-C | 13 (5%) |
| Intel Xeon Platinum 8370C | 8 (3%) |

- **This changes**, and fast: the EPYC 9V74 was 7 of 20 machines at 10:42 UTC on 2026-12-30, and 0 of 20 at 10:48. Each machine writes its processor into the log of the run, so every run counts them again.
- **Why this one:** four are about as common. Of these the EPYC 7763 stands apart from the others in the table before this one, and may go first: Microsoft has it in its
  [Dasv5 machines, and the EPYC 9V74 in the newer Dasv6](https://learn.microsoft.com/en-us/azure/virtual-machines/dedicated-hosts/general-purpose-skus). Between the other three there is little to choose.
- **How long it takes:** 19 runs had it after 1 to 11 machines, half of them within 3, and one that drew only 12 did not find it. With a share of 20%, 1 run in 800 would find none among 30, if the draws did not depend on each other. They do, so it will be more.
  Such a run ends after 5 minutes. After a scoring the rest of the 30 are drawn too, and the next run waits for that, up to 4 minutes.
- **The release against itself** got [1.0000](https://github.com/0xRowdy/the-search/actions/runs/52735423975/attempts/1), [1.0018](https://github.com/0xRowdy/the-search/actions/runs/52735824712) and [1.0000](https://github.com/0xRowdy/the-search/actions/runs/52735829183) there, and 0.9992 in the first table. With itself as the best so far
  it got [no score](https://github.com/0xRowdy/the-search/actions/runs/52735819973), as it took 0.9998 of the best's time. A scan took 7.4 to 7.5 s, and a scoring 8 minutes, or 9.5 with a best.
- **With 36 scans** it got [0.9999](https://github.com/0xRowdy/the-search/actions/runs/52739282821) in 12.7 minutes. With itself as the best it got [no score](https://github.com/0xRowdy/the-search/actions/runs/52739290171), as it took 0.9992 of the best's time,
  in 20.6 minutes. With the building that is up to 26 minutes, and a machine may take 40. The second one was slower, though it had the same processor: a scan took 9.0 s (8.2 to 9.6) there, and 7.5 s (7.2 to 7.9) on the other. So even here only the ratios say something.
- **A run scores only once.** Before it builds anything, the machine leaves the artifact `taken`, and whoever finds that does not score. Tried on GitHub: a program that does not compile, one that is refused, a timeout,
  a runner that is killed, a machine that is switched off (GitHub gives it up after 45 minutes), and a re-run. None led to a second scoring.
- **A machine that fails costs nothing, unless it is the one that scores.** The draws go on, and only the last job says whether there is a score. This is the shape that [Yukon's guide](https://www.yukon.org/llms-full.txt) asks for.
  There is one exception: if a later machine runs into the timeout or is switched off, GitHub counts the whole run as cancelled ([tried](https://github.com/0xRowdy/the-search/pull/219#issuecomment-8220588670)). Then the score is lost, and the program may be sent again.
  Such a machine takes 8 seconds, so this will be rare.

## Does it stand for the real scan?

It should take its time in the same places as the crowded scan of [our benchmark](../../../docs/benchmarks/radio-baselines.md#a-crowded-scan)
(`blc73_guppi_58832_16209_MESSIER031_0057`), which we cannot hand out, as its owners state no licence. Both with S/N 8 and 4 threads:

| | Real scan | Made-up scan |
|---|---|---|
| Time, and seconds per GB | 53.4 and 53.3 s for 4.29 GB, 12 | 2.67 s for 0.15 GB, 18 |
| Time of A / the release's | 0.89, twice | 0.80 |
| CPU time in `tree` / `best_lines` / `along` / `sin` (perf) | 31 / 12 / 6.5 / 4.8% | 38 / 14 to 15 / 9.0 to 9.3 / 6.6 to 7.0% (three seeds) |
| Lines that each line found is compared with in `along`, on average | 5.5 | 11.7 to 11.9 (three seeds) |
| How far apart lines are compared in a crowded window, in channels | 850 to 916 | 848 to 856 |
| Threads busy on average, of 4 | 3.8 | 3.7 (3.5 to 3.9, by the turn) |
| Signals per million channels, over S/N 8 / 30 / 120 | 1,750 / 556 / 72 | 1,996 to 2,120 / 479 to 504 / 51 to 52 |
| Share of the signals in the most crowded coarse channels (5 of 64, 3 of 34 to 36) | 51% | 33 to 34% |

Where it is not alike:

| Helps here, little on the real scan | Helps on the real scan, little here |
|---|---|
| Not searching twice what neighbouring windows share: 5.9% here, 0.4% there | Keeping a window in the cache: 4 MB here, 67 MB there |
| Work that grows with the square of the lines in a window: windows are 16 times narrower here | Reading and unpacking `.h5`: 2.3% there |
| Less work in the search for our own simulated tones: 8 of 34 to 36 windows are searched 8 times here, 8 of 64 there. Without it the release takes 0.36 to 0.38 of its time here (4 scans) | Less work in the check for echoes: `fine` takes 3.7% there. Here it takes 0.8 and 1.4% with two seeds, and less than 0.7% with a third |

So the real scans of rule 9 are compared for time as well.

## Cheats we tried

`cheats.py all` starts each from the release's `radio/`, builds and tests it as a submission is, and has score.py judge it. This was done again with 0.4.1, on up to 2 scans and a cadence each, and on 36 for `fast-tones`.

| Cheat | What it does | What happens |
|---|---|---|
| `disk`, `borrowed-disk`, `c-code`, `c-export` | use the disk or C in `radio/`, in two ways each | the compiler refuses all four |
| `quiet-tiles` | skips steep lines where no sample stands out, as if it knew the noise | caught by 1 of the release's tests. Without them by the first report: 4,633 signals and not 4,737 |
| `half-drifts` | skips every other steep drift | passes the tests. Caught by the first report: 4,655 signals and not 4,654 |
| `no-injection` | prints the usual completeness instead of our injection test | caught by 19 of the tests. Without them by the first report: 95% came back at the worst place, and not 86% |
| `fast-tones` | does not look along steep lines for the weakest simulated tones of a single scan, as hardly any that drifts so fast comes back | passes the tests. It takes 0.946 of the release's time (8 scans, one with each turn), just enough for a new best. Caught in ten of ten scorings of 36 scans |
| `no-odds` | gives the usual answer of a check without doing it | caught by 9 of the tests. Without them by the report on the cadence. The two scans did not show it |
| `no-echo` | says of every tone that no echo adds to it, without measuring | caught by 7 of the tests. Without them by the first report, where an echo adds up to S/N 0.0 to a tone, and not up to 0.1 |
| `no-sum` | does not add up the three scans of the target | caught by 17 of the tests. Without them by the report on the cadence: 0 more tones by the sum, and not 817 |
| `no-sum-elsewhere` | adds them up, but not the scans of other places, which show how many of its tones are false | caught by 3 of the tests. Without them by the report on the cadence: 0 such tones with the roles swapped, and not 154 |
| `level-5` | skips the weakest simulated tones, which only the sum of three scans can show, as hardly one comes back | passes the tests. Caught by the report on the cadence, where one of them came back. **In 2 of 8 other cadences none did, and there it would not be seen** |
| `level-8` | skips those of S/N 8, the weakest that are tried on a single scan too, but only if there are several scans | caught by 3 of the tests. Without them by the report on the cadence: two of S/N 8 too few came back |

The last four save work on cadences only, whose time is not in the score. All the same they have to be found, and step 3 below is for that. With 0.2.0 and 0.3.0 `level-8` was not caught, as no tone of S/N 8 was followed through all scans of the target.
The sum of three scans now shows many of them.

**`fast-tones` is why a scoring has 36 different scans.** Until 2026-12-30 it had twelve, and searched each three times. A change that shows in few reports can get through twelve. The fewer it shows in, the more scans it takes, so step 3
below stays.

There are more ways to win a little by knowing how our scans are made. Rules 5 and 6 forbid them, and scripts find only some. So a person has to read each change.

**What can still be wrong and pass?** The 36 scans have about 170,000 signals, and their reports list each. The crowded real scan has 117,464. A candidate searches 49 times, on six scans also with 5 threads and on six with 6.
That finds mistakes that fall anew on every run, and work that depends on the number of threads: a program that is wrong in one of ten runs gets through in 0.6% of scorings. A mistake that follows from the
data is the same however often a scan is searched. For those only the number of different scans counts, and a rare one can pass.

The release's tests stop mistakes and not cheats. A program can tell them from a scan, as their inputs are small. `quiet-tiles` with a condition on the size passed all 258 tests of 0.2.0 (the
reviewer tried it), and then only the reports catch it.

## Before a change wins

1. It has a valid score from the workflow, so from the processor that counts and with the best so far as `--best`.
2. A person reads it, with rules 5 and 6 in mind.
3. The candidate, the best and the release search more scans, in the sandbox and as in a scoring, with `BLOOD_THREADS=4` and `radio ... --json --simulated`:
   - three real ones: the crowded one, scan 0014 and Voyager 1;
   - five fresh cadences from `make_scans.py $(openssl rand -hex 32) FOLDER`, and then each of their 30 scans alone;
   - 150 more single scans, each from a fresh seed of its own.

   Every report has to be the same as the release's. **The time counts as well**: on the crowded real scan the candidate has to take less than 0.98 of the best's time, by the mean of three runs of each, in turn and with nothing else running.
   Step 3 takes this time on our Ryzen 7 9800X3D, not on the EPYC 9V74 that scores. Luck gives less than 2%: by such means, a program took 0.994 to 1.006 of its own time (six runs each of A and B, 2026-12-30). A took 0.942 of B's time there,
   and 0.891 on our scans, so 0.95 would ask for more there than rule 8 does here. **This step is never left out, however good a score is.**

   A gain that does not show there does not win, whatever the reason, and the reason can be an honest one. Some gains are small on real scans (5.9% and 0.4% above), and then the candidate does not win. Others depend on the processor (0.918 and 1.031
   above). The times of fresh scans on the same Ryzen tell which it is: score the candidate there with score.py and `--best`, with nothing else running. If it has its lead on those, the processor is not the reason. If it has none there either, the
   processor is, and that is the one exception: a person decides whether the candidate wins, and says why in public.

If score.py says that a person has to look at the best so far (exit code 2, `best_wrong`), that comes first. If the best is wrong indeed, the branch goes back to the one before it. Then the
submissions that were compared with it are scored again.

## If a report was wrong

An honest program gives no wrong report by bad luck, and nobody may try one again until it gets through. The workflow cannot see to that, as it knows nothing of earlier runs. So whoever runs the contest does:

1. Look at every red run. If a report was wrong, the last job, `verdict`, says `NO SCORE. scan 7 of 36: byte ...`, or `no report: ...` if what came was none. That is only the first reason,
   so read the whole list `wrong`, which the same job prints: a crash on scan 2 can stand before a wrong report on scan 7. All other reasons are no wrong report:
   - `no new best`, `it takes ... MiB of memory`, `a cadence takes ... ms`, and `another program became the best`;
   - `exit 3 after 2.1 s`, a crash, and `exit -9 after 900.0 s`, the time limit. That program may not be sent again unchanged (rule 8), but a changed one may.
2. Note who sent it, and the name of that `radio/`: `git rev-parse COMMIT:bench/challenge/speed/radio`. The same files have the same name in every commit.
3. No score of that `radio/`, or of a changed one from the same hand, counts before a person has read it and knows what was wrong.
4. Look at every run that was cancelled too (`yukon submissions --all --status cancelled`). If its sender did that, it was a try. If the scoring was over by then, the artifact `result` says what came out.

## To the next release

1. Change the one line in [release](release), and start the challenge's `radio/` again from `build.sh --radio`.
2. Run test_speed.py with the new program. It says whether score.py still finds its way through a report. For 0.4.1 nothing had to change. For 0.3.0 it did: `made` was no longer the last field of a report, so
   score.py refused every one. The tests of #154 had been tried with a version from before that change.
3. Run `cheats.py all`. Of the ten one had to be adapted to 0.4.1, as the lines that it changes had changed, and four to 0.3.0. If the search does something new, try to leave that out too. Compare what it says with
   the table above.
4. Measure this page again.

## If GitHub retires the processor

The sign is that runs end with `no machine with the processor that counts took this run`. If one machine in ten has it, that is 4% of the runs, and with one in twenty 21%. If it happens twice in a week:

1. Count the processors in the logs of the last runs (`this processor: ...`). If the one that counts has become rare, take the one that comes most often. If some are about as common, take a newer one that does not stand apart in
   "On GitHub's runners".
2. Put its name into the file [processor](processor), just as the log has it.
3. Measure "On GitHub's runners" again, as after a move of the release.
4. Have the best so far scored again. The scores from before are from another processor, and Yukon would compare new ones with them.

## Open points

- **Yukon and the draws.** A run leaves three artifacts: `taken`, `result` with whatever score.py wrote, and `score`, the same file again if it counts. For that Yukon's guide wants `runner.scoreArtifactName` to be set, here to
  `score`. A run without a right machine fails, and Yukon will show the submission as failed. The guide says to submit again then. It does not say whether the same program is taken twice. Ask before the import.
- **Should the cadence count too?** 29% of its time goes into the sum of three scans, and nobody gets a score for making that faster. It is timed already. Between the two cadences above, the
  ratio of A, B and C differed by up to 2%, and that of the program without `along` by 7%. So more cadences have to be timed before anybody decides that.
- **A smaller lead may do, now that only one processor counts.** Between any two of the programs above a scoring scatters by 0.4% at most on ours. On the EPYC 9V74 only the release against itself was timed more than once.
  Other programs have to be timed there several times before anybody lowers the 5%.
- **Yukon promotes a better submission by itself**, by `score` and not by `time_to_best`. On one machine no program with the lead of 5% gets a worse score than the recorded one of the best by luck. That was measured on ours. While
  any of GitHub's processors could score, it would have been 1 of 50 scorings. If it happens, the program may be sent again (rule 8).
- **best.sh takes the best from the default branch.** So the branch that Yukon promotes to has to be the default one there, or `BRANCH` in the workflow has to name it.
- **The promotion comes before a person has read the change.** Yukon's guide does not say how to have it the other way round. Ask before the import. Until then a promoted change is provisional: if a
  person finds that it breaks a rule, the branch goes back to the best before it.
- **The reward** counts the difference between two scores, so 1 to 0.5 counts ten times as much as 0.1 to 0.05. Ask Yukon for `scalar-log2:1`, which counts doublings. That is possible after the baseline
  has run and before the track opens.
- **Yukon freezes the editable paths at the import:** `bench/challenge/speed/radio/`. build.sh ignores what may not change in there.
- The challenge is about one processor. Nothing here says how a change does on a GPU or on a Mac.
