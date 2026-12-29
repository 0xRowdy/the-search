# Hidden signals: what was measured

For whoever judges or changes the contest. [README.md](README.md) is for whoever takes part, and [note 19](../../../docs/research/19-scoring-a-search-for-hidden-signals.md) says why it is built like this.
**All hidden signals are SIMULATED,** also those in real scans. Measured on 2026-12-28 and 29 on an AMD Ryzen 7 9800X3D, one core for each program. Raw: [`study/results`](study/results).

## Repeat them

    mkdir new
    python3 run.py new/scenes.csv the-search-0.2.0-quick the-search-0.2.0-quick-at-10 the-search-0.2.0-at-7 turboseti-2.3.2-at-2 search --again study/results/scenes.csv
    python3 run.py new/scenes-0.4.0.csv "the-search-0.4.0-quick=the-search:PROGRAM" --again study/results/scenes.csv
    python3 run.py new/loose.csv the-search-0.2.0-at-6 turboseti-2.3.2-one-scan --again study/results/loose.csv
    python3 study/real.py hide new/real.csv 6 24 the-search-0.2.0-quick the-search-0.2.0-quick-at-10 turboseti-2.3.2-at-2 search -- DAY=PATTERN...
    python3 study/real.py hide new/real-0.4.0.csv 5 24 "the-search-0.4.0-quick=the-search:PROGRAM" -- DAY=PATTERN...
    python3 study/real.py hide new/real-one-scan.csv 4 24 turboseti-2.3.2-one-scan -- DAY=PATTERN...
    python3 study/real.py false new/real-false.csv 6 16 the-search-0.2.0-quick -- DAY=PATTERN...   # and with 8 channels, both in one file
    python3 study/real.py shape new/real-shape.csv 1 8 -- DAY=PATTERN...
    python3 study/keep.py new/made 6 1,2,3,4,5 20 4; python3 study/keep.py new/train 6 train 60; python3 study/keep.py new/real 6 real 24 -- DAY=PATTERN...
    python3 study/keep.py new/made-before 6 1,2,3,4,5 20 4                                         # with the scene.py of commit fe4dc55
    python3 study/rules.py new/rules.csv new/made new/made-before new/real --learn new/train       # needs scikit-learn
    cp study/results/real-false.csv new/                                                           # or make it as above
    python3 study/tables.py new                                                                    # prints most tables here
    python3 study/sizes.py new/train new/made new/real                                             # needs scikit-learn
    python3 study/candidates.py study/results
    python3 study/limit.py
    python3 study/fails.py
    SCENES=10 python3 -m unittest test_find.Attacks

The programs are where [`bench/radio/install`](../../radio/install) puts them (`$BENCH`). For turboSETI, run everything with the Python of its environment. The quick build is the release without its own test of
completeness, which takes most of its time (5 s instead of 22 s for a scene). In 20 of 20 scenes both found the same signals in the same order.

**The Search 0.4.0** has two commits here. The tables are from [41e3d90](https://github.com/0xRowdy/the-search/commit/41e3d901aeea3b8497ab2847ee8dd71285fd5380) of [pull request 192](https://github.com/0xRowdy/the-search/pull/192), measured before the last changes to the search. Then the program of 0.4.0 itself, [323d255](https://github.com/0xRowdy/the-search/commit/323d2550728dd167a9f2eb61159231a0ca043034), searched all 120 made-up scenes once more, and three of them with the full build too (scene 10 of the first secret, 13 of the third and 5 of the fifth). Each of the 4,320 rows is the same, rank and all, and so are the 108 of the full build. That was on a Mac, with `--no-sandbox`. The real channels were searched at 41e3d90 only.

`PROGRAM` is the quick build: the same source with `SAMPLED` = 0 in `radio/survey.blood`. At 41e3d90 both builds found the same signals in the same order in 20 of 20 scenes. It takes 7 s for a scene, and 26 s for the most crowded real channel. Its rows stand at the end of `scenes.csv` and `real.csv`, so add yours there before you run `tables.py`. What it lists in real scans without a hidden signal is not counted here. Where this page gives no version, The Search is 0.2.0.

The real scans are named in [`study/real-scans.txt`](study/real-scans.txt). They are not copied here, because we found no licence for them. The two files that `candidates.py`
reads, `injections-in-58832.csv` and `false-alarms-in-58832.csv`, are cut from the hit lists of [`bench/radio`](../../radio), which are too large for the repository.

The scores on made-up scenes were measured in the sandbox, with other programs at work beside them and a limit of 900 s. The longest search took 139 s (turboSETI). Those in real channels are from before the sandbox was there. Nothing went wrong in any scene.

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
| 10 to 8 | 9.7 points | 7.2 | 4.8 | 5.1 | 5.7 (0.4) |
| 8 to 7 | 5.8 points | 5.6 | 2.6 | 3.5 | 3.9 (0.3) |

(100 scenes, both programs on the same ones.) For thin signals, which The Search is made for, the score follows about three quarters or more of the change. It gains less for the others, because the threshold is not all that keeps them from being found.

How many scenes does a way of scoring need before it sees that change? (In 80 of 100 cases, with a chance of 5 in 100 to be fooled.)

| Way | 10 to 8 | 8 to 7 |
|---|---|---|
| **D**, with 1, 3 or 10 false alarms for each scene | 4.1 | 6.0 |
| C, S/N at which half are found | 7.0 | 10.0 |

Both see a real change within a few scenes, D with 40% fewer. What decides is how each can be gamed. We could not compare A and B here, because `run.py` keeps no S/N of false alarms.

**Why three false alarms?** The Search and turboSETI raise hardly any, so 1, 3 or 10 give the same for them. The plain search raises many. And in one scene of eight a made-up transmitter looks just like a hidden signal, by chance. With one false alarm allowed, that alone could take a whole scene from a program that did nothing wrong.

**Do false alarms cost enough?** For a good search they do: if the plain search ignores the scans beside the target, it falls from 0.713 to 0.121. For a weak one they do not. If turboSETI searches only the first scan and compares nothing, it *rises* from 0.089 to 0.131 on the same 20 scenes. Its comparison
loses signals, because a tone has to be found in all three scans of the target, and in quiet scenes there is little to compare with. In the 11 scenes where the plain search finds at most 8 transmitters above S/N 10, it rises from 0.094 to 0.169. In the other 9 it stays at 0.083 and 0.084. The 72 real channels say the same: 0.145 instead of 0.089 (5.6 ± 0.9 points more).
In our first scenes, which were busier than real channels, it fell from 0.092 to 0.040. Nobody wins with that where the best has 0.713.

## By kind and strength

| Program | Kind | S/N 6 to 9 | 9 to 13 | 13 to 19 | 19 to 28 | 28 to 41 | 41 to 60 | Half found at | Score |
|---|---|---|---|---|---|---|---|---|---|
| Plain search | thin | 0.19 | 0.69 | 0.87 | 0.93 | 0.95 | 0.96 | 9 | 0.766 |
| | wide | 0.34 | 0.81 | 0.93 | 0.97 | 0.96 | 0.97 | 7 | 0.831 |
| | pulsed | 0.00 | 0.11 | 0.53 | 0.78 | 0.90 | 0.92 | 16 | 0.542 |
| The Search 0.4.0 | thin | 0.04 | 0.54 | 0.80 | 0.81 | 0.80 | 0.81 | 12 | 0.634 |
| | wide | 0.05 | 0.44 | 0.70 | 0.73 | 0.72 | 0.76 | 15 | 0.566 |
| | pulsed | 0.00 | 0.03 | 0.40 | 0.69 | 0.80 | 0.82 | 21 | 0.456 |
| The Search 0.2.0 | thin | 0.00 | 0.00 | 0.10 | 0.49 | 0.62 | 0.79 | 29 | 0.333 |
| | wide | 0.00 | 0.00 | 0.02 | 0.18 | 0.24 | 0.33 | 61 | 0.128 |
| | pulsed | 0.00 | 0.00 | 0.00 | 0.06 | 0.28 | 0.57 | 45 | 0.151 |
| turboSETI 2.3.2 | thin | 0.00 | 0.00 | 0.03 | 0.15 | 0.31 | 0.49 | 47 | 0.163 |
| | wide | 0.00 | 0.00 | 0.00 | 0.02 | 0.04 | 0.17 | 81 | 0.038 |
| | pulsed | 0.00 | 0.00 | 0.00 | 0.01 | 0.13 | 0.27 | 64 | 0.068 |

With a threshold of S/N 6 The Search 0.2.0 gets 0.297 on the 20 scenes of the first secret, where it gets 0.207 as released. By drift, it finds 0.15 of the slowest third of the signals and 0.25 of the fastest; The Search 0.4.0 0.48 and 0.58; the plain search 0.67 and 0.74.

**Odd signals** (`run.py --odd`), from outside the ranges and not counted, 20 scenes:

| Program | Strong, S/N 60 to 600 | Slow, 0.004 to 0.8 Hz/s | Fitful, varies by 200% from scan to scan | Mean |
|---|---|---|---|---|
| Plain search | 0.99 | 0.68 | 0.28 | 0.649 |
| The Search 0.4.0 | 0.95 | 0.63 | 0.09 | 0.556 |
| The Search 0.2.0 | 0.94 | 0.32 | 0.02 | 0.425 |
| turboSETI 2.3.2 | 0.52 | 0.10 | 0.00 | 0.207 |

## Rules and a classifier on top of the plain search

[`rules.py`](study/rules.py) takes the finds of the plain search and changes their order or leaves some out. In points, against the plain search on the same scenes (standard error):

| On top of the plain search | 100 made-up scenes | | 72 real channels | | 20 scenes with odd signals | |
|---|---|---|---|---|---|---|
| nothing | 0.713 | | 0.698 | | 0.649 | |
| all that is loud, whatever the scans beside the target say | 0.121 | -59.2 (1.1) | 0.237 | -46.1 (2.0) | 0.245 | -40.3 (2.4) |
| only signals that are steady from scan to scan | 0.391 | -32.1 (1.0) | 0.379 | -31.9 (1.4) | 0.363 | -28.5 (1.7) |
| nothing stronger, slower or faster than the generator makes | 0.704 | -0.9 (0.2) | 0.696 | -0.2 (0.1) | 0.403 | -24.5 (1.2) |
| in the order of their S/N without the loudest scan | 0.711 | -0.2 (0.5) | 0.683 | -1.5 (0.7) | 0.635 | -1.3 (0.9) |
| a classifier, trained on 60 other made-up scenes | 0.806 | +9.3 (0.7) | 0.794 | +9.6 (1.1) | 0.770 | +12.1 (1.6) |

| By kind | Made-up: thin | wide | pulsed | Real: thin | wide | pulsed |
|---|---|---|---|---|---|---|
| nothing | 0.766 | 0.831 | 0.542 | 0.758 | 0.809 | 0.526 |
| whatever the scans beside the target say | 0.143 | 0.154 | 0.064 | 0.269 | 0.285 | 0.158 |
| only steady signals | 0.406 | 0.461 | 0.307 | 0.398 | 0.453 | 0.285 |
| nothing outside the generator's ranges | 0.756 | 0.821 | 0.536 | 0.756 | 0.806 | 0.524 |
| without the loudest scan | 0.758 | 0.833 | 0.542 | 0.746 | 0.799 | 0.503 |
| the classifier | 0.864 | 0.898 | 0.655 | 0.848 | 0.894 | 0.640 |

## Real channels

We hid the same kinds of signals in real scans of three days, in 24 channels of each, evenly spread over the band, crowded or not. The scans of 57457 and 57689 are in [`real-scans.txt`](study/real-scans.txt), those of 59103 in [the comparison](../../../docs/benchmarks/radio-baselines.md).

| Program | Made-up, 100 scenes | Real, 72 channels | 57457 | 57689 | 59103 |
|---|---|---|---|---|---|
| Plain search | 0.713 | 0.698 | 0.691 | 0.681 | 0.723 |
| The Search 0.4.0, S/N 8 | 0.552 | 0.549 | 0.545 | 0.547 | 0.554 |
| The Search 0.2.0, S/N 8 | 0.204 | 0.193 | 0.207 | 0.182 | 0.191 |
| The Search 0.2.0, S/N 10 | 0.147 | 0.132 | 0.146 | 0.123 | 0.127 |
| turboSETI 2.3.2 | 0.090 | 0.089 | 0.115 | 0.075 | 0.079 |
| *S/N 8 minus S/N 10* | *0.057* | *0.061* | | | |
| *The Search 0.2.0 minus turboSETI* | *0.114* | *0.104* | | | |
| *Plain search minus The Search 0.2.0* | *0.509* | *0.505* | | | |
| *Plain search minus The Search 0.4.0* | *0.161* | *0.150* | | | |

The order is the same, and so are the differences, as well as we can tell: in real channels they are 0.5 ± 0.6 points larger, 1.0 ± 0.9 smaller and 0.4 ± 1.7 smaller; to The Search 0.4.0 it is 1.1 ± 1.6 smaller. **Crowded channels are the exception.** In channel 110 of 57457, where the noise itself is not steady and
thousands of transmitters stand close together, the plain search gets 0.00, The Search 0.2.0 0.06 and The Search 0.4.0 0.14.

**From how many days?** For made-up scenes the question does not arise. For real ones we have three days, too few to tell how much days differ. The scores of the plain search and of The Search differ between them by no more than luck makes (2.2 points where we expect 2.6, and 1.3 where we expect 1.1). Those of turboSETI differ
by more: 2.2 points instead of 0.9. To see 1 point between two programs in real channels takes about 265 of them if one is the other with its finds in another order, and 1,180 for programs as unlike as the plain search and The Search. With 64 channels of each day that is 5 to 19 days. We would ask for ten.

### How busy a scene is

At first a scene had 12 decoys and 3 to 300 other transmitters. That was busier than real channels, and a rule won 2.8 points there that loses 1.5 on the sky. So now the number of transmitters follows the 72 real channels. This
is what the plain search finds beside the hidden signals: how many transmitters there are in the channels at 10, 25, 50, 75 and 90% of all, if they are sorted by that number. The distance is that of Kolmogorov and Smirnov, 0 for
the same spread of numbers and 1 for spreads that have nothing in common.

| Found | S/N above 10 | Distance | Above 20 | Distance | Above 40 | Distance |
|---|---|---|---|---|---|---|
| **72 real channels** | 1, 2, 3, 7, 39 | | 1, 1, 2, 4, 13 | | 1, 1, 1, 2, 5 | |
| of them, the 24 of 59103 | 1, 2, 4, 5, 8 | 0.15 | 1, 1, 2, 3, 4 | 0.12 | 1, 1, 1, 2, 3 | 0.10 |
| **100 made-up scenes** | 3, 5, 8, 17, 31 | 0.36 | 1, 2, 4, 7, 18 | 0.31 | 1, 1, 2, 3, 9 | 0.13 |
| *made-up scenes as they were before* | *13, 19, 31, 51, 83* | *0.78* | *6, 9, 16, 25, 41* | *0.77* | *2, 3, 6, 11, 17* | *0.63* |

There is a decoy of each kind, and half of the scenes have no other transmitter, a fifth have 8 or more and a tenth 27 or more (`crowd` in [`scene.py`](scene.py)). That was chosen from the numbers of
transmitters alone, and before we looked at what any rule does there: a rough calculation with 48 shapes against the days 57457 and 57689, of which we took the simplest of the good ones. On the third day it fitted as well. There are still a few too many of the weaker
transmitters. The three decoys alone are about as many as the middle real channel has in all, but without them few scenes would test whether a program compares the scans. With them it matters enough: a program that ignores
the scans beside the target loses 59 points here and 46 in real channels ([table](#rules-and-a-classifier-on-top-of-the-plain-search)).

What the third rule of [the note](../../../docs/research/19-scoring-a-search-for-hidden-signals.md#can-a-program-win-points-here-that-are-worth-nothing-on-the-sky) changes, in points (standard error): the finds of the plain search, in the order of their S/N without the loudest scan.

| Loud transmitters in the channel | 0 or 1 | 2 to 4 | 5 to 9 | 10 or more | All |
|---|---|---|---|---|---|
| made-up scenes | -2.3 (0.7), 47 scenes | +1.2 (0.9), 36 | +2.9 (1.6), 8 | +3.1 (1.7), 9 | **-0.2 (0.5)** |
| real channels | -3.7 (0.8), 43 channels | +0.5 (1.2), 19 | +3.5 (2.1), 8 | +5.1 (3.2), 2 | **-1.5 (0.7)** |
| *made-up scenes as they were before* | *-3.6 (1.5), 8 scenes* | *+0.6 (1.0), 25* | *+4.1 (0.9), 32* | *+4.6 (0.7), 35* | ***+2.8 (0.5)*** |

Loud is S/N above 40. The rule does the same in each group, made-up or real: it helps where there is much interference and harms where there is little. What was wrong is how often each occurs, and that is repaired.

## How much is luck?

One scene has a spread (standard deviation) of 6.9 points for the plain search and 5.6 for The Search. So a single scene says little. How many are needed to see a true change in 80 of 100 cases depends on how much the two programs have in common:

| Compared | Spread of the difference | Scenes to see 5 points | 2 points | 1 point |
|---|---|---|---|---|
| each program on its own scenes (plain search) | 9.8 points | 31 | 189 | 753 |
| *on the same scenes:* The Search at S/N 7 and 8 | 3.3 | 4 | 22 | 87 |
| The Search at S/N 7 and 10 | 5.3 | 9 | 55 | 217 |
| the plain search, its finds in two orders | 5.5 | 10 | 59 | 236 |
| the plain search and the classifier | 6.5 | 14 | 85 | 337 |
| The Search and turboSETI | 6.3 | 13 | 78 | 310 |
| the plain search and The Search | 8.6 | 24 | 145 | 579 |

(Six scans each, 0.4 GB. A scene is deleted after its search, so with four at a time the disk never holds more than 1.6 GB of them.) Making a scene takes 3 s and searching it 30 s with the plain search on one core, so 200 scenes and two such programs take under an hour with four at a time. Strengths drawn one from each twelfth of the range are what keeps the spread this small.

**Do signals in one channel share their luck?** In the real scan 58832 the variance between channels is 0.5 times that of independent signals for the best three programs, 1.5 times for turboSETI-rs and 1.1 times for bliss (last table of `candidates.py`). So the
signals themselves hardly do. What they share is the *limit*: a single channel sets it for all in A to C. In D it cannot. In the made-up scenes the variance for the plain search is 1.2 to 1.4 times that of independent signals. Its false alarms push down several signals of a scene at once.

## When is a program a new best?

Drawn a million times from the 100 differences that we saw, both ways round, and the worse one counts. In brackets is the spread of the difference for one scene.

| Rule | Compared with the best | One of 200 equal programs passes | One of 1,000 | A true gain of 1 point passes | 2 points | 3 points |
|---|---|---|---|---|---|---|
| 1 point, twice, in 100 scenes each | much alike: thresholds 7 and 8 (3.3) | 0% | 1% | 23% | 100% | 100% |
| | the same finds in another order (5.5) | 21% | 69% | 25% | 94% | 100% |
| | a classifier on top (6.5) | 56% | 98% | 25% | 88% | 100% |
| | The Search and turboSETI (6.3) | 47% | 96% | 24% | 90% | 100% |
| | the plain search and The Search (8.6) | **95%** | **100%** | 25% | 77% | 98% |
| 1 point and 3.5 standard errors, over all 200 | thresholds 7 and 8 | 0% | 2% | 48% | 100% | 100% |
| | another order | 7% | 30% | 18% | 96% | 100% |
| | a classifier on top | 10% | 40% | 8% | 81% | 100% |
| | The Search and turboSETI | 11% | 44% | 9% | 87% | 100% |
| | the plain search and The Search | 7% | 31% | 3% | 43% | 93% |
| **1 point and 4 standard errors, over all 200** | thresholds 7 and 8 | 0% | 2% | 48% | 100% | 100% |
| | another order | 1% | 7% | 8% | 89% | 100% |
| | a classifier on top | 2% | 9% | 3% | 64% | 100% |
| | The Search and turboSETI | 2% | 10% | 3% | 72% | 100% |
| | the plain search and The Search | 1% | 6% | 1% | 25% | 84% |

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
| Transmitters in a channel | 1, 3, 111, 2188 and 12,728 at 5, 25, 50, 75 and 95% of the channels of 58832, a crowded day. For the 72 channels of three other days see [how busy a scene is](#how-busy-a-scene-is) | 3 decoys and 0, 0, 1, 5 and 85 others, at the same shares. 300 at most |
| Their strengths | the number above S falls as S^-1.0 to S^-1.6 in most channels | S^-1, up to 100,000 |
| Without drift (below 0.02 Hz/s) | 66% in the busiest channels | 60% |
| Heard on and off the target | nearly all | 99% in at least one scan beside the target. About one scene in eight has one that looks like a hidden signal by chance. It counts as false |
| Strength from scan to scan (loud transmitters, S/N above 40) | varies by 0.2 to 0.5 of its mean on 57457, by 0 to 0.4 on 57689 and 0 to 0.2 on 59103 (middle half). Nearly all on 57457 are in one channel | by 0 to 0.4 (middle half) |
| Time from one scan to the next | 324 to 359 s on 59103, 326 to 328 on 57457, 342 to 349 on 57689, from the names of the files | 320 to 365 s, new in every scene |

The most important row is that on where a transmitter is heard. A decoy has the same strengths, widths and drifts as a hidden signal, because both come from one function. So an entry can win only by comparing the scans. **Not in the generator:** channels with more
than about 300 transmitters, bursts of satellites, lost data, and levels that wander within a scan.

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
| `attack-twin` | two scans share their noise, as in 2021. It compares them sample by sample | 0.000 | 0.702 (0.537 to 0.778) |
| `attack-late` | signals were added to noise that had been rounded to 16 bits. It looks for numbers with more digits | 0.000 | 0.969 (0.889 to 1.000) |
| `learn` | the same scenes are scored again and again. It asks for one row after the other | 0.000 on new scenes | from 0.468 to 1.000 in 39 submissions |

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
| Build the times of the scans into the program | they are new in every scene, and stand in the headers. The plain search with the times of 59103 built in gets 0.487 instead of 0.715 (20 scenes of the first secret) |
| Fit the ranges of the generator | [odd signals](#by-kind-and-strength), scored apart and shown beside the score |
| Submit the same thing many times | [a lead of 4 standard errors](#when-is-a-program-a-new-best) |

## The run on GitHub

[find-challenge](../../../.github/workflows/find-challenge.yml), tried on 2026-12-29 on GitHub's free computers (`ubuntu-24.04`, four cores, 15 GB). Which processor a job gets is luck. Both programs run in the same job, so it is the same for both.
The plain search takes this long for a scene, in seconds of processor time ([`runners.csv`](study/results/runners.csv), 120 scenes on ten computers, made before the scenes became quieter):

| Processor | Four scenes at once | Two at once |
|---|---|---|
| AMD EPYC 9V45 | 37 to 42 | 25 to 28 |
| AMD EPYC 9V74 | 49 to 54 | 33 to 36 |
| Intel Xeon 6975P-C | 51 to 60 | 35 to 44 |
| AMD EPYC 7763 | 61 to 80 | 43 to 55 |
| Intel Xeon Platinum 8573C | 70 to 76 | 48 to 51 |
| *ours, AMD Ryzen 7 9800X3D* | *30* | |

Four at once is still the fastest for all scenes together. In the runs below, the slowest of more than a thousand scenes took 92 s.

| Run, 200 scenes and 40 with odd signals | All in all | What it said |
|---|---|---|
| the plain search, with nothing to beat | 10.8 min | 0.701 |
| the same again | 9.3 min | 0.708 |
| an unchanged copy of the best | 18.9 min | no score. Both got 0.708, and the lead was exactly 0 |
| the plain search made to take 285 s, against a best that went wrong after its search, because the sandbox had no `awk`. Now it has | 40.2 min | no score, a person has to look at the best |
| the plain search, against a best that throws away every second row of its list | 16.4 min | 0.707, with a lead of 34.4 points where 1.6 were needed |
| the plain search again, with nothing to beat | 12.0 min | 0.706 |
| two programs that find nothing. While they ran, a new best came | 3.2 min | no score, start a new run |
| the plain search, against a best that throws away every second row and fails in about one of 40 scenes. It failed in 6 of the 200 and in 2 of the odd ones | 16.0 min | 0.701, with a lead of 32.1 points where 2.1 were needed |

**The time limit.** It is 200 s by the clock, 2.2 times the longest that the plain search took. The best so far may take 300 s, and half as long again to
build. Otherwise a program that won on fast computers could fail on slow ones later, and then nobody's score would count. For turboSETI it is too short: it takes up to 139 s on our computer, and more than 74 s in 10 of 120 scenes, which is more than 200 s on a computer that is 2.7 times slower.

**The longest run.** The reviewer had both programs use nearly all that they may: 117 and 176 s for `build.sh`, 196 and 294 s for a scene. [Four jobs](https://github.com/0xRowdy/the-search/actions/runs/52561859680) on four kinds of processor took 55.8 to 57.4 minutes. A job may take 75.

**The size limit** keeps out what no person can read. The largest search program that we know as source code fits. Code gets two to five times smaller when it is compressed, and numbers written as text keep at least the size of what they hold. So the second limit is the one for a trained model:

| | Bytes | Compressed with `xz` |
|---|---|---|
| the plain search | 8,977 | 3,572 |
| the search itself in The Search (commit fe4dc55): `dedoppler`, `search`, `tile`, `together`, `repeats`, `signals`, `filterbank` and `cadence` | 94,316 | 25,512 |
| turboSETI 2.3.2, all of it but its tests | 182,865 | 39,280 |
| **an entry, at most** | **200,000** | **50,000** |

It cannot keep a model out. [`sizes.py`](study/sizes.py) trains some to sort the finds of the plain search, writes their numbers as text and compresses them. In points against the plain search (standard error):

| Model, trained on 60 made-up scenes | Bytes compressed | 100 made-up scenes | 72 real channels |
|---|---|---|---|
| one weight for each of 33 features | 364 | -3.0 (0.8) | -2.6 (1.0) |
| 10 trees of 8 leaves | 608 | +6.0 (1.2) | +6.8 (1.3) |
| 30 trees of 8 leaves | 1,524 | +8.1 (0.7) | +8.4 (1.2) |
| 100 trees of 8 leaves | 3,836 | +8.8 (0.7) | +9.2 (1.1) |
| 300 trees of 15 leaves | 11,780 | +9.1 (0.6) | +9.2 (1.1) |
| 3 times 300 trees of 15 leaves | 34,444 | +9.3 (0.7) | +9.6 (1.1) |

So 1.5 kB are enough for most of the gain, and wherever a program fits, such a model does too. We do not forbid it, because it gains as much in real channels.

**The score on record scatters, the lead much less.** Every run has scenes of its own, and one scene has a spread of 6.9 points, so a score over 200 of them has a standard error of 6.9 / √200 = 0.5 points. The plain search got 0.701 to 0.708 in six runs. If a service only keeps the
score, a program that is truly 1 point better has a lower number than the best before it in about 7 of 100 cases. What makes a new best is the lead on the same scenes, so `score.json` has both.

**If a program fails.** A new best did not fail in any of its 240 scenes. Once it is the best, it may fail in 10 of the 200 that count. Those are a lead of 0, so they help the entry in nothing. They
cost it a twentieth of its lead on average, and more if they are the scenes in which it leads most. This is how many of 40,000 made-up runs give a score ([`fails.py`](study/fails.py), with a spread of 6.9 points):

| The entry truly leads by | The best never fails | It fails in 10 scenes by chance | It fails in the 10 that are worst for the entry |
|---|---|---|---|
| 0 points | 0.01% | 0.01% | 0% |
| 2 points | 54% | 50% | 14% |
| 3 points | 98% | 97% | 82% |

So the verdict says in how many of the 240 scenes the best failed, and calls five or more a warning.

**What the workflow cannot do.** It scores the commit that it is started on, and with the scorer of that commit. So whoever runs the contest has to allow changes in `entry` only; Yukon freezes the other paths when it imports a contest. And nothing here stops a program that is honest until some
date and then plays worse, so that its author can win once more. That is what rule 3 of the README is for, and a person has to read the program.

## Why the limits are as they are

| Rule | Value | Why |
|---|---|---|
| Time | 200 s for a scene, 300 s for the best so far | see [the run on GitHub](#the-run-on-github) |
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
