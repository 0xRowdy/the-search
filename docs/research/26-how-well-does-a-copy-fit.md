# 26: How well does a copy fit, in place and strength together?

**Not counted, and not built. Decided on 2026-12-31, after a review of the plan.** Neither Wolf 359 nor Lalande 21185 was asked, and the check `lookalikes` stays as it is. The reasons, in short:

- **The two bands would mostly have answered what other data answer better.** The published list of [Price et al. 2020](https://arxiv.org/abs/1906.07750) has about 1,000 L-band searches of other stars, with thousands of real copies in them. We put the rule on it instead.
- **The one new answer would have been close to a coin toss.** A rule just as good as this one would hold at bar 6 in both bands with a chance of 47 to 54%.
- **Wolf 359 is no independent band.** It was observed minutes before Ross 128, on which the rule was shaped.

The plan stands below as it was reviewed. **Some of its sentences are wrong.** They are named [after it](#later-why-it-was-not-counted), with what the published list says and what a new rule should bring. Whoever tries again starts there.

---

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

---

# Later: why it was not counted

**Written on 2026-12-31, after the review.** Everything above is the plan as it was. All counts here are ours, unless we say that they are the review's.

## The reasons

1. **Wolf 359 was observed in the same night as Ross 128.** The first scan of Ross 128 starts 389 seconds after the last one of Wolf 359, as the names of the files say. In the published list a clock with three lines or more is there again in 39% of the searches that start less than 40 minutes later, and in 1% of those
   more than 100 days later. So the rule would have met interference that had helped to make it. Only Lalande 21185 is a blind test.
2. **Bar 6 is close to a coin toss.** If Wolf 359 is like Ross 128 (42 of 81), and Lalande 21185 like Ross 128 or the lower band of Barnard's star, a rule exactly as good as this holds in both with a chance of 47 to 54%. A failure would have said nothing about the rule, and the bands would have been used up.
3. **Most other bars could hardly fail, or are answered better elsewhere:**
   - **Bars 4 and 5 could not fail.** The rule hands `Explained` through as it is. They test the script and not the rule.
   - **Bar 7 would probably have had no case.** None of the 137 real tones only elsewhere in the known bands was fast enough to be asked.
   - **Bar 2 planted copies of the same 14 families that made the rule**, with the smear that made it. And with half as much scatter again it hangs on the random numbers: the review got 89.8 to 93.8% for Ross 128 in nine runs, and the bar is 90.
   - **Bar 3 asked for new families**, at least five in two bands. The published list has more than 2,000.
4. **There is little to gain.** Of 2,836 SIMULATED tones that the search found in the three known bands, 222 (8%) would pass with the rule. All of them are fast and have S/N 45 or more.

## What was wrong in the plan

**"A fifth more or less changes little."** It changes much. The plan counted every third tone. Besides, a mistake in `edge.py` changed only two of the three scatters, and not that of the strengths, which matters most. Both are mended. These are all fast SIMULATED tones with S/N 70, by the whole rule:

| | As it is | All three a fifth smaller | **All three a fifth larger** | Only the strengths a fifth larger | Limit 1 in 1,000 | Limit 1 in 100,000 |
|---|---:|---:|---:|---:|---:|---:|
| Ross 128 | 42 of 81 | 47 | **34** | 39 | 45 | 38 |
| Barnard's star, lower band | 57 of 84 | 68 | **38** | 46 | 65 | 52 |
| Barnard's star, upper band | 56 of 89 | 65 | **46** | 48 | 63 | 49 |

- **"In 1 of 10,000 cases" is not what the limit does.** It is a limit from experience. The sum takes the errors of place and of drift in one scan as independent, and they are not (r = −0.47, the median of the slow families in the list). Families differ too. How often real copies fall below it is in the next part.
- **The scatters are those of slow lines.** Fast families in the list scatter by 1.04 channels in place and 1.45 in drift, not by 0.69 and 0.93. With these numbers 35, 47 and 49 of the fast tones would pass, and Ross 128 would miss bar 6.
- **"No real family was as fast as the tones that the rule is asked about."** The list has such families, up to 0.72 nHz. But the tones that pass are faster still: of the 99 in the two L bands 87 drift by more than 1.2 Hz/s (0.85 nHz at 1.41 GHz). Of 8,660 fast real lines in the list, 28 are faster than 0.8 nHz. **So for most of
  what passes nobody can say whether the rule would see a real copy.**
- **A scan that gives only a limit counts as a full one** in the degrees of freedom. That is not right, and it makes the rule milder. The review found that it changes no result here.
- **A known line was missing: the one near 1426.62 MHz**, in the protected band ([note 25](25-ordinary-tones-where-nobody-may-send.md)). It is loud, it is there nearly always, and at times it is faster than 0.44 nHz. What the rule does with it is in the next part.
- **Bar 1 can be counted now.** The cuts with blc1 were not at hand when the plan was written. They are kept by us, and their SHA-256 are those that `the-search verify radio-blc1` asks for (`cli/verify_blc1.blood`). Anybody can make them from the original files with `tools/cut_blc1.py`. It was not counted, and it should be the first thing that is.

**What held:** the review repeated all scripts, and its own code gives the same answer for each of the 254 fast tones. The smear, which was changed after a count, describes the errors well without that count too. It is a little too wide above 8 channels in a spectrum, and without it 49, 67 and 64 tones would pass and not 42, 57 and 56.

## The rule on the published list

Price et al. publish every hit of their searches ([doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403)), which [note 22](22-how-often-ordinary-tones-get-this-far.md) has used before. `published.py` puts the rule on 991 searches in L band, of 898 stars on 173 days. **Before anything was looked at, 104 scans were dropped:** all of Wolf 359 and Lalande 21185, whatever was observed within 12 hours
of our scans of them, and the others of ours. This is the most useful part of the review, because it needs no band of ours. The review did it first, and we did it again with a script of our own.

**Are real copies seen?** Slow families are those of the plan, at multiples of 1.5625, 10 and 10.23 MHz. Fast ones are lines of one navigation satellite. Its code repeats each millisecond, so its lines are whole kilohertz apart. That the tone is heard only at the star is SIMULATED, as in `kept.py`.

| Families | Cases | Place, drift, channels | Copies near enough for today's check, of 100 | **Seen by the rule, of 100** | Seen by the lead | Families below 80 | Copies near enough that fall below the limit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slow, steady lines | 2,164 | 0.59, 0.85 | 99.3 | **99.0** | 81 | 19 | 1 of 461 |
| Fast (0.44 to 0.72 nHz), steady lines | 137 | 1.04, 1.45 | 97.6 | **95.7** | 51 | 7 | 1 of 49 |
| Slow, with less steady lines | 2,657 | 0.80, 1.06 | 98.0 | **96.3** | 75 | 130 | 1 of 47 |
| Fast (up to 1.05 nHz), with less steady lines | 255 | 1.29, 1.95 | 91.0 | **82.2** | 37 | 82 | 1 of 11 |

- **Steady lines** keep to 4 channels from scan to scan. The review followed lines with nearly the same limits, so its numbers are of the same kind. **They flatter the rule**, which likes steady lines. The last two rows allow twice as much.
- **Most of what comes in with them are the same lines, and up to about one in six could be chance.** Of 15,710 fast lines followed through five scans, 836 more are there in the sixth with twice the room. By chance it is 130 at each place 2,000 to 5,000 channels away, 73 at 700 to 1,400 and 33 at 9,000 to 12,000. Nearer by nobody can
  tell: within about 575 channels the list keeps only the loudest hit (note 22). Our first control looked just there, 40 to 100 channels away, and so it could not fail. The review found that.
- **For fast lines, plan with the lower row: 82 of 100.** Steady lines are little more than half of the fast ones, 8,660 against 15,338 with twice the room. With three times the room it is 16,706, so twice catches nearly all, and the rule then sees 79 of 100.
- **It may be too low for broad lines**, because the rule gives those more room and the list does not say how broad a line is. The review asked three fast satellite families in our own L bands. Two are about 30 channels broad, and 94 to 100 of 100 copies are seen. The third is thin, and it is 38 to 53.
- **The fast families are few cases:** 137 in 104 searches on 72 days, all of them in the bands of navigation satellites (1164 to 1300 and 1559 to 1610 MHz). With odd spacings instead of a kilohertz the largest groups have 382 to 433 lines in all, and with a kilohertz 4,039. So these families are real. At multiples of three frequencies that nobody uses there are 28 slow families, against 2,164, and even these follow each other like copies.
- **The lead of issue 30** sees even less here than in our own bands.

**Does a line fit each fast tone that is heard only elsewhere?** Such a tone is no signal from the star. The list has 513 of them, in 88 searches. How strong they were at the star it does not say, only that they had less than S/N 10 there.

| If the tone had at most this S/N at the star | No line fits |
|---:|---:|
| 4.5, about what hidden tones have in our search | 23 of 513, in 15 searches |
| 8 | 7, in 7 searches |
| 10 | 4, in 4 searches |

So by itself the rule would let some real interference pass, in up to 15 of 991 searches. All 23 lie from 1544 to 1545 and from 1574 to 1606 MHz, in the bands of satellite phones and navigation satellites, where `known-transmitters` asks about satellites. With `elsewhere.py`, the plan's own search for such tones, there are only 255 in 48 searches, and 4 that no line
fits. It is stricter: any hit near the track at the star will do for it, even one with another drift.

**The line near 1426.62 MHz** is in all six scans of 878 of the 991 searches. In 135 it is faster than 0.44 nHz, but mostly it wanders so much that our search would not follow it. It would in 2. We took it out of the scans elsewhere, as if it had come and gone. By place and drift another line fits both times (chance 1.0 and 0.95). By strength too, none does.
That does not say that it would pass: the other lines did not come and go with it, as they would if one sender were behind them.

**From 1400 to 1427 MHz** the list has no fast tone only at the star and none only elsewhere. With 95% confidence that is at most 3 in 991 searches, or 1.2% for a release with four. But this list hears only loud ones: a tone that drifts by 0.16 to 4 Hz/s and has S/N 200 in our search reaches its limit in 6 of 100 cases (note 25). For our S/N 70 nobody knows.

### Where our numbers and those of the review differ

| | Review | Here | Why |
|---|---:|---:|---|
| Searches | 1,004 | 991 | It dropped the two stars and their sets, we their nights and our other scans too |
| Slow families | 2,277 | 2,164 | It took lines from S/N 10 on, we from 15, as in the plan |
| Slow copies seen | 99.4 of 100 | 99.0 | It allows 4 channels of drift between a tone and its copy, the program and we 3, and it takes fainter lines. On every tenth search ours rise from 97.9 to 99.0 if both are done its way |
| Slow copies near enough that fall below the limit | 1 of about 280 | 1 of 461 | A few families hold most of these, so the number swings: on every tenth search it is 1 of 309 our way, and 1 of 289 with tones and lines as loud as the review's |
| Fast copies that are not seen | 1 of 25 to 30 | 1 of 23 | The same thing: all copies are counted here, and not only those near enough for today's check (1 of 49) |
| Fast tones only elsewhere | 559 in 103 searches | 513 in 88 | It asks for a fast drift in the first scan, we for one over all three |
| Of these no line fits | 6, with at most S/N 8 at the star | 7 | Other tones, see above |

Fast families (137), fast lines (8,638 and 8,660) and the scatters of the fast families agree.

## For whoever comes next

A new rule should bring this:

1. **Slow and fast tones apart**, in the rule, in each bar, and in each sentence about it. Most signals would be slow, and for slow ones we have nothing yet.
2. **Real families from the list, and not only ours.** The 2,164 slow ones are a good base for a rule that helps slow tones. That would be worth more than this rule. Choose on some days and test on others, because a clock is often there again in the next search.
3. **Steady lines and wandering ones**, each with its own number. For fast lines plan with that of all.
4. **Errors as they are.** Place and drift in one scan go together, and the scatter of the strengths decides most. Above 0.8 nHz there are hardly any real lines, so there no rule can be tested on real copies.
5. **A bar that is no coin toss.** Ask only about tones that the rule is for, well below the share that is known, and say beforehand how often a good rule would fail.
6. **Fixed random numbers and 100 planted copies for each tone**, so that the bar does not hang on chance.
7. **The cheap test first.** Bar 1 on the cuts of blc1, then the list, and then one band. Stop at the first failure.

**What is still untouched:** no rule of this kind has been asked about **Lalande 21185**. That is the one blind test in the scans of results-6. **Wolf 359** was not asked either, but it can only be a second look, for a rule that Ross 128 had no part in. The same telescope observed both
stars again on other days in S band ([note 12](12-what-others-found-in-the-same-scans.md)). We have not searched those scans.

**To repeat it:** `ordinary_tones.py read` makes a folder from the published list, then `published.py look FOLDER` and `published.py say FOLDER`. With `2` at the end of both, less steady lines are followed too. `edge.py LISTS.json 0 1` gives the table about a fifth more or less.
