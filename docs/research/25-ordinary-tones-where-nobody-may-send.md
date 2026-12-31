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
