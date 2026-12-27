# 05. The sky channel: what we reproduced, and where we differ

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

Every change found goes through 15 checks. Seeing can never be checked on the data we fetch, so today
nothing gets past `Unvetted`. That is on purpose. ZTF data also have no positions or alignment flags.

**The checks count nights, not exposures, and look at each band by itself.** Measurements less than half a day
apart are one night, and rows that measured nothing are left out before anything is counted. A night is faint
if all its exposures together are, not if one of forty is. If a check
explains the change in either band, it explains it. If either band has fewer than three nights that can
answer, the check is "not run". It is never "passed" on the strength of the other band. Only the dust check
looks at the two bands together, since it compares colours.

No change is given a chance of being noise. Ordinary stars drift for months, so their nights are not
independent, and a chance worked out as if they were is absurdly small. The upside-down control cannot give
one either: with as many control stars as stars searched, it can never show that a false alarm somewhere
is unlikely.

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
read it, that is what the paper does: it adds the dip to the observed magnitudes.

| Made-up dip | All stars | All stars, faint nights kept | Stars that stay visible | Paper |
|---|---|---|---|---|
| 40% deep, 50 days | 51% | 72% | 99% | about 100% |
| 40% deep, 150 days | 50% | 79% | 100% | about 100% |
| 40% deep, 10 days | 42% | 57% | 91% | 20 to 60% |
| 40% deep, 3 days | 26% | 30% | 63% | |
| 20% deep, 50 days | 36% | 38% | 94% | |
| 10% deep, 50 days | 13% | 12% | 57% | |
| 80% deep, 150 days | 41% | 99% | 73% | |
| 40% deep, 50 days, falls fast and recovers slowly | 48% | 67% | 98% | |
| 80% deep, 10 days, falls fast and recovers slowly | 26% | 55% | 62% | |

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
a star that reaches `FollowUp`. Today none can, because the check for seeing never runs.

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
searched on the same night. The date alone says which, so nothing has to be remembered. Sixteen nights are fewer
than the 30 days for which an alert counts as recent. If a night is skipped, its strips wait for 16 nights. We
expect 180 to 400 stars a night. If a strip has more than 400, it is cut into parts that take turns, and the report
says how many stars wait.

**Strips, and not a random share,** because the camera check needs five neighbours within 10 arcminutes. In the
first strip 85% of the stars had them. A random sixteenth would leave them less than one on average.

### How we treat the brokers

On 2026-12-27 we found no published limit at either. Fink asks not to "abuse" repeated questions
([tips](https://doc.lsst.fink-broker.org/services/api/tips/)) and says that looping over "10,000+ sources" can
"impact other users" ([cone search](https://doc.lsst.fink-broker.org/services/api/conesearch/)). ALeRCE recommends
[its table service](https://science.alerce.online/services/accessing-data-tap/) for "bulk selection".

One run asks one question at a time and waits 3 seconds before the next. It asks for at most 400 stars, 25 at a
time, and at most 50 questions. The first night took 25 questions, 40 MB and four minutes. After three failures in a
row it stops asking. Answers are kept for the day, so a second run asks nobody. Each question says that a program is
asking, and not whose.

If a broker fails, the report names the stars that were not searched and says why, and the program ends with an
error, so the workflow turns red. Without ALeRCE's list there is no report at all.

### What the first night found

On 2026-12-27 it searched strip 10 of 16. ALeRCE listed 1980 certain stars there, 285 of them with ten nights in two
bands: 142 in the Euclid Deep Field South, 131 in COSMOS and 12 in ELAIS-S1. Fink sent all 285 light curves, and 267
were searched. Of the other 18, six have fewer than ten nights at Fink, and twelve do once unusable measurements are
left out.

**16 changes passed the cuts, and all 16 stars were measured off-centre on the nights when they looked faint.** All
are dips in February 2026 (MJD 61090 to 61098). 14 of the stars were then measured 0.5 to 1.4 arcsec from where
Rubin measures them now, which costs about a third to half of the light. The other two were 0.2 to 0.4 arcsec off,
which explains only a part of what they lost. One of those also had badly aligned images.

The checks reject 12 of the 16. The other four are `Unvetted`: each lasted only two nights in at least one band, and
the check needs three. We looked at their places by hand.

Eight changes passed with the light curves upside down, where no real dimming can be found. So the cuts alone still
say little on Rubin data.

### Two mistakes that the first night showed

Both were in how we read the alerts, since the first version of this channel. No limit of a check was changed.

- **We took the shape of the leftovers for the shape of the star.** An alert's `extendedness` is measured on the
  difference image ([Rubin's
  schema](https://github.com/lsst/sdm_schemas/blob/main/python/lsst/sdm/schemas/apdb.yaml), `DiaSource`). It was
  above 0.5 for 80% of the 285 certain stars, and for only 23% of 22 objects with colours unlike a star's. So the
  check for galaxies "explained" any change in four out of five real stars. It no longer uses that value. An earlier
  version of this page called 11 objects galaxies for that reason alone, and that was wrong.
- **We ignored where forced photometry was measured.** It is measured where Rubin thought at the time that the
  object is, and that place moves. Alerts measured 0.5 to 0.7 arcsec off show 69% of the star's usual light in the
  middle, and those within 0.1 arcsec show 100%. Fink sends the place, and the check for off-centre measurements now
  reads it.

Read the old way, the same 16 changes passed the cuts. Eleven were rejected as galaxies, seven of them for that
reason alone, and five were `Unvetted`. Made-up signals could be hidden in only 42 light curves.

### What is missed

Made-up signals were hidden in the 239 light curves in which nothing was found. Twelve more were left out because a
catalogue calls the star a galaxy. The range is what one try on each of 100 light curves would tell.

| Made-up signal | Comes back | Range |
|---|---|---|
| Dip, 40% deep, 10 days | 38% | 29 to 48% |
| Dip, 40% deep, 50 days | 17% | 11 to 26% |
| Dip, 40% deep, 150 days | 23% | 16 to 32% |
| Lasting fade of 40% | 37% | 28 to 47% |
| Star gone for 60 days | 59% | 49 to 68% |

So most dips are missed. Finding nothing in a strip rules out little, and only for stars that Gaia sees and that
sent an alert.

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
- `scienceFlux` is the star itself. `psfFlux` is only the difference, so a depth cannot be read from it.

## Choices that are ours, not published

- **Fades:** five nights, and 5 times the largest of: the scatter, how much the star wanders anyway, and ZTF's 2%
  calibration. **We chose 5 after seeing what it removes.** It was 5, then 3, and at 3 one star of our first Rubin
  search, LSST 171141218426159198, was reported and nothing explained it. The only reason for 5 is the control. On
  the first night's 267 stars both values report the same 16 changes, but with the light curves upside down, where
  every change is a brightening, 3 lets 19 through and 5 lets eight. ZTF gives no reason either way: 0 of 82 stars
  at both values, and 0 upside down.

  | Of 100 made-up signals in the same light curves | At 5 | At 3 |
  |---|---|---|
  | Rubin: lasting fade of 20% | 19 | 28 |
  | Rubin: lasting fade of 40% | 37 | 39 |
  | Rubin: dip, 40% deep, 50 days | 17 | 20 |
  | Rubin: dip, 40% deep, 150 days | 23 | 26 |
  | ZTF: lasting fade of 40% | 52 | 55 |

  So 5 also misses more.
- **Vanished:** two nights seen and two missing in each band, half the usual brightness in the reference
  image, and one night in ten allowed to fail before that.
- **Checks:** at least three nights in each band before a check says anything, and 60 days that count as a gap. A
  night too shallow to show the star at half its brightness does not end a gap. For the colour of dust, each of
  the three nights in one band needs its own night in the other, at most a day away. The camera check asks
  whether neighbours lost half as much, and is not run if the star itself lost less than 3.7%: half of that can be
  ZTF's calibration alone. To call something a star and not an outburst, it has to be at its usual brightness for
  365 days and on more than half of the nights outside the change.
- **Rubin:** ten nights, and what counts as a certain star.

## How to get these numbers again

| Numbers | Command |
|---|---|
| The seven stars, and "What is missed" but for "faint nights kept" and the dark spells | `the-search verify sky` |
| "Ours, release 24" for all 81 stars, and the 11 we lose | `blood run dippers.main` (in `tools/check/dippers`) |
| Rubin | `the-search sky`, on the strip of that night and whatever alerts are public by then |

**The rest cannot be repeated with what is in this repository.** We made them once, outside it:

- *Zubercal* and *authors' code*, in both tables that have them, came from the services and the commit named above,
  with scripts that are not kept here. The printed log scores were read off the paper's figures.
- *Faint nights kept*, *without the skewness cut* and *3 times instead of 5* came from this code with one place
  changed. In `inject` in `sky/report.blood`, the brightness and its error were both scaled, with no noise added
  and no night dropped. The other two are `Search.passes` in `sky/dips.blood` and `MIN_SURE` in `sky/fade.blood`.
  The stars that go dark at once were made up in a test that is not kept.
- Rubin's fields, neighbours, shapes and places were counted from the brokers' answers of that day, with scripts
  that are not kept here. The 22 objects with colours unlike a star's are from our first search, of 100 objects
  around RA 62, Dec -48 (commit b63105b).
