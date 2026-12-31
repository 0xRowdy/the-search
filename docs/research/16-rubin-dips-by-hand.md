# 16. The 11 open dips in Rubin's deep fields, looked at by hand

`the-search sky` went through all 16 strips of the fields that Rubin watches most closely (the reports of the release
`results-3`). In 3,278 stars it found 18 dips. For 7 a check found an ordinary cause, and 11 are open (`Unvetted`). For
each we looked at every exposure, at the pictures, and at catalogues and older surveys that the program does not ask.
Done on 2026-12-28, by one AI agent. A second one checked it with its own code
([its review](https://github.com/0xRowdy/the-search/pull/129#issuecomment-8155949665)), and what it found wrong is mended here.

**In short.** Nine of the 11 have an ordinary cause: five are pairs of stars that eclipse each other, four of them surely,
and four are faults of the measurement. Of those, three stars are too bright for the camera when the images are sharp, and one lay
at the edge of a chip and on a part of a chip that gives no light. That one is the star that "lost 99% for 12 days".
One dip (1) is no larger than such stars usually scatter. One (7) stays open.

Star 2 stays open for another reason. The dip that the search found is a fault of the measurement, but in the older measurements of
ZTF the star has been 0.1 to 0.2 magnitudes fainter since 2024 ([issue 130](https://github.com/0xRowdy/the-search/issues/130)).

| | LSST | Strip | The report says | Most likely ordinary cause | How sure | What would settle it |
|---:|---|---:|---|---|---|---|
| 1 | `170028485864587376` | 1 | 5%, 20 days, i and r | usual scatter, of the measurement or of the star | likely | A |
| 2 | `313985345528004656` | 5 | 68%, 20 days, r and z | too bright for the camera in sharp images | sure for the dip; why it is fainter since 2024 is open | B, D |
| 3 | `170032912155541564` | 6 | 14%, 28 days, i and z | too bright for the camera in sharp images | likely | B |
| 4 | `313875416844075106` | 6 | 42%, one night, r and i | eclipsing pair, 1.0385 days or half that | pair sure | C |
| 5 | `313985345560510491` | 8 | 72%, 12 days, r and z | too bright for the camera, and once at the edge of a chip | likely | B |
| 6 | `313888627065094216` | 8 | 15%, 10 days, z and r | eclipsing pair, 0.3307 days or twice that | sure | C |
| 7 | `313875416100110385` | 9 | 8%, 13 days, g and r | not known. The place at which it is measured moved, which explains less than half; the rest may be a slow change of the star, such as spots | open | A |
| 8 | `313893021760356431` | 11 | 23%, 18 days, i and g | eclipsing pair, 0.9698 days | sure | C |
| 9 | `170028488501755932` | 12 | 99%, 12 days, g and r | the edge of a chip, a dead amplifier, and one image too sharp for it | sure | |
| 10 | `313893022817321009` | 13 | 17%, 124 days, i and r | eclipsing pair, period not shown | likely | C |
| 11 | `313831458469838911` | 14 | 35%, 5 days, g and i | eclipsing pair, 0.404, 0.673 or 2.019 days | pair sure, period open | C |

- **A**: the brightness in Rubin's next data release, measured again with the star's own motion.
- **B**: brightness from a smaller telescope on such a night, or from Rubin itself in blurred images. ZTF shows 3 and 5
  steady for seven years.
- **C**: some hours of measurements at the time that the period predicts, or spectra that show two stars moving.
- **D**: a spectrum, and ZTF's next releases.

## Where the numbers come from

- **By the script.** [`tools/check/rubin_dips.py`](../../tools/check/rubin_dips.py) repeats the comparison with chance
  (`chance`), the faint exposures of all 18 stars and the periods (`dips`), the light in ZTF (`older`), how much bright stars lose
  and the moved place (`bright`), and where on the chips light is lost (`chips`). It uses only Python's standard library and shares
  no code with the program. It asks [Fink](https://api.lsst.fink-portal.org) for the 18 stars, [SNAD](https://db.ztf.snad.space)
  for ZTF's release 24, [ALeRCE](https://alerce.science) for alerts and [MAST](https://catalogs.mast.stsci.edu) for Pan-STARRS.
  `bright` and `chips` need the 4,178 light curves that the search kept.
- **By hand, once.** The pictures (Fink's cutouts: the exposure, the reference picture and their difference); the
  colours, distances and motions from [Gaia DR3](https://gea.esac.esa.int/archive/); the catalogues of variable stars;
  which of several periods fits best for 10 and 11; the shuffled nights for the periods; the dead amplifiers over all exposures.
- **The search itself** was run again from its saved answers for the nine strips with the open dips. The reports came
  out the same, byte for byte.
- **Catalogues of variable stars.** VSX, the periodic stars of ZTF and of Catalina, ASAS-SN, ATLAS and Gaia's own tables
  list none of the 11 within 5″. They do list the known ones among the seven explained.
- **Did not answer or was not asked.** SIMBAD did not answer us, so all we have of it is what Fink passes on: none of
  the 11. The archive with older exposures of the southern stars (NOIRLab's) did not answer in time. TESS, and the light
  curves of ASAS-SN and ATLAS, were not asked.

All changes are given against the star's middle brightness in that band. Magnitudes are AB. MJD 61172 is 2026-05-12.

## What chance gives

The reports count how many dips come up if the nights are put in random order. Added over the 16 strips:

| | Found | Nights shuffled |
|---|---:|---:|
| Dips | 18 | 11.9 |
| Dips that no check explains | 11 | 7.2 |

For 11 open dips or more the chance is 1 in 9, and for all 18 it is 1 in 16. That is weak. **Up to two thirds of such a list is
what scatter and bad nights give by themselves**, and no single dip means anything until somebody has looked at it.

The shuffled nights are no pure chance either. Eclipses are real and come at any time, so they also pass with
the nights shuffled. Sharp nights come one after the other: the dips of 2, 3 and 5 all rest on MJD 61172 to 61180.
Shuffling takes such nights apart, so this control cannot count what they do.

## Stars too bright for the camera

This is the main weakness that we found ([issue 126](https://github.com/0xRowdy/the-search/issues/126)). In a sharp
image the light falls on fewer pixels, and those in the middle fill up. The share of exposures in which a star loses
more than 10%, by how wide its image is:

| | 0.7″ | 0.8″ | 0.9″ | 1.0″ | 1.1″ | 1.2″ and more |
|---|---:|---:|---:|---:|---:|---:|
| r, brighter than magnitude 16.5 | 52% | 36% | 19% | 10% | 8% | 4% |
| i, brighter than 16.5 | 39% | 15% | 6% | 3% | 4% | 3% |
| z, brighter than 16.0 | 45% | 27% | 12% | 4% | 3% | 2% |
| the same bands, more than 1.5 magnitudes fainter | 1% | 1% | 1% | 1% | 1% | 1% |

**That is close to what Rubin itself expects.** The formula in Rubin's own
[rubin_sim](https://github.com/lsst/rubin_sim/blob/173a90b0d8917076b1dcc4f16d39aaa4fa8b66ef/rubin_sim/maf/stackers/general_stackers.py)
(`SaturationStacker`), with the numbers of [SMTN-002](https://smtn-002.lsst.io) and exposures of
[30 seconds](https://survey-strategy.lsst.io/baseline/changes.html), says from which magnitude a pixel is full. It depends on how many
electrons fill one. For images of 0.7″:

| Electrons in a full pixel | r | i | z |
|---|---:|---:|---:|
| 102,000, measured on the sky for one kind of chip (e2v, [arXiv:2606.31806](https://arxiv.org/abs/2606.31806), Table 2) | 16.7 | 16.5 | 16.1 |
| 120,000, about the middle of the 117,000 to 129,000 for the other kind (ITL) | 16.5 | 16.3 | 15.9 |
| 150,000, what the formula itself assumes | 16.3 | 16.1 | 15.7 |

For images of 1.0″ all are 0.8 brighter. The LSST Science Book had 15.8, 15.8 and 15.3 for 15 seconds, and 30 seconds add 0.7 to 0.8
([arXiv:2111.10172](https://arxiv.org/abs/2111.10172), section 5). **Being brighter than that explains nothing by itself:** of the stars
in the first rows with five or more exposures sharper than 0.8″, 11 of 50 in i and 4 of 39 in z never lost 10%.

**The check "saturation" cannot see it.** It reads a flag that only an alert carries. These exposures sent no alert: of
the faint exposures that make up 2, 3 and 5, none did. And of 3,391 alerts from stars this bright (r and i 15.5 to 16.5,
z 15 to 16) only 9 have the flag. The check of the camera compares with the nearest stars, and nearly all of those are
fainter and lose nothing. A newer version of the program also asks how bright the star is and how sharp the images were
([note 10](10-sky-channel.md#stars-too-bright-for-the-camera)). Of the dips on this page that explains number 2.

What does show it is a comparison with stars about as bright in the same exposure:

| Exposure | Band, width | The star | As faint among stars like it | Among stars 2 to 4 magnitudes fainter |
|---|---|---|---:|---:|
| MJD 61172.0047 | z, 0.69″ | number 2: −67% | 8 of 8 | 2 of 247 |
| | | number 3: −14% | 16 of 48 | 0 of 189 |
| | | number 5: −59% | 18 of 27 | 1 of 235 |
| MJD 61178.0051 | z, 0.85″ | number 2: −45% | 4 of 9 | 6 of 252 |
| | | number 5: −39% | 4 of 28 | 6 of 241 |
| MJD 61179.9916 | r, 0.77″ | number 2: −66% | 8 of 17 | 0 of 149 |

"As faint" is a loss of over 15%, and for number 3 of over 8%.

## The edges of the chips, and four dead amplifiers

In 0.5% of all measurements a star loses over half of its light. We drew 148 exposures by lot and worked out where on the chip each
star was, from alerts of the same exposure, which carry their place on the chip:

| Place on the chip | Measurements | Lost over half |
|---|---:|---:|
| less than 4 pixels from an edge | 123 | 100% |
| 4 to 6 pixels | 79 | 92% |
| 6 to 8 pixels | 88 | 14% |
| 8 to 10 pixels | 94 | none |
| on one of four dead amplifiers | 46 | 96% |
| elsewhere | 61,978 | 0.08% |

**The edges and those four amplifiers make 84% of all such losses** (252 of 301). The review found 83% in 391 exposures of its own
choice. The dead amplifiers are on chip 22 (x below 512, lower half), 117 (x below 512, upper half), 178 (x from 3563, lower half) and
186 (x from 2036 to 2548, upper half). In 3,216 exposures 1,028 of 1,103 measurements there lost over half. The one on chip 186 gives
light again since MJD 61392 (2026-12-18). The places are good to less than a pixel where the chip itself has alerts.

No alert is closer than 10 pixels to an edge. So Rubin leaves that border out when it looks for alerts, but its forced photometry
measures there as anywhere else. The brokers pass on the number of the chip for every measurement (`r:detector` at Fink), but the
place on it only for alerts. Such an exposure therefore looks like a star that is gone, with small errors and no warning.

## Star by star

**1.** `170028485864587376`, magnitude 18.2 in r. The dip is one exposure in i with −3.9% (MJD 61371.27), one with −3.2%
(61375.16) and r between them with −1.4%. In g it was faint on the same two nights: −3.9 and −3.2% on the first, −2.0% on the
second. That speaks against scatter of the measurement alone. In the two exposures in i 18 of 75 and 11 of 95 stars about as bright
also lose over 2%, and so do 31 and 15 of 225 fainter ones. The difference picture shows a dark middle with a bright ring, as two
pictures of different sharpness do, and no missing point of light. Nothing repeats. It is the weakest of the 11.

**2.** `313985345528004656`, 16.0 in r and 15.2 in z. On MJD 61172, 61178 and 61180 it loses 16 to 67% in r and z. In u,
which it does not saturate, it is within 2% of its usual light 3 minutes before the exposure in r of 61178, and 4%
brighter 3 minutes after those of 61180. In images sharper than 0.9″ it lost over 8% in 28 of 60, in the others in 48 of
379. The nights of the dip are explained by that.

*The star itself has been fainter since 2024.* ZTF's release 24 shows it 0.16 magnitudes fainter in r and 0.21 in g after MJD
60560 than before 60400. Three stars within an arcminute, on the same part of the same chip, stay within 0.004. In April and May
2024 it went back and forth, and since September 2024 it has stayed faint. ZTF's alerts, all compared with the same reference
image, had it still 0.1 fainter in December 2026 than in 2020, though a little brighter again than in early 2025. Rubin sees nothing of
this, for it began in February 2026. Since then the star has been steady within 2% in g, r and y, apart from images in which it is too
bright and three failed exposures with a normal one within a minute. Pan-STARRS had it about as faint from 2010 to 2014 as it is now,
as far as one neighbour of similar colour tells. So it may be the years from 2018 to 2024 that were unusual. A star with spots that
come and go over years does this, and so does dust. More in [issue 130](https://github.com/0xRowdy/the-search/issues/130).

We first took it for a second eclipse, with a period of 0.9985 days. That was wrong: the period is the rhythm of ZTF's own nights,
and all 90 exposures over 0.12 fainter came after MJD 60391, none of 1,068 before.

**3.** `170032912155541564`, 16.1 in i and z. It loses 9 to 25% on MJD 61151.03, 61172.00 and 61178.98, only in images
sharper than 0.9″: in 7 of 37 of those, and in none of 160 others. In u and g it is at its usual light 3 and 10 minutes
after the exposures of 61151. In ZTF it is steady over seven years: 940 exposures in r scatter by 0.017 magnitudes, as
much as their errors. What keeps this at "likely": in the two exposures of 61151 only 1 of 51 stars like it lost as
much. Two exposures in u lost 76 and 98%, with the next one normal within a minute. There the star
lay 6 and 2 pixels from the edge of a chip.

**4.** `313875416844075106`, a red dwarf (Gaia's G 18.4, absolute 9.2). It loses about half of its light in r, i, z and
y alike, in all exposures of a row, along one smooth curve. Folded with 0.51924 days 11% of the scatter is left, with a usual period
85%. The faintest exposures in ZTF, up to six years older, fall into the same eclipse with 0.51923 days. Half a turn away nothing
happens (12 exposures, −1 to +4%), so with this period the companion would have to be dark and about as large as the star. Two
similar stars with twice the period, 1.0385 days, are more ordinary, and both halves of that period do show the eclipse: three times
in the even turns, six in the odd ones. The picture shows the star in its place, and a clean dark point in the difference.

**5.** `313985345560510491`, a red dwarf of 15.6 in z and 16.2 in i. In z it loses 39 to 59% on MJD 61172.00 and
61178.00, and in i 22 and 25% on 61178.98. In z it did so in 10 of 19 images sharper than 0.9″ and in none of 64 others.
In r there is one exposure with −72%, and 40 seconds later −3%. In the first the star lay 6
pixels from the edge of a chip. ZTF has 952 exposures in r over seven years, none more
than 0.09 magnitudes fainter.

**6.** `313888627065094216`, a red dwarf of 19.9 in r. It is flat except for two dips half a turn apart, 15 and 11%
deep, in all bands. The period is 0.33066 days (16% of the scatter is left), or 0.6613 if every second pair of dips
differs. ZTF's errors are too large to see it.

**7.** `313875416100110385`, a red dwarf at 190 parsecs that moves 0.10″ a year. It is 5 to 9% fainter in g and r in
nearly every exposure from MJD 61388 to 61393, on many parts of the camera and in sharp and blurred images. Between two
exposures on 61382 the place at which Rubin measures it moved by 0.116″. The difference picture shows a bright and a dark spot side
by side, as for a star that has moved, and how much of each is counted depends on the place ([issue
127](https://github.com/0xRowdy/the-search/issues/127)). But that is too little. Since 61350 the middle change is −3.3% in g and
−2.0% in r at the old place, and −7.5 and −5.8% at the new one. With the star's motion in Gaia, images of their real width and a
reference image of about MJD 61024, the move predicts a step of −1.6% in both, not −4.2 and −3.8%. (We do not know the date of that
image. 50 days more or less change the step by less than half a percent.) In 15 images in r blurred to over 1.8″ the place hardly
matters (−0.7% predicted), and there the star is still 4.9% fainter, while the middle of the stars around it stays within 0.2%.
About half of the loss that the move does not explain came slowly: in r the star was 2.1% faint by MJD 61381. The other half, again
about 2%, came within a week of the move. Spots on the star would do the first. The timing of the second leaves room for a fault of the
measurement that we do not understand. So it is open.

**8.** `313893021760356431`, 19.5 in r. [Note 10](10-sky-channel.md) has it already, with 0.96977 days from ZTF. Our own
search in Rubin's measurements alone gives 0.96978. Half and twice that fit nearly as well.

**9.** `170028488501755932`, a red dwarf of 17.8 in g and 16.5 in r, the "99% for 12 days". Every exposure of those days:

| MJD | | | |
|---|---|---|---|
| 61343.1411, 61343.1413 | g | −82%, −92% | 5 and 4 pixels from the edge of chip 94 |
| 61343.1433, 61343.1436 | i | +39%, +41% | 3 minutes later |
| 61344.1851 | r | −1.5% | |
| 61349.2261, 61349.2285 | g, i | −0.7%, +34% | |
| 61350.2240, 61350.2300 | r, z | −2.9%, −25% | |
| 61351.2252 | i | +29% | |
| 61352.3264, 61352.3455 | r | −1.3%, −0.3% | |
| 61353.2182 | i | +22% | |
| 61353.2555 | r | −99% | on the dead amplifier of chip 117 |
| 61355.2376, 61355.2414 | i, g | −24%, −1.6% | |
| 61356.2235, 61356.2259 | r, z | −11%, −39% | images of 0.67 and 0.76″: too bright for the camera |
| 61357.2271, 61357.2293 | g, i | −0.7%, +35% | |

In i and z it is too bright for most sharp images. That pulls the middle value down, so there "above" is its full light. None of
the failed exposures sent an alert, so there is no picture. In g and r it is as bright as in the [Dark Energy
Survey](https://arxiv.org/abs/2101.05765) years before (17.8 and 16.4).

*Why the search took this for a dip.* It uses the first exposure of each night, and it wants three faint nights. It had one in g
(61343) and one in r (61353). The third is r on 61356, −11% in the sharpest image. Without that one exposure the search finds no
dip here ([issue 128](https://github.com/0xRowdy/the-search/issues/128)).

**10.** `313893022817321009`, 19.6 in r. The dip of 124 days is made of single exposures. But on most nights with many
exposures the star gets 9 to 12% fainter and recovers, each time for about an hour. The best periods lie near 0.251 and
0.502 days, and a quarter of the scatter is left. The picture shows one clean dark point. The star looks double in that
exposure alone, not in the difference, so we take that for the shape of the image.

**11.** `313831458469838911`, a red dwarf (G 18.1, absolute 8.5). Two eclipses, one of 45% and one of 20 to 28%, deeper
in z than in r, as with a cooler companion. They come 1.0096 days apart by turns. That leaves several periods: 0.404,
0.673 and 2.019 days all give one smooth curve. The script, which only asks for little scatter, also lists shorter ones,
which mix the two eclipses. The picture shows the star, and a clean dark point in the difference.

**How sure are the periods?** For each star we tried about 100,000 periods from 0.2 to 2.2 days, and did the same after putting the
nights in random order, a hundred times, with each night kept whole. The review did the same with its own code (55,000 periods, 75 rounds).

| Star | Scatter left | Best of 100 shuffled rounds | The review: real | The review: best shuffled |
|---:|---:|---:|---:|---:|
| 4 | 0.11 | 0.27 | 0.13 | 0.32 |
| 6 | 0.17 | 0.47 | 0.14 | 0.52 |
| 8 | 0.15 | 0.22 | 0.15 | 0.27 |
| 10 | 0.27 | 0.27 | | |
| 11 | 0.12 | 0.11 | | |

So the periods of 4, 6 and 8 are real. Those of 10 and 11 are not shown by this test. That 11 is a pair we see from its smooth
way into and out of eclipse on several nights.

## The seven that count as explained

| LSST | Strip | The program's reason | Do we agree? |
|---|---:|---|---|
| `170028488523776047` | 1 | known variable; also "seeing" | Yes to the first: an eclipsing pair in VSX, 0.2045 days, and Rubin's light repeats with it. No to the second: it is also faint on nights with similar images because it eclipses then too |
| `170028514128429096` | 3 | known variable; also "seeing" | In part. It is a known eclipsing pair (0.4163 days), but most of this dip is a star of 15.7 in r on the sharp nights of MJD 61172 to 61180. In u and g it did lose 11 to 18% on 61172.98 |
| `313853517437599815` | 7 | known variable | Yes. VSX has 1.3284 days, and in z only 8% of the scatter is left |
| `313985345018920985` | 7 | known variable | Yes. VSX has 3.3425 days, and in g only 8% of the scatter is left |
| `313761042215206924` | 11 | known variable | Yes. VSX has 0.3000 days, and in g only 4% of the scatter is left. Its loss of 84% on 61349 is one more exposure at the edge of a chip |
| `170028486629523616` | 12 | bad subtraction | Yes. It is a loss of 2%, which means nothing in either case |
| `170028485827362846` | 13 | known variable | Right to reject it, for the wrong reason. The star varies by about 0.2 magnitudes in Gaia, but a loss of 62% at 15.4 in z is most likely saturation: in one exposure in r (−78%) all 8 stars like it lost over 25% |

## What this says about the search

- **Five of 11 are real changes of a star, and all five look like eclipses.** The check for eclipses needs about 11
  separate faint times and could run for none of them. Yet for three of the five the period is in Rubin's own measurements, if all
  bands are searched together.
- **Four of 11 are faults of the measurement.** Each could have been seen in the same data: from stars as bright in the same
  exposure, from another band minutes away, or from the place on the chip. Stars 1 and 7 are undecided.
- **The edges of the chips and four amplifiers make most of the failed exposures.** The program does not know these places
  ([issue 128](https://github.com/0xRowdy/the-search/issues/128)). When this was written it used such exposures like any others. Since
  [#135](https://github.com/0xRowdy/the-search/pull/135) it leaves out most of them, because another exposure minutes away shows the
  star: 242 of the 252 above ([note 10](10-sky-channel.md#exposures-that-failed)).
- **For each of the 11, 10 to 12 of the 16 checks could not run.** Six of the 16 need three nights that are faint as a whole (the
  camera, satellites, too few points, seeing, an off-centre measurement and the reference image), and most of these dips have fewer.
  Others need alerts from those nights, or many more nights. That is why the dips are open, and not that they stand out.
- **"Known variable" can hide another cause.** For two of the seven it was right about the star and not about the dip.
- **A slow change that began before Rubin did is out of reach.** The program asks no older survey about the stars that it searches,
  so it could not see that star 2 has faded.
- **What this does not show.** We looked only at what the search found. How much it misses is in the reports, and it is
  a lot for short dips: of 100 made-up dips of 10% that last 3 days it finds 2 to 7, depending on the strip.
