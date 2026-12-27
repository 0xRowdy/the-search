# 05. The sky channel: what we reproduced, and where we differ

The sky channel looks for stars that dim, fade or vanish in ways ordinary stars do not. Its known
answer is [Tzanidakis et al. 2025](https://arxiv.org/abs/2508.03964), "the paper" below: 81 dipping stars in
ZTF. All numbers here were measured on 2026-12-27 with this repository's code unless said otherwise.

## What it does

1. **Dips**, the paper's search: how far each night is from the star's usual brightness, in units of its
   own scatter (Eq. 1), peaks above 3 in one band, confirmed in a second band, scored by Eq. 2, kept if
   log score > 3 and skewness > 0.6.
2. **Lasting fades**, ours: the star ends the data fainter than before, in both bands. The dip search
   misses these because a long fade raises the scatter it divides by.
3. **Vanished stars**, ours: there from the start, then measured and missing on every later night, in both
   bands. "From the start" means that the reference image shows it, if there is one, and so do nine in ten
   of the nights before it was last seen. Without that rule a supernova looks like a star that vanished.
   This needs forced photometry, which measures a place whether or not anything is seen there. ZTF data
   releases list detections only, so on ZTF the answer is "cannot tell".

Every change found goes through 15 checks. A check says "not run" when its input is missing, and never
"passed". Seeing can never be checked on the data we fetch, so today nothing gets past `Unvetted`. That is
on purpose. ZTF data also have no positions or alignment flags.

No change is given a chance of being noise. Ordinary stars drift for months, so their nights are not
independent, and a chance worked out as if they were is absurdly small. The upside-down control cannot give
one either: with as many control stars as stars searched, it can never show that a false alarm somewhere
is unlikely.

## All 81 published stars

We ran all 81 on two versions of ZTF's photometry. **Zubercal** is the recalibration the paper names, from
its [public service](http://atua.caltech.edu/ZTF/Zubercal.html). **Release 24** is ZTF's own, from
[SNAD](https://ztf.snad.space/). `the-search verify` uses release 24, because SNAD can be fetched over HTTPS.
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
- RA 28.6752: the paper disagrees with itself. Its table says two dips, its figure shades three. We find two.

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
| 40% deep, 50 days | 50% | 71% | 99% | about 100% |
| 40% deep, 150 days | 50% | 79% | 100% | about 100% |
| 40% deep, 10 days | 43% | 59% | 90% | 20 to 60% |
| 40% deep, 3 days | 25% | 29% | 64% | |
| 20% deep, 50 days | 39% | 40% | 94% | |
| 10% deep, 50 days | 13% | 12% | 59% | |
| 80% deep, 150 days | 41% | 99% | 73% | |
| 40% deep, 50 days, falls fast and recovers slowly | 49% | 69% | 98% | |
| 80% deep, 10 days, falls fast and recovers slowly | 26% | 57% | 62% | |

**We get the paper's 100% only on stars bright enough to stay visible.** On all 82 stars half of the dips of 40%
over 50 days are missed, for two reasons:

- ZTF stops listing a faint star when it dims below the limit, so the deepest nights are lost. Keeping those
  nights brings 50% up to 71%. This is also why very deep dips are found *less* often than moderate ones.
- The rest are lost on faint stars, whose own scatter hides the dip. Dropping the skewness cut, which the
  paper's test does not apply, adds only 3 points. We do not know how bright the paper's test stars were.

Lopsided dips cost little when wide, and more than a third when short and deep.

## Rubin

`the-search sky` searches recent public alerts around RA 62, Dec -48, the Euclid Deep Field South. It is the
field with most nights so far. The paper asks for 50 nights in each of two bands and that would search nothing,
so we ask for 10. That choice is ours.

On 2026-12-27 we asked for the 100 most often detected objects that do not look like galaxies in Fink's list.
For 30 of them the list does not say. 33 had enough nights: 10 to 27 in each of two bands, over about a year.

- **Most of the 33 are probably not stars.** 14 have colours unlike a star's in the Legacy Surveys, and 11
  more look extended in most of their own alerts. That leaves eight.
- **Six changes passed the cuts, and five passed with the light curves upside down**, where no real dimming
  can be found. So the cuts alone say nothing on Rubin data yet.
- **The checks explained five of the six**: four are probably galaxies or quasars, and the fifth was measured
  0.31 arcsec away from its usual place.
- **One stays `Unvetted`**: LSST 171141218426159198 is 19% fainter than Rubin's reference image in g and i.
  Nine of its checks could not run. A slowly changing quasar would look the same.

Nothing here is a sign of life.

**What is missed is most of it.** 14% of dips of 40% over 50 days come back, 36% of lasting fades of 40%, and 65%
of stars gone for 60 days. Those signals could only be hidden in **six** light curves, the quiet ones that are
not known galaxies, so the rates are rough. Finding nothing in this field would rule out very little.

**Things to know about these data**

- **Most measurements carry no flags.** Only alerts say whether an exposure was misaligned, crossed by a
  satellite or too bright: 24% of the visits here. The rest is forced photometry. A check on flags counts
  only the measurements that have them and is not run on fewer than three.
- **The place that is measured moves.** On galaxies the centre used by Rubin shifted by 0.3 to 0.8 arcsec
  between seasons, and the brightness changed by up to 4 times. That looked just like dimming stars. A check
  now compares positions, and one pixel (0.2 arcsec) is enough to explain a change.
- **Fink's lookups can fail, and only SIMBAD says so.** `Fail` means that the lookup did not work and `nan`
  that it worked and found nothing. Here 94 of 100 objects had one that worked. A column with no value at all
  is left out of the answer. For the other catalogues, "not listed" and "not asked" look the same
  ([Fink's code](https://github.com/astrolabsoftware/fink-science), `rubin/xmatch/processor.py`), so they can
  explain a change and never clear it.
- **Fink's HyperLEDA column is not used.** It names the nearest galaxy within 60 arcsec, and one galaxy came
  back for a dozen different objects.
- **The Legacy Surveys can only say "not a star".** A low chance of being a star explains a change. A high one
  says nothing, because known galaxies get it too.
- **A broken answer is an error, not a quiet sky.** If an answer holds no objects or no brightness, it is
  asked for once more, then ALeRCE is asked instead. ALeRCE has no catalogue lookups and says nothing about
  shape.
- **Only things that changed are in it.** Rubin sends alerts only for differences from the reference image, so
  these objects are not typical stars.
- `scienceFlux` is the star itself. `psfFlux` is only the difference, so a depth cannot be read from it.

## Choices that are ours, not published

- **Fades:** five nights, and 3 times the largest of: the scatter, how much the star wanders anyway, and
  ZTF's 2% calibration. It began at 5 times and was lowered to 3 after injections, not detections, showed
  that 5 missed 95% of fades of 40%.
- **Vanished:** two nights seen and two missing in each band, half the usual brightness in the reference
  image, and one night in ten allowed to fail before that.
- **Checks:** at least three measurements before a check says anything, 60 days that count as a gap, and 365
  days at the usual brightness before we call something a star and not an outburst.
- **Rubin:** 10 nights.
