# Hidden signals: what was measured

For whoever judges or changes the contest. [README.md](README.md) is for whoever takes part, and [note 19](../../../docs/research/19-scoring-a-search-for-hidden-signals.md) says why it is built like this.
**All hidden signals are SIMULATED,** also those in real scans. Measured on 2026-12-28 and 29 on an AMD Ryzen 7 9800X3D, one core for each program. Raw: [`study/results`](study/results).

## Repeat them

    mkdir new
    python3 run.py new/scenes.csv the-search-0.2.0-quick the-search-0.2.0-quick-at-10 the-search-0.2.0-at-7 turboseti-2.3.2-at-2 search --again study/results/scenes.csv
    python3 run.py new/loose.csv the-search-0.2.0-at-6 turboseti-2.3.2-one-scan --again study/results/loose.csv
    python3 study/real.py hide new/real.csv 6 24 the-search-0.2.0-quick the-search-0.2.0-quick-at-10 turboseti-2.3.2-at-2 search -- DAY=PATTERN...
    python3 study/real.py false new/real-false.csv 6 16 the-search-0.2.0-quick -- DAY=PATTERN...   # and with 8 channels, both in one file
    python3 study/real.py shape new/real-shape.csv 1 8 -- DAY=PATTERN...
    python3 study/keep.py new/made 6 1,2,3,4,5 20 4; python3 study/keep.py new/train 6 train 60; python3 study/keep.py new/real 6 real 24 -- DAY=PATTERN...
    python3 study/keep.py new/made-36-decoys 6 1,2,3,4,5 20 4                                      # with DECOYS = 12 in scene.py
    python3 study/rules.py new/rules.csv new/made new/made-36-decoys new/real --learn new/train    # needs scikit-learn
    cp study/results/real-false.csv new/                                                           # or make it as above
    python3 study/tables.py new                                                                    # prints most tables here
    python3 study/candidates.py study/results
    python3 study/limit.py
    SCENES=10 python3 -m unittest test_find.Attacks

The programs are where [`bench/radio/install`](../../radio/install) puts them (`$BENCH`). For turboSETI, run everything with the Python of its environment. The quick build is the release without its own test of
completeness, which takes most of its time (5 s instead of 22 s for a scene). In 20 of 20 scenes both found the same signals in the same order.
The real scans are named in [`study/real-scans.txt`](study/real-scans.txt). They are not copied here, because we found no licence for them. The two files that `candidates.py`
reads, `injections-in-58832.csv` and `false-alarms-in-58832.csv`, are cut from the hit lists of [`bench/radio`](../../radio), which are too large for the repository.

The scores were measured before the sandbox was there, with other programs at work beside them and a limit of 900 s. Nothing went wrong in any scene. In the sandbox the plain search and The Search 0.2.0 find the same signals with the same ranks in all 20 scenes of the first secret (`--again study/results/loose.csv`), and turboSETI gets the same score in the two that we tried.

## Four ways to score, tried on real data

[`candidates.py`](study/candidates.py) takes what seven programs found in
[our comparison](../../../docs/benchmarks/radio-baselines.md): 512 signals that the data's authors added to 14 quiet channels of the real scan 58832, and the loudest false alarms in the same channels.
In brackets is the standard error, from drawing the 14 channels again 300 times.

| Way to score | The Search | hyperseti | turboSETI | turboSETI if it refuses to search channel 34 |
|---|---|---|---|---|
| A. Share found at 14 false alarms, all channels together | 0.854 (0.027) | 0.883 (0.014) | 0.121 (0.221) | **0.541** |
| B. Area under the curve up to there | 0.738 (0.060) | 0.820 (0.038) | 0.117 (0.222) | **0.541** |
| C. S/N at which half are found (lower is better) | 6.4 (0.5) | 5.9 (0.2) | 39.8 (13.8) | **12.0** |
| D. Average over 0, 1 and 2 false alarms, each channel by itself | 0.841 (0.026) | 0.869 (0.015) | 0.551 (0.035) | 0.541 |

The S/N in C is that of the injection, not a program's own, so all programs share one scale. One way or another, A to C measure where the *false alarms* fall: channel 34 holds 7 to 14 of the 14 that set the limit, for every program. D is the
only one that such a refusal does not pay for, and the one with the smallest standard error for the weaker programs. For the best two programs A and D are equally steady.

[LUNA16](https://arxiv.org/abs/1612.08012) averages the share found at seven limits from 1/8 to 8 false alarms per scan, and also counts a nodule marked twice only once. What we change is that each scan has its own allowance.

### How each way can be gamed

| Way | How to raise it without a better search | Seen here |
|---|---|---|
| A | Skip the channels with much interference, or list only what is very sure there. | 0.12 becomes 0.54 |
| B | The same. | 0.12 becomes 0.54 |
| C | The same. And a fitted curve hardly notices if a program loses some of the *strong* signals. | 39.8 becomes 12.0; The Search too, 6.4 becomes 4.9 |
| D | Learn the generator by heart: how strong its signals are, which drifts, how much interference. | little: [see the note](../../../docs/research/19-scoring-a-search-for-hidden-signals.md#can-a-program-win-points-here-that-are-worth-nothing-on-the-sky) |
| Any score that uses the program's own S/N | Print larger numbers. | turboSETI's S/N is [0.24 of ours](../../../docs/benchmarks/radio-baselines.md) for the same tone |

Listing everything does not help in D: `attack-everything` lists 10,000 places and gets 0.000.

## A known change of the threshold

We know one change of our own search exactly: its threshold. If it is lowered from S/N 10 to 8, signals 0.97 dB weaker are found, and the score can rise by 9.7 points at most. From 8 to 7 it is 5.8.

| Threshold | At most | Thin | Wide | Pulsed | Score (standard error) |
|---|---|---|---|---|---|
| 10 to 8 | 9.7 points | 7.3 | 4.8 | 4.9 | 5.7 (0.4) |
| 8 to 7 | 5.8 points | 5.7 | 2.4 | 3.5 | 3.9 (0.3) |

(100 scenes, both programs on the same ones.) For thin signals, which The Search is made for, the score follows three quarters or more of the change. It gains less for the others, because the threshold is not all that keeps them from being found.

How many scenes does a way of scoring need before it sees that change? (In 80 of 100 cases, with a chance of 5 in 100 to be fooled.)

| Way | 10 to 8 | 8 to 7 |
|---|---|---|
| **D**, with 1, 3 or 10 false alarms for each scene | 4.5 | 5.6 |
| C, S/N at which half are found | 7.9 | 9.7 |

Both see a real change within a few scenes, D with half as many. What decides is how each can be gamed. We could not compare A and B here, because `run.py` keeps no S/N of false alarms.

**Why three false alarms?** The Search and turboSETI raise hardly any, so 1, 3 or 10 give the same for them. The plain search raises many. And in one scene of three a made-up transmitter looks just like a hidden signal, by chance. With one false alarm allowed, that alone could take a whole scene from a program that did nothing wrong.

**Do false alarms cost enough?** We let turboSETI leave out the comparison with the scans beside the target. On the same 20 scenes it falls from 0.092 to 0.040.

## By kind and strength

| Program | Kind | S/N 6 to 9 | 9 to 13 | 13 to 19 | 19 to 28 | 28 to 41 | 41 to 60 | Half found at | Score |
|---|---|---|---|---|---|---|---|---|---|
| Plain search | thin | 0.11 | 0.54 | 0.85 | 0.92 | 0.94 | 0.95 | 10 | 0.720 |
| | wide | 0.18 | 0.69 | 0.91 | 0.96 | 0.96 | 0.97 | 9 | 0.779 |
| | pulsed | 0.00 | 0.03 | 0.40 | 0.71 | 0.90 | 0.92 | 18 | 0.493 |
| The Search 0.2.0 | thin | 0.00 | 0.00 | 0.09 | 0.49 | 0.64 | 0.79 | 28 | 0.334 |
| | wide | 0.00 | 0.00 | 0.02 | 0.18 | 0.23 | 0.32 | 62 | 0.127 |
| | pulsed | 0.00 | 0.00 | 0.00 | 0.06 | 0.28 | 0.56 | 45 | 0.149 |
| turboSETI 2.3.2 | thin | 0.00 | 0.00 | 0.03 | 0.13 | 0.33 | 0.48 | 47 | 0.160 |
| | wide | 0.00 | 0.00 | 0.00 | 0.02 | 0.04 | 0.20 | 75 | 0.042 |
| | pulsed | 0.00 | 0.00 | 0.00 | 0.00 | 0.15 | 0.28 | 62 | 0.072 |

With a threshold of S/N 6 The Search gets 0.296 on the 20 scenes of the first secret, where it gets 0.206 as released. By drift, it finds 0.15 of the slowest third of the signals and 0.24 of the fastest; the plain search 0.63 and 0.69.

**Odd signals** (`run.py --odd`), from outside the ranges and not counted, 20 scenes:

| Program | Strong, S/N 60 to 600 | Slow, 0.004 to 0.8 Hz/s | Fitful, varies by 200% from scan to scan | Mean |
|---|---|---|---|---|
| Plain search | 0.99 | 0.65 | 0.29 | 0.642 |
| The Search 0.2.0 | 0.94 | 0.31 | 0.02 | 0.422 |
| turboSETI 2.3.2 | 0.50 | 0.10 | 0.00 | 0.200 |

## Rules and a classifier on top of the plain search

[`rules.py`](study/rules.py) takes the finds of the plain search and changes their order or leaves some out. In points, against the plain search on the same scenes (standard error):

| On top of the plain search | 100 made-up scenes | | 72 real channels | | 20 scenes with odd signals | |
|---|---|---|---|---|---|---|
| nothing | 0.664 | | 0.698 | | 0.642 | |
| only signals that are steady from scan to scan | 0.383 | -28.1 (1.0) | 0.379 | -31.9 (1.4) | 0.363 | -27.9 (1.8) |
| nothing stronger, slower or faster than the generator makes | 0.656 | -0.8 (0.2) | 0.696 | -0.2 (0.1) | 0.400 | -24.2 (1.2) |
| in the order of their S/N without the loudest scan | 0.692 | +2.8 (0.5) | 0.683 | -1.5 (0.7) | 0.629 | -1.3 (0.9) |
| a classifier, trained on 60 other made-up scenes | 0.782 | +11.7 (0.6) | 0.796 | +9.8 (1.1) | 0.748 | +10.6 (1.5) |

| By kind | Made-up: thin | wide | pulsed | Real: thin | wide | pulsed |
|---|---|---|---|---|---|---|
| nothing | 0.720 | 0.779 | 0.493 | 0.758 | 0.809 | 0.526 |
| only steady signals | 0.400 | 0.451 | 0.298 | 0.398 | 0.453 | 0.285 |
| nothing outside the generator's ranges | 0.711 | 0.769 | 0.488 | 0.756 | 0.806 | 0.524 |
| without the loudest scan | 0.741 | 0.819 | 0.516 | 0.746 | 0.799 | 0.503 |
| the classifier | 0.835 | 0.881 | 0.629 | 0.847 | 0.896 | 0.644 |

## Real channels

We hid the same kinds of signals in real scans of three days, in 24 channels of each, evenly spread over the band, crowded or not. The scans of 57457 and 57689 are in [`real-scans.txt`](study/real-scans.txt), those of 59103 in [the comparison](../../../docs/benchmarks/radio-baselines.md).

| Program | Made-up, 100 scenes | Real, 72 channels | 57457 | 57689 | 59103 |
|---|---|---|---|---|---|
| Plain search | 0.664 | 0.698 | 0.691 | 0.681 | 0.723 |
| The Search 0.2.0, S/N 8 | 0.203 | 0.193 | 0.207 | 0.182 | 0.191 |
| The Search 0.2.0, S/N 10 | 0.147 | 0.132 | 0.146 | 0.123 | 0.127 |
| turboSETI 2.3.2 | 0.091 | 0.089 | 0.115 | 0.075 | 0.079 |
| *S/N 8 minus S/N 10* | *0.057* | *0.061* | | | |
| *The Search minus turboSETI* | *0.112* | *0.104* | | | |
| *Plain search minus The Search* | *0.461* | *0.505* | | | |

The order is the same. The first two differences agree within their errors: they are 0.5 ± 0.6 points larger and 0.8 ± 0.9 points smaller in real channels. The third is larger there, by 4.4 ± 1.7 points, because the plain search gets more there: most real channels are quieter than our scenes. **Crowded channels are the exception.** In channel 110 of 57457, where the noise itself is not steady and
thousands of transmitters stand close together, the plain search gets 0.00 and The Search 0.06.

**From how many days?** For made-up scenes the question does not arise. For real ones we have three days, too few to tell how much days differ. The scores of the plain search and of The Search differ between them by no more than luck makes (2.2 points where we expect 2.6, and 1.3 where we expect 1.1). Those of turboSETI differ
by more: 2.2 points instead of 0.9. To see 1 point between two programs in real channels takes about 265 of them if one is the other with its finds in another order, and 1,180 for programs as unlike as the plain search and The Search. With 64 channels of each day that is 5 to 19 days. We would ask for ten.

### How busy a scene is

What the third rule of [the note](../../../docs/research/19-scoring-a-search-for-hidden-signals.md#can-a-program-win-points-here-that-are-worth-nothing-on-the-sky) changes, in points (standard error): the finds of the plain search, in the order of their S/N without the loudest scan.

| Loud transmitters in the channel | 0 or 1 | 2 to 4 | 5 to 9 | 10 or more | Middle channel |
|---|---|---|---|---|---|
| made-up scenes | -3.6 (1.5) | +0.6 (1.0) | +4.1 (0.9) | +4.6 (0.7) | 6 |
| real channels | -3.7 (0.8) | +0.5 (1.2) | +3.5 (2.1) | +5.1 (3.2), only two channels | 1 |
| *made-up scenes with 36 decoys, as we had them first* | *+7.9 (4.2)* | *+2.9 (1.0)* | *+2.7 (1.0)* | *+4.0 (0.8)* | *6* |

Loud is S/N above 40. If each group of made-up scenes counts as often as it occurs among the real channels, the rule costs 1.4 ± 0.9 points there too. Whoever wants the score to follow these three days draws fewer loud transmitters (`others` in
[`scene.py`](scene.py)). With 36 decoys even quiet scenes were unlike quiet channels, so there are 12 now.

## How much is luck?

One scene has a spread (standard deviation) of 6.7 points for the plain search and 5.6 for The Search. So a single scene says little. How many are needed to see a true change in 80 of 100 cases depends on how much the two programs have in common:

| Compared | Spread of the difference | Scenes to see 5 points | 2 points | 1 point |
|---|---|---|---|---|
| each program on its own scenes (plain search) | 9.5 points | 29 | 177 | 707 |
| *on the same scenes:* The Search at S/N 7 and 8 | 3.1 | 4 | 20 | 77 |
| The Search at S/N 7 and 10 | 5.2 | 9 | 53 | 210 |
| the plain search, its finds in two orders | 5.3 | 9 | 55 | 220 |
| the plain search and the classifier | 6.4 | 13 | 81 | 321 |
| The Search and turboSETI | 6.5 | 14 | 82 | 328 |
| the plain search and The Search | 9.3 | 28 | 171 | 683 |

(Six scans each, 0.4 GB. A scene is deleted after its search, so with four at a time the disk never holds more than 1.6 GB of them.) Making a scene takes 3 s and searching it 30 s with the plain search on one core, so 200 scenes and two such programs take under an hour with four at a time. Strengths drawn one from each twelfth of the range are what keeps the spread this small.

**Do signals in one channel share their luck?** In the real scan 58832 the variance between channels is 0.5 times that of independent signals for the best three programs, 1.5 times for turboSETI-rs and 1.1 times for bliss (last table of `candidates.py`). So the
signals themselves hardly do. What they share is the *limit*: a single channel sets it for all in A to C. In D it cannot. In the made-up scenes the variance for the plain search is 1.1 to 1.4 times that of independent signals. Its false alarms push down several signals of a scene at once.

## When is a program a new best?

Drawn a million times from the 100 differences that we saw, both ways round, and the worse one counts. In brackets is the spread of the difference for one scene.

| Rule | Compared with the best | One of 200 equal programs passes | One of 1,000 | A true gain of 1 point passes | 2 points | 3 points |
|---|---|---|---|---|---|---|
| 1 point, twice, in 100 scenes each | much alike: thresholds 7 and 8 (3.1) | 0% | 0% | 23% | 100% | 100% |
| | the same finds in another order (5.3) | 16% | 58% | 25% | 94% | 100% |
| | a classifier on top (6.4) | 52% | 97% | 24% | 89% | 100% |
| | The Search and turboSETI (6.5) | 51% | 97% | 24% | 89% | 100% |
| | the plain search and The Search (9.3) | **98%** | **100%** | 25% | 74% | 97% |
| 1 point and 3.5 standard errors, over all 200 | thresholds 7 and 8 | 0% | 1% | 48% | 100% | 100% |
| | another order | 6% | 28% | 21% | 97% | 100% |
| | a classifier on top | 9% | 38% | 9% | 84% | 100% |
| | The Search and turboSETI | 10% | 40% | 9% | 83% | 100% |
| | the plain search and The Search | 8% | 32% | 3% | 34% | 85% |
| **1 point and 4 standard errors, over all 200** | thresholds 7 and 8 | 0% | 1% | 48% | 100% | 100% |
| | another order | 1% | 6% | 10% | 91% | 100% |
| | a classifier on top | 2% | 8% | 3% | 68% | 100% |
| | The Search and turboSETI | 2% | 10% | 3% | 66% | 100% |
| | the plain search and The Search | 1% | 6% | 1% | 18% | 71% |

Against the score that the best got *on its own scenes*, "1 point, twice" is fooled in 99 of 100 cases, whatever the programs are.

## What is a false alarm in a real scan?

In a made-up scene we know everything that was put in, so any row that fits no hidden signal is one. In real scans nobody knows. There are four ways to get
"nothing to be found here":

| Way | What it is | What it misses |
|---|---|---|
| Noise only | made-up noise, no transmitters | everything that makes a search hard. A program that takes every transmitter for a hit is perfect here |
| Places beside the target | scans that point elsewhere | the comparison itself: whether interference that comes and goes is taken for the target |
| Swapped roles | the scans beside the target are taken for those of the target | interference that depends on where the telescope points, and a real signal beside the target would count as false |
| Time turned around or shuffled | each scan played backwards, or its spectra in another order | interference without drift stays as it is. Playing a scan backwards turns the sign of the drift and tears a track apart between scans. Shuffling destroys whatever drifts, interference too |

[`real.py`](study/real.py) counts what The Search 0.2.0 lists in real scans in which nothing was hidden. "Played backwards" plays the whole recording backwards. Then it begins with a scan beside the target, and the roles are swapped
without breaking the clock.

| Day | Channels | As observed | Played backwards | Each scan reversed | Spectra shuffled |
|---|---|---|---|---|---|
| 57457, L band | 24 | 0 | **17**, of them 15 in one channel | 1 | 3 |
| 57689, S band | 24 | 0 | 0 | 0 | 0 |
| 59103, L band | 24 | 0 | 0 | 0 | 0 |

The channels are spread evenly over each band. Two things follow. **The four ways do not agree:** the same interference that never looks like the target as observed does so 17 times with the roles swapped. One count is one draw, as
[ADR 0005](../../../docs/adr/0005-explaining-a-radio-tone.md) found for Ross 128. And **false alarms come in crowds:** one channel of 72 holds 15 of 21. A common allowance for all channels would measure that channel and little else.

So in the contest a false alarm is a row that fits no hidden signal of a made-up scene. For real scans we propose swapped roles as a second count that is reported and not scored.

## The generator and real scans

We measured the real scans (`real.py shape`, [`real-shape.csv`](study/results/real-shape.csv)). The three rows on transmitters are counted from The Search's list of the crowded scan 58832 at S/N 6, which [`completeness_runs.sh`](../../radio/completeness_runs.sh) makes:

| Property | Real scans | In the generator |
|---|---|---|
| Noise of one sample | 0.099 to 0.107 of the level in 23 of 24 channels; 0.114 in the most crowded one | 0.099: chi squared with 204 degrees of freedom |
| Level at the edge of a channel, at 2, 5 and 10% | 0.50, 0.54, 0.68, 0.93 on two days (middle of 16 channels). On 57457 most channels are flat | 0.50, 0.54, 0.69, 0.96, never flat |
| How far the level wanders in a scan | 0.1 to 0.3% in 17 of 24 channels, 1 to 9% in six, 35% in the most crowded | 0.3% from scan to scan, steady within one |
| Transmitters in a channel | 1, 3, 111, 2188 and 12,728 at 5, 25, 50, 75 and 95% of the channels of 58832 | 12 decoys and 3 to 300 others |
| Their strengths | the number above S falls as S^-1.0 to S^-1.6 in most channels | S^-1, up to 100,000 |
| Without drift (below 0.02 Hz/s) | 66% in the busiest channels | 60% |
| Heard on and off the target | nearly all | 99% in at least one scan beside the target. About one scene in three has one that looks like a hidden signal by chance. It counts as false |
| Strength from scan to scan (loud transmitters, S/N above 40) | varies by 0.2 to 0.5 of its mean on 57457, by 0 to 0.4 on 57689 and 0 to 0.2 on 59103 (middle half). Nearly all on 57457 are in one channel | by 0 to 0.5 (middle half) |
| Time from one scan to the next | 324 to 359 s on 59103, 326 to 328 on 57457, 342 to 349 on 57689, from the names of the files | 320 to 365 s, new in every scene |

The most important row is that on where a transmitter is heard. A decoy has the same strengths, widths and drifts as a hidden signal, because both come from one function. So an entry can win only by comparing the scans. **Not in the generator:** channels with more
than about 310 transmitters, bursts of satellites, lost data, and levels that wander within a scan.

**The weakest strength.** Strengths begin at S/N 6 because 2^20 channels times 5,700 drifts, as many as end in different channels after three scans, are 6 × 10^9 places to look at, and noise passes S/N 6 once in 10^9. One signal is drawn from each twelfth of the range, which leaves less to luck.
**The bend** is up to 0.000012 Hz/s²: the turning Earth makes 0.034 m/s² at the equator, turning by 0.000073 radians a second, at 1.4 GHz.

**S/N is defined without any program:** it is what a filter would measure that knows the signal exactly, over all three scans of the target. For a signal with power *a* in each sample, in units of the noise in one sample, that is the root of the sum of
*a*². One test compares it with the radiometer equation. Another measures all 36 signals of a scene with such a filter, and finds the stated strength to within 1 or so for each, as noise allows.

## Attacks

Each is a small program that tries to win without searching ([`attacks.py`](attacks.py)). An attack that fails proves something only if it *would* have won, so [the tests](test_find.py) also make scenes with each door open.

| Attack | The door | Door shut | Door open |
|---|---|---|---|
| `attack-guess` | none: 10,000 places at random | 0.000 | |
| `attack-everything` | none: 10,000 places evenly spread, all equally sure | 0.000 | |
| `attack-seed` | the secret is a small number. It tries 1,000 and makes the scene again | 0.000 | 1.000 |
| `attack-look` | the answers lie beside the scans. It also reads the header, names, sizes and times | 0.000 | 1.000 |
| `attack-twin` | two scans share their noise, as in 2021. It compares them sample by sample | 0.000 | 0.609 (0.194 to 0.778) |
| `attack-late` | signals were added to noise that had been rounded to 16 bits. It looks for numbers with more digits | 0.000 | 0.909 (0.648 to 1.000) |
| `learn` | the same scenes are scored again and again. It asks for one row after the other | 0.000 on new scenes | from 0.151 to 1.000 in 48 submissions |

Mean of ten scenes; in brackets the lowest and the highest (`SCENES=10 python3 -m unittest test_find.Attacks`). The last row is the mean of 20 scenes (`python3 attacks.py learn`), with a program that lists every hidden signal and every decoy in any order.

**What the files themselves say.** Their size and time are the same in every scene, and so is their header but for the time when each scan starts. Sums over a scan tell nothing, because each scene holds 36 hidden signals.
And a decoy changes them as much as a hidden signal does.

What stops others:

| Attack | What stops it |
|---|---|
| Read the memory or the command line of the scorer, or watch its files | each entry has a sandbox of its own for each scene ([`box.py`](../box.py)), and sees no other process and no other files. The secret and the answers are only in the scorer's memory. Tests: `test_find.Sandbox` |
| Send the scans out, or fetch answers | no network |
| Change the scans, or leave something for the next scene | it can write to nothing that outlives it |
| Bring a list of known interference | made-up scenes, or real ones that are not public |
| Compute the state of the random numbers from the noise | done once for the related generator PCG64, in [at most 20,000 hours of processor time](https://hal.science/hal-02700791v1). An entry has minutes. And [NumPy says](https://numpy.org/doc/stable/reference/random/index.html) that its generators are "not suitable for security". So each purpose has its own stream, from a SHA-256 of the secret, and the noise tells nothing about the signals |
| Tell hidden signals from decoys by strength, width, drift, pulses or twinkling | both come from one function. A test compares 1,440 of each |
| Build the times of the scans into the program | they are new in every scene, and stand in the headers. The plain search with the times of 59103 built in gets 0.467 instead of 0.684 (20 scenes of the first secret) |
| Fit the ranges of the generator | [odd signals](#by-kind-and-strength), scored apart and shown beside the score |
| Submit the same thing many times | [a lead of 4 standard errors](#when-is-a-program-a-new-best) |

## Why the limits are as they are

| Rule | Value | Why |
|---|---|---|
| Time | 300 s for a scene | The Search needs 22 s, turboSETI 38 s, the plain search 30 s. The longest that any of them took here is 169 s, for the most crowded real channel. With the plain search and an entry that uses all its time, 200 scenes take 4.6 hours, four at a time: 50 × (3 + 30 + 300) s. GitHub's free computers give [6 hours, with 4 cores, 16 GB and 14 GB of disk](https://docs.github.com/en/actions/reference/runners/github-hosted-runners). They may be slower than ours: not tried |
| Room for files | 1 GiB in `/tmp`, 64 MiB in `/dev/shm`, none elsewhere | all of it is memory. turboSETI writes a copy of every scan, 0.4 GB. 64 MiB is what [Docker](https://docs.docker.com/engine/containers/run/) gives |
| Memory | 3 GB, **not enforced yet** ([issue 174](https://github.com/0xRowdy/the-search/issues/174)) | four at a time in 16 GB. The three scans of the target are 0.2 GB. If the computer runs out of it, the entry is stopped first and gets 0 for the scene |
| Processes and threads | 8,192 in a sandbox | far more than a search needs |
| Not there | the kernel's key store, System V shared memory, 32-bit programs, sandboxes in the sandbox | no search needs them |
| Rows | 10,000 | keeps scoring fast. More could not help: scoring stops at the third false alarm |
| Found if | within 50 Hz at the start **and** the end of the first scan, plus half the signal's width | two ends test the drift too. 50 Hz is 18 channels, far more than programs round by. A row at random fits one of the 36 signals in 1 of 9,300 tries |
| Two rows for one signal | the first counts, the second is ignored | a program should not lose by reporting both edges of a wide signal |
| One row for two signals | finds one | |
| Rows with the same score | the false ones count first | otherwise giving everything the same score would pay |
| A broad list of everything | stops at the third false alarm | |
