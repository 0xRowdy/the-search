# 19. How to score a search for hidden signals

We want other people to improve our search, best of all as an open contest: "find more hidden signals, without more false alarms". People improve exactly
what is measured. So the score has to go up only if the search really got better. This note proposes such a score, and a [prototype](../../bench/challenge/find/README.md)
that tests the parts it depends on. Done on 2026-12-28 by one AI agent. A second one
[reviewed it](https://github.com/0xRowdy/the-search/pull/155#issuecomment-8175258767) and broke it in two places. Both are repaired, and all scores here are from after that. No person outside the project has looked at it.

**All hidden signals here are SIMULATED.** Nothing in this note is a sign of life.

## In short

- **The score.** Hide 36 signals in each made-up scan set. Go down an entry's list from its surest row. Take the share of hidden signals found before the first
  false alarm, before the second and before the third, and average the three. Do that for each scan set *by itself*, then average over 200 sets.
- **One number, two meanings.** The strengths are spread evenly over a factor of ten. So one point more (0.01) means that signals 2.3% weaker are found.
- **Why each scan set by itself.** With one common allowance of false alarms, turboSETI goes from 0.12 to 0.54 on real data by *refusing to search* one crowded
  channel of 14. With an allowance for each channel it gains nothing.
- **What it gives.** On 100 scenes from five secrets The Search 0.2.0 gets **0.203**, turboSETI 2.3.2 **0.091**, and [a plain search](../../bench/challenge/find/search.py) that adds up the
  three scans of the target before it looks for anything **0.664**. That is the one to beat. No search can get more than about 0.94.
- **How the answers stay hidden.** New scans from a new secret for every scoring run, made after the entry is frozen. On fixed scans, 48 submissions are enough to
  take a program that ignores where the telescope points from 0.15 to 1.
- **Six attacks get nothing.** On ten scenes each scores 0.000, as much as guessing. If we open its door on purpose, the four that need one get 0.61 to 1.00. A seventh, which we had not thought of, did get in, and is shut out now.
- **Made-up scenes rank programs as real ones do, with one weak spot.** With the same kinds of hidden signals in 72 real channels of three days, the plain search gets 0.698, The Search 0.193 and turboSETI 0.089. But our scenes are busier than most of these channels. The best rule we found for coping with interference gains 2.8 points on made-up scenes and loses 1.5 on real ones.
- **What it does not cover:** crowded channels. Between a quarter and a half of the channels of a crowded real scan hold more transmitters than any scene here. In the most crowded one of our 72 the plain search gets 0.00.
- **What we recommend** is [below](#recommendation).

## 1. What is scored?

### The words

A **scene** is a set of six scans of one coarse channel (2.9 MHz), three on the target and three beside it. A **hidden signal** is there only on the target. A **decoy** is
made by the same code with the same strengths, but is heard beside the target too. A row of an entry's list that fits no hidden signal is a **false alarm**.

### Four ways to score, tried on real data

[`candidates.py`](../../bench/challenge/find/study/candidates.py) takes what seven programs found in
[our comparison](../benchmarks/radio-baselines.md): 512 signals that the data's authors added to 14 quiet channels of the real scan 58832, and the loudest false alarms in the same channels.
In brackets is the standard error, from drawing the 14 channels again 300 times.

| Way to score | The Search | hyperseti | turboSETI | turboSETI if it refuses to search channel 34 |
|---|---|---|---|---|
| A. Share found at 14 false alarms, all channels together | 0.854 (0.027) | 0.883 (0.014) | 0.121 (0.221) | **0.541** |
| B. Area under the curve up to there | 0.738 (0.060) | 0.820 (0.038) | 0.117 (0.222) | **0.541** |
| C. S/N at which half are found (lower is better) | 6.4 (0.5) | 5.9 (0.2) | 39.8 (13.8) | **12.0** |
| D. Average over 0, 1 and 2 false alarms, each channel by itself | 0.841 (0.026) | 0.869 (0.015) | 0.551 (0.035) | 0.541 |

The S/N in C is that of the injection, not a program's own, so all programs share one scale. One way or another, A to C measure where the *false alarms* fall: channel 34 holds 7 to 14 of the 14 that set the limit, for every program. D is the
only one that such a refusal does not pay for, and the one with the smallest standard error for the weaker programs. For the best two programs A and D are equally steady.

Averaging over several false-alarm limits is an old idea. [LUNA16](https://arxiv.org/abs/1612.08012), a contest for finding nodules in lung scans, averages the share found at
seven limits from 1/8 to 8 false alarms per scan. It also counts a nodule marked twice only once. What we change is that each scan has its own allowance.

### How each way can be gamed

| Way | How to raise it without a better search | Seen here |
|---|---|---|
| A | Skip the channels with much interference, or list only what is very sure there. | 0.12 becomes 0.54 |
| B | The same. | 0.12 becomes 0.54 |
| C | The same. And a fitted curve hardly notices if a program loses some of the *strong* signals. | 39.8 becomes 12.0; The Search too, 6.4 becomes 4.9 |
| D | Learn the generator by heart: how strong its signals are, which drifts, how much interference. | little: [see below](#is-a-better-score-a-better-search-on-the-sky) |
| Any score that uses the program's own S/N | Print larger numbers. | turboSETI's S/N is [0.24 of ours](../benchmarks/radio-baselines.md) for the same tone |

Listing everything does not help in D: `attack-everything` lists 10,000 places and gets 0.000.

### Which one sees a real improvement?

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

Both see a real change within a few scenes, D with half as many. What decides is the table above it, on gaming. We could not compare A and B here, because `run.py` keeps no S/N of false alarms.

**Why three false alarms?** The Search and turboSETI raise hardly any, so 1, 3 or 10 give the same for them. The plain search raises many. And in one scene of three a made-up transmitter looks just like a hidden signal, by chance. With one false alarm allowed, that alone could take a whole scene from a program that did nothing wrong.

**Do false alarms cost enough?** We let turboSETI leave out the comparison with the scans beside the target. On the same 20 scenes it falls from 0.092 to 0.040.

### Why the score is also a sensitivity

Strengths are drawn evenly in the logarithm, from S/N 6 to 60: a factor of ten, or 10 dB. If a search finds everything above some strength and nothing below, its score is the part of the range above it. A score of *s* then means a limit at
S/N 60 / 10^s. So 0.30 is a limit of S/N 30, and 0.60 is one of S/N 15. One point is 0.1 dB, or 2.3% in strength. The share found and the weakest signal found are one number here, and nobody has to choose between them.

**It is a point in S/N, not in transmitter power.** A fast signal is smeared over more channels, so it needs more power for the same S/N. A score does not show that a program is good with slow signals and bad with fast ones, or the other way round.
The Search finds 0.15 of the slowest third of the signals and 0.24 of the fastest; the plain search 0.63 and 0.69.

**S/N is defined without any program:** it is what a filter would measure that knows the signal exactly, over all three scans of the target. For a signal with power *a* in each sample, in units of the
noise in one sample, that is the root of the sum of *a*². One test compares it with the radiometer equation. Another measures all 36 signals of a scene in the noisy scans with such a filter, and finds the stated strength to within 1 or so for each, as noise allows.

### How much room is there?

| | 100 made-up scenes | 72 real channels | Code |
|---|---|---|---|
| The most that is possible: a filter for every shape at every place, and no interference | 0.94 | | [`study/limit.py`](../../bench/challenge/find/study/limit.py) |
| A classifier trained on 60 other scenes, on the finds of the plain search | 0.782 | 0.796 | [`study/rules.py`](../../bench/challenge/find/study/rules.py) |
| **Plain search: adds up the three scans of the target** | **0.664** | **0.698** | [`search.py`](../../bench/challenge/find/search.py) |
| The Search 0.2.0 | 0.203 | 0.193 | [`entries.py`](../../bench/challenge/find/entries.py) |

The first three rows are the reviewer's idea. Before the repairs the reviewer had measured at most 0.92 for the ideal filter, 0.82 and 0.82 for the classifier, and 0.72 and 0.75 for the plain search. The limit differs because we count the shapes to be tried in another way. The plain
search is written anew here, with NumPy alone; the scenes are harder than they were, because signals now vary from scan to scan.

**Learning from the generator is no cheat so far.** The classifier has seen nothing but made-up scenes, and gains about as much in real channels (9.8 ± 1.1 points) as in made-up ones (11.7 ± 0.6). On odd signals from outside the generator's ranges it gains 10.6 ± 1.5. The limit of this test: the signals in the real channels are the same made-up ones. So it
tests what a program has learned about interference, and not about signals.

**A contest could soon use up most of this room.** The plain search is 170 lines long and more than doubles the score of The Search ([issue 161](https://github.com/0xRowdy/the-search/issues/161)). If the best get close to the limit, weaker signals would make new room.
Two thirds of the score are wide and pulsed signals, and for how often those exist we have [no source](#7-what-does-a-hidden-signal-look-like).

## 2. What is a false alarm?

In a made-up scene we know everything that was put in, so any row that fits no hidden signal is one. In real scans nobody knows. There are four ways to get
"nothing to be found here":

| Way | What it is | What it misses |
|---|---|---|
| Noise only | made-up noise, no transmitters | everything that makes a search hard. A program that takes every transmitter for a hit is perfect here |
| Places beside the target | scans that point elsewhere | the comparison itself: whether interference that comes and goes is taken for the target |
| Swapped roles | the scans beside the target are taken for those of the target | interference that depends on where the telescope points, and a real signal beside the target would count as false |
| Time turned around or shuffled | each scan played backwards, or its spectra in another order | interference without drift stays as it is. Playing a scan backwards turns the sign of the drift and tears a track apart between scans. Shuffling destroys whatever drifts, interference too |

[`real.py`](../../bench/challenge/find/study/real.py) counts what The Search 0.2.0 lists in real scans in which nothing was hidden. "Played backwards" plays the whole recording backwards. Then it begins with a scan beside the target, and the roles are swapped
without breaking the clock.

| Day | Channels | As observed | Played backwards | Each scan reversed | Spectra shuffled |
|---|---|---|---|---|---|
| 57457, L band | 24 | 0 | **17**, of them 15 in one channel | 1 | 3 |
| 57689, S band | 24 | 0 | 0 | 0 | 0 |
| 59103, L band | 24 | 0 | 0 | 0 | 0 |

The channels are spread evenly over each band. Two things follow. **The four ways do not agree:** the same interference that never looks like the target as observed does so 17 times with the roles swapped. One count is one draw, as
[ADR 0005](../adr/0005-explaining-a-radio-tone.md) found for Ross 128. And **false alarms come in crowds:** one channel of 72 holds 15 of 21. A common allowance for all channels would measure that channel and little else.

**We propose:** in the contest a false alarm is a row that fits no hidden signal of a made-up scene, in which most interference is heard on and off the target. For real scans we propose swapped roles as a second count that is reported and not scored.

## 3. How many scans and signals?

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

(Six scans each, 0.4 GB. A scene is deleted after its search, so with four at a time the disk never holds more than 1.6 GB.) Making a scene takes 3 s and searching it 30 s with the plain search on one core, so 200 scenes and two programs take under an hour on a computer with four. Strengths drawn one from each twelfth of the range are what keeps the spread this small.

**Do signals in one channel share their luck?** In the real scan 58832 the variance between channels is 0.5 times that of independent signals for the best three programs, 1.5 times for turboSETI-rs and 1.1 times for bliss (last table of `candidates.py`). So the
signals themselves hardly do. What they share is the *limit*: a single channel sets it for all in A to C. In D it cannot. In the made-up scenes the variance for the plain search is 1.1 to 1.4 times that of independent signals. Its false alarms push down several signals of a scene at once.

### When is a program a new best?

Luck adds up: somebody who submits 200 programs that are no better than the best gets 200 chances. So we tried rules on a computer. Every submission gets 200 new scenes, in one run or as two runs of 100. The program and the current best search **the same scenes**.

| Rule | Compared with the best | A program that is just as good gets the record in 200 tries | True gain of 1 point passes | 2 points | 3 points |
|---|---|---|---|---|---|
| 2 points, then any lead in the second run | much alike (3.1) | 0% | 0% | 50% | 100% |
| | another order (5.3) | 1% | 3% | 50% | 97% |
| | quite another program (9.3) | 80% | 12% | 49% | 86% |
| 2 points, twice | much alike | 0% | 0% | 25% | 100% |
| | another order | 0% | 0% | 25% | 94% |
| | quite another program | 4% | 2% | 25% | 74% |
| 1 point, twice | much alike | 0% | 25% | 100% | 100% |
| | another order | 15% | 25% | 94% | 100% |
| | quite another program | **98%** | 25% | 74% | 97% |
| **1 point and 3.5 standard errors, over all 200** | much alike | 0% | 48% | 100% | 100% |
| | another order | 6% | 21% | 97% | 100% |
| | quite another program | 7% | 3% | 33% | 85% |

(In brackets the spread of the difference from the table above. `python3 study/tables.py` prints more pairs.)

- **"1 point, twice" lets more true gains pass than "2 points, twice", but it can be fooled.** It is safe only between programs that are much alike. With programs that work in quite another way and are just as good, 200 tries bring a record by luck almost surely.
- **We propose the last row:** a lead of at least 1 point *and* of 3.5 standard errors, over all 200 scenes together. The standard error comes from the 200 differences, so the rule asks for more by itself where luck plays a larger part. It costs the same number of scenes, and at most 7 of 100 people who try 200 times get a record by luck.
- **Comparing with the score that the best got on its own scenes** is worse: its spread is 9.5 points for every program, however much alike they are. Then "2 points, then any lead" is fooled in 83 of 100 cases and "1 point, twice" in 99.

**On Yukon** there is one scoring run for a submission, and [the guide](https://www.yukon.org/llms-full.txt) says not to repeat one. So all 200 scenes and both programs have to be in that run. A better submission is put onto the contest's main branch, so the run finds the current best there.
One contest has a field `minScoreImprovementBips` in its [settings](https://github.com/Layr-Labs/matrices-fast/blob/HEAD/benchmark.json). The guide does not explain it. A bip is a hundredth of a percent, so it is probably a share of the score and not points. We would not rely on it: the run applies the
rule itself and prints the score of the current best plus the measured lead if the rule is passed, and no more than the score of the current best if not. We did not try this.

**From how many days?** For made-up scenes the question does not arise. For real ones we have three days, too few to tell how much days differ. The scores of the plain search and of The Search differ between them by no more than luck makes (2.2 points where we expect 2.6, and 1.3 where we expect 1.1). Those of turboSETI differ
by more: 2.2 points instead of 0.9. To see 1 point between two programs in real channels takes about 265 of them if one is the other with its finds in another order, and 1,180 for programs as unlike as the plain search and The Search. With 64 channels of each day that is 5 to 19 days. We would ask for ten.

## 4. Where do the scans come from?

| Source | For | Against |
|---|---|---|
| Made-up only | new scans for every run; every answer known; no licence needed | a better score may only mean a better fit to our generator |
| Real only | the real thing | nobody knows the answers |
| Real scans with made-up signals | real interference and known answers | public scans can be known beforehand; Breakthrough Listen states no licence |

**Public scans are a leak.** An entry on Yukon may be [25 MiB](https://www.yukon.org/llms-full.txt) large. A list of all transmitters in 640 real channels, with 2,000 in each and 6 bytes for each one, takes 7.7 MB. Whoever brings that list strikes out all interference, and what is left
is hidden signals. We computed this and did not try it.

### Is a better score a better search on the sky?

We hid the same kinds of signals in real scans of three days, in 24 channels of each, evenly spread over the band, crowded or not. The scans of 57457 and 57689 are in [`real-scans.txt`](../../bench/challenge/find/study/real-scans.txt), those of 59103 in [the comparison](../benchmarks/radio-baselines.md).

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

**Can a program win points here that are worth nothing on the sky?** That is what the review asked, and in our first version the answer was yes. All signals were steady, and a rule that prefers steady signals gained 2.8 points on made-up scenes and none on real ones. Now signals vary as gas between the stars can make them, and such rules
lose points in both:

| Change to the plain search, in points (standard error) | 100 made-up scenes | 72 real channels |
|---|---|---|
| only finds whose weakest scan is at least half as loud as the loudest | -28.1 (1.0) | -31.9 (1.4) |
| nothing stronger, slower or faster than the generator makes | -0.8 (0.2) | -0.2 (0.1) |
| the same finds, in the order of their S/N *without the loudest scan* | **+2.8 (0.5)** | -1.5 (0.7) |

**The last row is a weak spot.** We looked for a rule that still pays, tried about ten, and this is the best: worth 2.8 points on made-up scenes, and a small loss on real ones. It pushes down what is loud in one scan only, and that is mostly a strong transmitter that crosses the track there. So it should help where there is much interference and harm where there is little.
Sorted by the number of loud transmitters (S/N above 40), it does, in both kinds of scans alike:

| Loud transmitters in the channel | 0 or 1 | 2 to 4 | 5 to 9 | 10 or more | Middle channel |
|---|---|---|---|---|---|
| made-up scenes | -3.6 (1.5) | +0.6 (1.0) | +4.1 (0.9) | +4.6 (0.7) | 6 |
| real channels | -3.7 (0.8) | +0.5 (1.2) | +3.5 (2.1) | +5.1 (3.2), only two channels | 1 |
| *made-up scenes with 36 decoys, as we had them first* | *+7.9 (4.2)* | *+2.9 (1.0)* | *+2.7 (1.0)* | *+4.0 (0.8)* | *6* |

If each group of made-up scenes counts as often as it occurs among the real channels, the rule costs 1.4 ± 0.9 points there too. So it is no trick on the generator. But **a made-up scene is busier than most of our real channels,** and the score pays more for coping with interference than these three days would. We left it so: a contest should
be about the hard part, and three days do not tell us how busy the sky is elsewhere. Whoever wants the score to follow these days draws fewer loud transmitters (`others` in [`scene.py`](../../bench/challenge/find/scene.py)). With 36 decoys even quiet scenes were unlike quiet channels, so we now use 12. That did not make the gain go away, as a first try with 40 scenes had
seemed to show. ([`study/rules.py`](../../bench/challenge/find/study/rules.py).)

**The guard against learning the generator by heart:** `run.py --odd` adds scenes with signals that it otherwise never makes: ten times stronger, five times slower, or there in one scan and almost gone in the next. Their score is shown beside the real one and does not count. The rule that leaves out all that is stronger, slower or faster falls there from 0.64 to 0.40, while it loses less than a point where it counts.

### What the interference has to look like

We measured the real scans (`real.py shape`, [`real-shape.csv`](../../bench/challenge/find/study/results/real-shape.csv)). The three rows on transmitters are counted from The Search's list of the crowded scan 58832 at S/N 6, which [`completeness_runs.sh`](../../bench/radio/completeness_runs.sh) makes:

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

### Radio data with an open licence

From the interface of [Zenodo](https://zenodo.org), searched on 2026-12-28. All are CC BY 4.0. We read the records and did not download the data.

| What | Size | Use |
|---|---|---|
| Allen Telescope Array, Voyager 1, 2020-11-14: [4521217](https://zenodo.org/records/4521217), [4522166](https://zenodo.org/records/4522166), [4524683](https://zenodo.org/records/4524683), [4527040](https://zenodo.org/records/4527040) | 27 to 29 GB each | voltages, four scans of 30 minutes, 0.96 MHz wide. A real, weak, drifting signal from space |
| Allen Telescope Array, James Webb telescope: [5813770](https://zenodo.org/records/5813770), [5812277](https://zenodo.org/records/5812277) | 43 and 46 GB | voltages, over 4 hours |
| Allen Telescope Array, Lucy: [5577180](https://zenodo.org/records/5577180), [5579165](https://zenodo.org/records/5579165), [5582218](https://zenodo.org/records/5582218), [5585389](https://zenodo.org/records/5585389) | 47 to 48 GB each | voltages |
| Allen Telescope Array, Tianwen-1: [4568100](https://zenodo.org/records/4568100) | 19 GB | voltages |
| Interference near the Allen Telescope Array: [8242048](https://zenodo.org/records/8242048) | 3.4 GB | real transmitters, but with a small antenna and not through the telescope |
| Hits of the search of 1327 stars: [7600403](https://zenodo.org/records/7600403) | 4.3 GB | lists of tones, no scans |

Voltages can be turned into channels of any width. But all of these point at spacecraft, and none has scans that change between a target and places beside it. We found no such scans of the Green Bank, Parkes, FAST or MeerKAT telescopes with an open licence.
[setigen](https://github.com/bbrzycki/setigen) (MIT licence) makes signals and noise and puts them into scans. We wrote our own few lines because hidden signals and decoys have to come from one function, and because setigen's
S/N and ours are different things.

### Draft of a request to Breakthrough Listen

*Not sent. The owner decides whether and to whom.*

> Subject: May we use Green Bank scans in an open contest for better signal searches?
>
> The Search (https://github.com/0xRowdy/the-search) is an open-source program that looks for narrow radio signals in your public data. We plan an open contest: find more made-up signals without more false alarms. It would run on Yukon (https://www.yukon.org), where people may earn rewards for better programs. All results and programs would be public.
>
> Made-up scans are not enough to tell whether a search got better. We would like to use real ones as the background, and put made-up signals into them. We found no licence on your data pages, so we ask.
>
> **What we would use.** High-resolution files (`0000`, 2.79 Hz) of ten complete ON-OFF sets of six scans in L band, from ten different days, and one compute node (64 coarse channels) of each. That is 60 files, about 190 GB. We suggest sets that you choose.
>
> **What we ask you to allow:**
>
> 1. to cut out single coarse channels, put made-up signals into them, and store and score them on a contest service (GitHub Actions, for example);
> 2. to publish up to 20 such cuts (about 8 GB) as examples, under a licence of your choice. CC BY 4.0 would be the easiest;
> 3. to publish results, plots and lists of signals that come from the files.
>
> **Perhaps later:** public scans can be learned by heart, so sets that are not public yet would be a better test. We do not ask for them now. First we would have to show you how we keep them secret.
>
> We would name Breakthrough Listen and the telescope in the way you prescribe, cite Lebofsky et al. 2019, label every hidden signal as made-up, and send you the results before we publish them. We would never call a signal in your data a sign of life.

The [paper on the public data](https://arxiv.org/abs/1906.07391) says: "it is our hope that experts from outside the SETI community, and even from outside radio astronomy, will be empowered to help us improve our technosignature
searches". It names no licence, and neither does what we could read of the [data page](https://breakthroughinitiatives.org/opendatasearch). [Berkeley's own page](https://seti.berkeley.edu/opendata) names none either. Its last line says "Copyright © Breakthrough Listen / BSRC 2019".

## 5. How do the answers stay hidden?

### What went wrong in 2021

Breakthrough Listen ran a contest on [Kaggle](https://www.kaggle.com/c/seti-breakthrough-listen) in 2021, with 768 teams. Three things leaked:

1. **The time of the files.** They had been written in the order of their labels, and [the times were not reset](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/246782). One
   [notebook](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/246772) got 0.991 from them alone.
2. **Rounding.** [A simple statistic](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/246901) of the numbers, mixed with a public model, got 0.995. One commenter puts it down to how the
   numbers had been cut to 16 bits. All data were replaced.
3. **The same background twice.** After the restart the [winners](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/266385) found that several samples shared a background and subtracted one from the other. They write that this first
   took them from about 0.800 to 0.853, and later to 0.967. They ended at 0.968. Second place, without it, got 0.812.

Breakthrough Listen's own [account](https://arxiv.org/abs/2610.04449) (section 3.1): "the winning solution exploited some subtleties in the method used for signal injection. Building a synthetic signal population that transfers cleanly to real survey data turned out to be the hard part".

### Leak tests

Each attack is a small program that tries to win without searching ([`attacks.py`](../../bench/challenge/find/attacks.py)). An attack that fails proves something only if it *would* have won. So [the tests](../../bench/challenge/find/test_find.py) also make scenes with each door open.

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

**One leak was real, and we had not seen it.** Our first generator left a trace of how it had made its numbers. The reviewer built an attack that never looks at how bright anything is, and it got 0.315, more than The Search. It is closed: the reviewer's check
finds nothing any more (at most 2.0 standard errors in four scans, before more than 1,000), and a new test fails on the old generator. How the attack worked, and what closed it, will be added here once the repair is on the main branch, because others who build such a test should know. The lesson is the one of 2021 again:
**let somebody else attack the test before anybody can win something with it.**

Seven more that are not in the prototype, and what stops them:

| Attack | What stops it |
|---|---|
| Read the memory of the scorer | each entry runs in its own container without a view of other processes. A contest on Yukon [does this](https://github.com/Layr-Labs/matrices-fast) because "a shared /proc would expose trusted-parent memory to workers" |
| Send the scans out, or fetch answers | no network |
| Leave a note for the next scene | a new empty folder and a new process for each scene |
| Bring a list of known interference | made-up scenes, or real ones that are not public |
| Compute the state of the random numbers from the noise | done once for the related generator PCG64, in [at most 20,000 hours of processor time](https://hal.science/hal-02700791v1). An entry has minutes. And [NumPy says](https://numpy.org/doc/stable/reference/random/index.html) that its generators are "not suitable for security". So each purpose has its own stream, from a SHA-256 of the secret, and the noise tells nothing about the signals |
| Tell hidden signals from decoys by strength, width, drift, pulses or twinkling | both come from one function. A test compares 1,440 of each |
| Build the times of the scans into the program | they are new in every scene, and stand in the headers. The plain search with the times of 59103 built in gets 0.467 instead of 0.684 (20 scenes of the first secret). The reviewer had done it without noticing: on real scans of two days that search got 0.41 instead of 0.71 |
| Fit the ranges of the generator | [odd signals](#scores-by-kind-and-strength), scored apart and shown beside the score |
| Submit the same thing many times | [a lead that has to be reached, and a second run](#3-how-many-scans-and-signals) |

### Rules for the scoring run

1. The entry is frozen: its commit is fixed before anything is drawn.
2. 32 bytes from the operating system's random source are the secret. It is published after the run, so that everybody can repeat the scoring.
3. The scenes are made, one by one. The answers stay in the scorer's memory.
4. The entry searches in its container. Only its list comes out.
5. If it crashes, takes too long or writes a list that cannot be read, it gets 0 for that scene, with the reason. Its other scenes count, and the run goes on for everybody.
6. The scorer prints the total and the three kinds, to three digits, and the score for odd signals beside it. Nothing for single scenes.

Because the secret is new each time, rule 6 matters little. It guards against a mistake in rule 2.

## 6. What does a contestant hand in?

A program in any language that reads a folder and writes a list. The files, columns and units are in the [README](../../bench/challenge/find/README.md).

| Rule | Value | Why |
|---|---|---|
| Time | 120 s for a scene on one core | The Search needs 22 s, turboSETI 38 s, the plain search 30 s. 200 scenes for two programs end within four hours on GitHub's free computers even if both use all their time ([4 cores, 16 GB, 14 GB of disk, 6 hours](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)) |
| Memory | 3 GB | four at a time in 16 GB. The three scans of the target are 0.2 GB |
| Rows | 10,000 | keeps scoring fast. More could not help: scoring stops at the third false alarm |
| Found if | within 50 Hz at the start **and** the end of the first scan, plus half the signal's width | two ends test the drift too. 50 Hz is 18 channels, far more than programs round by. A row at random fits one of the 36 signals in 1 of 9,300 tries |
| Two rows for one signal | the first counts, the second is ignored | a program should not lose by reporting both edges of a wide signal |
| One row for two signals | finds one | |
| Rows with the same score | the false ones count first | otherwise giving everything the same score would pay |
| A broad list of everything | stops at the third false alarm | |

## 7. What does a hidden signal look like?

| Property | Value | Why |
|---|---|---|
| Kind | a third each: thin, wide, pulsed | thin is what all programs look for. The other two are the ones they find least |
| Strength | S/N 6 to 60 over three scans, even in the logarithm, one in each twelfth of the range | 2^20 channels times 5,700 drifts, as many as end in different channels after three scans, are 6 × 10^9 places to look at, and noise passes S/N 6 once in 10^9. So the weakest are at the edge of what can be found at all. At 60 a program that works finds most. Twelfths leave less to luck |
| Drift | 0.02 to 4 Hz/s either way, even in the logarithm | 4 Hz/s at 1.41 GHz is 2.8 nHz. For stars without known planets [0.44 nHz](https://arxiv.org/abs/2311.01427) "would be sufficient". For 99% of the known planets it takes 53 nHz, and [200 nHz](https://arxiv.org/abs/1910.01148) has been recommended. That is a contest of its own |
| Bend | up to 0.000012 Hz/s² | the turning Earth: 0.034 m/s² at the equator, turning by 0.000073 radians a second, at 1.4 GHz |
| Width | 0, or 10 to 300 Hz for the wide ones | wider ones than 300 Hz look like a change of the level. Our choice: we have no source on how wide real ones are |
| Pulses | 40 to 300 s apart, on for 10 to 50% of the time | shorter ones are averaged out in a spectrum of 18 s. Our choice too, without a source |
| On and off | on in all three scans of the target, off in the others | what the comparison is for |
| Twinkling | the strength in each scan varies around its mean by anything from 0 to 100% | gas between the stars [does that](https://arxiv.org/abs/2307.08793) to a signal from a star: little if it scatters little, and by 100%, with strengths spread exponentially, if it scatters much (sections 2.1 and 2.2). For a star 1 kpc away it changes within minutes at 1 GHz. **How often a signal varies by how much has no source:** we take every value from 0 to 100% as equally likely. Within one scan nothing twinkles here |

**Not in it, on purpose:** signals that are on in only one scan, faster drifts, and bursts shorter than a spectrum. Each needs other data or another comparison. A surprise is no good either: the 2021 winners describe a kind of
signal, shaped like an S, that was only in the test set. Every kind here is described and can be made at home.

### Scores by kind and strength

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

The Search looks at each scan by itself and asks for S/N 8 in *every* scan of the target. A steady thin signal then needs 8 × √3 = 14 over the three, and one that varies needs more. The plain search adds the scans first. The most room it leaves is in pulsed signals: it looks for a steady tone and so adds up the time between the pulses too.
And The Search does not use its allowance of false alarms. With a threshold of S/N 6 it gets 0.296 on the 20 scenes of the first secret, where it gets 0.206 as released.

**Odd signals,** from outside the ranges above and not counted (20 scenes):

| Program | Strong, S/N 60 to 600 | Slow, 0.004 to 0.8 Hz/s | Fitful, varies by 200% from scan to scan | Mean |
|---|---|---|---|---|
| Plain search | 0.99 | 0.65 | 0.29 | 0.642 |
| The Search 0.2.0 | 0.94 | 0.31 | 0.02 | 0.422 |
| turboSETI 2.3.2 | 0.50 | 0.10 | 0.00 | 0.200 |

## Recommendation

1. **Score made-up scenes with way D.** 200 scenes, each new, for every submission.
2. **The plain search is the one to beat.** Show the score for odd signals beside the score that counts.
3. **A new best has to lead by 1 point and by 3.5 standard errors** over 200 new scenes that the current best searches too, all in one run.
4. **Before we adopt anything,** run it on real scans with made-up signals, and count false alarms there with swapped roles. A person reads the program.
5. **Ask Breakthrough Listen** with the draft above. The contest does not have to wait for the answer.

## What we are not sure of

- **Our generator is not the sky.** It has no channels with more than about 310 transmitters, no satellite bursts, no lost data, a level that is steady within a scan, no twinkling within a scan, and one shape of the
  band. A program trained on it can fit it. Real scans are the only guard, and we have those of three days, all from Green Bank.
- **How busy a channel should be is a guess.** The score pays more for coping with interference than our real channels would ([why](#is-a-better-score-a-better-search-on-the-sky)). A better mix of quiet and busy scenes needs more days of real scans.
- **The Search was scored without its own test of completeness,** which takes most of its time (5 s instead of 22 s for a scene). In 20 of 20 scenes of our first version the released program found the same signals in the same order.
- **Only three families of programs were scored,** and only the plain search uses up its allowance of false alarms.
- **turboSETI's score is not a verdict on turboSETI.** It is made for thin signals, and two of three kinds here are not thin. We chose its threshold as the best of four on six other scenes, and took its strictest comparison of scans.
  Other settings may do better.
- **The strengths are our choice.** Every 0.1 dB counts the same, from S/N 6 to 60. Nobody knows how strong a real signal would be.
- **The run on a contest service is not built.** No container, no GitHub workflow and no part of Yukon was tried. Times are from a workstation, and we did not measure GitHub's computers.
- **The same secret gives the same scenes only with the same NumPy.** The contest has to pin its version.
- **We found no licence for Breakthrough Listen's data,** which is not the same as there being none.

## Sources

Opened and read for this note on 2026-12-28, besides those linked above:

- [LUNA16](https://arxiv.org/abs/1612.08012), Setio et al. 2017: section 3.3, the score. Read as converted to a web page, through a program that summarises it.
- [Li et al. 2023](https://arxiv.org/abs/2311.01427) and [Sheikh et al. 2019](https://arxiv.org/abs/1910.01148): the drifts.
- [Brzycki et al. 2023](https://arxiv.org/abs/2307.08793): twinkling. At 1 GHz they give 702 s for a signal 1 kpc away, and an exponential spread of strengths.
- [Lebofsky et al. 2019](https://arxiv.org/abs/1906.07391): the public data.
- Two pages on the Kaggle contest: [arXiv:2505.00612](https://arxiv.org/abs/2505.00612), section 4, and [arXiv:2610.04449](https://arxiv.org/abs/2610.04449), section 3.1.
- [Yukon's guide](https://www.yukon.org/llms-full.txt) and two of its contests, [labinius-fast-challenge](https://github.com/Layr-Labs/labinius-fast-challenge) and [matrices-fast](https://github.com/Layr-Labs/matrices-fast). We did not sign in or send anything.
- GitHub's pages on [its computers](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) and [limits](https://docs.github.com/en/actions/reference/limits).
