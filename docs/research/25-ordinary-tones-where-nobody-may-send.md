# 25. How often an ordinary tone is heard only at the star where nobody may send

**A plan, written on 2026-12-30, before the list was opened for it.** Nothing of it is in the program. It says what is counted, how, and which number decides. The answer goes below, and what stands above it is not changed afterwards.

## Why

In a whole band no tone can pass the check `lookalikes`, because something always moves as the tone does. We tried two fairer rules and both failed ([note 24](https://github.com/0xRowdy/the-search/pull/262)). So today even a tone with S/N 1000 at 1420 MHz that is there only when the telescope points at the star would not be shown to a
person as worth a look.

[ADR 0006](../adr/0006-a-check-that-needs-a-new-observation.md) allows another answer: a check that did not run may say how many ordinary cases to expect. [Note 22](22-how-often-ordinary-tones-get-this-far.md) counted them in quiet parts of the whole band, and we did not build it, because hardly any of our SIMULATED tones would have
passed. But those tones were spread over the whole band. Of 168 that were hidden where nobody may send, 167 pass every check but `lookalikes` ([pull request 260](https://github.com/0xRowdy/the-search/pull/260)). So the question is only: **how often does an ordinary tone appear there, and only at the star?**

This time nothing is chosen by looking at data. The bands are fixed by treaty, and the two strengths by this text.

## The rule

The list is every hit of [Price et al. 2020](https://arxiv.org/abs/1906.07750) ([doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403), CC BY 4.0), as in note 22.

1. **Bands:** 1400 to 1427 MHz for the L-band receiver and 2690 to 2700 MHz for the S-band one, read from the program's own table (`radio/bands.blood`). Nothing within them is left out for being crowded.
2. **Searches:** six scans in turn, star, elsewhere, star, elsewhere, star, elsewhere, each at most 500 s after the one before. All days count. Left out are our own five sets, searches whose scans are not like ours (16 spectra of 18 s, channels of 2.8 Hz), and searches in which one of the six lists does not reach over the whole band. How many
   that are is said.
3. **A tone** is one by the rule of note 22 as it was mended there: a hit in each of the three scans of the star, on one track that bends no more than the Earth can make it, and none on it in the three scans elsewhere. It moves by more than 2 channels from the first to the third, and is more than 3 channels from the middle of a coarse
   channel. It belongs to the band in which it lies in the first scan.
4. **Strength** is its S/N in the *weakest* of the three scans, as the list gives it. It is counted **from 10 on**, where the list begins, **and from 15 on**. No other strength is tried.
5. **What is counted:** searches with at least one such tone, for each band by itself.
6. **The limit:** if n searches on d days have one, the limit for d is taken from the Poisson distribution, times n / d. For none it is that for 0. There are two bands and two strengths, and we choose the strength after we see the counts. So each limit is one of 98.75%, and all four hold together at 95%. The plain 95% are given too.
7. **The worst half counts.** Note 22 found more such tones when the star was low. So the share is taken from all searches, from the half with the star lower, from that with the star higher, from the earlier and from the later half of the days, and the highest limit of the five counts.
8. **A release** is five searches, four in L band and one in S band, as results-5.

## The bar

**The limit on the number of such searches in one release stays below 0.2**, the share of radio in ADR 0006, and it does so in two ways: for tones as in rule 3, and if a tone gets twice the room at the star and no more elsewhere, because real lines wander.

- If that holds from S/N 10 on, 10 is the strength. If not, but from 15 on, it is 15. If neither, we say plainly that nobody can tell, and look for no third number.
- About twelve searches with a tone in the worse half of L band would already be too many.

## What could make the count worthless

Each is looked at, and the first two can end it:

- **Is the list there at all in these bands?** They may have been left out, or flagged. Our own 30 scans are in the list. So we search them again by *their* rule in these bands. Of the hits with S/N 10.5 or more that we find there, away from the middle of a coarse channel and from anything louder within 575 channels, at least 95 of 100 have to
  be in the list. **If more are missing, or if there are fewer than 20 such hits to ask about, the list gives no upper limit there**, for a list that misses cases gives none.
- **Does it look away more often than it looks at the star?** The same count with the roles swapped, tones heard only elsewhere, should come out alike. If chance does the difference less than once in 100 times, we do not understand the list, and there is no count.
- **Are these scans like ours?** Telescope, receiver, length and channel width of the searches that are counted are listed, and the years. What we search from another telescope, or with longer scans, gets nothing from this.
- **Does one star or one year carry it?** Every search that has such a tone is listed with its day and its star.
- **Is a case a search or a tone?** ADR 0006 counts tones, note 22 searches, and the owner has not decided. Both are given. If the count of tones stays below 0.2 too, the question does not matter here. If it does not, that is said beside the result.

## Is it worth it?

Two more numbers, for SIMULATED tones in our own real scans. They have no bar. They are given so that others can decide:

1. How loud a tone has to be, in our S/N and in flux, so that 95 of 100 have S/N 10, or 15, by their rule in each of the three scans, and how fast it may drift.
2. Tones with S/N 70, 100, 200 and 500 hidden where nobody may send: the share that would pass every other check **and** reach that strength by their rule, found or not.

A tone would only ever get this answer from a measurement by their rule, not from its S/N of ours. And as ADR 0006 has it, it gets none where our own control heard a tone in the same band.

## What we knew when we wrote this

- **The author also wrote note 22**, and has had this list open for it. They know its tables: in the whole of the quiet MHz 95 tones in 10 searches from S/N 15 on, most of them with the star low. They have not looked at the two bands by themselves, and note 22 has no number for them, only that 23 of their 37 MHz are quiet by its rule.
- **Nothing of ours is waiting for the answer.** Of the tones that results-5 lists, two lie in these bands, both in the search of Lalande 21185. One is explained, since it stands still and is heard elsewhere. The other, at 1424.791 MHz, shows only when three scans are added up, and such a tone gets nothing from this count.
- **The script was written and tried before the list was opened**, on a made-up list only: `tools/check/where_nobody_sends.py`.

---

# What came out

Counted once, on 2026-12-30, after the plan above was pushed (commit 6c92b0a). **The bar does not hold, so nobody can tell, and nothing is built.**

**It fails only because of "twice the room".** The strict count, by rule 3 alone, stays below the bar of 0.2: 0.17 in L band, and 0.19 with the search in S band added. The plan asks for both. The strict count alone would not have been an honest pass either, for three reasons [below](#why-the-strict-count-alone-is-no-pass).

What to take home:

- **A tone in a protected band can still be made by us.** Nobody may send there, and still there are lines near 1410.0, 1420.0 and 1426.62 MHz in 78 to 87% of all scans. They are there as often when the telescope points at a star as when it points elsewhere. The one at 1420.0 MHz is not the line of hydrogen, which is at 1420.406 MHz (ITU-R RA.314).
- **How often such a line seems to be only at the star, nobody can say well enough.** So a loud tone in a protected band gets no number for how many ordinary cases to expect.
- **Whoever takes this up again needs a new plan.** It has to settle beforehand how broad a line may be, how much room a tone gets on both sides, and how S band can be tested. It could also bring a list of known lines, and it needs other scans than these.

One sentence of the plan says more than we have measured: "In a whole band no tone can pass the check `lookalikes`". What we know is that none passed of 930 SIMULATED tones in the whole band of Barnard's star, and none of 902 in that of Ross 128.

## The count

L band, 1400 to 1427 MHz, 1,000 searches of 905 stars, from January 2016 to 2018:

| | Tones, searches, days | Limit for a release, four searches | Bar |
|---|---:|---:|---|
| **From S/N 10 on**, only at the star | 15, 15, 15 | 0.17 | below 0.2 |
| The same with twice the room | 56, 52, 45 | **0.37** | above |
| **From S/N 15 on**, only at the star | 1, 1, 1 | 0.05 | below |
| The same with twice the room | 29, 26, 25 | **0.23** | above |

- The worst half is the one with the star low each time. Each limit is one of 98.75%. With plain 95% limits the two with twice the room are 0.34 and 0.21, so that does not save it either.
- With one search in S band added, as rule 8 has it, the four are 0.19, 0.39, 0.07 and 0.25. S band has no limit to add (see below), and the answer is the same.
- The limit for S/N 15 is close to the bar. That is no reason to look for another strength: the plan says that there is none.
- **Searches or tones?** For the two rows at the star each search has one tone, so both counts are the same. With twice the room it is 0.38 and 0.23 if tones are counted.

**S band, 2690 to 2700 MHz, gets no limit.** None of the 478 searches has such a tone, but the plan asks for 20 hits of our own to test the list with, and there are 6. Another 584 searches were left out, because one of their six lists has no hit above 2700 MHz (two of them have an empty list). That does not mean that they were not searched there: hits are rare in this part. The rule
was too strict, and since there is no limit it does not matter.

## How hard the opponent was

The plan gives a tone twice the room in the three scans of the star "and no more elsewhere". So a line that wanders, or a broad one, is counted if it lies a little off its track elsewhere. Our own program would hear it there, because it gives a broad line more room on both sides. Asked by the reviewer, after the count:

| L band, 1,000 searches | From S/N 10: searches, limit | From S/N 15: searches, limit |
|---|---:|---:|
| By the rule | 15, 0.17 | 1, 0.05 |
| Twice the room at the star only, as the plan has it | 52, 0.37 | 26, 0.23 |
| Twice the room on both sides | 12, 0.15 | 3, 0.08 |

So 40 of the 52 searches, and 23 of the 26, are there only because the scans elsewhere got less room. The opponent was a hard one, and the plan's wording made it so. We do not change it now that we know the numbers.

## Why the strict count alone is no pass

- **S band has no limit.** A release is four searches in L band and one in S band. So there is no limit for a release, whatever L band says.
- **The strict room is that of a thin line, and some of these lines are broad.** In our own scans the line near 1426.62 MHz is typically 2 channels broad for Ross 128 and 10 for Barnard's star. Our program then gives it about 12 and 40 channels of room, and rule 3 gives 9. The list does not say how broad a line is. If a search counts as soon as it has a
  tone for any breadth from 1 to 10 channels, with the room of our program on both sides, it is 50 searches from S/N 10 and 28 from S/N 15, with limits of 0.37 and 0.21. The reviewer measured and counted this, after seeing the numbers above. **So it is a reason, and not a new bar.**
- **From S/N 10 it is close.** With a quarter more room at the star the limit is already 0.200. From S/N 15 there is more to spare: 0.07 with a quarter more, and 0.10 with half more.

## Is the list to be trusted there?

- **It is complete.** By their rule our 24 scans in L band have 180 hits with S/N 10.5 or more there. The list has all 180, each with the same S/N to 1%, and no other. In S band it is 6 of 6.
- **It does not prefer the star, but it is uneven.** The same count with the roles swapped, tones heard only elsewhere:

  | L band | Only at the star | Only elsewhere | As uneven by chance | The same if whole days are swapped |
  |---|---:|---:|---:|---:|
  | By the rule, from S/N 10 | 15 searches | 14 | always | always |
  | By the rule, from S/N 15 | 1 | 6 | 13 in 100 | 13 in 100 |
  | Twice the room, from S/N 10 | 52 | 81 | 1.5 in 100 | 2.4 in 100 |
  | Twice the room, from S/N 15 | 26 | 52 | **0.4 in 100** | 1.5 in 100 |

- **So one of the two rows that decide may be no count at all.** The plan says that below 1 in 100 we do not understand the list, and there is no count. The last row is below it if searches are swapped, and above it if days are. We first left this out, and the reviewer found it. What follows:
  - From S/N 15 on we have no count that we can rely on. Without one the bar cannot hold there, because it asks for both rows.
  - From S/N 10 on the row with twice the room stands by that rule, though not by much, and it is far above the bar by itself.
  - So the answer is the same. But the 0.23 is not to be used as a limit on anything.
  - There are more such tones elsewhere than at the star, so this is no sign of anything at the stars. Why it is so uneven, we do not know.
- **The scans are like ours:** Green Bank, 16 spectra of 18 s, 2.8 Hz. 839 of the L band searches are from 2016, 150 from 2017 and 11 from 2018.

## What these tones are

**They are the same few lines again and again.** No star and no year carries the count: the 15 tones from S/N 10 on belong to 14 stars. But they lie in few places:

| Near, MHz | At the star, from S/N 10 | Twice the room, from S/N 15 | Only elsewhere, from S/N 10 | Share of all 6,540 scans in L band with a hit there |
|---|---:|---:|---:|---:|
| 1409.98 to 1410.04 | 4 | 16 | 6 | 78% |
| 1419.98 to 1420.02 | 7 | 0 | 5 | 81% |
| 1426.62 | 0 | 6 | 1 | 87% |
| 1403.94 to 1404.14, four lines 64 kHz apart | 0 | 6 | 1 | 7% |
| 1400.000 | 0 | 0 | 0 | 97% |
| 1400.04 | 1 | 0 | 0 | 74% |
| 1419.00 | 1 | 1 | 0 | 37% |
| 1425.00 | 1 | 0 | 0 | 12% |
| anywhere else | 1 | 0 | 1 | |

For comparison: from 1405.98 to 1406.04 MHz, where none of these lines is, it is 0% of the scans.

So these are lines that Green Bank hears wherever it points. In the 1,000 searches the three most frequent of those with tones are in 77, 81 and 87% of the scans at the star, and in 77, 81 and 87% of those elsewhere. They wander, and now and then the three scans elsewhere miss them. Thirteen of the 15 tones lie within 40 kHz of a multiple of 5 MHz, so we think that they come from the observatory's own equipment. Nobody has shown that.

It is tempting to leave these places out and count again. **We did not, because we would choose the places after seeing the tones.** Another set of scans could test such a list of known lines. It needs a plan of its own.

## Would it have been worth it?

Asked in the plan, and measured although the bar does not hold. 320 SIMULATED tones were hidden from 1400 to 1427 MHz in the three scans of the star, for each of Ross 128, Wolf 359, Lalande 21185 and Barnard's star 80, and measured by their rule. This many have the S/N in all three scans:

| Our S/N | S/N 10, all | S/N 10, up to 0.16 Hz/s | S/N 15, all | S/N 15, up to 0.16 Hz/s |
|---:|---:|---:|---:|---:|
| 70 | 33% | 66% | 0% | 1% |
| 100 | 44% | 87% | 28% | 57% |
| 150 | 50% | 96% | 44% | 88% |
| 200 | 52% | 99% | 49% | 96% |
| 500 | 64% | 99% | 58% | 99% |
| 1000 | 91% | 99% | 73% | 99% |

- **How loud:** to be sure of S/N 10 on their scale in 95 of 100 cases, a tone that drifts by at most 0.16 Hz/s needs S/N 150 of ours, and S/N 200 for their 15. In flux that is 1.1e-24 and 1.4e-24 W/m² (10 Jy, 2.8 Hz, 288 s), and 0.88 of the signal is left in scans of two bits, so there it takes a seventh more.
- **How fast:** up to 0.16 Hz/s, one channel per spectrum. Of 160 tones with a drift of 0.16 to 4 Hz/s only 6% reach S/N 10 at our S/N 200, and 29% at 500.
- These are the shares that reach the strength. That they also pass every other check but `lookalikes` was measured up to S/N 70 only: 167 of 168.

The slow tones are those that `lookalikes` holds back most, so the count would have helped where it is needed. But only a loud tone would have got it.

## How to repeat it

    python3 -I tools/check/ordinary_tones.py read sband2019.tar.gz FOLDER      as note 22 says
    python3 -I tools/check/where_nobody_sends.py ours FOLDER radio/bands.blood
    python3 -I tools/check/where_nobody_sends.py again ours.json radio/bands.blood SCAN.h5... > again.json
    python3 -I tools/check/where_nobody_sends.py lacks again.json
    python3 -I tools/check/where_nobody_sends.py count FOLDER radio/bands.blood
    python3 -I tools/check/where_nobody_sends.py roles FOLDER radio/bands.blood
    python3 -I tools/check/where_nobody_sends.py lines FOLDER radio/bands.blood
    python3 -I tools/check/where_nobody_sends.py loud 1 radio/bands.blood SCAN1.h5 SCAN3.h5 SCAN5.h5 > loud.json
    python3 -I tools/check/where_nobody_sends.py louder loud.json

The addresses of the 30 scans and their SHA-256 are in the reports of results-5.
