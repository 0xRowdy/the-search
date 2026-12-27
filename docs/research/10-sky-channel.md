# 10. The sky channel: what we reproduced, and where we differ

The sky channel looks for stars that dim, fade or vanish in ways ordinary stars do not. Its known
answer is [Tzanidakis et al. 2025](https://arxiv.org/abs/2508.03964), "the paper" below: 81 dipping stars in
ZTF. All numbers here were measured on 2026-12-27 with this repository's code unless said otherwise.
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
   Nights too shallow to show the star do not count either way. This needs forced photometry, which
   measures a place whether or not anything is seen there. ZTF data releases list detections only, so on ZTF
   the answer is "cannot tell".

Every change found goes through 16 checks. Seeing can never be checked on the data we fetch, so today
nothing gets past `Unvetted`. That is on purpose. ZTF data also have no positions, alignment flags or
difference images. Three checks can only clear a change or not run: "too few points", "gap in the data" and
"moving object" ask whether there are enough nights to rule something out.

**The checks count nights, not exposures, and look at each band by itself.** Measurements less than half a day
apart are one night, and rows that measured nothing are left out before anything is counted. A night is faint
if all its exposures together are, not if one of forty is. If a check
explains the change in either band, it explains it. If either band has fewer than three nights that can
answer, the check is "not run". It is never "passed" on the strength of the other band. Only the dust check
looks at the two bands together, since it compares colours.

No change is given a chance of being noise. Ordinary stars drift for months, so their nights are not
independent, and a chance worked out as if they were is absurdly small. The upside-down control cannot give
one either: with as many control stars as stars searched, it can never show that a false alarm somewhere
is unlikely. It also turns every fault that only takes light away into a brightening, which the search does
not look for. Rubin's data allow [a second control](#what-the-first-night-found) that does show those.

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
- **A third band.** Only the two bands with most nights are searched. A star that is gone in those and steady
  in a third is still reported as gone, and nothing in the report says so.

## Rubin

`the-search sky` searches recent public alerts in Rubin's deep drilling fields, another part of them each night.
`the-search sky RA DEC ARCSEC [MOST]` searches around one place instead.

[A workflow](../../.github/workflows/search.yml) runs it every day and keeps the report. It opens an issue only for
a star that reaches `FollowUp`. Today none can, for two reasons: the check for seeing never runs, and this channel
gives no chance that a change is noise, without which nothing gets beyond `Unvetted`.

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
strips wait for 16 nights. We expect 180 to 400 stars a night.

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

### What the first night found

On 2026-12-27 it searched strip 10 of 16. ALeRCE listed 1980 certain stars there, 285 of them with ten nights in two
bands: 142 in the Euclid Deep Field South, 131 in COSMOS and 12 in ELAIS-S1. Fink sent all 285 light curves, and
267 were searched. The others do not have ten nights in two bands at Fink, or not after unusable measurements are
left out.

**18 changes passed the cuts, all of them dips, and none is on the difference images.** Rubin subtracts a reference image
from each exposure. On the nights of the dips the measured brightness was 3 to 92% lower, depending on star and band, and
the difference images show at most 10%. All 18 are `Rejected`, each by the check called "no change on the difference
image", and 13 of them also by the check for off-centre measurements.

All are deepest in February 2026 (MJD 61091 to 61098). Five of them were also faint between 24 December and 18 January.
Only alerts say so, because Rubin's forced photometry of these stars begins in February. On their faint nights all 18 were
measured 0.25 to 1.4 arcsec from where Rubin has them now.

**The same cuts find 21 dips in a picture that cannot change.** That is a control: we take the light of the reference image,
measured at the same places on the same nights, and search it in the same way. Until Rubin replaces that image nothing in
it can dim, so all 21 are faults of the measurement. It cannot show faults that are only in the nightly images, such as a
satellite or bad weather. 17 of the 18 stars found dip there too, so passing the cuts
means little on this data.

**Upside down nothing passes**, neither a dip nor a fade. That control turns every light curve over, so that only
brightenings can pass. It cannot see a fault that only takes light away, and measuring beside the star is one, so it said
nothing about the dips above.

### What measuring beside a star costs

Forced photometry is measured where Rubin thought at the time that the object is, and that place moves. An alert is
measured where the change was brightest, which can be farther off still. The table compares about 162,000 forced measurements
of the 285 stars with the same star's light when measured within 0.2 arcsec of where Rubin has it now. It uses the reference
image alone, so that no real change of a star is in it.

| Off by | Measurements | Light lost, middle | 95% lose less than | The most our check allows |
|---|---|---|---|---|
| 0.1 to 0.2" | 24,065 | 1% | 6% | 3 to 11% |
| 0.2 to 0.3" | 6855 | 6% | 15% | 11 to 24% |
| 0.3 to 0.4" | 2313 | 11% | 20% | 24 to 38% |
| 0.5 to 0.6" | 2310 | 27% | 43% | 53 to 66% |
| 0.7 to 0.8" | 1732 | 46% | 65% | 77 to 85% |
| 1.0 to 1.1" | 150 | 72% | 84% | 95 to 97% |
| 1.4 to 1.5" | 147 | 92% | 95% | 100% |

The last column is worked out: a Gaussian star fitted by the same Gaussian beside it, for images of 0.68 arcsec, the
sharpest of the median seeings that [Rubin expects](https://arxiv.org/abs/0805.2366) (Table 2). From 0.1 arcsec on, at
least 96% of the measurements at every distance lost no more than that. "Off-centre" explains a
change only if that can cost at least half of the light that was lost. The check on the difference image uses the estimate
only to notice a new reference image: at a wrong place the star and the reference image lose the same share.

### When Rubin replaces its reference images

Rubin plans to use a reference image "exclusively until it can be updated in the next Data Release"
([RTN-011](https://rtn-011.lsst.io/RTN-011.pdf), section 4.1). If that happens during a fade, the new image shows the faint
star and the difference image shows nothing. The check "no change on the difference image" then rejected the fade
([issue 29](https://github.com/0xRowdy/the-search/issues/29)).

Now it is not run if the reference image may have been another one:

- **With three nights on either side, the light in the reference image before and after the change decides.** A new image
  stays. So if the light is the same, it is the same image, and if not, it counts as another one.
- **Without them, it counts the nights of the change** on which the reference image shows another light than at other times.
  Three, or half of them, are too many. Half can move the middle night, which the check goes by. So can three, because the
  dates of a change often take in nights on which the star was not faint: with half alone, and the image replaced halfway, 13
  of 933 made-up fades were called explained again. A fade has no nights after it, so it is always decided this way.

"Another light" is a difference of at least half of what the star lost plus what the distance between the two places can
cost. Half, because the check says "explained" if the difference image shows less than half of the loss. At one place, a new
image can only cause that if it differs by more than half of the loss.

What is still lost by this:

- **Some faults that dim both images at the star's own place** are no longer explained. Without three nights on either side
  such a fault looks like a new image. We let the star and the reference image lose 5, 10 or 40% for 20 or 60 days, each forty
  times in each of the 237 quiet light curves. These passed the cuts:

  | Nights with a reference image | Faults | Not rejected before | Not rejected now |
  |---|---|---|---|
  | Three or more on either side, in one band or both | 2378 | 18 | 30 |
  | Fewer than three before, in both bands | 1091 | 3 | 438 |
  | Fewer than three after, in both bands | 1298 | 4 | 987 |

  So at the end of the data, where a nightly search meets a change, three in four such faults are let off.
- **The real data hardly test the light before and after.** With the data cut off on 100 earlier days, all 364 changes that
  pass the cuts are still rejected. But only four of them have three nights on either side, all of one star and in one band. How
  many changes there are depends on the days: the review counted 403 when it cut on every third day and 300 on every fourth,
  and came to the same conclusion. Of
  136 real stretches of 20 or 60 days in which the reference image has at least 4% less light in both bands, 18 are no longer
  rejected.
- **Beside the star it cannot tell when it counts nights.** Once the distance can cost half of what the star lost, the check
  can blame the place, as before: from 0.13 arcsec for a fade of 10%, 0.19 for 20% and 0.27 for 40%. With three nights on
  either side the same holds if the star's measured place moved between before and after.
- **Two replacements during one dip look like none.** If the second one shows the bright star again, the light before and
  after is the same, and the dip is called explained. That takes a dip from one data release to the next, about a year, or an
  image that Rubin takes back.
- **A few fades are still called explained if the image is replaced near their end:** after 90% of the fade 12 of 1061, all of
  two stars. The search dates these from nights on which one band was not faint yet or was measured beside the star.
  With the few nights of the new image that is just over half.
- **Some dips are not cleared that could be.** If only the last nights of a dip have the new image, the difference image still
  shows the dip. With the image replaced after 90% of a dip, 253 of 889 pass this check, and 709 did before. That
  is a mix of short and long dips: of its own, the review counted 17% for 10 days, 25% for 50 and 57% for 150.

With the image replaced after 10, 50 or 90% of a signal, this check alone still rejects at most 4 of 948 signals of a kind.

We saw no replacement in the first night's data. We compared the light of the reference image before and after MJD 61300, in
all six bands, where a star has three nights on either side within 0.2 arcsec of its present place and a difference image. In
these 856 bands it changed by 1.1% in the middle, by less than 4.2% in 95 of 100, and by 18% at most.

This is what the rule brings. We hid 948 signals of each kind, four in each of the 237 quiet light curves, and replaced the image
halfway through the signal by one that shows the star as it is on that day. The report hides only 100 of each, so its
numbers differ a little.

| Made-up signal | Found, same image | New image, before | New image, now |
|---|---|---|---|
| Lasting fade of 10% | 8% | 0% | 7% |
| Lasting fade of 20% | 34% | 0% | 28% |
| Lasting fade of 40% | 49% | 0% | 39% |
| Dip, 40% deep, 10 days | 10% | 6% | 10% |
| Dip, 40% deep, 50 days | 16% | 11% | 16% |
| Dip, 40% deep, 150 days | 16% | 8% | 14% |
| Star gone for 60 days | 65% | 49% | 49% |

The first column is the same with and without the new rule. The fades that are still lost with a new image never pass the
cuts: if most measurements come after the replacement, the new image gives the star's usual brightness, and a star as faint as
that did not fade.

### Mistakes that the first night showed

We found the first two ourselves. [The review of the first nightly
search](https://github.com/0xRowdy/the-search/pull/25#issuecomment-8120072790) found the others.

- **We took the shape of the leftovers for the shape of the star.** An alert's `extendedness` is measured on the
  difference image ([Rubin's
  schema](https://github.com/lsst/sdm_schemas/blob/main/python/lsst/sdm/schemas/apdb.yaml), `DiaSource`). It was
  above 0.5 for 80% of the 285 certain stars, and for only 23% of 22 objects with colours unlike a star's. So the
  check for galaxies "explained" any change in four out of five real stars. It no longer uses that value. An earlier
  version of this page called 11 objects galaxies for that reason alone, and that was wrong.
- **We ignored where forced photometry was measured.** Fink sends the place, and the checks now read it.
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
- **"Off-centre" explained a change of any size.** A distance of 0.21 arcsec, which costs 12% at most, "explained" a loss of
  43%. And an earlier version of this page said that 0.5 to 1.4 arcsec costs a third to half of the light. It is a quarter
  to nine tenths.

Before the review the report had 16 changes, 12 `Rejected` and four `Unvetted`. The four were `Unvetted` only because
the checks could not see what the difference images show.

### What is missed

Made-up signals were hidden in the 237 light curves in which nothing was found and that no catalogue calls a galaxy. A
made-up dip is deepest on any day between the first and the last measurement of its light curve, whether the star was
measured on that day or not. It counts as found if it passes the cuts and no check explains it away. The range is what
one try on each of 100 light curves would tell. "Before" is the first version, with dips only on nights with data.

| Made-up signal | Found | Range | Before |
|---|---|---|---|
| Dip, 40% deep, 10 days | 12% | 7 to 20% | 38% |
| Dip, 40% deep, 50 days | 18% | 12 to 27% | 17% |
| Dip, 40% deep, 150 days | 19% | 13 to 28% | 23% |
| Lasting fade of 40% | 55% | 45 to 64% | 37% |
| Star gone for 60 days | 64% | 54 to 73% | 59% |

So most dips are missed. Finding nothing in a strip rules out little, and only for stars that Gaia sees and that
sent an alert. Fades are found more often than before because the usual brightness is no longer read too faint.

**The checks explain away many of the made-up signals too.** Without any check 16 of 100 dips of 40% over 10 days would come
back, 31 over 50 days and 29 over 150. "Bad subtraction" alone costs 5 of the 100 over 50 days. It asks for alerts
that look like a bright spot next to a dark one, and 43% of the alerts of these stars do. That says little about the
brightness, which is not measured on the difference image, so this check is stricter than it has to be.

### Things to know about these data

- **Most measurements carry no flags.** Only alerts say whether an exposure was misaligned, crossed by a satellite
  or too bright. The rest is forced photometry. A check on flags counts only the nights that have them and is not
  run on fewer than three.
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
  all at the same place. Where an alert is within 0.05 arcsec of the forced measurement, its `templateFlux` agrees with that
  to 0.7% for nine in ten.
- **Where Rubin has no difference image, the change is 0 and not missing.** That holds for 61 of the 1392 bands of these
  stars: more than 3 in 10 of the changes there are smaller than a tenth of the error, and most are exactly 0. In the other
  bands 3 of 100 are that small, never more than 2 in 10, and none is 0. We leave the reference image out for such a band. Else it would be the star
  itself, and would dim with it.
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
  image, and one night in ten allowed to fail before that.
- **Checks:** at least three nights in each band before a check says anything, and 60 days that count as a gap. A
  night too shallow to show the star at half its brightness does not end a gap. For the colour of dust, each of
  the three nights in one band needs its own night in the other, at most a day away. The camera check asks
  whether neighbours lost half as much, and is not run if the star itself lost less than 3.7%: half of that can be
  ZTF's calibration alone. To call something a star and not an outburst, it has to be at its usual brightness for
  365 days and on more than half of the nights outside the change.
- **Half:** neighbours, a wrong place and the difference image are all asked about half of the light that was lost. More
  than that is an explanation, and less is not.
- **Rubin:** ten nights, and what counts as a certain star.

## How to get these numbers again

| Numbers | Command |
|---|---|
| The seven stars, and "What is missed" but for "faint nights kept" and the dark spells | `the-search verify sky` |
| "Ours, release 24" for all 81 stars, and the 11 we lose | `blood run dippers.main` (in `tools/check/dippers`) |
| Rubin: found, controls and "Found" | `the-search sky`, on the strip of that night and whatever alerts are public by then |

**The rest cannot be repeated with what is in this repository.** We made them once, outside it:

- *Zubercal* and *authors' code*, in both tables that have them, came from the services and the commit named above,
  with scripts that are not kept here. The printed log scores were read off the paper's figures.
- *Faint nights kept*, *without the skewness cut* and *3 times instead of 5* came from this code with one place
  changed. In `inject` in `sky/report.blood`, the brightness and its error were both scaled, with no noise added
  and no night dropped. The other two are `Search.passes` in `sky/dips.blood` and `MIN_SURE` in `sky/fade.blood`.
  The stars that go dark at once were made up in a test that is not kept.
- *At 4* and *at 3*, and *without any check*, came from this code with `MIN_SURE` in `sky/fade.blood` or the last lines of
  `comes_back` in `sky/report.blood` changed.
- Rubin's fields, neighbours, shapes and places were counted from the brokers' answers of that day, with scripts
  that are not kept here. The 22 objects with colours unlike a star's are from our first search, of 100 objects
  around RA 62, Dec -48 (commit b63105b).
