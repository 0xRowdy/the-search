# 09: Could the copies of a tone be there by chance?

The check `lookalikes` looks for signals elsewhere in the band that move as a tone does and are also there when the telescope points
elsewhere. Such a copy is what unmasked blc1 ([06](06-blc1.md)). But something may fit by chance. This note says how we tell, how
often that is wrong, and what is still missed. Measured on 2026-12-27.

**In short:**

- **Before, a real tone could be thrown out for nothing.** With 5 to 100 unrelated drifting lines in a simulated band, the check explained away 14 to 91% of
  tones that had no copies. Now it is 0.6 to 1.4%.
- **In real scans it is 0.7% (Ross 128) and 0.2% (the scans with blc1).** The second were not looked at before the rule was fixed.
- **The price: more tones stay open.** In a quiet simulated band one copy explained every tone before. Now it explains nearly every tone that moves
  150 channels or more during the scans, two in three of those that move 60 to 150, and hardly any that move less than 20.
- **In a real crowded band copies still prove next to nothing**, before and now. That is not for want of a better count: see
  [below](#why-copies-prove-little-in-a-crowded-band).

## What was wrong

Until now the program shifted the track of the tone to eight wrong places nearby and counted what fits there
([issue 30](https://github.com/0xRowdy/the-search/issues/30)).

- **In a crowded band that count is too high**, because lines that stand still are counted at a wrong place and not at the right one. So the
  check hardly ever said `Explained` there.
- **In a quieter band it is too low.** The wrong places keep the drift of the tone. One line that has nothing to do with the tone, and just
  happens to drift like it, fits the tone and none of the wrong places.

## Two kinds of chance

1. **Accident.** Signals that come and go agree with the track in a few scans. How likely that is follows from how many signals with a fitting
   drift there are within 1000 channels to each side, scan by scan. The chances of all the other scans together (Fisher's method), times the number
   of signals looked at, give the chance for one copy. What is left of the evidence is added up over the copies.
2. **A drift that happens to be alike.** A line that lasts agrees in every scan. No number of scans makes that less likely, and a
   hundred such lines may be one device. We do not know what drifts lines have in a given band, so we ask the band itself: how well does it
   follow the other drifts that the tone could have had?

For the second the track is made to move `s` times as far, with the same shape, for 400 values of `s`, evenly spread in their logarithm. The
slowest still moves by more than what stands still seems to (8 channels in all for a thin tone). The fastest is as many times faster than the
tone as the slowest is slower, but no faster than the search goes. If at most three of the 400 are followed as well as the tone's own
drift, the tone is explained.

This is the usual test by trying other values. If the tone's drift has nothing to do with the band, each of the 401 is as likely as the next to be the
best. Its own drift counts as one of them, so that the chance is never zero ([Phipson and Smyth 2010](https://arxiv.org/abs/1603.05766)). It holds for
any interference, related or not, and needs no model of it. It assumes one thing: that a tone from far away could as well have had one of the other drifts.

Lines that stand still are left out first: signals at one place, to within three channels, in half of the scans or more, and at least three. A copy that
crosses such a line is taken for it in that scan.

`Survived` is as strict as it was. If anything fits in three scans, the tone has not survived, whatever chance says.

## What we settled before measuring

The rule may say `Explained` in about 1 of 100 cases without copies, in the real scans of Ross 128, in the real scans with blc1, and in simulated
bands, quiet and crowded, and the 95% interval has to end below 3%. It has to find clearly more copies in crowded bands than the 4, 5 and 14 of 60 of
the old one. And `verify radio-blc1` has to go on explaining blc1 by its two lookalikes. We made our choices on Ross 128 and on simulated bands. The scans
with blc1 were for the test, and blc1 in its whole band came last.

The first and the last hold. The second holds in a simulated crowd and **not in the real ones**.

### A mistake that only real scans showed

The first version explained away 19 of 600 made-up tones in the scans of Ross 128 (3.2%). For 10 of the 19, none of the 400 other drifts did as well, where
one or two are chance. The reason was rounding. Signals have whole channels and whole steps, and so does the track of a tone, which is made of them. The
other 400 tracks had fractions, and so always fitted a little worse. Now all are rounded alike, and 7 of the same 600 are left. In simulated bands
the mistake had made 1.5% out of 1.2%, and we had not noticed.

## Tones without copies

Made-up straight tracks through real lists of signals, at random places, with places wrong by 0.4 channel. They move 6 to 300 channels from the first scan
to the last of the target. Nothing in the band belongs to them, so each `Explained` is a mistake. In brackets: 95% interval (Wilson).

| Scans | `Explained` before | Now |
|---|---|---|
| Ross 128, 1.0 to 1.9 GHz, 934,739 signals: the 600 tones that we made our choices with | 0 of 100 | 7 of 600 (0.6 to 2.4%) |
| Ross 128, new tones | not measured | 7 of 1000 (0.3 to 1.4%) |
| Ross 128, tones that move 300 to 2300 channels | 0 of 100 | 0 of 1000 (at most 0.4%) |
| **The scans with blc1, 960 to 1088 MHz, 1,766,216 signals: not used for any choice** | not measured | **1 of 600 (0.0 to 0.9%)** |

And **SIMULATED** ones: lists of signals, not spectra, each tone in a band of its own, 2000 tones per row. The first eight rows are the bands of the table
that was in [ADR 0005](../adr/0005-explaining-a-radio-tone.md): six scans of 107 spectra, tones of 0.01 to 0.3 Hz/s. "Slow" is 0.01 to 0.06 Hz/s.

| Lines in every scan that have nothing to do with the tone | Before | Now |
|---|---|---|
| none | 0 | 0 |
| 5, one in five slow, the others standing still | 274 (14%) | 11 (0.6%) |
| 5, all drifting by 0.02 to 0.3 Hz/s | 609 (30%) | 24 (1.2%) |
| 5, all slow | 873 (44%) | 19 (1.0%) |
| 20, one in five slow, the others standing still | 776 (39%) | 27 (1.4%) |
| 20, all drifting by 0.02 to 0.3 Hz/s | 1322 (66%) | 21 (1.1%) |
| 20, all slow | 1047 (52%) | 24 (1.2%) |
| 100, all drifting by 0.02 to 0.3 Hz/s | 1815 (91%) | 22 (1.1%) |
| 200 that stand still, 30 signals a scan that come and go | 3 | 0 |
| the same, scans like those with blc1, 5 drifting lines | 252 (13%) | 21 (1.1%) |

## Tones with copies

Copies drift by as many hertz as the tone or in proportion to their frequency. A quiet band, **SIMULATED**, with six scans like those of Ross 128, and 300 tones in each case:

| The tone moves, in channels | One copy | Three copies |
|---|---|---|
| 8 to 20 | 4 | 12 |
| 20 to 60 | 55 | 120 |
| 60 to 150 | 198 | 286 |
| 150 to 300 | 294 | 300 |
| 300 to 2300 | 299 | 300 |

In the scans of Ross 128, 60 channels are 0.12 Hz/s. In the longer ones with blc1 they are 0.03 Hz/s, and blc1 moves by 65.

The rest is for tones that move 20 to 300 channels. "Before" is the old rule on the same tones.

| Band | Tones | One copy: before, now | Three | Ten |
|---|---|---|---|---|
| Quiet, simulated | 600 | 600, 342 | 600, 450 | 600, 452 |
| 5 lines that drift by chance, simulated | 600 | 599, 109 | 600, 407 | 600, 461 |
| 20 such lines, simulated | 600 | 599, 43 | 600, 284 | 600, 451 |
| The crowd of issue 30, simulated: nine scans, each copy missing in one scan of five | 60 | 8, 19 | 8, 29 | 12, 23 |
| **Ross 128**, copies of S/N 30 | 60 | 0, 1 | 0, 3 | 0, 5 |
| Ross 128, S/N 30, off during one turn away | 60 | 0, 1 | 0, 2 | 0, 5 |
| Ross 128, S/N 11 | 60 | 0, 1 | 0, 2 | 0, 5 |
| Ross 128, S/N 11, off during one turn away | 60 | 0, 1 | 0, 2 | 0, 3 |
| **The scans with blc1**, copies of S/N 60 | 60 | 0, 0 | 0, 0 | not measured, 3 |

In the scans with blc1 we did not measure weaker copies, or copies that are off during one turn away, because even strong ones are hardly ever found.

The numbers of the old rule in the rows with drifting lines are no merit: it explains nearly as many tones there that have no copies.

## Why copies prove little in a crowded band

The drift of a tone is known to one or two parts in a hundred. So a family of lines that drift together has a chance of about one in a hundred to drift like
a tone that it has nothing to do with. If a band holds several such families, that alone is more than one in a hundred, and no copy, however strong and
however many scans it is in, can be told from chance by its drift.

Real bands hold them. In the scans of Ross 128 there are 19 lines at multiples of 12.5 MHz, from 1049.9866 MHz (84 times) to 1899.9757 (152 times). Each is lower
than the multiple by the same 12.8 parts in a million, each is there in all six scans, and all drift up in proportion to their frequency. That is what the harmonics of one
clock do. The seven new tones that were explained away wrongly move by 67 to 116 channels, as this family does.

What could tell more is something other than the drift: whether a copy fades when the tone fades, whether both bend alike, whether their distance is a
multiple of a clock. The paper on blc1 compared the shapes by eye, and found the clock ([Sheikh et al. 2021](https://arxiv.org/abs/2111.06350)). None of that is built.

## How many tones chance holds back

Measured on 2026-12-30 with the SIMULATED tones that the search hides where nobody may send ([ADR 0005](../adr/0005-explaining-a-radio-tone.md)), in a quiet piece of the scans of Ross 128: 36 coarse channels, 1369.6 to 1475.1 MHz. It holds 5,854 signals in all six
scans together. The whole band had 934,739 when the tables above were made. These are the tones with S/N 70, hidden from 1400 to 1427 MHz:

| Drift | Found | Matches of one tone: median (least to most) | Without a match | Pass every check | At most, if matches that could be there by chance held nothing back |
|---|---:|---:|---:|---:|---:|
| Up to 0.04 Hz/s | 40 | 18 (14 to 20) | 0 | 0 | 37 |
| 0.04 to 0.16 Hz/s | 41 | 6 (2 to 18) | 0 | 0 | 37 |
| Faster, up to 4 Hz/s | 82 | 0 (0 to 3) | 76 | 76 | 82 |

- **Here the matches are not accidents.** We moved the scans against each other by 30 to 1000 channels, after taking out the lines that stand still. Of 1,630 such trials with these tones, fewer than one in a hundred had a match left.
- **They are lines that last.** About 16 lines in this piece are there in all six scans and move by 4 to 30 channels from the first to the last. The slowest tones move no farther, and a match may lie four channels off, or more for a broad signal. So these tones fit the same few lines each time,
  among them those at 1374.98, 1436.75, 1438.22 and 1446.45 MHz. Each of the four rules (as many hertz or in proportion to the frequency, the same way or mirrored) finds some for each of the 40 slowest tones.
- **More scans would not tell them apart.** Each of the 40 slowest has a match in all six scans. Of the 41 others that are slow, 14 do, and none of the fast ones.
- **A closer fit alone would not either.** A place is known to about 0.4 channel. If a match with a thin line had to lie within 1.5 channels, still only 3 of the 81 slow tones had none.
- **The slow ones matter most.** The turning Earth alone gives a steady tone at 1.42 GHz a drift of at most 0.13 Hz/s at Green Bank (ω² R cos φ · f / c). So a tone from a sender that allows for its own motion, and does not know ours, is a slow one.
- **Some are explained away.** That is worse than `NotRun`, because nobody looks at a tone that is `Explained`. In this piece it is 15 of the 891 hidden tones that were found. All 15 drift by 0.05 to 0.16 Hz/s. Of the 285 that move a quarter of a channel to one channel per spectrum,
  0.04 to 0.16 Hz/s, that is 5% (3 to 9%). The text of the check speaks of "about one such tone in 100 like this, and more where many lines drift alike". The review of this work found it. Another set of SIMULATED tones, put into the same scans by a script, says the same: 16 of 777, all of them at 0.15 or 0.16 Hz/s. In whole bands it is rarer: 2 of 930 for Barnard's star
  and 5 of 902 for Ross 128.

In a whole band fast tones have matches as well. Of the 1,026 tones listed in the five reports of results-5, 600 move enough to be compared, and each of these has matches: at least 386 for Ross 128, 58 for Wolf 359, 45 for Lalande 21185, and 47 and 10 for the two bands of Barnard's star. The typical number is 570 to 4,942. No listed tone passed
this check, and none of the 500 simulated ones that the checks looked at. Then we hid SIMULATED tones from 1400 to 1427 MHz in the whole band of Barnard's star, 1126 to 1876 MHz. Of those with S/N 20 or more, 624 were found and 600 move enough to be compared. Each of the 600 has at least 37 matches. Two are called
explained, and for the others the matches could be there by chance. So in a whole band this check says that the band is crowded, whatever the tone is. That is right as far as it goes: it does not call these tones explained. But of all 930 that were found, of every strength, none passed it.
Nor did any of the 902 in the whole band of Ross 128, 1024 to 1926 MHz, where 1,474 were hidden.

How it was counted: a build that also writes out all signals and tracks, and a script that shares no code with the program. For all 590 tones with S/N 20 or more that were found, the script gives the number of matches that the program gives.

## The real tones

- **Ross 128:** 24 tones in the six scans are not heard elsewhere. Eight move too little for the check. The other 16 stay `NotRun`. Each has 657 to 1,690 fits in three scans or more, and for 15 of them that is no more than accident. The 16th, at
  1694.587 MHz, has more, but so do many other drifts.
- **Its control**, the same scans with the roles swapped: 929 tones are heard in all three scans of other places and in none of Ross 128, going by the list of signals
  alone. (The search itself listens more closely and lets 26 pass.) Of 150 of them the check explains none.
- **blc1 in its whole band** stays `NotRun`, as do the three other tones there. It has 1,210 fits. Accident would do as well once in 270 times, but of the
  first seven other drifts tried four do too. For the other three tones it is no more than accident. The lookalike that settles blc1 is in another
  band. With the cuts from the three bands `verify radio-blc1` explains it, by both lookalikes and by nothing else.

## How it was measured

The program wrote out the signals and tracks of both searches. A separate program in C has the old rule and the new one, written again from their description. On
those lists it gives the same numbers as the reports of the old rule for all 20 open tones that have any (blc1: 1,210 found, 7,055.9 at wrong places). It agrees with the new rule in `radio` on 188
tracks through the real scans: the same number of copies, the same evidence to 0.1 and the same verdict. The tables come from the C program, because it can place
copies. How well places are known, 0.4 channel, comes from simulated spectra that the real program searched.

## What is still missed

- A tone that moves less than about 20 channels is never explained by copies unless it has many, and one of less than 8 never at all. It stays open.
- One copy among several unrelated drifting lines: found for 109 of 600 tones with 5 lines and 43 with 20.
- Copies in a real crowded band, nearly always.
- A copy that is not found by the search itself in three scans. Adding up short scans along its track would help and is not built.
- Copies that move in another way than by as many hertz or in proportion to their frequency.
- About one real tone in a hundred is explained away for nothing. If its drift is one that the band prefers, more often.
