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

`the-search sky` searches recent public alerts around RA 62, Dec -48, the Euclid Deep Field South. It is the
field with most nights so far. The paper asks for 50 nights in each of two bands and that would search nothing,
so we ask for 10. That choice is ours.

On 2026-12-27 we asked for the 100 most often detected objects that do not look like galaxies in Fink's list.
For 30 of them the list does not say. 33 had enough nights: 10 to 27 in each of two bands, over about a year.

- **Most of the 33 are probably not stars.** 14 have colours unlike a star's in the Legacy Surveys, and 11
  more look extended in most of their own alerts. That leaves eight.
- **Two changes passed the cuts, and two passed with the light curves upside down**, where no real dimming
  can be found. So the cuts alone say nothing on Rubin data yet.
- **One check each explained them.** LSST 170028500058112099 is an extended source, so probably a galaxy. LSST
  314007345844715621 was measured 0.37 arcsec away from its usual place in g. In i nobody knows: no place was
  measured there during the change. Most other checks could not run on them, because they were clearly faint on
  only one or two nights in one of the bands.
- **One more was left out by a threshold we chose after seeing it.** LSST 171141218426159198 is 19% fainter in i
  and g since MJD 61343 and still so at MJD 61401. That is more than 3 times what it does anyway, but not the 5 that
  a fade needs. No check explained it, and nine of the 15 could not run. With a threshold of 3 it is reported, as
  `Unvetted`. A quasar that slowly gets fainter would look the same.
  ["Choices that are ours"](#choices-that-are-ours-not-published) says why it is 5.

ALeRCE gave nine light curves on the same day, and no change in them passed the cuts. With a threshold of 3,
three do. The checks explain one. They do not explain LSST 170028485667979414 and LSST 313985347983245314, which are
`Unvetted`. ALeRCE sends no catalogues. With Fink's, the second is explained: its colours are not a star's.

Nothing here is a sign of life.

**What is missed is most of it.** Those signals could only be hidden in **seven** light curves, the quiet ones that
are not known galaxies. The range is what one try on each of them would tell:

| Made-up signal | Comes back | Range |
|---|---|---|
| Dip, 40% deep, 50 days | 7% | 0 to 51% |
| Dip, 40% deep, 150 days | 26% | 3 to 64% |
| Lasting fade of 40% | 31% | 8 to 75% |
| Star gone for 60 days | 42% | 8 to 75% |

**One star flatters the fades.** LSST 171141218426159198, the one above, is among the seven, and a made-up fade on
top of its own is easy to find. It gives every fade of 10% or 20% that comes back, and 15 of the 31 of 40%. On
the other six, fades of 40% come back in 17%. Finding nothing in this field would rule out very little.

**Things to know about these data**

- **Most measurements carry no flags.** Only alerts say whether an exposure was misaligned, crossed by a
  satellite or too bright: 24% of the visits here. The rest is forced photometry. A check on flags counts
  only the nights that have them and is not run on fewer than three.
- **The place that is measured moves.** On galaxies the centre used by Rubin shifted by 0.3 to 0.8 arcsec
  between seasons, and the brightness changed by up to 4 times. That looked just like dimming stars. A check
  compares the middle of the places during the change with the middle at other times. More than one pixel (0.2
  arcsec) between them explains a change, even if the place also jumps about. If the middles are closer than that
  and the place jumps about by more than a pixel, the check is "not run".
- **Fink's lookups can fail, and only SIMBAD says so.** `Fail` means that the lookup did not work and `nan`
  that it worked and found nothing. Here 94 of 100 objects had one that worked. A column with no value at all
  is left out of the answer. For the other catalogues, "not listed" and "not asked" look the same
  ([Fink's code](https://github.com/astrolabsoftware/fink-science), `rubin/xmatch/processor.py`), so they can
  explain a change and never clear it.
- **The list of supernovae has never met real data.** Fink can name an object in the Transient Name Server, and
  that would explain a change. Not one of these 5114 alerts had such a name, so only made-up rows test it.
- **Fink's HyperLEDA column is not used.** It names the nearest galaxy within 60 arcsec, and one galaxy came
  back for a dozen different objects.
- **The Legacy Surveys can only say "not a star".** A low chance of being a star explains a change. A high one
  says nothing, because known galaxies get it too.
- **A broken answer is an error, not a quiet sky.** If an answer holds no objects or no brightness, it is
  asked for once more, then ALeRCE is asked instead. If Fink takes more than two minutes for an answer, ALeRCE is
  asked at once, and the program says so. Fink's nine answers took less than half a minute together. ALeRCE is
  asked for one object at a time. If one cannot be had, the report names it, says why, and says that nothing was
  run on it. After three failures in a row the rest are not asked for. ALeRCE has no catalogue lookups and says
  nothing about shape.
- **Only things that changed are in it.** Rubin sends alerts only for differences from the reference image, so
  these objects are not typical stars.
- `scienceFlux` is the star itself. `psfFlux` is only the difference, so a depth cannot be read from it.

## Choices that are ours, not published

- **Fades:** five nights, and 5 times the largest of: the scatter, how much the star wanders anyway, and
  ZTF's 2% calibration. **We chose 5 after seeing what it removes.** It was 5, then 3, and at 3 LSST
  171141218426159198 is reported and nothing explains it. The only reason for 5 is the control: with the same
  light curves upside down, where every change is a brightening, 3 lets five through and 5 lets two. ZTF gives no
  reason either way: 0 of 82 stars at both values, and 0 upside down.

  | Of 100 made-up signals in the same light curves | At 5 | At 3 |
  |---|---|---|
  | Rubin: lasting fade of 40% | 17 | 19 |
  | Rubin: dip, 40% deep, 50 days | 7 | 12 |
  | Rubin: dip, 40% deep, 150 days | 13 | 21 |
  | ZTF: lasting fade of 40% | 52 | 55 |

  So 5 also misses more. The Rubin rows use the six light curves that are quiet at both values.
- **Vanished:** two nights seen and two missing in each band, half the usual brightness in the reference
  image, and one night in ten allowed to fail before that.
- **Checks:** at least three nights in each band before a check says anything, and 60 days that count as a gap. A
  night too shallow to show the star at half its brightness does not end a gap. For the colour of dust, each of
  the three nights in one band needs its own night in the other, at most a day away. The camera check asks
  whether neighbours lost half as much, and is not run if the star itself lost less than 3.7%: half of that can be
  ZTF's calibration alone. To call something a star and not an outburst, it has to be at its usual brightness for
  365 days and on more than half of the nights outside the change.
- **Rubin:** 10 nights.

## How to get these numbers again

| Numbers | Command |
|---|---|
| The seven stars, and "What is missed" but for "faint nights kept" and the dark spells | `the-search verify sky` |
| "Ours, release 24" for all 81 stars, and the 11 we lose | `blood run dippers.main` (in `tools/check/dippers`) |
| Rubin | `the-search sky`, on whatever alerts are public that day |

**The rest cannot be repeated with what is in this repository.** We made them once, outside it:

- *Zubercal* and *authors' code*, in both tables that have them, came from the services and the commit named above,
  with scripts that are not kept here. The printed log scores were read off the paper's figures.
- *Faint nights kept*, *without the skewness cut* and *3 times instead of 5* came from this code with one place
  changed. In `inject` in `sky/report.blood`, the brightness and its error were both scaled, with no noise added
  and no night dropped. The other two are `Search.passes` in `sky/dips.blood` and `MIN_SURE` in `sky/fade.blood`.
  For 3 against 5 on Rubin, the light curves were also held to the six that are quiet at both. For ALeRCE, Fink's
  address was made wrong. The stars that go dark at once were made up in a test that is not kept.
- The counts of colours, shapes, flags and lookups in Rubin's alerts were made from that day's answers.
