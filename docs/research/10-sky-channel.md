# 10. The sky channel: what we reproduced, and where we differ

The sky channel looks for stars that dim, fade or vanish in ways ordinary stars do not. Its known
answer is [Tzanidakis et al. 2025](https://arxiv.org/abs/2508.03964), "the paper" below: 81 dipping stars in
ZTF. All numbers here were measured on 2026-12-27 with this repository's code unless said otherwise, and those about
the brightness of Rubin's stars, its two strips, replaced images and what is missed there on 2026-12-28.
["How to get these numbers again"](#how-to-get-these-numbers-again) says which of them you can repeat.

## What it does

1. **Dips**, the paper's search: how far each night is from the star's usual brightness, in units of its
   own scatter (Eq. 1), peaks above 3 in one band, confirmed in a second band, scored by Eq. 2, kept if
   log score > 3 and skewness > 0.6.
2. **Lasting fades**, ours: the star ends the data fainter than before, in both bands. The dip search
   misses these because a long fade raises the scatter it divides by.
3. **Vanished stars**, ours: there from the start, then measured and missing on every later night, in both
   bands. "From the start" means that the reference image shows it, if there is one, and so do nine in ten
   of the nights before it was last seen. Without that rule a supernova looks like a star that vanished.
   "Missing" means that no night shows light, alone or together with all later ones, that Gaussian noise would show less
   than once in 100 such stars ([below](#a-star-that-is-gone-for-longer)).
   Nights too shallow to show the star do not count either way. This needs forced photometry, which
   measures a place whether or not anything is seen there. ZTF data releases list detections only, so on ZTF
   the answer is "cannot tell".

Every change found goes through 16 checks. Nothing gets past `Unvetted` today, because this channel gives no chance
that a change is noise (below). ZTF's data have no seeing, positions, alignment flags or difference images, so the
checks that need those never run on them. Four checks can only clear a change or not run: "too few points", "gap in
the data" and "moving object" ask whether there are enough nights to rule something out, and "off-centre" whether a
star that moved would look the same.

**The checks count nights, not exposures, and look at each band by itself.** Measurements less than half a day
apart are one night, and rows that measured nothing are left out before anything is counted. A night is faint
if all its exposures together are, not if one of forty is. If a check
explains the change in either band, it explains it. If either band has fewer than three nights that can
answer, the check is "not run". It is never "passed" on the strength of the other band. Only the dust check
looks at the two bands together, since it compares colours. The check for stars that are too bright for the camera looks at
other bands too ([below](#stars-too-bright-for-the-camera)).

No change is given a chance of being noise. Ordinary stars drift for months, so their nights are not
independent, and a chance worked out as if they were is absurdly small. The upside-down control cannot give
one either: with as many control stars as stars searched, it can never show that a false alarm somewhere
is unlikely. It also turns every fault that only takes light away into a brightening, which the search does
not look for. [Note 23](23-chance-of-noise-for-rubin.md) measured both for Rubin.

## All 81 published stars

We ran all 81 on two versions of ZTF's photometry. **Zubercal** is the recalibration the paper names, from
its [public service](http://atua.caltech.edu/ZTF/Zubercal.html). **Release 24** is ZTF's own, from
[SNAD](https://ztf.snad.space/). `the-search verify` uses release 24. It reads our copies of SNAD's answers from
the release [`data-sky-1`](https://github.com/0xRowdy/the-search/releases/tag/data-sky-1), whose notes give the
terms and the credits. With `--live` it asks SNAD itself.
The authors' code is [LINCC-dippers-demo](https://github.com/AndyTza/LINCC-dippers-demo), commit 625682b.

| | Paper | Ours, Zubercal | Authors' code, Zubercal | Ours, release 24 | Authors' code, release 24 |
|---|---|---|---|---|---|
| Stars that pass every cut | 81 | 79 | 80 | 70 | 71 |
| Same number of dips | 81 | 59 | 60 | 57 | 48 |
| Strongest dip within 5 days of the published time | 81 | 60 | 61 | 66 | 65 |
| Mean depth | about 35% | 31% | | 33% | |
| Deeper than 60% | about 6% (5 stars) | 6 stars | | 5 stars | |
| Mean duration | about 100 days | 131 days | | 116 days | |
| Range of durations | 3 to 2000 days | 6 to 728 days | | 4 to 908 days | |

The arXiv version prints 29 of the table's 81 rows. The full table is the journal's machine-readable one, from
a [public copy](https://raw.githubusercontent.com/rpinho/deep-dimmers-ztf-2026/a6b2d4f399b5baf69e44da4ebcac9b4c84d1f503/data/raw/tzanidakis2025_table2_mrt.txt)
with SHA-256 `aca358e5e00d3c2d79e250c89df911cfb48a00c24ff20bbffba1f4666f070a54`. It agrees with all 29 printed rows.

ZTF lists some stars once per field. Both release 24 columns join those lists. With the longest list only,
the authors' code passes 69.

**Our search and the authors' code agree.** On release 24 they count the same number of dips on 48 stars.
There, once both use the same score formula, half of the log scores agree within 0.0001 and the
largest gap is 0.8. On the 27 other
stars that both could score, their code counts more dips than ours every time, because of the "three
detections" rule below.

**Neither gives back the published table exactly.** The figures print a log score for 52 of the stars:

| Middle of (measured - printed), and half are within | Zubercal | Release 24 |
|---|---|---|
| Ours | +0.25, 0.37 | +0.27, 0.32 |
| Authors' code | +0.12, 0.30 | -0.03, 0.11 |

So the printed scores fit ZTF's own releases better than the Zubercal photometry that the paper names.

- **Other photometry.** The paper says it used Zubercal release 16, to March 2023. The public copy is now
  release 20, which ends on 7 November 2023 (MJD 60255). Six published dips are later than March 2023 and
  four are later than release 20, so the table must also use data that the paper does not name.
- **The score.** Eq. 2 divides by a chi-square. The authors' code divides by the sum of squared residuals in
  magnitudes, and only that gives the printed scores. Eq. 2 also divides by ln(N+1)^N where the code uses
  N ln(N+1): the same for one dip, 1.8 times apart for two. We follow the paper there.
- **Confirming in the second band.** The text asks for a deviation of 1 within two days. That lets noise
  through. The code ends with 2, and so do we, anywhere in the dip or two days either side.
- **Three detections in a dip.** The code counts the two ordinary nights next to the dip, so its rule never
  rejects anything. We ask for three faint nights in both bands together.
- **Narrowest dip.** The text says 1.5 days, the code 1.45. One published star needs the lower value.
- **One night.** Like the code, we take two exposures less than 0.9 days apart as one night. That sometimes
  joins two real nights: on the Rubin stars below it costs 14 of 1123.

**The seven stars in `verify`.** Three need a word:

- RA 13.8408 and RA 69.1131: the table lists two dips and we find one. On the first, the authors' code also
  finds one on release 24, with the printed score. On the second it finds two, with the printed score. We
  drop one of them, and our score is 0.59 higher.
- RA 28.6752: the paper disagrees with itself. Its full table says two dips, its figure shades three. We find two.

`verify` asks for the published time within a day, the depth within 0.05 and the log score within 0.6. It also
asks for the number of dips that *this* code found when it was written. That last one is not a known answer.
It only shows when the search changes.

`verify` would not notice a missing cut: none of the 82 stars around these seven passes even without the score
cut or without the skewness cut. The tests check both cuts instead, with stars just inside and just outside and
values from the authors' code.

**The stars we lose.** On Zubercal there are two. RA 84.7738 dims by 7% and has a skewness of 0.56, which the
authors' code also rejects. RA 303.0248 is faint on a single night, and we ask for three faint measurements.
On release 24 there are 11: six have no dip confirmed in the second band (RA 345.3749, 3.1959, 308.8228,
84.7738, 135.8884, 303.0248), three fail the skewness cut (355.6912, 86.4931, 350.7244) and two score just
under 3 (319.353 at 2.47 and 144.7564 at 2.97, which the paper suspects is an eclipsing binary).

Depth and duration are not tabulated per star, only plotted. `the-search verify` compares depth with what
we read off the plots, good to about 0.05. Duration can only be compared as an average.

## What is missed

Dips are added to 82 real, quiet ZTF light curves, 100 per row, and run through the whole chain. "Stays
visible" means the 29 of those stars that ZTF would still list after losing 40% of their light. Each light
curve is used more than once, so these rates are less certain than 100 separate stars would make them.

"Faint nights kept" is all stars again, but without dropping the nights that fall below ZTF's limit. As we
read it, that is what the paper does: it adds the dip to the observed magnitudes. The dips are deepest on a night
with data, as we read the paper ("randomly sampled from the time axis" of the light curve, Section 3.5). "Any day" is all
stars with dips that are deepest on any day between the first and the last measurement, so also in the months in which
ZTF does not see the star. **Only that column says how many real dips are missed**, and it is what a report gives.

| Made-up dip | All stars | Any day | All stars, faint nights kept | Stars that stay visible | Paper |
|---|---|---|---|---|---|
| 40% deep, 50 days | 51% | 38% | 72% | 99% | about 100% |
| 40% deep, 150 days | 50% | 49% | 79% | 100% | about 100% |
| 40% deep, 10 days | 42% | 22% | 57% | 91% | 20 to 60% |
| 40% deep, 3 days | 26% | 6% | 30% | 63% | |
| 20% deep, 50 days | 36% | 31% | 38% | 94% | |
| 10% deep, 50 days | 13% | 10% | 12% | 57% | |
| 80% deep, 150 days | 41% | 44% | 99% | 73% | |
| 40% deep, 50 days, falls fast and recovers slowly | 48% | 30% | 67% | 98% | |
| 80% deep, 10 days, falls fast and recovers slowly | 26% | 17% | 55% | 62% | |

**We get the paper's 100% only on stars bright enough to stay visible.** On all 82 stars half of the dips of 40%
over 50 days are missed, for two reasons:

- ZTF stops listing a faint star when it dims below the limit, so the deepest nights are lost. Keeping those
  nights brings 51% up to 72%. This is also why very deep dips are found *less* often than moderate ones.
- The rest are lost on faint stars, whose own scatter hides the dip. The skewness cut, which the paper's test
  does not apply, is not the reason: without it not one more dip of 40% is found. We do not know how bright
  the paper's test stars were.

Lopsided dips cost little when wide. When 80% deep and 10 days wide, about a third of those found are lost.

**Two things nobody would hear about.**

- **A star that goes dark at once and comes back.** All made-up dips above are smooth, and none is deeper than
  80%. The dip search uses magnitudes, and a night without light has none. Its score also falls when a dip is not
  bell-shaped. We made up a steady star with forced photometry every four days for 640 days and errors of 2%. A
  spell of 30 days without 80% or 100% of its light is not reported, and neither is one of 90 days without 60%,
  80% or 100%. Only a star that stays away to the end of the data counts as vanished.
- **A third band.** Fades and stars that vanish are looked for only in the two bands with most nights. A star that is
  gone in those and steady in a third is still reported as gone, and nothing in the report says so. On Rubin's data dips
  are looked for in every two bands with ten nights, but the report does not say what the other bands show.

## Rubin

`the-search sky` searches recent public alerts in Rubin's deep drilling fields, another part of them each night.
`the-search sky RA DEC ARCSEC [MOST]` searches around one place instead.

[A workflow](../../.github/workflows/search.yml) runs it every day and keeps the report. It opens an issue only for a
star that reaches `FollowUp`. Today none can, because this channel gives no chance that a change is noise, without which
nothing gets beyond `Unvetted`.

### Where it looks

**Only the deep fields have enough nights so far.** The paper asks for 50 nights in each of two bands. That would
search nothing, so we ask for ten, which is our choice. On 2026-12-27 ALeRCE listed about 26,000 stars with an alert
in the last 30 days and at least 20 measurements, and about 4300 of them had ten nights in two bands. Both numbers
are 13 times what we counted in every thirteenth object of the whole sky:

| Field | Centre (RA, Dec) | Stars in the sample | With ten nights in two bands |
|---|---|---|---|
| Euclid Deep Field South, a and b | 58.90, -49.32 and 63.60, -47.60 | 764 | 216 |
| COSMOS | 150.11, +2.23 | 1163 | 92 |
| ELAIS-S1 | 9.45, -44.03 | 58 | 20 |
| ECDFS | 52.98, -28.12 | 27 | 1 |
| XMM-LSS | 35.58, -4.82 | 1 | 0 |

No star of the sample was outside these fields. The centres are those of [Rubin's
scheduler](https://github.com/lsst/rubin_scheduler/blob/main/rubin_scheduler/utils/ddf_locations.py), and [its
survey strategy](https://survey-strategy.lsst.io/baseline/ddf.html) describes the fields. Many exposures are not
many nights: a typical star in COSMOS had 321 exposures on 5 nights.

### Which stars it takes

**ALeRCE says which stars there are, and Fink sends their light curves.** Fink's list cannot be asked for stars or
for a number of nights. ALeRCE's tables can, in one question, but its light curves come without the catalogue
lookups that the checks need.

- **Only certain stars:** an object within 1 arcsec of one in Gaia DR3 whose parallax or proper motion is more than
  5 times its error. That limit is ours. It leaves out most galaxies, every star too faint for Gaia (about magnitude
  21), and stars that move more than about 0.1 arcsec a year, because Gaia's places are ten years old.
- **Not only stars that got fainter.** ALeRCE could be asked for those: 16% of the alerts on such stars (1741 of
  10,660 in a sample) are fainter than the reference image. But the control and the completeness would then be
  measured on stars that were picked for dimming.

**Sixteen nights for everything.** The sky is cut into strips of 0.3 degrees of declination, and every sixteenth is
searched on the same night. The date alone says which, so nothing has to be remembered. If a night is skipped, its
strips wait for 16 nights. We expect 180 to 400 stars a night. `the-search sky --strip 10` searches the tenth of the
sixteen on any night, to look again at what an earlier search found, or to look at all of them, one after the other.

If a strip has more than 400, it is cut into two halves that take turns, or four quarters, and so on. A quarter's
turn is always a turn of the half it is in, so no star is passed over when the number of parts changes in between. An
alert counts as recent for 35 days, which is longer than the 32 for both halves. With four quarters a star that sent a
single alert can leave the list before its turn comes. The report says how many stars wait and for how many turns.

**Strips, and not a random share,** because the camera check needs five neighbours within 10 arcminutes. In the
first strip 85% of the stars had them. A random sixteenth would leave them less than one on average.

### How we treat the brokers

On 2026-12-27 we found no published limit at either. Fink asks not to "abuse" repeated questions
([tips](https://doc.lsst.fink-broker.org/services/api/tips/)) and says that looping over "10,000+ sources" can
"impact other users" ([cone search](https://doc.lsst.fink-broker.org/services/api/conesearch/)). ALeRCE recommends
[its table service](https://science.alerce.online/services/accessing-data-tap/) for "bulk selection".

One run asks one question at a time and waits 3 seconds before the next. It asks for at most 400 stars, 25 at a time,
follows no redirect, and sends at most 50 requests. A night takes about 25, for 56 MB in four minutes. A question that
fails, or that is answered with something else, is asked once more after the same pause, and that counts too. After
three pages of stars in a row that failed twice, and after 30 minutes, nothing more is asked, so that the workflow can
write the report before it is stopped at 45. Each question says that a program is asking, and not whose.

Answers are kept for the day, so a second run on the same machine asks nobody. The workflow starts on an empty machine
each time, so running it twice asks everything twice.

If a broker fails, the report names the stars that were not searched and says why, and the program ends with an
error, so the workflow turns red. It does the same when no star at all could be searched. Without ALeRCE's list there
is no report.

### How bright a star is

An alert or a forced measurement gives the star itself on the image of the exposure (`scienceFlux`) and its change on
the difference image (`psfFlux`). Until 2026-12-28 we searched the first. Now we search

> the light of the star in the reference image + the change on the difference image.

The rule was written down [before it was tried on the
dips](https://github.com/0xRowdy/the-search/issues/93#issuecomment-8146481865).

**Because the survey does not always measure at the star.** Forced photometry is measured where Rubin thought at the
time that the object is ([its
schema](https://github.com/lsst/sdm_schemas/blob/main/python/lsst/sdm/schemas/apdb.yaml), `DiaForcedSource`: "at the
position of the DiaObject"), and that place moves. Beside the star there is less light. But the reference image is as
faint at the same place, so the difference does not have this fault. The table has 159,000 forced measurements of the
285 stars of strip 10, and shows for the star the light that the reference image loses, so that no real change is in
it. Both are shares of the light of the star:

| Off by | Measurements | The star looks fainter by, middle | 95% less than | The difference image changes by, middle |
|---|---|---|---|---|
| 0.1 to 0.2" | 23,044 | 1% | 6% | +1.2% |
| 0.2 to 0.3" | 6826 | 6% | 15% | +1.1% |
| 0.3 to 0.4" | 2230 | 11% | 20% | +0.9% |
| 0.5 to 0.6" | 2424 | 27% | 43% | -1.3% |
| 0.6 to 0.8" | 5203 | 41% | 62% | -1.0% |
| 0.8 to 1.0" | 1634 | 59% | 77% | +0.8% |
| 1.0" and more | 737 | 79% | 94% | +0.3% |

- **The light in the reference image** is one number for each band and each reference image: the middle of
  `scienceFlux` minus `psfFlux` over the forced measurements within 0.2 arcsec of where Rubin has the star now, at
  least three of them. 0.2 arcsec is one pixel.
- **The place still costs a little.** A dimming is measured beside the star too, and looks shallower there: by 12% of
  itself 0.3 arcsec off in seeing of 1 arcsec. We leave out measurements more than 0.48 arcsec off, where images of
  0.68 arcsec would hide half of it. That is the sharpest of the median seeings that [Rubin
  expects](https://arxiv.org/abs/0805.2366) (Table 2). Nothing is corrected for the rest. The made-up signals lose the
  same share, so completeness has it in it.
- **An exposure that only sent an alert is left out.** There is one only if something changed, so these nights say
  nothing about how the star usually is. Forced photometry is there either way: 70% of its changes are below the 5
  errors that an alert takes.
- **A band has no brightness** if it has no difference image or fewer than three measurements on the star. The report
  says how many there are. A star without two bands of ten nights is not searched, and does not count as quiet.

**Seeing.** An alert says how blurred its exposure is: `ixxPSF` and `iyyPSF` are the second moments of the image of a
star, in arcsec². For a Gaussian the full width at half maximum is 2.355 times the root of their mean, here 0.84 to
1.47 arcsec for nine in ten. Forced photometry does not say it. So an exposure gets the middle over all alerts of that
exposure, of whatever star in the search: 98% of the forced measurements get one that way, and the alerts of one
exposure differ by 2.5%. An earlier version of this page said that the data do not have the seeing. They do, and we
had not asked for it.

The check takes the nights outside the change whose seeing is within 10% of that on its faint nights. If the star lost
at least half as much on those, seeing explains the change. With fewer than three such nights on either side it is not
run. That is most of the time: in [the review](https://github.com/0xRowdy/the-search/pull/107) it did not run for two in
three made-up signals, and explained none of 442.

### Which bands it takes

**A dip can show in any two bands with ten nights,** and the pair in which it scores highest counts. Until 2026-12-28
the search took only the two bands with most nights. A dip that lasts days can fall between the nights of one of those
and still be there in two others. In the two strips below this makes the number of tests six times as large, 25,298 and
23,265 and not 4076 and 3898: a test is one night of the first band of a pair, and 340 of the 415 stars searched have
more than one pair. The dips found are the same two, but more tests also mean [more false
dips](#how-many-false-dips-to-expect). Of made-up dips of 40% over 50 days it finds 34 and 40% more
([below](#what-is-missed-on-rubin)).

Fades and vanished stars are still looked for in the two bands with most nights.

### What two strips hold

On 2026-12-27 and 28 the search took strips 10 and 11 of 16. ALeRCE listed 285 and 275 certain stars there with ten
nights in two bands. We ran the old rule and the new one, in every two bands, on the same answers of Fink:

| | Strip 10, old | Strip 10, new | Strip 11, old | Strip 11, new |
|---|---|---|---|---|
| Stars searched | 267 | 214 | 247 | 201 |
| Nights, counted by band | 20,270 | 16,792 | 18,881 | 16,232 |
| Dips that pass the cuts | 18 | 0 | 18 | 2 |
| of those not `Rejected` | 0 | 0 | 1 | 1 |
| Fades and vanished stars | 0 | 0 | 0 | 0 |
| Dips and fades upside down | 0 | 0 | 0 | 0 |
| Dips within a night | | 0 | | 0 |
| False dips to expect, from shuffled nights | | 0.31 | | 0.74 |

**Dips within a night is a control that can catch a bad exposure.** It takes the first exposure of each night, which is
the one that the search looks at, against the middle of the others of that night in the same band. Nothing slower than
hours can show there. 85 and 76 of the stars have ten such nights in two bands. To see that it can fail we took half of
the light off the first exposure on three nights in a row, in a third of the stars: 16 dips pass in either strip. On
five nights it is 11 in either. The search itself then reports 34 to 40 dips and rejects only 3 to 11 of them, so this
control is the one to look at first. **It misses** nights that are bad as a whole, the third of the nights that have a
single exposure (32 and 34%, says the review), and measuring beside the star, because the place hardly moves within a
night. The review took half of the light off all exposures of three nights: 1 and 0 dips pass in the control, and the
search reports 38 and 39. This control takes the place of the search in the light of the reference image, which can find
nothing now that this light is one number.

#### How many false dips to expect

**Often none in one strip, and some in every round of 16.** We gave every night of a star the date of another one, 400
times. A night keeps all it measured, in all bands. So a change that lasts falls apart, and what passes is scatter and
bad nights that fall together:

| False dips in one search of a strip | Strip 10 | Strip 11 |
|---|---|---|
| Every two bands | 0.31 | 0.74 |
| of those not `Rejected` | 0.17 | 0.32 |
| The review, every two bands | 0.29 | 0.58 |
| of those not `Rejected` | 0.14 | 0.21 |
| The review, the two bands with most nights | 0.11 | 0.26 |

- **For strip 11 we left out the two stars in which a dip was found.** Both have eclipses, which come and go in a night
  and pass however the nights are ordered. With them it is 1.72 and 0.83. The review left out two known binaries.
- **By our numbers a round of 16 strips gives about 8 false dips, 4 of them `Unvetted`.** By the review's it is 4 to 7,
  and 2 or 3. So an `Unvetted` dip alone is no news.
- **A few restless stars make most of them:** in strip 11 five of 199 stars give nine in ten. A higher limit for the
  score would not help much. The review tried 3.5 in place of 3.0, and only a quarter of them went.
- **Every report says how many to expect,** since 2026-12-28, from 50 rounds. That takes two seconds.

#### All 16 strips

On 2026-12-28 the search went through all 16 strips, with the alerts up to MJD 61402. The reports are in the release
[results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3). "Listed" are the certain stars with at least ten
nights in two bands, by ALeRCE's count. "By chance" is what the nights in another order give:

| Strip | Listed | Searched | Dips | not `Rejected` | Dips by chance | not `Rejected` |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 315 | 265 | 2 | 1 | 0.68 | 0.02 |
| 2 | 231 | 187 | 0 | 0 | 0.66 | 0.30 |
| 3 | 210 | 168 | 1 | 0 | 0.48 | 0.04 |
| 4 | 265 | 198 | 0 | 0 | 0.66 | 0.54 |
| 5 | 258 | 192 | 1 | 1 | 0.52 | 0.46 |
| 6 | 224 | 166 | 2 | 2 | 0.62 | 0.50 |
| 7 | 201 | 154 | 2 | 0 | 0.58 | 0.22 |
| 8 | 231 | 177 | 2 | 2 | 1.50 | 1.46 |
| 9 | 225 | 174 | 1 | 1 | 0.40 | 0.12 |
| 10 | 286 | 215 | 0 | 0 | 0.32 | 0.18 |
| 11 | 275 | 201 | 2 | 1 | 1.88 | 0.98 |
| 12 | 323 | 254 | 2 | 1 | 1.02 | 0.54 |
| 13 | 329 | 257 | 2 | 1 | 0.68 | 0.44 |
| 14 | 277 | 230 | 1 | 1 | 1.50 | 1.08 |
| 15 | 239 | 194 | 0 | 0 | 0.14 | 0.14 |
| 16 | 289 | 246 | 0 | 0 | 0.30 | 0.14 |
| **all** | 4,178 | 3,278 | 18 | 11 | 11.9 | 7.2 |

There were no fades and no vanished stars. Upside down 2 dips and 2 fades pass, and 1 dip within a night. The 11 open
dips were looked at one by one ([note 16](16-rubin-dips-by-hand.md)).

Made-up dips found again and not explained away, in percent of 1,600 each, for even and for lopsided ones:

| Width | 10% deep | 20% | 40% | 80% |
|---|---:|---:|---:|---:|
| 3 days | 4, 3 | 7, 6 | 9, 7 | 11, 8 |
| 10 days | 8, 9 | 17, 17 | 23, 21 | 25, 22 |
| 50 days | 9, 11 | 24, 25 | 38, 33 | 47, 36 |
| 150 days | 9, 8 | 21, 25 | 31, 39 | 35, 45 |

Of stars that lose light for good 150 days before the end, 21% were found if they lose 10%, 52% at 20% and 67% at 40%. Of
stars that are gone for the last 60 days it is 23%.

#### What became of the 36 dips

**35 of the 36 dips are gone, and one stays. 34 of them were faults of the measurement, and two were not.** On their
faint nights the 34 were measured beside the star. For 32 the difference images had shown no such loss in the old
report. The 33rd, LSST 170019716881973333, is steady within 2% in both bands now, and the 34th is the open star below.
26 of the 36 stars can still be searched and ten cannot, so for those ten "gone" means that nobody looked again.

**One of the two is in no catalogue that we asked, and we had said that it was a fault.** LSST 313893021760356431 (RA
150.97955, Dec +3.07979, Gaia DR3 3836415490599735296, magnitude 19.6) gets fainter by a quarter in five bands together,
within hours, on nights when it is measured at its place. The old report called it `Rejected` for two reasons: the
difference images showed too little of the dip in one band, and it was measured beside its place. Both went by the
middle of all nights between the dates of the dip, and on most of those the star is not faint.

- **It repeats every 0.96977 days.** That was checked by hand, twice and apart, in [ZTF's release 24 from
  SNAD](https://db.ztf.snad.space/api/v3/data/dr24/circle/full/json?ra=150.97955&dec=3.07979&radius_arcsec=2): 1140
  measurements over seven years. The review of this work tried 88,000 periods, and we tried 393,270 from 3 hours to 3.3
  days. In both that period comes first and half of it second.
- **What it looks like.** Folded on that period, Rubin's data show the star up to 0.39 magnitudes fainter for about an
  hour and a half of each turn, on ten nights. Half a turn later it is about 0.06 fainter, on three of the four nights
  that have that part. ZTF shows the first, 0.2 to 0.3 deep, and is too noisy for the second. A star that another one
  passes in front of does that.
- **Where we looked for it:** within 5 arcsec there is nothing in SIMBAD, VSX, Gaia DR3's variables, the periodic
  variables of [ZTF](https://arxiv.org/abs/2005.08662) and of [Catalina](https://arxiv.org/abs/1405.4290), or the
  variables of [ASAS-SN](https://arxiv.org/abs/1809.07329) and [ATLAS](https://arxiv.org/abs/1804.02132), all asked at
  the VizieR and SIMBAD mirrors of the CfA on 2026-12-28. The last three did not answer at first and did later. Each of
  the six tables at VizieR does return a star of its own when asked the same way. ASAS-SN and ATLAS hardly reach a star
  this faint, so their silence says little. The review found no entry in the Transient Name Server and no ZTF alert at
  ALeRCE. For the review the servers of CDS did not answer. Somebody may still have listed it where we did not look.

The report has it as `Unvetted`: the check for eclipses needs eleven separate times in the 300 days of these data, and
the search saw three.

**The other is a known eclipsing binary, and the new search does not find it.** LSST 313963359332466708 has a period of
6.6 days in VSX, and the old report rejected it for that too. Its eclipse is there. On MJD 61095, within two hours, the
difference images show it going into one at the end of i, and well inside in three other bands:

| Band | Exposures | Change | Errors, each exposure |
|---|---|---|---|
| i, MJD 61095.023 to 61095.050 | 13 | +7 to -9% | 10 to 38 |
| g, 61095.053 to 61095.065 | 12 | -14 to -24% | 27 to 50 |
| z, 61095.067 to 61095.080 | 13 | -26 to -31% | 110 to 131 |
| r, 61095.083 to 61095.094 | 12 | -28 to -33% | 108 to 131 |

The two bands with most nights are i and g, and i was measured just before the eclipse. So with those two alone it could
not be found. In every two bands it is not found either: that is one night, so any two bands have at most two faint
nights together, and we ask for three. One more exposure, in i on MJD 61101, shows 12% less. The old dip had enough
faint nights because on some the star was also measured beside its place. So **an eclipse that Rubin saw on a single
night is lost, however clear it is.** That is the price of asking for three nights, which keeps out bad exposures.

**The other dip is a known eclipsing binary, and its own eclipses are enough to find it.** LSST 313761042215206924 has a
period of 0.300 days in VSX and is 0.29 magnitudes deep there. On MJD 61107.031 it is 35% fainter in i than usual, and 8
minutes later 36% fainter in g. On five nights from MJD 61090 to 61098 the exposures show it going into or out of an
eclipse step by step. With i and r, and with i and z, that dip passes with a log score of 3.54.

The report names another one, because it scores 5.10 with g and i: a single exposure in g that shows 84% less light, on
MJD 61349.089. The next one, 1.2 minutes later, shows no loss at all, so that exposure is bad. Without it the star is
found all the same. The check for variable stars rejects it, as it should, and nothing else does.

**One measurement in 250 shows half of the star or more gone, and most of those are faults that we still let in.** That
is 1144 of 282,542, in both strips. In 882 of them the star had lost less than a fifth in the other exposures of the
same night in the same band. 614 show nine tenths or more gone, and Rubin sent an alert for none of these, though the
change is far above 5 errors. That alone does not make them faults, because the 37 exposures of the eclipse above sent
none either. We do not know why; Fink's answer carries no flag for it. The old brightness has the same fault. A night
with ten exposures hardly notices, and one with a single exposure looks faint. The check "too few points" keeps such a
dip from being more than `Unvetted`. Since then [most of them are left out](#exposures-that-failed).

**The star that was open was a fault of the measurement.** LSST 170028510466803872 was `Unvetted` in strip 11. On MJD
61091 it was measured beside its place. In i the star had 31,000 to 45,000 nJy there, the reference image 30,000 to
45,000, and the difference image a change of -2 to +4%. In z there is no difference image, so nothing could tell. That
leaves it without two bands of ten nights, and it is not searched now.

**A fifth of the stars can no longer be searched,** 53 of 267 and 46 of 247. 100 stars dropped out and one came in.
For 35 the nights beside the star are the only reason, for 30 the nights that only had an alert, for 10 the missing
difference image, and for 25 too few measurements on the star or several of these. A script in Python that applies the
rule to the same answers, written apart from this code, gets the same number of stars and of nights in both strips.

**Known eclipsing binaries look the same or better.** 15 of the 560 stars are eclipsing binaries in VSX, and eight
have enough measurements to fold on the published period, in 21 bands together. In 18 of those bands the depth is the
same within 0.04 magnitudes, and in three it is 0.06, 0.10 and 0.20 smaller now (of 0.36, 0.27 and 1.40). The scatter
around the folded curve is 0.025 magnitudes in the middle for both, and smaller now in 14 of the 21. So the new
brightness does not flatten stars that really vary, but for one of the eight it may.

### When Rubin replaces its reference images

Rubin plans to use a reference image "exclusively until it can be updated in the next Data Release"
([RTN-011](https://rtn-011.lsst.io/RTN-011.pdf), section 4.1). If that happens during a fade, the new image shows the
faint star and the difference image shows nothing ([issue 29](https://github.com/0xRowdy/the-search/issues/29)).

Since December 2026 an alert has the date of the newest exposure in its reference image (`templateMjdMax`). Each
reference image gets its own light on the star, and the change is added to that one. So a fade goes on being a fade.
How we tell the images apart:

- **By the light of the star in it.** A star that has faded and stays that way changes no more once the new image
  shows it, so it sends no alert that would tell. But forced photometry goes on, and shows the reference image at the
  star with less light. A step of 20% that is also 5 times the noise, with three nights on either side, is another
  image. In 2191 bands with enough nights on the star no step is that large: 17% at most, but for stars in u that are
  as faint as the noise. We set the 20% after seeing those steps and before we tried it on made-up signals.
- **By the dates, for smaller steps.** Exposures between the last alert with one image and the first with the next are
  left out, because nobody knows which one they were compared with. Alerts from before the dates count as compared
  with the first dated image: the light of the reference image on the star is the same before and after the first
  dated alert, within 3% for nine in ten stars.

In 14 of the 646 bands whose alerts tell, 22 alerts are older than the end of that image, so an earlier one was in use
then. No forced measurement is that old, so **on real data none of this has been tested.**

For what slips through there is a check, "another reference image". It asks how much more light the reference image
shows on the faint nights of the change than on the others. If that is at least half of what the star lost, it explains
the change. Two things have to be ruled out first, or else the check is not run:

- **Noise.** The extra light has to be three times what that light scatters by on other nights.
- **The place.** Beside the star the same image shows less. Rubin has moved the place of some stars by 0.3 arcsec, and
  on the nights before that their reference image shows 10 to 15% less light. So the check allows for what the distance
  can hide, on the faint nights and on the others.

The light that we added cannot stand for the other nights. It is the middle over all exposures, so it may be that of the
new image. Two trials in strips 10 and 11:

- **Nothing changes but the image.** We made it 12, 16 or 19% brighter for the last 20 or 60 days, with no alert that
  tells. Of 1749 changes that came up the check explains 1446, is not run for 303 and clears none.
- **The image stays.** Of 6984 changes in made-up dips and fades of 10 to 40% it explains none.

We hid one signal in each of 267 stars of strip 10, in the brokers' own rows, a sixth of the stars at a time. Then we
replaced the image halfway through the signal by one that shows the star as it is on that day, and dropped the alerts
that would not have been sent. This is how many came back and were not rejected ("dates alone" is an earlier version of
the rule, which searched two bands):

| Made-up signal, of 267 stars | Same image, old | Same image, new | New image, old | New image, dates alone | New image, new |
|---|---|---|---|---|---|
| Lasting fade of 40%, 150 days | 99 | 111 | 94 | 14 | 122 |
| Lasting fade of 20%, 150 days | 65 | 87 | 61 | 14 | 41 |
| Dip, 40% deep, 50 days | 48 | 76 | 48 | 15 | 72 |
| Dip, 40% deep, 150 days | 39 | 56 | 37 | 11 | 51 |

**So a fade of 20% or less is found less often than before if the image is replaced while it lasts,** because its step
is too small to be told from noise. Going by the dates alone lost most of the others too. Dips of 20% over 50 days
suffer too: 51 come back with the same image and 28 with the new one. The check "another reference image" explains some
of those, because the image did change.

### Stars too bright for the camera

In a sharp image the light of a star falls on fewer pixels, and when those are full the rest of it is lost. That looks like a dip.
The check "saturation" used to read only the flag that an alert carries. In the dips of the 16 strips that such exposures make, none
of them sent an alert, and of 3,391 alerts of stars this bright 9 have the flag ([issue
126](https://github.com/0xRowdy/the-search/issues/126)). So for Rubin the check now does this:

- **A set flag explains the change,** as before. A clear one no longer passes it.
- **It asks whether the star could fill a pixel** on each faint night, from how bright it usually is and how sharp the images were.
  We know the sharpness of 94 to 98% of the measurements, from what the alerts of all stars say about the same exposure. The limit is
  the formula of Rubin's own simulator (`SaturationStacker` in
  [rubin_sim](https://github.com/lsst/rubin_sim/blob/173a90b0d8917076b1dcc4f16d39aaa4fa8b66ef/rubin_sim/maf/stackers/general_stackers.py)),
  with zero points and dark sky from [SMTN-002](https://smtn-002.lsst.io/), exposures of [30 seconds and 38 in
  u](https://survey-strategy.lsst.io/baseline/changes.html) (plan v5.0), and 102,000 electrons in a full pixel. That was measured on
  the sky for one of the two kinds of chip ([arXiv:2606.31806](https://arxiv.org/abs/2606.31806), Table 2). The other kind has 117,000
  to 129,000, and the simulator itself takes 150,000, which makes the limit 0.4 magnitudes brighter. We take the lowest, because the
  limit only says where a pixel can be full. For images of 0.7 arcsec it is magnitude 15.1, 16.8, 16.7, 16.5, 16.1 and 15.2 in u to y,
  and 0.8 brighter for 1.0 arcsec. A star up to 0.4 magnitudes fainter than that is not said to be too faint for it either, because
  more exposures lose light there too (first table below).
- **Being bright explains nothing by itself,** since bright stars have real dips too. The check explains a dip only if all of this holds:
  - On every faint night the star could fill a pixel.
  - On two or more of them another band, at most 15 minutes away, in which the star was too faint for that, lost less than a quarter as
    much and shows no clear loss of its own. "Clear" is what the search asks of a faint night: three times the error and the scatter.
  - Three or more nights are faint in this band, and without those two or more fewer than three are left. With only two faint nights in
    the band the check is not run, because the search asks for three over both bands and the check for three in one. This is
    so for LSST 170032912155541564, which is still open: it is faint on two nights in i and on one in z. More faint nights alone would
    not change that, because on one of the two in i the images were not surely sharp enough for it to fill a pixel
    ([issue 126](https://github.com/0xRowdy/the-search/issues/126)).
  - On no faint night did another band lose at least half as much.
  - No other band shows a clear loss, of a quarter as much or more, on any night of the change, unless the star could fill a pixel in it
    that night. The camera is no reason for such a loss. A star just below the limit counts here, and so does an image of unknown
    sharpness.
- **It passes** if on three faint nights the star was too faint to fill a pixel, or another band lost at least half as much. Otherwise it
  is not run. The report says why, and names the bands in which the star was faint too. Where the check explains a dip, the report says
  that a real one in that colour alone would look the same.

Dust between the stars does not look like this. By [Schlafly & Finkbeiner 2011](https://arxiv.org/abs/1012.4804), Table 6, the usual
kind (R_V = 3.1) dims a star in any band by at least 26% as many magnitudes as in any other. For the smallest grains in that table (R_V
= 2.1) it is 21%, for y against u.

**The limit was not fitted to our dips.** We tried it on 4,160 stars without one. The share of exposures that lose more than 10%, by how
much fainter the star is than the limit, in magnitudes:

| | -0.4 to -0.2 | -0.2 to 0 | 0 to 0.2 | 0.2 to 0.4 | 0.4 to 1 | 1 and more | Stars that come within 0.4 | The same stars at 0.8 and more |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| u | none | none | none | none | 3% of 31 | 5% | 0 | |
| g | 64% of 39 | 40% | 25% | 20% | 10% | 1.5% | 34 | 16% |
| r | 64% | 39% | 12% | 5% | 5% | 1.2% | 80 | 3% |
| i | 69% | 32% | 9% | 3% | 2% | 1.1% | 129 | 2% |
| z | 72% | 36% | 12% | 3% | 2.5% | 1.3% | 128 | 2% |
| y | 10% of 20 | 13% of 24 | 40% of 43 | 19% of 58 | 12% | 4% | 9 | 16% |

**So the limit is shown to hold in r, i and z, and not in u, g and y.** In g the same stars lose light nearly as often in blurred images,
so below the limit it is mostly the stars. In y there are nine of them, and in u none. A report says so where the check meets one of
these three bands.

**What it changes.** Of the 18 dips in the 16 strips it explains one, LSST 313985345528004656, which was open. The other ten stay open.
In the known variable LSST 170028514128429096 the light in r was lost on nights on which the star could fill a pixel, but the star was
clearly faint in g too, where it could not. So the check is not run for it. With the nights shuffled 7.10 open dips come up and not 7.16.
Completeness is the same for every made-up signal.

**How often it explains a dip that is real.** We hid dips of 20 to 80%, 10 and 50 days wide, and eclipses of 40 and 60% every 0.25 to 4
days in stars without a dip. Each line of this table stands for 9,000 of them. The 44 bright stars could fill a pixel on three nights or
more in a band with enough nights to be searched. The light of all 3,180 stars was multiplied until they were as bright as that. Some
signals are 10 or 100 times as deep in y as in u, and some the other way round. All 16 strips are taken together here. So the sharpness
of more exposures is known than in a search of one strip, and the check runs more often:

| | Found | Explained by this check | without the flags of alerts | and by no other check | If brightness alone were enough |
|---|---:|---:|---:|---:|---:|
| 44 bright stars, as deep in every band | 3,746 | 10 | 0 | 0 | 52 |
| 10 times deeper in the blue | 2,687 | 3 | 0 | 0 | 62 |
| 100 times deeper in the blue | 1,884 | 0 | 0 | 0 | 72 |
| 10 times deeper in the red | 1,521 | 14 | 11 | 0 | 55 |
| 100 times deeper in the red | 549 | 21 | 21 | 21 | 35 |
| 3,180 stars made bright, as deep in every band | 4,335 | 0 | 0 | 0 | 2,261 |
| 10 times deeper in the blue | 2,436 | 1 | 1 | 0 | 859 |
| 100 times deeper in the blue | 901 | 0 | 0 | 0 | 152 |
| 10 times deeper in the red | 2,326 | 33 | 33 | 20 | 1,215 |
| 100 times deeper in the red | 872 | 37 | 37 | 22 | 481 |

- **It explains real dips that are almost only in the red.** At 10 times deeper in y than in u it is 1 in 70 of those made bright, and at
  100 times 1 in 24. More than half of them are explained by nothing else, so the search loses them. In the stars that are really bright
  it is 1 in 26 at 100 times, all by this check alone. Such a dip is an eclipse in which the star that goes behind has nearly all the
  light in one band and little in the other, such as a cool star behind a much hotter one. A loss in the other band that is too small to
  be sure of looks like none.
- A white dwarf behind a red dwarf is deeper in the blue. That goes wrong only if the loss in the red is too small to be sure of.
- It would also be wrong about one that is over within minutes.
- 5 or 60 minutes instead of 15 give the same answer for all 18 dips.

### Exposures that failed

In 0.5% of Rubin's measurements over half of the star is gone. 84% of those lie within 10 pixels of the edge of a chip or on one of four
dead amplifiers ([note 16](16-rubin-dips-by-hand.md)). Rubin sends no alert there, but its forced photometry measures there as
anywhere else and does not say so. The search takes the first exposure of each night, so three of these make a dip ([issue
128](https://github.com/0xRowdy/the-search/issues/128)).

**A measurement is left out if another one contradicts it:** over half of the light is gone, and at most 15 minutes before or after, in any
band, the star lost less than a quarter as much. Both losses have to be certain: a tenth of the loss is more than the error. Dust between
the stars does not do that: where it takes half of the light in one band, it takes at least 26% as much in any other, even with the
smallest grains in Table 6 of [Schlafly & Finkbeiner 2011](https://arxiv.org/abs/1012.4804) (R_V = 2.1, y against u). This comes before
everything else, so the checks and the controls do not see these measurements either.

**Three or more such losses in a row in one band stay in, and the report names the star.** A failed exposure is nearly always alone: of 8,087
rows of deep losses in one band, each at most 15 minutes after the one before, 7,888 are single ones, 182 are two and 17 are longer.
Nine of the 17 would have been cut. They are in six stars, each worth a closer look by hand:

| Star | Band and MJD | Lost | What it may be |
|---|---|---:|---|
| LSST 313756673090519086 | g 61090.064, r 61091.154 | 99 to 101%, 85 to 87% | dark for 13 minutes every 3.284 hours, most likely a white dwarf that goes behind a red dwarf ([the review of this rule](https://github.com/0xRowdy/the-search/pull/135#issuecomment-8159405384) found and folded it) |
| LSST 313677516795543648 | g 61096.072 | 71 to 86% | goes dark within three minutes, and three minutes after the last of the six it has its usual light in z; no period known |
| LSST 170028497739186335 | g 61096.069 | 64 to 68% | no period known |
| LSST 313831458605105176 | g 61095.062, 61098.043, i 61096.034 | 50 to 58% | an eclipsing binary in VSX |
| LSST 170028512648364075 | r 61179.982 | 60 to 70% | type RS in VSX, a close pair whose spots change its light, and magnitude 15.7 in r, in sharp images: maybe too bright for the camera |
| LSST 170028488501755932 | i 61096.032 | 50 to 62% | magnitude 15.8 in i, and up and down from one minute to the next: maybe too bright for the camera |

The search itself finds none of the first three, with this rule or without it: they are dark for too few nights. So the report naming them
is all that there is.

**What it leaves out.** Of 8,333 measurements in the 16 strips that surely lost over half, 7,925 are left out (95%). Not all of them
failed. In 148 exposures drawn by lot we know where on the chip each star was: 242 of the 252 at an edge or on a dead amplifier are left
out, and 44 of the 49 elsewhere.

| The 16 strips, both with the check above | Before | After |
|---|---:|---:|
| Stars searched | 3,278 | 3,276 |
| Dips | 18 | 16 |
| Dips that no check explains | 10 | 8 |
| The same with the nights shuffled | 11.94 and 7.10 | 10.68 and 6.32 |
| Made-up dips of 40% that come back, of 12,800 | 3,226 | 3,256 |
| Made-up fades of 40% that come back, of 1,600 | 1,070 | 1,087 |

- **Two open dips are gone:** LSST 170028488501755932 ("99% of the light over 12 days") and LSST 313985345560510491. Note 16 found by hand
  that both hang on such exposures. No other dip changes status.
- **One more dip passes in "dips within a night".** LSST 313875415246569500 is a star that really changes within hours: 24% fainter in g on
  MJD 61389.230 and back 75 minutes later, step by step in r, i and z between. Its failed exposures had hidden that.

**What it costs:**

- **Short eclipses that were measured only once or twice in a row in a band.** They look like failures. Of 41 measurements in the eclipses of
  the first four stars above 12 are still left out (the same review), and one measurement is enough to contradict two that agree with
  each other. Copies of the first star, hidden in 500 others, lose 12% of their deep measurements, and 18 of 489 lose all of them without
  being named ([the second review](https://github.com/0xRowdy/the-search/pull/135#issuecomment-8161864467); our own copies lose 11%).
- **A change that is over half in one colour and hardly there in another,** also if it lasts for days: a made-up dip of 10 days that takes 90%
  in g and 12% in z loses 9% of its deepest measurements (the second review; 6 to 11% in ours, by where the dip lies). Before the rows of
  three stayed in it lost 71%, and even then the search found it as often (the first review).
- **The usual light is the middle of all exposures, not of all nights.** In 80% of the bands half of the exposures or more are from three
  nights or fewer (the first review). A dip on those nights becomes the usual light of that band, which then contradicts the others. The
  middle of the nights gives the same 16 dips, so we left it at that.
- **What still gets through:** failures with no other exposure within 15 minutes, such as the one of LSST 170028488501755932 on a dead
  amplifier, those that take less than half of the light, and nights that are bad as a whole. The place on the chip would show most of the
  first. Fink gives it for alerts only.

### Mistakes that the first nights showed

We found the first two ourselves. [The review of the first nightly
search](https://github.com/0xRowdy/the-search/pull/25#issuecomment-8120072790) found the others.

- **We took the shape of the leftovers for the shape of the star.** An alert's `extendedness` is measured on the
  difference image ([Rubin's
  schema](https://github.com/lsst/sdm_schemas/blob/main/python/lsst/sdm/schemas/apdb.yaml), `DiaSource`). It was
  above 0.5 for 80% of the 285 certain stars, and for only 23% of 22 objects with colours unlike a star's. So the
  check for galaxies "explained" any change in four out of five real stars. It no longer uses that value. An earlier
  version of this page called 11 objects galaxies for that reason alone, and that was wrong.
- **We ignored where forced photometry was measured.** Fink sends the place. First only the checks read it, and since
  2026-12-28 the search does.
- **We took the usual brightness of a star from all its alerts.** `templateFlux` is the reference image at the place of
  the alert. Over all alerts of a star that is too faint by more than 10% in 27% of the bands, and by 40% in the worst 5%.
  So stars seemed brighter now than in the reference image, and eight passed as fades upside down. Now it is read from
  measurements within 0.2 arcsec of the star, and none passes. The dips that were found did not depend on it.
- **We let an alert's brightness replace a better one of the same exposure.** An alert now gives only its warnings if
  forced photometry has the same exposure.
- **The control could not fail for dips.** All 16 changes were dips and all eight that passed upside down were fades. This
  page added them up as if the second number said something about the first.
- **The made-up dips were placed only on nights with data.** That made the shares below up to three times too high.
- **A difference image with nothing in it counted as "no change".** In four of the 267 stars that rejected every made-up
  dimming in one band ([the recheck](https://github.com/0xRowdy/the-search/pull/25#issuecomment-8120887241) found it). It
  touched none of the 18 changes.
- **We searched the light of the star itself, and not its change.** Beside the star both images are faint, and that
  looked like a dip. A check on the difference image found out most of them, but the scatter that this adds also hid
  real dips: see [what is missed](#what-is-missed-on-rubin).
- **We said that Rubin's data do not have the seeing.** Its alerts do, for the exposure they are in.
- **We counted nights that only had an alert.** The alert was sent because something changed, so they made a star look
  less steady than it is.
- **We said that 35 of the 36 dips have a cause in the measurement.** It is 34: two of these stars really get fainter
  ([above](#what-two-strips-hold)). The check on the difference image went by one of the two bands, and by all dates of
  the dip, on most of which the star is not faint. Every check on the light that was lost now goes by the faint nights.
- **We counted vanished stars that a real search would skip.** A star that is gone for the last 60 days often has fewer
  than ten nights left, and is then not searched. Our made-up ones were searched all the same, so both published reports
  give 64% for them. With the rule of that time it is 18 and 14%. [The review of the new
  brightness](https://github.com/0xRowdy/the-search/pull/107) found this, the noise in the check for another reference
  image, and that a missing alert proves nothing about an exposure.
- **We said that we saw no replaced reference image.** In 14 of the 646 bands whose alerts tell, some alerts are older
  than the end of today's image. They had been compared with an earlier one.
- **"Off-centre" explained a change of any size.** A distance of 0.21 arcsec, which costs 12% at most, "explained" a loss of
  43%. And an earlier version of this page said that 0.5 to 1.4 arcsec costs a third to half of the light. It is a quarter
  to nine tenths.

Before the review the report had 16 changes, 12 `Rejected` and four `Unvetted`. The four were `Unvetted` only because
the checks could not see what the difference images show.

### What is missed on Rubin

Made-up signals were hidden in the light curves in which nothing was found and that no catalogue calls a galaxy: 237
of them with the old rule and 206 with the new one in strip 10, and 227 and 197 in strip 11. There were 1000 of each
kind. A made-up dip is deepest on any day between the first and the last measurement of its light curve, whether the
star was measured on that day or not. It counts as found if it passes the cuts and no check explains it away. Where
the star was measured beside its place, the signal is as much shallower as the star is fainter there. A star that the
signal leaves with too few nights to be searched counts as missed.

| Made-up signal | Strip 10, old | Strip 10, new | Strip 11, old | Strip 11, new |
|---|---|---|---|---|
| Dip, 40% deep, 3 days | 3.6% | 7.7% | 3.9% | 7.6% |
| Dip, 40% deep, 10 days | 11% | 22% | 11% | 24% |
| Dip, 10% deep, 50 days | 0.9% | 8.5% | 1.1% | 9.8% |
| Dip, 20% deep, 50 days | 8.3% | 23% | 6.5% | 24% |
| Dip, 40% deep, 50 days | 18% | 35% | 18% | 39% |
| Dip, 80% deep, 50 days | 27% | 44% | 28% | 49% |
| Dip, 40% deep, 150 days | 17% | 28% | 17% | 33% |
| Dip, 40% deep, 50 days, falls fast and recovers slowly | 17% | 33% | 16% | 33% |
| Lasting fade of 10% | 8.1% | 21% | 4.3% | 26% |
| Lasting fade of 20% | 35% | 50% | 31% | 54% |
| Lasting fade of 40% | 50% | 65% | 47% | 68% |
| Star gone for 60 days | 18% | 28% | 14% | 30% |

With answers of Fink from some hours later all of these are the same within 1 in 100, for the review too. One try on
each light curve leaves about 7 in 100 to either side of a middling number, and the reports give that range. All 36
kinds of the report are found more often now, in both strips.

**These columns are not about the same stars,** because the new rule leaves out the fifth that is measured worst. On the
191 and 186 light curves in which both hide signals the gain is as large. Here the two steps are apart, first the new
brightness and then every two bands:

| On the same stars | Strip 10, old | brightness | all bands | Strip 11, old | brightness | all bands |
|---|---|---|---|---|---|---|
| Dip, 20% deep, 50 days | 9.0% | 13% | 23% | 8.6% | 16% | 25% |
| Dip, 40% deep, 50 days | 20% | 26% | 35% | 23% | 31% | 41% |
| Lasting fade of 20% | 40% | 48% | 52% | 37% | 49% | 55% |
| Star gone for 60 days | 22% | 28% | 29% | 18% | 28% | 29% |

The review measured the first step with signals of its own, one in each of the 215 stars of strip 10 that both can
search: 24% and then 30% of dips of 40% over 50 days. Leaving out the other stars costs little. In the 46 and 40 light
curves that only the old rule searches it found 1.7 and 1.8% of those dips.

**Most dips are still missed.** Finding nothing in a strip rules out little, and only for stars that Gaia sees and
that sent an alert. Searched stars times the share found, for dips of 40% over 50 days, is 49 before and 74 now in strip
10, and 43 and 79 in strip 11.

**The checks explain away some of the made-up signals too.** On 2026-12-27, with the old rule, 31 of 100 dips of 40%
over 50 days came back without any check and 18 with them. "Bad subtraction" alone cost 5. It asks for alerts that
look like a bright spot next to a dark one, and 43% of the alerts of these stars do. Now that the brightness comes
from the difference image, that check asks about the right image.

#### A star that is gone for longer

Until [issue 151](https://github.com/0xRowdy/the-search/issues/151) one night with 3 errors of light was enough to say that a star is
still there. Gaussian noise does that once in 741 nights, so a star was reported less often the longer it was gone. Now the limit follows from
how many nights there are, from 3.0 errors for two nights in each band to 4.3 for 300. Every night has to stay below it, alone and
together with all later nights of its band. So a star that only became faint does not count as gone after enough nights, nor one that comes
back faintly for long enough. After 60 dark nights and two with 2 errors of light about 67 of 100 still count as gone, because noise shows
that much light too, and after five such nights 6. One that was back so faintly for 17 nights in the middle of 300, and is dark again,
counts as gone in about 6 of 10 cases. SIMULATED, reported as gone in percent of 1000 steady stars, **with Gaussian noise**:

| Nights after, in each of two bands | 2 | 10 | 60 | 150 | 300 |
|---|---:|---:|---:|---:|---:|
| No light left, before | 99.3 | 97.3 | 84.3 | 65.7 | 44.2 |
| No light left, now | 99.2 | 99.4 | 99.7 | 99.2 | 99.5 |
| 1 error of light left each night, before | 90.5 | 62.5 | 4.8 | 0.2 | 0 |
| 1 error of light left each night, now | 83.7 | 30.3 | 0 | 0 | 0 |
| 2 errors of light left each night, before | 48.5 | 3.3 | 0 | 0 | 0 |
| 2 errors of light left each night, now | 28.4 | 0 | 0 | 0 | 0 |
| As in the first line, and then 17 nights with 2 errors of light, before | 0.6 | 0.4 | 0.6 | 0.2 | 0.2 |
| As in the first line, and then 17 nights with 2 errors of light, now | 0 | 0 | 0 | 0 | 0 |

**Rubin's nights stray further than that, and nobody knows yet what it costs in long light curves**
([issue 160](https://github.com/0xRowdy/the-search/issues/160)). In 257 bands in which the star is fainter than 3 errors in one exposure,
1.4% of 4,280 nights are 3 errors above the middle night of their band and 0.9% as far below. For a Gaussian it is 0.13%.

**That was measured in u, which this search hardly uses.** 256 of the 257 bands are u and one is g. Stars that vanish are looked for in
the two bands with most nights, and u is one of them for 22 of the 3,276 stars searched. So these numbers say little about the other bands,
in either direction. With nights drawn from these bands a star that is gone is reported this often:

| Nights gone, in each of two bands | 5 | 10 |
|---|---:|---:|
| Nights of one band, before | 89% | 83% |
| Nights of one band, now | 90% | 86% |
| Nights of any band, before | 88% | 77% |
| Nights of any band, now | 90% | 83% |

No band has more than 20 nights, so this cannot say more. Given Gaussian nights in the same bands it returns 89 to 98% for the old rule at
60 nights, in 12 draws, where 85% is right.

**In the 16 strips it changes almost nothing yet,** because the light curves are short. On the same answers of the brokers no star is
reported as gone, before or now, and every detection, control and other completeness is the same. Of 1,600 stars gone for 60 days 384
come back and not 381. We hid one in each of the 3,180 light curves without a change to see what loses the others: 2,165 had fewer than
ten nights left from before, 38 were measured on fewer than two nights after, and the checks explain 303 of the 969 that are found.
The other 8 are missed nearly all for noise, and before it was 18. **All of these are for Gaussian noise:** a made-up star that is gone keeps
nothing of the real night, so what Rubin's own noise costs is not in our completeness.

**We have no control for stars that vanish.** None of the 3,276 real stars has two nights without light in both bands, and one has a
single such night. So whatever the rule about light is, it finds none among them, also with the nights in another order or with time
running backwards. That none was found speaks for the data and not for the rule. The rule has only been tried on simulated stars. A
control that can fail is a task in issue 160.

**A star that keeps a trace of its light can be found by nothing.** Of made-up fades that take 99% for the last 150 days the search now
reports 15 of 1,202 as gone, and 44 before. In 312 of them it finds no change at all, and in 297 before. A fade needs nights on which
the star still shows 3 errors.

### Things to know about these data

- **Most measurements carry no flags.** Only alerts say whether an exposure was misaligned, crossed by a satellite
  or too bright. The rest is forced photometry. A check on flags counts only the nights that have them and is not
  run on fewer than three. For stars too bright for the camera we do not rely on the flag
  ([above](#stars-too-bright-for-the-camera)).
- **Fink's lookups can fail, and only SIMBAD says so.** `Fail` means that the lookup did not work and `nan` that it
  worked and found nothing. A column with no value at all is left out of the answer. For the other catalogues, "not
  listed" and "not asked" look the same ([Fink's code](https://github.com/astrolabsoftware/fink-science),
  `rubin/xmatch/processor.py`), so they can explain a change and never clear it.
- **The list of supernovae has never met real data.** Fink can name an object in the Transient Name Server, and that
  would explain a change. We have not seen an alert with such a name, so only made-up rows test it.
- **Fink's HyperLEDA column is not used.** It names the nearest galaxy within 60 arcsec, and one galaxy came back
  for a dozen different objects.
- **The Legacy Surveys can only say "not a star".** A low chance of being a star explains a change. A high one says
  nothing, because known galaxies get it too.
- **A broken answer is an error, not a quiet sky.** If an answer holds no stars or no brightness, it is asked for
  once more, and then counts as a failure.
- **The brokers do not hold the same nights.** For most stars they differ by a few. Counting each band by itself,
  six of the 285 stars had at least 35 fewer nights at Fink than at ALeRCE. We do not know why.
- **Only things that changed are in it.** Rubin sends alerts only for differences from the reference image, so these
  are not typical stars.
- `scienceFlux` is the star itself, `psfFlux` the difference image, and the first minus the second the reference image,
  all at the same place. In an alert that is the place of the change. Where an alert is within 0.05 arcsec of the forced
  measurement, its `templateFlux` agrees with that to 0.7% for nine in ten.
- **The two are not quite on one scale.** `psfFlux` is corrected for the light outside the aperture and `scienceFlux` is
  not, says the schema. In the 11,569 alerts of these stars with a change of more than 20 errors, `scienceFlux` minus
  `templateFlux` is 1.3% larger than `psfFlux` in the middle, and within -2 and +4% for nine in ten. So a change comes
  out about 1% of itself too small, which changes nothing here.
- **Where Rubin has no difference image, the change is 0 and not missing.** That holds for 61 of the 1392 bands of these
  stars: more than 3 in 10 of the changes there are smaller than a tenth of the error, and most are exactly 0. In the
  other bands 3 of 100 are that small, never more than 2 in 10, and none is 0. Such a band is not searched.
- **Alerts of these objects never name an asteroid.** `ssObjectId` is empty when an alert belongs to an object, so the
  check for moving objects uses only whether the star was seen at its place before.
- **The warnings are about the whole patch of sky that changed**, and not only its centre. Rubin also has a streak and a
  saturation flag for the centre alone. We use the wider ones, which can reject too much but not too little.

## Choices that are ours, not published

- **Fades:** five nights, and 5 times the largest of: the scatter, how much the star wanders anyway, and ZTF's 2%
  calibration. 5 is also how many errors Rubin asks of a change before it sends an alert. **The first night gives no reason for
  5 rather than 4.** It was 5, then 3, and at 3 one star of our first Rubin search, LSST 171141218426159198, was reported and nothing
  explained it. So we went back to 5 after seeing what it removes. The reason we gave was the control: eight changes passed
  upside down at 5 and 19 at 3. But a wrong usual brightness made most of those. With the right one it is none at 5, none at
  4 and two at 3, and no fade is found at any of the three. We keep 5 because it was there before this night was searched,
  is Rubin's own limit, and costs little:

  | Of 100 made-up signals in the same light curves | At 5 | At 4 | At 3 |
  |---|---|---|---|
  | Rubin: lasting fade of 10% | 6 | 11 | 20 |
  | Rubin: lasting fade of 20% | 38 | 39 | 43 |
  | Rubin: lasting fade of 40% | 55 | 58 | 58 |

  ZTF gives no reason either way: 0 of 82 stars at 5 and at 3, and 0 upside down.
- **Vanished:** two nights seen and two missing in each band, half the usual brightness in the reference
  image, and one night in ten allowed to fail before that. After that Gaussian noise may cost 1 star in 100
  (`evidence.NOISE_P`).
- **Checks:** at least three nights in each band before a check says anything, and 60 days that count as a gap. A
  night too shallow to show the star at half its brightness does not end a gap. For the colour of dust, each of
  the three nights in one band needs its own night in the other, at most a day away. The camera check asks
  whether neighbours lost half as much, and is not run if the star itself lost less than 3.7%: half of that can be
  ZTF's calibration alone. To call something a star and not an outburst, it has to be at its usual brightness for
  365 days and on more than half of the nights outside the change.
- **Half:** neighbours, nights as blurred and the reference image are all asked about half of the light that was lost.
  More than that is an explanation, and less is not. A wrong place that can cost half is no explanation, but the check
  for it cannot be run then.
- **False dips to expect:** nights are shuffled whole and in all bands together, because clouds and faults come with the
  night. The review also shuffled each band by itself, and found fewer: 0.15 and 0.35.
- **Rubin:** ten nights, and what counts as a certain star. For the brightness: 0.2 arcsec, three measurements, and
  0.48 arcsec. For the seeing: 10%. All four were set before we saw what they do to the dips.
- **Too bright for the camera:** 15 minutes between two bands, a quarter and half of the loss, two contradicted nights with fewer than
  three left, that a measurement counts if half of the loss would be five of its errors, and the 0.4 magnitudes below the limit. We chose
  the 15 minutes after seeing the exposures of LSST 313985345528004656, which are 3 and 7 minutes apart, and the 0.4 after seeing the
  table of the lost light.
- **Failed exposures:** 15 minutes, over half of the light, less than a quarter of that loss in the other one, a tenth of the loss more
  than the error, and three in a row. The 15 minutes were set after we saw the two dips that these exposures make, and the three in a row
  after the review showed a star that really goes dark. Without the three in a row 93% of the deep losses would be left out with 5 minutes,
  95.5% with 15 and 97% with 60.
- **Another reference image:** a step of 20% in its light, 5 times the noise, with three nights on either side. **The
  20% was set after seeing the data:** the largest step without a new image was 17%. For the check, three times the
  scatter. That was set before it was tried on real stars.
- **Every two bands** with ten nights for dips. We chose that after the review showed what two bands lose, and before we
  saw what it finds.

## How to get these numbers again

| Numbers | Command |
|---|---|
| The seven stars, and "What is missed" but for "faint nights kept" and the dark spells | `the-search verify sky` |
| "Ours, release 24" for all 81 stars, and the 11 we lose | `blood run dippers.main` (in `tools/check/dippers`) |
| Rubin: found, controls and "Found" | `the-search sky`, on the strip of that night and whatever alerts are public by then. It hides 100 signals of a kind, and the table has 1000 |

**The rest cannot be repeated with what is in this repository.** We made them once, outside it:

- *Zubercal* and *authors' code*, in both tables that have them, came from the services and the commit named above,
  with scripts that are not kept here. The printed log scores were read off the paper's figures.
- *Faint nights kept*, *without the skewness cut* and *3 times instead of 5* came from this code with one place
  changed. In `inject` in `sky/report.blood`, the brightness and its error were both scaled, with no noise added
  and no night dropped. The other two are `Search.passes` in `sky/dips.blood` and `MIN_SURE` in `sky/fade.blood`.
  The stars that go dark at once were made up in a test that is not kept.
- *At 4* and *at 3*, and *without any check*, came from this code with `MIN_SURE` in `sky/fade.blood` or the last lines of
  `comes_back` in `sky/report.blood` changed.
- *Old* and *new* on the same answers, on the same stars and in two bands, the Python script, the folded curves, the
  replaced images, the bad exposures that we planted and the 400 rounds of shuffled nights were made once for [issue
  93](https://github.com/0xRowdy/the-search/issues/93), from Fink's answers of 2026-12-28. *Old* has one line more than
  the code of that time: a vanished star that would not be searched counts as missed there too.
- *Stars too bright for the camera*: the same 16 strips, run before and after from the brokers' answers of 2026-12-28. Both
  tables are printed by `blood run --release bright_dips.main -- data/rubin-61402` (`tools/check/bright_dips`), from the folder that the
  16 strips fill. `tools/check/rubin_dips.py bright` counts the lost light by width and brightness, and shares no code with the program.
- *Exposures that failed*: the 16 strips were run before and after from the brokers' answers of 2026-12-28. The counts by length, by star
  and by place on the chip come from `tools/check/rubin_dips.py failed`, which shares no code with the program and leaves out the same
  measurements but for two: 7,925, and the 16 reports add up to 7,923. In those two bands the program reckons with more than one
  reference image, and the script with one. The two tables on stars too bright for the camera still count these exposures: `bright_dips` does not leave them out.
- *A star that is gone for longer*: the 16 strips were run before and after from the brokers' answers of 2026-12-28. The programs that
  made the other numbers are in the [pull request](https://github.com/0xRowdy/the-search/pull/156) and in issue 160.
- Rubin's fields, neighbours, shapes and places were counted from the brokers' answers of that day, with scripts
  that are not kept here. The 22 objects with colours unlike a star's are from our first search, of 100 objects
  around RA 62, Dec -48 (commit b63105b).
