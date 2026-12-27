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
3. **Vanished stars**, ours: seen on two or more nights, then measured and missing on every later night.
   This needs forced photometry, which measures a place whether or not anything is seen there. ZTF data
   releases list detections only, so on ZTF the answer is "cannot tell".

Every change found goes through 14 checks. Two of them, seeing and (on ZTF) proper motion, cannot be run
on the data we fetch, so today nothing gets past `Unvetted`. That is on purpose.

## All 81 published stars

We ran all 81 on two versions of ZTF's photometry. **Zubercal** is the recalibration the paper names, from
its [public service](http://atua.caltech.edu/ZTF/Zubercal.html). **Release 24** is ZTF's own, from
[SNAD](https://ztf.snad.space/). `the-search verify` uses release 24, because SNAD can be fetched over HTTPS.

| | Paper | Ours, Zubercal | Authors' code, Zubercal | Ours, release 24 | Authors' code, release 24 |
|---|---|---|---|---|---|
| Stars that pass every cut | 81 | 79 | 80 | 70 | |
| Same number of dips | 81 | 59 | 60 | 57 | 48 |
| Strongest dip within 5 days of the published time | 81 | 60 | 61 | 66 | |
| Mean depth | about 35% | 31% | | 33% | |
| Deeper than 60% | about 6% (5 stars) | 6 stars | | 5 stars | |
| Mean duration | about 100 days | 131 days | | 116 days | |
| Range of durations | 3 to 2000 days | 6 to 728 days | | 4 to 908 days | |

The paper's figures print a log score for 52 of the stars. On Zubercal ours is 0.25 higher in the middle and
half are within 0.37. The authors' own code is 0.12 higher and half are within 0.30.

**So the search agrees with the authors' code, and neither gives back the published table exactly.**

- **Other photometry.** The paper says it used Zubercal release 16, to March 2023. The public copy is now
  release 20, which ends on 7 November 2023 (MJD 60255). Six published dips are later than March 2023 and
  four are later than release 20, so the table must also use data that the paper does not name.
- **The score.** Eq. 2 divides by a chi-square. The authors' code
  ([LINCC-dippers-demo](https://github.com/AndyTza/LINCC-dippers-demo), commit 625682b) divides by the sum of
  squared residuals in magnitudes, and only that gives the printed scores. Eq. 2 also divides by
  ln(N+1)^N where the code uses N ln(N+1): the same for one dip, 1.8 times apart for two. We follow the
  paper there.
- **Confirming in the second band.** The text asks for a deviation of 1 within two days. That lets noise
  through. The code ends with 2, and so do we, anywhere in the dip or two days either side.
- **Three detections in a dip.** The code counts the two ordinary nights next to the dip, so its rule never
  rejects anything. We ask for three faint nights in both bands together.
- **Narrowest dip.** The text says 1.5 days, the code 1.45. One published star needs the lower value.

**The stars we lose.** On Zubercal there are two. RA 84.7738 dims by 7% and has a skewness of 0.56, which the
authors' code also rejects. RA 303.0248 is faint on a single night, and we ask for three faint measurements.
On release 24 there are 11: six have no dip confirmed in the second band (RA 345.3749, 3.1959, 308.8228,
84.7738, 135.8884, 303.0248), three fail the skewness cut (355.6912, 86.4931, 350.7244) and two score just
under 3 (319.353 at 2.47 and 144.7564 at 2.97, which the paper suspects is an eclipsing binary).

Depth and duration are not tabulated per star, only plotted. `the-search verify` compares depth with what
we read off the plots, good to about 0.05. Duration can only be compared as an average.

## What is missed

Dips are added to 82 real, quiet ZTF light curves, 100 per row, and run through the whole chain. "Stays
visible" means the 29 of those stars that ZTF would still list after losing 40% of their light.

"Faint nights kept" is all stars again, but without dropping the nights that fall below ZTF's limit. As we
read it, that is what the paper does: it adds the dip to the observed magnitudes.

| Made-up dip | All stars | All stars, faint nights kept | Stars that stay visible | Paper |
|---|---|---|---|---|
| 40% deep, 50 days | 49% | 71% | 99% | about 100% |
| 40% deep, 150 days | 50% | 79% | 100% | about 100% |
| 40% deep, 10 days | 42% | 55% | 90% | 20 to 60% |
| 40% deep, 3 days | 20% | 24% | 57% | |
| 20% deep, 50 days | 39% | 40% | 94% | |
| 10% deep, 50 days | 12% | 12% | 54% | |
| 80% deep, 150 days | 41% | 98% | 73% | |
| 40% deep, 50 days, falls fast and recovers slowly | 49% | 69% | 98% | |
| 80% deep, 10 days, falls fast and recovers slowly | 26% | 56% | 61% | |

**We get the paper's 100% only on stars bright enough to stay visible.** On all 82 stars half of the dips of 40%
over 50 days are missed, for two reasons:

- ZTF stops listing a faint star when it dims below the limit, so the deepest nights are lost. Keeping those
  nights brings 49% up to 71%. This is also why very deep dips are found *less* often than moderate ones.
- The rest are lost on faint stars, whose own scatter hides the dip. Dropping the skewness cut, which the
  paper's test does not apply, adds only 3 points. We do not know how bright the paper's test stars were.

Lopsided dips cost little when wide, and up to a third when short and deep.

## Rubin

`the-search sky` searches recent public alerts around RA 62, Dec -48, the Euclid Deep Field South. It is the
field with most nights so far: 20 to 30 in two bands, over 310 days. The paper asks for 50 nights and that would
search nothing, so we ask for 10. That choice is ours.

On 2026-12-27, of 100 star-like objects with recent alerts, 33 had enough nights. Six changes passed the cuts,
and **five passed with the light curves upside down**, where no real dimming can be found. So the cuts alone
say nothing on Rubin data yet. The checks explained five of the six. The sixth, LSST 171141218426159198, is
19% fainter than Rubin's reference image in g and i. It stays `Unvetted`: six checks could not run, and a
slowly changing quasar would look the same. Nothing here is a sign of life.

Completeness there is low: 9% for dips of 40% over 50 days, 44% for lasting fades of 40%, 48% for stars gone
for 60 days. With 33 objects and these rates, finding nothing would rule out very little.

**Things to know about these data**

- **The place that is measured moves.** On galaxies the centre used by Rubin shifted by 0.3 to 0.8 arcsec
  between seasons, and the brightness changed by up to 4 times. That looked just like dimming stars. A check
  now compares positions, and one pixel (0.2 arcsec) is enough to explain a change.
- **"Fail" is not "nothing found".** Fink writes `Fail` when a catalogue lookup did not work and `nan` when it
  worked and found nothing. All SIMBAD and Gaia lookups for alerts of late December 2026 say `Fail`. We
  report those checks as not run.
- **Only things that changed are in it.** Rubin sends alerts only for differences from the reference image, so
  these objects are not typical stars.
- `scienceFlux` is the star itself. `psfFlux` is only the difference, so a depth cannot be read from it.

## Choices that are ours, not published

The fade thresholds (five nights, 5% deep, 3 times the scatter), the 10 nights for Rubin, the limits inside
the checks, and the 60 days that count as a gap. The fade threshold began at 5 times the scatter and was
lowered to 3 after injections, not detections, showed that 5 missed 95% of fades of 40%.

The chance given for a dip assumes that nights are independent. Slow variation breaks that, so read it as "not
a few bad nights" and nothing more. Fades get no chance at all.

## SETI Ellipsoid

`sky.ellipsoid_delay` gives how long after a bright event, such as supernova 1987A, a signal sent by someone who
also saw it would reach us (Eq. 1 of [Davenport et al. 2022](https://arxiv.org/abs/2206.04092)). It says when a star
is worth watching. It is never evidence. Nothing uses it yet, because Rubin's alerts carry no distances.
