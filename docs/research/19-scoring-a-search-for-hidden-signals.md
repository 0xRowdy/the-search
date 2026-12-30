# 19. How to score a search for hidden signals

We want other people to improve our radio search, best of all as an open contest: "find more hidden signals, without more false alarms". People improve exactly what is
measured, so the score has to go up only if the search really got better. This note proposes such a score. A [prototype](../../bench/challenge/find/README.md) tests
the parts it depends on.

Done on 2026-12-28 and 29 by one AI agent. A second one reviewed it [twice](https://github.com/0xRowdy/the-search/pull/155#issuecomment-8183088472). In the
[first round](https://github.com/0xRowdy/the-search/pull/155#issuecomment-8175258767) it won a third of the points without searching. That is repaired, and all scores here are from after that.
No person outside the project has looked at it.

**All hidden signals here are SIMULATED.** Nothing in this note is a sign of life.

If you want to take part, the [README](../../bench/challenge/find/README.md) is enough. If you want to change the scorer, [NUMBERS.md](../../bench/challenge/find/NUMBERS.md)
has all tables, and the commands that made them.

## In short

- **The score.** Hide 36 signals in made-up scans. Go down an entry's list from its surest row. Take the share of the signals found before the first false alarm, before
  the second and before the third, and average the three. Do that for each set of scans *by itself*, then average over 200 sets.
- **One point is also a strength.** One point more (0.01) means that signals 2.3% weaker are found.
- **The one to beat** is a [plain search](../../bench/challenge/find/search.py) of 170 lines. It gets **0.713**, and no search can get more than about 0.94.
- **The answers stay hidden** because every scoring makes new scans, from a secret drawn after the entry is frozen. Each entry runs in a sandbox and can only read the scans.
- **Made-up scenes rank programs as real scans do.** They hold about as many transmitters as 72 real channels of three days. At first they were busier, and a rule for coping with interference won 2.8 points on
  them that loses 1.5 on real ones. It wins nothing any more. To be safe, a new best also must not do worse on real channels.
- **What it does not cover:** crowded channels. Between a quarter and a half of the channels of a crowded real scan hold more transmitters than any scene here. In the most
  crowded one of our 72 the plain search gets 0.00.

## 1. The score

### What a signal looks like

A radio telescope that looks for narrow signals writes pictures. One **scan** is a picture of 5 minutes: frequency runs across, in steps (**channels**) of 2.8 Hz, and time runs down, in
16 rows of 18 seconds. The telescope looks at the target for one scan, beside it for the next, and so on, six scans in all. ON is on the target, OFF is beside it.

```text
            frequency →
ON   1   . . \ . . . . . | . .        \  drifts, and is there only in ON:   what we look for
OFF  2   . . . . . . . . | . .        |  stands still, and is always there: a transmitter near the telescope
ON   3   . . . . \ . . . | . .        .  noise
OFF  4   . . . . . . . . | . .
```

- **Drift.** The Earth turns, and a planet with a transmitter turns and goes round its star. So the two move towards or away from each other, ever faster or slower, and that shifts the
  frequency a little all the time, as the pitch of a siren shifts when it drives by. The line is slanted. We give the slope in Hz per second. The turning Earth alone makes up to 0.16 Hz/s at
  1.4 GHz. A transmitter that stands near the telescope does not move against it, so its line is upright.
- **S/N** is signal to noise. S/N 10 means: all the power along the line, added up, is ten times as large as the noise makes such a sum go up and down by itself. S/N 6 is about the weakest that can be told from
  noise at all when a whole scan is searched. Our S/N counts all three scans of the target together.
- **Thin** signals have all their power in one channel at a time. That is what most programs look for.
- **Wide** signals spread it over 10 to 300 Hz, up to 107 channels side by side. Each channel shows little.
- **Pulsed** signals are thin and go on and off, once in 40 to 300 seconds. Between the pulses there is nothing to add up.

A **scene** is six made-up scans of a piece of the band 2.9 MHz wide. A **hidden signal** is there only on the target. A **decoy** is made by the same code with the same strengths, but is
heard beside the target too. A row of an entry's list that fits no hidden signal is a **false alarm**.

### Why each scene by itself

The usual way is one allowance for all scans together: how much is found before false alarm number 14, say? We tried that on what real programs found in a real scan with 512 added signals.
Nearly all false alarms come from the most crowded channels. So a program can win by *not searching* there:

| Way to score, 14 real channels | turboSETI, a [search program from Berkeley](https://github.com/UCBerkeleySETI/turbo_seti) | turboSETI if it skips the most crowded channel |
|---|---|---|
| one allowance of 14 false alarms for all channels | 0.12 | **0.54** |
| each channel by itself, average over 0, 1 and 2 false alarms (ours) | 0.55 | 0.54 |

With an allowance for each scene, skipping one can only lose. Averaging over several allowances is an old idea; [LUNA16](https://arxiv.org/abs/1612.08012), a contest for finding nodules in
lung scans, does it too.

### Why one point is also a strength

Strengths are drawn evenly in the logarithm, from S/N 6 to 60: a factor of ten. If a search finds everything above some strength and nothing below, its score is the part of that range above it. A score of
0.30 is a limit of S/N 30, and 0.60 is one of S/N 15. So nobody has to choose between "finds more" and "finds weaker ones". It is a point in S/N, not in the power of a transmitter: a
fast signal is smeared over more channels and needs more power for the same S/N.

The score sees a change that we know. If the threshold of The Search is lowered from S/N 10 to 8, it can gain 9.7 points at most. It gains 7.2 for thin signals, which it is made for, and
5.7 ± 0.4 for all.

## 2. What it gives

| | 100 made-up scenes | The same signals in 72 real channels |
|---|---|---|
| The most that is possible, if there were no interference | 0.94 | |
| A classifier on the finds of the plain search, trained on 60 other scenes | 0.806 | 0.794 |
| **Plain search: adds up the three scans of the target** | **0.713** | **0.698** |
| The Search 0.2.0 | 0.204 | 0.193 |
| turboSETI 2.3.2 | 0.090 | 0.089 |

The README has the [table with newer versions](../../bench/challenge/find/README.md#scores-so-far). The real channels come from three days of public scans of the Green Bank telescope, 24 from
each, evenly spread over the band.

- **Why The Search 0.2.0 is so far behind:** it looks at each scan by itself and asks for S/N 8 in *every* scan of the target. The plain search adds the scans first
  ([issue 161](https://github.com/0xRowdy/the-search/issues/161)). Since 0.4.0 The Search does that too ([ADR 0007](../adr/0007-three-scans-added-up.md)).
- **turboSETI's score is no verdict on turboSETI.** It is made for thin signals, and two of three kinds here are not thin. Other settings may do better.
- **Learning from the generator is no cheat so far.** The classifier has seen only made-up scenes, and gains as much in real channels (9.6 ± 1.1 points) as in made-up ones (9.3 ± 0.7). But the
  signals in the real channels are the same made-up ones. So this tests what it learned about interference, and not about signals.
- **A contest could soon use up most of the room.** Then weaker signals would make new room.

### Can a program win points here that are worth nothing on the sky?

We tried three simple rules on top of the plain search:

| Change, in points (standard error) | Made-up | Real |
|---|---|---|
| only signals that are steady from scan to scan | -32.1 (1.0) | -31.9 (1.4) |
| nothing stronger, slower or faster than the generator makes | -0.9 (0.2) | -0.2 (0.1) |
| the same finds, in the order of their S/N *without the loudest scan* | -0.2 (0.5) | -1.5 (0.7) |

None of them wins. **The last one used to:** 2.8 ± 0.5 points in our first scenes. The rule pushes down what is loud in one scan only, and that is mostly a strong transmitter that crosses the line there. It helps where there is much interference and
harms where there is little, in made-up scenes and real channels alike ([table](../../bench/challenge/find/NUMBERS.md#how-busy-a-scene-is)). The first scenes were too busy: the middle one had 6 loud transmitters, where the middle real channel has 1. Now the
number of transmitters follows the 72 real channels, and the middle scene has 2. Three days do not tell us how busy the sky is elsewhere, so the rule for a new best still asks for the real channels too.

**The guard against learning the generator by heart** is `run.py --odd`: scenes with signals that are otherwise never made, ten times stronger, five times slower, or there in one scan and almost gone in the next. Their score is
shown and does not count. It does not see everything: on signals 300 to 900 Hz wide the classifier gained only 1.4 ± 1.7 points in our first scenes, measured by the reviewer
([issue 174](https://github.com/0xRowdy/the-search/issues/174)).

## 3. When is a program a new best?

Luck adds up: somebody who submits 1,000 programs that are no better than the best gets 1,000 chances. We tried rules on a computer. Every submission gets 200 new scenes, and the current best searches
**the same ones**.

| Rule | Compared with the best | One of 200 equal programs passes | One of 1,000 | A true gain of 2 points passes | of 3 |
|---|---|---|---|---|---|
| 1 point, twice, in 100 scenes each | much alike | 0% | 1% | 100% | 100% |
| | quite another program | **95%** | **100%** | 77% | 98% |
| **1 point and 4 standard errors, over all 200** | much alike | 0% | 2% | 100% | 100% |
| | quite another program | 1% | 6% | 25% | 84% |

**We propose:**

1. **On 200 new made-up scenes it leads by at least 1 point and by at least 4 standard errors.** The standard error comes from the 200 differences. So the rule asks for more by itself where luck plays a
   larger part. The worst that we saw is 2% in 200 tries and 10% in 1,000. With 3.5 standard errors it would be 11% and 44%.
2. **On the 72 real channels it does not score less than the current best.** This is a veto and gives no points, because public scans can be learned by heart. It would have stopped the rule above when it still won. A program that truly
   gains 2 points there fails it by bad luck in 8 of 100 cases at most. A person runs it, because we may not hand out these scans, and reads the program too.

**On Yukon**, a website that [hosts research challenges](https://www.yukon.org/llms-full.txt) and could run ours, there is one scoring run for a submission, and its guide says not to repeat one. So all 200 scenes and both programs have to be in that run. That takes about 20 minutes,
and an hour at most, in ten jobs at once ([measured](../../bench/challenge/find/NUMBERS.md#the-run-on-github)). One contest there has a setting for the least improvement, `minScoreImprovementBips`. The guide does not explain it, and it is probably a share of the score and not points. We would not rely on it.

## 4. How do the answers stay hidden?

### What went wrong in 2021

Breakthrough Listen, which calls itself the [largest program ever](https://breakthroughinitiatives.org/initiative/1) to look for civilizations beyond Earth, ran a contest on [Kaggle](https://www.kaggle.com/c/seti-breakthrough-listen) in 2021, with 768 teams. Three things leaked:

1. **The time of the files.** They had been written in the order of their labels, and [the times were not reset](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/246782). One
   [notebook](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/246772) got 0.991 from them alone.
2. **Rounding.** [A simple statistic](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/246901) of the numbers, mixed with a public model, got 0.995. One commenter puts it down to how the numbers had been cut to 16 bits. All
   data were replaced.
3. **The same background twice.** After the restart the [winners](https://www.kaggle.com/c/seti-breakthrough-listen/discussion/266385) found samples that shared a background, and subtracted one from the other. That took them to 0.967. They ended at
   0.968, and second place, without it, at 0.812.

Breakthrough Listen's own [account](https://arxiv.org/abs/2610.04449) (section 3.1): "the winning solution exploited some subtleties in the method used for signal injection. Building a synthetic signal population that transfers
cleanly to real survey data turned out to be the hard part".

### It happened to us too

Six attacks that we wrote ourselves get 0.000. Each of the four that need a door open gets 0.70 to 1.00 if we open it on purpose ([table](../../bench/challenge/find/NUMBERS.md#attacks)). The reviewer then found a seventh. It never looked at how bright
anything is, and got 0.315 where The Search got 0.278 on the same nine scenes.

- **How it worked.** Our generator drew its noise as 32-bit numbers. Those lie on a grid: here every one was a multiple of 1/65,536. Then it multiplied them, by the noise level where there was no wide signal, and by the noise level
  times (1 + signal) where there was one. The noise level is a smooth curve, so it can be worked out from the scan itself, very exactly. Divide by it, and the samples without a wide signal fall back onto the grid. Those with one do not.
  The attack found 102 of 108 wide signals like that.
- **What closed it.** All numbers are now drawn and computed with 64 bits, where the grid is far finer than what a file can hold, and rounded once at the very end. The reviewer looked again, also with the exact noise
  level in hand: nothing beyond 1.8 standard errors, where the old generator gave more than 2,700. A [test](../../bench/challenge/find/test_find.py) looks for the grid and fails on the old generator.
- **What we take from it.** It is the lesson of 2021 again. If signals and noise go through different arithmetic, the last digits say which is which. **Let somebody else attack the test before anybody can win something with it.**

A second mistake hid the other way round. All scenes had the same start times of the six scans, and the reviewer's own search had them built in without the reviewer noticing. It scored well here and got 0.41 instead of 0.71
on two real days. Now every scene has new times, written in the files. The plain search with fixed times gets 0.487 instead of 0.715.

### Rules for the scoring run

1. The entry is frozen: its commit is fixed before anything is drawn.
2. 32 bytes from the operating system's random source are the secret. It is published after the run, so that everybody can repeat the scoring. Scores of the same scenes, given again and again, would tell the answers: 39 submissions
   take a program that ignores where the telescope points from 0.47 to 1.
3. The scenes are made one by one. The secret and the answers stay in the scorer's memory: in no file, on no command line and in no variable.
4. For every scene each entry gets a new sandbox, the same as in the [speed challenge](../../bench/challenge/speed/README.md). It can only read: the scans, its own files and the system's. It has no network and an empty `/tmp`, and sees no other process. Nothing that it writes
   or starts is left when it ends. Only its list comes out. While one entry searches, no other does, so none can slow down another.
5. If it crashes, takes too long or writes a list that cannot be read, it gets 0 for that scene, with the reason. Its other scenes count, and the run goes on for everybody. A new best may not fail at all. If the best so far fails
   in a scene, that is a lead of 0, or a new best could win by the other's bad luck. If it fails in more than 10 of 200, a person has to look.
6. The scorer prints the total and the three kinds, and the score for odd signals beside it. Nothing for single scenes.

The workflow [find-challenge](../../.github/workflows/find-challenge.yml) does all of this on GitHub's free computers, in ten jobs that each draw a secret of their own and search 20 of the 200 scenes. `run.py` is for trying things at home, and prints single scenes.

## 5. What is hidden?

| Property | Value | Why |
|---|---|---|
| Kind | 12 thin, 12 wide, 12 pulsed | thin is what all programs look for. The other two are the ones they find least |
| Strength | S/N 6 to 60, even in the logarithm | the weakest are at the edge of what can be found at all; at 60 a program that works finds most |
| Drift | 0.02 to 4 Hz/s either way, even in the logarithm | drift grows with the frequency, so it is often given as a share of it: 4 Hz/s at 1.41 GHz is 2.8 billionths a second (nHz). For stars without known planets [0.44 nHz](https://arxiv.org/abs/2311.01427) "would be sufficient". For 99% of the known planets it takes 53, and [200](https://arxiv.org/abs/1910.01148) has been recommended. That is a contest of its own |
| Width | 0, or 10 to 300 Hz for the wide ones | our choice: **we have no source** on how wide real ones are |
| Pulses | 40 to 300 s apart, on for 10 to 50% of the time | our choice too, **without a source** |
| Twinkling | the strength in each scan varies around its mean by anything from 0 to 100% | gas between the stars [does that](https://arxiv.org/abs/2307.08793) to a signal from a star |

**What we know of the twinkling, and what not.** The source says that the strengths are spread exponentially if the gas scatters much (Brzycki et al. 2023, equation 4). The steps between steady and that are our choice, a gamma distribution, and
so is how often each happens. The source also gives 702 s as the time in which a signal from 1 kpc away changes at 1 GHz. That is about the time from one scan of the target to the next, so real strengths would be less independent than ours.

**Around them** a scene has 3 decoys, one of each kind, and other transmitters: none in half of the scenes, 8 or more in a fifth, and never more than 300. Nearly all of these are heard beside the target too, as in the real scans. About one scene in eight has one that looks like a hidden signal by chance; it counts as false. Noise, band shape, strengths
and twinkling follow what we [measured in real scans](../../bench/challenge/find/NUMBERS.md#the-generator-and-real-scans).

**Not in it, on purpose:** signals that are on in only one scan, faster drifts, and bursts shorter than 18 seconds. Each needs other data or another comparison. Every kind is described here and can be made at home, because a surprise tests
luck and not skill.

## 6. Why not simply use real scans?

| Source | For | Against |
|---|---|---|
| Made-up only | new scans for every run; every answer known; no licence needed | a better score may only mean a better fit to our generator |
| Real only | the real thing | nobody knows the answers |
| Real scans with made-up signals | real interference and known answers | public scans can be learned by heart; Breakthrough Listen states no licence that we could find |

**Learned by heart** is no empty worry. An entry on Yukon may be [25 MiB](https://www.yukon.org/llms-full.txt) large, and a list of all transmitters in 640 real channels takes about 8 MB. The reviewer tried it: a list of what is loud in 23 real channels
gives the plain search 4.0 ± 1.6 points. So real channels only have a veto.

We looked for [radio data with an open licence](19-open-radio-data.md) and found none that fit. There is a [draft of a request](19-request-to-breakthrough-listen.md) to Breakthrough Listen, which was not sent.

## Recommendation

1. **Score made-up scenes, each by itself,** as above. 200 new ones for every submission.
2. **The plain search is the one to beat.** Show the score for odd signals beside the score that counts.
3. **A new best** leads by 1 point and by 4 standard errors, and does not score less on real channels.
4. **Before we adopt anything,** a person reads the program, and counts its false alarms in real scans with the roles of ON and OFF swapped.
5. **Ask Breakthrough Listen.** The contest does not have to wait for the answer.

## What we are not sure of

- **Our generator is not the sky.** It has no channels with more than about 300 transmitters, no satellite bursts, no lost data, and a level that is steady within a scan. Our real scans are of three days, all from Green Bank.
- **How busy a channel should be** we have from three days only. The widths, the pulses and how often a signal twinkles by how much are guesses. A better mix needs more days of real scans.
- **Only three families of programs were scored,** and only the plain search uses up its allowance of false alarms.
- **The strengths are our choice.** Nobody knows how strong a real signal would be.
- **No part of Yukon was tried.** The workflow for it has run on GitHub, started by us.
- **We found no licence for Breakthrough Listen's data,** which is not the same as there being none.

## Sources

Opened and read for this note on 2026-12-28, besides those linked above:

- [LUNA16](https://arxiv.org/abs/1612.08012), Setio et al. 2017: section 3.3, the score. Read as converted to a web page, through a program that summarises it.
- [Li et al. 2023](https://arxiv.org/abs/2311.01427) and [Sheikh et al. 2019](https://arxiv.org/abs/1910.01148): the drifts.
- [Brzycki et al. 2023](https://arxiv.org/abs/2307.08793): twinkling.
- Two pages on the Kaggle contest: [arXiv:2505.00612](https://arxiv.org/abs/2505.00612), section 4, and [arXiv:2610.04449](https://arxiv.org/abs/2610.04449), section 3.1.
- [Yukon's guide](https://www.yukon.org/llms-full.txt) and two of its contests, [labinius-fast-challenge](https://github.com/Layr-Labs/labinius-fast-challenge) and [matrices-fast](https://github.com/Layr-Labs/matrices-fast). We did not sign in or send anything.
