# 26: How well does a copy fit, in place and strength together?

**A plan, written on 2026-12-31, before the numbers it is about exist.** Nothing of it is in the program. It fixes a rule and all its numbers, says what the rule has to show on two bands that nobody has asked yet, and what we do if it fails. The answer goes below, and what stands above it is not
changed afterwards.

## In short

- **We do not take over the lead** of [issue 30](https://github.com/0xRowdy/the-search/issues/30) (places agree to 1.5 channels, strength follows to 0.4). It misses real copies. Of 14 families of real lines it sees 78 of 100 copies on average, and 31 of 100 in the worst family. That is one reason why
  it lets so many tones pass.
- **Its 0.4 has a reason of its own,** its 1.5 channels only on paper. Both are sharp edges, and real copies do not keep to them.
- **So this is another rule.** It asks one question of each line: how rarely would a real copy fit as badly as this, in place, drift and strength together? Its three scatters and its limit were measured on real lines and not chosen by which tones pass. A fifth more or less changes little. One other part was changed after a count, and we say how below.
- **It can only help fast tones,** those that drift by more than 0.44 billionths of their frequency each second (nHz), which is 0.62 Hz/s at 1.41 GHz. For slower ones nothing changes: in a whole band the check goes on saying that nobody can tell. **Most signals would be slow.** For stars without known
  planets a search up to 0.44 nHz ["would be sufficient"](https://arxiv.org/abs/2311.01427) (see [note 19](19-scoring-a-search-for-hidden-signals.md)). Fast ones are expected from transmitters on planets close to their star.
- **Whoever gives the word should weigh that.** Wolf 359 and Lalande 21185 are the last two bands on which a rule can fail honestly, and this plan uses them up for a rule that helps with the smaller part.

## What we knew when we wrote this

- **Three bands helped to shape this rule:** Ross 128 (1.0 to 1.9 GHz) and Barnard's star (1.1 to 1.9 and 1.8 to 2.7 GHz), with the lists of [note 24](24-copies-by-strength.md). The lead was found on them too. They prove nothing here.
- **Of Wolf 359 and Lalande 21185** we have seen what the reports say (how many matches the listed tones have, and which are explained), the hits of others from 1400 to 1427 MHz, and how the search of others measured 80 SIMULATED tones in each ([note 25](25-ordinary-tones-where-nobody-may-send.md)).
  **Not seen:** any list of the signals of a whole band, and any answer of the rule of note 24, of the lead or of this rule. For this plan we looked at nothing of them.
- **The rule did not come about in one clean step.** While it took shape we counted several times which SIMULATED tones pass in the three known bands. The three scatters and the limit come from the real families alone. **But the smear was changed after a count.** Of the fast tones with S/N 70 (every third one of Ross 128 and
  of the two bands of Barnard's star) 16 of 27, 20 of 27 and 27 of 30 passed with no smear at all, and 12, 10 and 21 with a first, rough one that was read off the faintest tones. The law below describes the errors better and has no number to choose, and with it 14, 16 and 25 pass. Then a bend of the tone was made to widen the limits, which
  lets one or two of all fewer pass, and slow tones were left out. So the known bands may flatter the rule. Only the two new ones can tell.
- **The open tones that are only at the star** were not asked, in no band.

## Is the lead right from physics?

### How a copy moves

| What makes the copy | How it moves | Looked for today? |
|---|---|---|
| Mixing with something steady, or the sampler | by as many hertz, perhaps mirrored | yes |
| One clock with many lines, one satellite with many carriers, squares and cubes of one tone | in proportion to its frequency, perhaps mirrored | yes |
| Mixing of two tones of which the drifting one counts twice (2f − g) | by twice as many hertz | **no** |

All of that is exact. What is not exact is our knowledge of the places:

1. **Rounding.** The search gives whole channels. A place is off by 0.29 channels (1/√12) for that reason alone. Four places take part in one comparison, and in 99 of 100 cases their roundings together stay within 1.5 channels. **This is the reason for 1.5 channels, on paper.**
2. **Smear.** A tone that crosses D channels in one spectrum is spread over them. With S/N Q its place is known to about D/Q. We found this law by looking at 2,836 SIMULATED straight tones. It has no number to choose, and it holds within about a third from 0 to 40 channels in a spectrum (`law.py`).
3. **Bends.** Where the tone was while the telescope pointed elsewhere is not measured. It is read off a straight line. The turning Earth bends a tone by less than one channel here, but clocks wander and satellites turn.

### What real copies do

We looked for **families**: lines that are off from multiples of a round frequency (1.5625, 10 or 10.23 MHz) by the same share, to 0.03 parts in a million. Neither movement nor strength is used to find them, except to throw out a line that moves 8 channels unlike the others (`families.py`). A comb of 14 lines at
multiples of 33.17735 MHz was found by eye. All lines are in all six scans with S/N 15 or more and move by 12 channels or more.

| Family | Lines | One place, channels | One drift, channels | Ratio of two, ln |
|---|---:|---:|---:|---:|
| Ross 128: 1.5625 MHz, −13.85 millionths | 9 | 0.88 | 0.98 | 0.22 |
| 1.5625 MHz, −12.81 | 17 | 0.83 | 1.19 | 0.32 |
| 1.5625 MHz, +4.01 | 5 | 0.50 | 0.71 | 0.37 |
| 1.5625 MHz, +18.66 | 3 | 0.87 | 1.51 | 0.13 |
| 10.23 MHz (navigation satellites), −1.39 | 2 | 0.79 | 1.17 | 0.29 |
| 10.23 MHz, −0.46 | 7 | 0.53 | 0.79 | 0.39 |
| 10.23 MHz, +1.01 | 3 | 0.33 | 0.51 | 0.52 |
| 10.23 MHz, +1.37 | 5 | 0.77 | 0.90 | 0.37 |
| 10.23 MHz, +2.17 | 3 | 0.58 | 0.93 | 0.58 |
| 33.17735 MHz, the comb | 14 | 1.31 | 1.19 | 0.65 |
| Barnard's star, lower band: 10 MHz, −1.23 | 3 | 0.38 | 0.44 | 0.13 |
| 10.23 MHz, −0.37 | 2 | 0.29 | 0.67 | 0.11 |
| 10.23 MHz, +1.49 | 4 | 0.52 | 0.84 | 0.57 |
| 10.23 MHz, +1.90 | 3 | 0.30 | 0.54 | 0.29 |
| **All 14, each counted alike** (root of the mean square) | 80 | **0.69** | **0.93** | **0.39** |

- **Places are off by twice as much as rounding alone explains.** The rest is bends. So 1.5 channels is too close for real copies, and it fails twice: a line that is a little too far off in one scan counts as not heard there, and then its strength does not fit either.
- **0.4 is right as a typical scatter.** It comes out as 0.39 here, and as 0.36 to 0.41 if any one family is left out. A rough estimate of our own agrees: a dish of 100 m hears a transmitter far from where it points through side lobes about as wide as its beam, 0.12° at 1.4 GHz. In a scan of 288 s the
  sky turns by 1.2°, ten of these. The mean of ten random side lobes scatters by about 1/√10, and the ratio of two lines by 0.45. But families differ, from 0.11 to 0.65, so a sharp limit made for 0.4 loses the uneasy ones.

### What the lead loses

We took two lines of one family, one as the tone and one as its copy, with their real places, drifts and changes in strength. Only this was made up, so the cases are SIMULATED: what sends both is fainter when the telescope points elsewhere, so that the tone is heard only at the star. Nothing else was in the band
(`kept.py`, 400 cases or more for each family).

| Rule | Copies seen, of 100, mean over 14 families | Worst family |
|---|---:|---:|
| Places as today, no strengths | 99.9 | 99 |
| **The lead:** 1.5 channels, scatter 0.4 | **78** | **31** |
| This rule, limit 1 in 1,000 | 99.0 | 86 |
| **This rule, limit 1 in 10,000** | **99.9** | **99** |

The review of note 24 found 99% for the lead. Its copies were ideal ones, with errors of 0.4 channels and the same scatter for all.

## The rule

It is asked only about a tone that today's `lookalikes` leaves open with "they could be there by chance", and only if the tone drifts by more than **0.44 nHz**. `Explained` stays `Explained`. Every other `NotRun` stays too.

For each match, as `lookalikes` finds it today:

1. **Place.** How far the line is off in each scan from where it would be as a copy, less the mean of that. Each is known to √(0.69² (1 + r²) + smear + bend), where r says how many times as far as the tone it moves. *Smear* is (r D)² (1/Q² + 1/q²), with the S/N of the tone and of the line. *Bend* is (r b/2)², in
   the scans elsewhere only, where b is how far the tone's own three places are off from a straight line. The first part grows for a broad line, by its breadth over 8.
2. **Drift within each scan.** The same, with 0.93 and twice the smear.
3. **Strength.** As in note 24, for equal strength, square and cube, with a scatter of **0.39**. A scan in which only one of the two is heard gives a limit.
4. All squares are added. **The match counts if a real copy would fit as badly as this, or worse, in at least 1 of 10,000 cases** (chi squared). That is so rare because the errors of real lines are not as regular as chi squared takes them to be.

Then:

- **One match counts, or more:** `NotRun`, as today.
- **None counts:** as today in a band where nothing moves as the tone does. The older conditions stay: a copy must have been findable in three scans, and the tone loud enough for that. Only then `Survived`.

| Number | Where it comes from |
|---|---|
| 0.69 and 0.93 channels, 0.39 (ln) | the 14 families above |
| 1 in 10,000 | the largest power of ten with which no family falls below 90 of 100 |
| D/Q, 1/8 of the breadth | the law of the smear; what the check uses for broad lines today |
| half the bend | on a curve of constant bend the places and drifts elsewhere are off by up to 0.4 of it |
| 0.44 nHz | the most that stars without known planets need, by Li et al. 2023. blc1 lies below it (0.03 nHz), and so do all 14 families. In L band there is hardly anything to gain below it: without this limit the rule let 3 of 274 SIMULATED tones slower than 0.6 Hz/s pass. At 2.7 GHz it costs something, 18 tones of 89. We take the safer side |

`tools/check/copies_by_fit/fit.py` is this rule. It shares no code with the program.

## What it has to show

On the whole bands of **Wolf 359** and **Lalande 21185**, each for itself unless it says otherwise. Bars 1, 2, 4, 5 and 8 are those of note 24, 6 is changed, 3 and 7 are new.

1. **blc1 keeps its lookalikes.** The rule never changes `Explained`. But it must also count the line at 712 MHz as a copy in the cuts of `the-search verify radio-blc1` (`blc1.py`), as if blc1 were fast enough to be asked. By strength alone it does: chance 0.03 with the S/N that the search measures, and 0.8 with
   those of [note 06](06-blc1.md). The one at 856 MHz fits with 0.9, but the search does not find it elsewhere, so it does not count today either.
2. **Planted copies are still noticed.** One SIMULATED copy at a time is planted in the real lists, for each tone that would pass, ten times. It follows the tone as well as the lines of the 14 families follow each other. At least 97 of 100 of these no longer pass, and the 95% limit stays above 95%, with
   whole tones drawn again for the limit. With one and a half times the scatter it is at least 90 of 100 (`hidden.py`).
3. **New families are seen too.** `families.py` looks for families in these two bands, which had no part in the numbers. Of their copies `kept.py` must see at least 95 of 100 on average, and at least 80 in the worst family. If the two bands together have fewer than five families, this cannot be told, and the rule is
   not built.
4. **Nothing is explained away.** No tone may become `Explained` that is not today. The rule is made so, and we count it.
5. **No tone that results-6 calls explained by `lookalikes` becomes `Survived`.** The same.
6. **It is worth it.** Of the fast SIMULATED tones (faster than 0.16 Hz/s, as in note 24) with S/N 70 that are hidden where nobody may send and pass every other check, at least half pass. S/N 45 and 30 are given without a limit.
   *This bar is changed.* Note 24 asked for half of the slow ones too. The rule is not asked about them, because in the known bands it got none of 249 through. Other versions that we tried, and that see 97 of 100 real copies, got through a few at most. So for slow tones we ask for nothing and promise nothing. In exchange every sentence about this check
   that a reader sees, in a report or in the ceiling, must give the share of slow and of fast tones apart. If that cannot be done, the rule is not built.
7. **Real interference does not pass.** A tone that is there each time the telescope points elsewhere and never at the star is no signal from the star. If no match fits one that is fast enough to be asked, in one of the two bands, that is a false lead such as any search might bring, and the rule is not built (`elsewhere.py`, a simple search of our own in the lists). We also
   say how many were fast enough. If there are none, that is the answer too: then there are at most 3 in two bands, with 95% confidence.
8. **The open tones of results-6 come last**, and only if 1 to 7 hold. The rule is not changed after that. If one passes everything, it gets no name in public before somebody else has checked it with `.claude/skills/verify-detection`. And the most that we ever say is that a person should look.

**If one of 1 to 7 fails or cannot be counted,** this note says which, the rule is not built, and the check stays as it is. No number is changed to ask the same two bands again: they are used up then. **If all hold,** the rule goes into the program in a pull request of its own, with tests from `fit.py`.

**How it is counted.** The two searches use the scans of results-5 and the program with `tools/check/copies_by_strength/lists.patch`, which writes out all signals and changes nothing else that matters here. The scripts are those of the commit that adds this plan. The order is 1, 3, 2 and 6 together, 7, 4 and 5. All of them are counted
and written down, even if an earlier one fails.

## What a real signal could do and still be held back

- **Drift by less than 0.44 nHz.** The turning Earth alone gives up to 0.16 Hz/s at 1.4 GHz, a quarter of what is needed. So a transmitter that hardly moves is held back however loud it is. This is the largest gap, and the rule does not close it.
- **Be faint.** With S/N 30 nearly none pass in L band, because a faint tone says little about its strength elsewhere.
- **Drift very fast.** Above 2.4 Hz/s a tone is so smeared that its place is known less well, and more lines fit.
- **Bend.** Then the limits widen, and more lines fit by accident.
- **Lie where others may send.** Then `known-transmitters` holds it back, whatever this rule says.

## What interference it would let through that today's check stops

Today something always fits, so nothing passes. That also stops interference for which nobody ever looked. **This is the dangerous side**, and these would get through:

- **A copy whose partner is in another band,** or too faint, or under a louder line, or never there elsewhere. blc1 is the example: in its own whole band its two loud lookalikes are missing. It is slow, so this rule is not asked about it. A fast one of that kind would pass.
- **A copy that moves in none of the four ways,** such as one from mixing that moves by twice as many hertz.
- **A tone made of two transmitters,** of which the drifting one is steady and the other comes and goes. Note 24 has this too.
- **Families more uneasy than ours, or faster.** The 14 are clocks, a comb and navigation satellites, with a ratio that changes by 0.11 to 0.65. One above 1 would be missed often. And the fastest of them drifts by 0.37 nHz. **So no real family was as fast as the tones that the rule is asked about.** For those we add the
  smear as SIMULATED tones show it. Bar 3 does not close this gap if the new families are slow as well.
- **A tone that bends by more than about ten channels** between the scans. In our test the rule still saw 99 of 100 copies at 10 channels, and 23 of 100 at 30, where today's limits see 45. The search itself follows a tone only if it strays by less than about 8 channels in 11 minutes, so it should not list such a tone.

What is left against all of these is what is left against any transmitter that goes on and off in step with the telescope: `off-source` and `false-alarms-nearby`. The text of the check has to say so.

## What the known bands give

This only shows that the plan can be carried out. It proves nothing, because these bands helped to shape the rule. All tones are SIMULATED, hidden where nobody may send, and pass every other check. In brackets 95% limits.

| | Ross 128 | Barnard's star, lower band | Barnard's star, upper band |
|---|---:|---:|---:|
| **S/N 70, fast** (faster than 0.16 Hz/s): `Survived` | **42 of 81** (40 to 63%) | **57 of 84** (57 to 78%) | **56 of 89** (52 to 73%) |
| **S/N 70, slow** | **0 of 79** (0 to 5%) | **0 of 83** (0 to 4%) | **0 of 87** (0 to 4%) |
| S/N 45, fast; slow | 23 of 38; 0 of 77 | 22 of 43; 0 of 81 | 22 of 51; 0 of 89 |
| S/N 30, fast; slow | 0 of 11; 0 of 79 | 0 of 5; 0 of 80 | 0 of 20; 0 of 86 |
| One copy planted: no longer `Survived` | 644 of 650 (98.3 to 99.7%) | 783 of 790 (98.5 to 99.6%) | 776 of 780 (99.0 to 99.9%) |
| The same, half as much scatter again | 607 of 650 (93%) | 741 of 790 (94%) | 733 of 780 (94%) |
| Real tones only elsewhere: fast enough to be asked | 0 of 6 | 0 of 83 | 0 of 48 |

Today none of these tones pass. By drift, those with S/N 70 pass in this way: up to 0.6 Hz/s 0 of 274, from 0.6 to 1.2 Hz/s 12 of 47, from 1.2 to 2.4 Hz/s 78 of 79, above that 65 of 103.

- **For Ross 128 bar 6 would hold only just.** The two new bands are L band too. So this can fail.
- **Slow interference shows that the rule itself does not let everything through.** Asked about the 137 real tones that are only elsewhere, though they are too slow for it, it finds a match that fits for every one. But they are faint (median S/N 12 to 17), and the 17 that drift by more than 0.16 Hz/s lie within 3 MHz, so they are few cases and not many.
- **It is on no sharp edge.** With all three scatters a fifth smaller or larger, 14 and 13 of 27 fast tones of Ross 128 have no match that fits, against 14. For Barnard's star it is 16 and 13 against 16 of 27, and 26 and 23 against 25 of 30. The lead, with a scatter of 0.3, 0.4 and 0.5, has 25, 21 and 5 of 27 slow tones of
  Ross 128 (`edge.py`, every third tone, without the older conditions and the limit for slow tones).

## Scripts

`tools/check/copies_by_fit`: `families.py` (what real copies are like), `law.py` (rounding and smear), `kept.py` (real copies, this rule and the lead), `fit.py` (the rule), `hidden.py` and `hidden_sum.py` (SIMULATED tones and planted copies), `elsewhere.py` (real interference), `edge.py` (a fifth more or less), `blc1.py`. They
need numpy and scipy, and `rule.py` and `outcome.py` of note 24.
