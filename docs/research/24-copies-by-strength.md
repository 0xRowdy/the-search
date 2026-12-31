# 24: Does a copy have to come and go with its tone?

**A plan, written on 2026-12-30, before the numbers it is about exist.** Nothing of it is in the program. This note says which rule we try, how we choose its one number, and what it has to
show before it is built. The results go below, and what stands above them is not changed afterwards.

## Why

The check `lookalikes` takes `Survived` away from a tone as soon as one signal elsewhere in the band moves as it does, in three of the six scans. In a whole band something always does. Of 1,026 tones listed in
results-5, 600 move enough to be compared, and each of these has at least 10 such matches. So a tone cannot pass there, whatever it is ([pull request 260](https://github.com/0xRowdy/the-search/pull/260)).
Even in a quiet piece of 105 MHz every slow tone has some: about 16 lines last through all six scans and drift as slowly.

## The thought

**A copy comes and goes with what it is a copy of.** A tone that is only at the star is gone when the telescope turns away. A line that stays as loud elsewhere cannot be its source: one transmitter does not stop for one of its lines and
go on in the other. So the strengths should count too, not only the places.

But not to the letter. blc1 is the one copy that everybody knows, and its strength against that of its lookalike at 712 MHz is 0.10, 0.16, 0.07 and 0.18 in the four scans of the star
([note 06](06-blc1.md)). That is a change by 2.5 times, and the noise is 5 to 10%. A rule that allows only noise loses blc1.

## The rule

For each match, as `lookalikes` finds it today:

1. In each scan take x = ln(tone) − p · ln(line), with the S/N of both.
   - The tone was heard, and the line not: the line had less than S/N 8, so x is at least that.
   - The line was heard, and the tone not: the tone had at most the S/N measured on its track plus 2.33, so x is at most that.
   - Neither was heard: the scan says nothing.
2. Each x is known to within s, the scatter from scan to scan, and the noise of both, added in squares.
3. **The match counts if one factor fits all scans:** the smallest sum of squares, over all factors, is within the 99% limit of chi squared, with one degree of freedom less than there are scans that say something.
4. This is tried for p = 1, 2 and 3, because copies made in a receiver can go with a power of the line. One that fits is enough.

Then:

- **At least one match counts:** `Explained` or `NotRun`, decided as today by comparing with 400 other drifts. For those, too, only signals that agree in strength count.
- **None counts:** as today when there are no matches at all. So it is `Survived` only if a copy could have been found in three scans, and the tone is loud enough for that.

`tools/check/copies_by_strength/rule.py` is this rule. A tone that is too faint cannot be told from a steady line, so its matches go on counting and the check stays `NotRun`. That needs no limit of its own.

## Its one number, s

It is chosen on the scans of Ross 128, 1.0 to 1.9 GHz, and then not changed. `choose.py` does it:

- **Lines** with S/N 20 or more in all three scans of one side, the star or elsewhere, that move by 12 channels or more. What they are on the other side does not matter. If they are not found there, that is a limit. So nothing prefers lines that are steady.
- **Families** by place and drift, never by strength: lines close to different multiples of 12.5 MHz that are off by the same share, to 0.3 parts in a million, and move in all three scans as one clock would make them, to one channel. Each line is paired once, with one of its family drawn at random.
- **s** is the smallest scatter, in steps of 0.05, with which the rule (p = 1) keeps 99 of 100 of these pairs. It is never less than 0.5. If there are fewer than 30 pairs, lines that only drift alike are taken too, provided that those by chance are at most a tenth of them.
- Told apart, for the reader: how much the ratio changes from scan to scan on each side, and how much between star and elsewhere. Only the second is what the side lobes of the telescope do. Only that decides whether a steady line can explain a tone that is at the star alone.

## What it has to show

1. **blc1 stays explained by both lookalikes**, at 712 and at 856 MHz.
2. **Copies are still noticed.** SIMULATED copies are planted in the real lists of signals of a whole band, at random places, by any of the four rules of today. They come and go as the tone does, but for the scatter that was measured. Of the tones that would pass without the copy, at least 97 of
   100 do not pass with it, and the 95% limit stays above 95%. With one and a half times the scatter it is at least 90 of 100 (`band.py`).
3. **Nothing is explained away for nothing.** Without a copy `Explained` stays at about 1 in 100, and the 95% limit below 3%, as in [note 09](09-copies-by-chance.md).
4. **No tone that results-5 calls explained by `lookalikes` becomes `Survived`.** There are 17: 6 for Lalande 21185 and 11 for Barnard's star from 1.8 to 2.7 GHz. Some may become `NotRun`. We say how many, and why.
5. **It is worth it.** Of the SIMULATED tones with S/N 70 hidden where nobody may send, in a whole band and without a copy, at least half of all slow ones (up to 0.16 Hz/s) and half of all fast ones pass every check, found or not. The same count is given for S/N 30 and 45, without a limit, because 70 does not stand for all tones. If this
   fails, the rule is not built, and the check goes on saying that in a band this crowded nobody can tell.
6. **It holds for other stars.** 2, 3 and 5 are asked again, with the same s, for Wolf 359 and Lalande 21185.
7. **The open tones of results-5 come last**, after 1 to 6 are settled. The rule is not changed after that, however many of them it lets pass. If one passes everything, it gets no name in public before somebody else has checked it with `.claude/skills/verify-detection`. And the most that we ever say is that a person should look.

If one of 1 to 6 fails, the note says so, and the rule is not built as it is.

## What it cannot see

A tone can be made of two transmitters at once, in the receiver or in some metal near it. If the one that drifts is steady, and the other comes and goes, the tone moves like a steady line and is as fickle as another. Then no line has both. The rule lets such a tone pass, as today's check would in an
empty band. What is left against it is what is left against any transmitter that goes on and off in step with the telescope: `off-source` and `false-alarms-nearby`. The text of the check itself has to say that, and not only this note.

## What we knew when we wrote this

- **Measured before, on a quiet piece of the scans of Ross 128** (1369.6 to 1475.1 MHz, 36 of the 308 coarse channels). So this piece helped to shape the rule, and it is part of the band on which s is chosen. With s = 0.5: of the tones with S/N 70 that were found and pass every other check, 80 of 81 slow and 81 of 82 fast ones pass. With S/N 45 it is 46 of 79 and 32 of 35, with S/N 30 8 of
  78 and 9 of 14, with S/N 20 none. One planted copy was noticed for 255 of the 256 tones that would pass without it. In 7 pairs of one clock the ratio changed by 0.18 to 0.28 (ln) from scan to scan, and by 0.22 between star and elsewhere, of which 0.20 comes from three scans on each side.
- **Of the listed tones of results-5** we have seen what the reports say: how many matches each has, and which are explained. We have not asked this rule about any of them.
- **Not seen:** any list of signals of a whole band with strengths. The first such search had not begun.

## How the lists are made

`lists.patch` changes the program of pull request 260 so that it also writes out every signal of every scan with its place, drift and S/N, and the track and the outcomes of each hidden and each listed tone. It changes nothing else but for the number of places where completeness is measured, one and not eight, which saves time.
The scripts share no code with the program. The search is `the-search radio SCANS --json`.

---

**Everything below was written after the plan.** Nothing above this line was changed after [its first commit](https://github.com/0xRowdy/the-search/commit/0346d5d6fdc4509273b964b78b9555bed908f13e), which was on GitHub before the first of these searches began. [The commit with s](https://github.com/0xRowdy/the-search/commit/1dd0613f00bb88b98265603e320d59fe69b0256c)
came before any answer of the rule for a whole band.

## Before the numbers of a whole band

- **One number above is wrong.** On the quiet piece, 74 of the 81 slow tones with S/N 70 pass the check, not 80. The other seven get `NotRun` from older conditions of the check, which the first count left out: three move too little, and for four a copy could not be found in three scans. The rule and the
  bar stay as they are. Bar 5 is counted with the whole check, and "would pass without the copy" in bar 2 too.
- **The scripts say what the program says.** `outcome.py now` is the whole check of today, written again without a look at strengths. It gives the outcome of the program for all 991 SIMULATED tones of the piece, for 148 of 148 and 158 of 158 in the two whole bands of Barnard's star, and for the 11 real tones there that are called explained.
- **`rule.py` is faster and says the same.** It looks for the best factor by halving, not one by one: the same answer for 360,000 drawn matches and for all 891 tones of the piece.
- **On the piece with s = 0.5, and no copy planted,** 8 of 856 tones that move enough are called `Explained` (0.9%, 0.5 to 1.8%). This is not yet bar 3, because the piece helped to shape the rule.

## s = 0.85

Chosen with `choose.py` on the whole band of Ross 128, 1.0 to 1.9 GHz, on 2026-12-30, before the rule was asked about any tone of a whole band.

- 375 lines are loud enough and move enough: 308 chosen at the star and 67 elsewhere. 40 of them have a partner of the same clock. That is more than 30, so only these pairs count.
- With s = 0.30 the rule keeps 39 of the 40 pairs, and so it does up to 0.80. The last one needs 0.85. 99 of 100 means all 40 here, so **s is 0.85**.
- **One pair decides that**, and it may be there by chance: with movements stretched by 0.7 to 1.4, 3 to 13 pairs are found where there can be none. The plan sets no limit for that in families of one clock. We do not take the pair out afterwards.
- The ratio of two lines of one clock changes by 0.27 (ln) from scan to scan on the side where they were chosen, and by 0.46 on the other side. Between star and elsewhere it changes by 0.36, of which 0.31 comes from having only three scans on each side. So the side lobes add about 0.18.
- For bar 2, copies are planted with these: 0.38 from scan to scan (both sides together), and 0.18 between star and elsewhere.

## The answer: it fails at bar 5, and is not built

Counted on 2026-12-30 with s = 0.85. All tones and copies here are SIMULATED and all lists of signals are real, except in bar 1 and 4, where the tones are real too.

| Bar | Asked for | Found | |
|---|---|---|---|
| 1. blc1 | stays explained by both lookalikes | `Explained` by the one at 712 MHz, for every s from 0.4 on. The strengths of [note 06](06-blc1.md) allow the one at 856 MHz too, but the search does not find that line elsewhere, so it does not count today either | holds |
| 2. Copies are noticed | 97 of 100 of the tones that would pass without one | no tone would pass without one | cannot be counted |
| 3. `Explained` with no copy | about 1 in 100, at most 3% | Ross 128: 5 of 863 (0.6%, 0.2 to 1.3%), just as today | holds |
| 4. The explained tones of results-5 | none becomes `Survived` | Barnard's star, 1.8 to 2.7 GHz: 10 of 11 stay explained, and the one at 2188.442 MHz becomes `NotRun`. The 6 of Lalande 21185 were not asked | holds as far as asked |
| **5. It is worth it** | half of the slow and half of the fast tones with S/N 70 pass | **Ross 128: 0 of 79 slow and 0 of 81 fast** of those that pass every other check. With S/N 30 and 45 none either | **fails** |
| 6. Other stars | the same | Barnard's star: 0 of 167 and 0 of 176 in its two bands. Wolf 359 and Lalande 21185 were not asked | fails |

Bar 7, the open tones of results-5, was not asked, and will not be with this rule.

**For slow tones the bar was lost when s was chosen**, before any whole band was asked. A SIMULATED tone with S/N 70 in the longest scan has about 38 in one scan of the star, and at most 4.6 or so elsewhere (medians). With s = 0.85 a line that is equally loud in all six scans fits that: the reviewer took one of S/N 30, and it fits each of the 160
such tones of Ross 128. From s = 0.67 on it fits half of them. That is the very line the rule was made to tell apart. So in the quiet piece, too, s = 0.85 changes nothing. With S/N 70 no slow tone of 81 passes and 76 of 82 fast ones do, with S/N 45 it is 29 of 160, and with S/N 30 5 of 156, all as today.

**It is not the one odd pair.** A smaller s does not help either, because whole bands are crowded. These are the tones of Ross 128 with S/N 70 that no match holds back, if less scatter were allowed. We looked at this after the answer, to understand it:

| Scatter | Slow SIMULATED tones, of 79 | Fast ones, of 81 | Slow, if only p = 1 counts | Fast, if only p = 1 counts | blc1 |
|---:|---:|---:|---:|---:|---|
| 0 (noise only) | 40 | 20 | 79 | 79 | lost |
| 0.2 | 23 | 4 | 77 | 47 | lost |
| 0.3 | 1 | 0 | 48 | 16 | lost |
| 0.4 | 0 | 0 | 17 | 2 | kept |
| 0.5, the least that the plan allows | 0 | 0 | 0 | 0 | kept |
| 0.85 | 0 | 0 | 0 | 0 | kept |

For Barnard's star it is nearly the same. At 0.4, the least that keeps blc1, 13 of 167 pass in the lower band, all of them slow, and 3 of 176 in the upper one, all fast. At 0.5 it is 0 and 2. So in all three bands 16 of 503 pass at 0.4, and no scatter both keeps blc1 and lets half of the tones through.

The plan says that every factor f is tried. `rule.py` tries those from e^-6 to e^6. With all of them fewer tones pass, 13 and not 22 of the slow ones at 0.2, and from 0.4 on nothing changes (counted by the reviewer).

**Why the piece misled us.** We had looked at it with s = 0.5, where the rule does help. It holds 36 of 308 coarse channels, and quiet ones. There a slow tone had about 16 matches, all of them lines that last, and strengths do tell those from a tone that comes and goes. In the whole band a slow tone with S/N 70 matches at 3,516 places (median) and a fast one at 545. With s = 0.5
159 and 240 are left. Most of them are not lines that last: they are found in three or four scans, and among so many some come and go with the tone by accident. The reviewer measured that. They moved the scans against each other by up to 60,000 channels, twice, and counted the places that still match, strengths included, with s = 0.5 (medians):

| SIMULATED tones with S/N 70 | As they are | Moved | Moved again |
|---|---:|---:|---:|
| Ross 128, 10 slow ones | 185 | 291 | 455 |
| Ross 128, 11 fast ones | 372 | 230 | 199 |
| Barnard's star, lower band, 17 slow ones | 73 | 84 | 115 |
| Barnard's star, lower band, 17 fast ones | 51 | 17 | 24 |

So accident gives as many for slow tones, and about half as many for fast ones.

**blc1 leaves less room than we thought.** With the S/N that the search itself measures, its ratio to the line at 712 MHz is 0.09, 0.49, 0.08 and 0.19. With the numbers of note 06 it was 0.10, 0.16, 0.07 and 0.18. So the least scatter that keeps it is 0.4, not 0.2.

## Could one copy stand out instead?

Then a tone could pass if the band follows its drift no better than it follows 400 other drifts, as the check asks today before it says `Explained`, provided that a copy would have been noticed that way. **It would not.** For 80 of the hidden tones of Ross 128 with S/N 70 (39 slow, 41 fast) we planted one SIMULATED copy in the
real lists of the whole band. For 5 of the 80, all of them slow, nothing was compared: they move too little for the check to try other drifts. In none of the other 75 did the band then follow this drift better than nearly all others. Nor did it with a copy of S/N 100 in all six scans, exactly on the track. That is not even close: of the first five to eight other
drifts that were tried (medians), four were already followed as well, and the check allows three of 400 (`stands_out.py`). So this way is closed too.

**The check stays as it is.** In a band this crowded it goes on saying that nobody can tell.

## What was not tried

This note is about one rule, in one form, and about one copy that stands out. It does not say that no fair rule exists. The reviewer found a lead: places must agree more closely than today. It was found after seeing these numbers, on the same three bands, so it proves nothing yet. It stands with its numbers in
[issue 30](https://github.com/0xRowdy/the-search/issues/30), and needs its own plan, its own bar and other stars.

**Added on 2026-12-31.** [Note 26](26-how-well-does-a-copy-fit.md) is such a plan, and it was not counted. One reason concerns this note too: Wolf 359 was observed in the same night as Ross 128, and its last scan starts 389 seconds before the first of Ross 128. So for a number chosen on Ross 128 it was never as independent as bar 6 takes
it to be. It was not asked, so no result here changes.

**The scans** are those of results-5. Their addresses and SHA-256 are in its reports ([docs/results.md](../results.md)).
