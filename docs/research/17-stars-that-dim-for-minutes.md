# 17. Three stars in Rubin's deep fields that dim for minutes

`the-search sky` takes one brightness for each night, so it cannot see a star that dims for minutes. A [review](https://github.com/0xRowdy/the-search/pull/135#issuecomment-8159405384)
found three stars that seem to do that ([issue 137](https://github.com/0xRowdy/the-search/issues/137)). We looked at them by hand, from the
raw rows and without the program. Done on 2026-12-28 by one AI agent, and mended the same day after
[another one reviewed it](https://github.com/0xRowdy/the-search/pull/139#issuecomment-8161787379).

**In short.** All three are most likely a white dwarf that goes behind a red dwarf, again and again. That is an ordinary pair of stars.
Nothing here is a sign of life. [Euclid's infrared spectra](#what-do-euclids-spectra-show) show the red dwarf in all three. We know of no spectrum in
visible light, which would show the white dwarf.

| | LSST | Lost in g, r, i, z | How long | Period | How sure |
|---:|---|---|---|---|---|
| 1 | `313756673090519086` | 99, 85, 55, 33% | 13 minutes | 0.13683657 days (3.28 hours) | period and red dwarf sure, white dwarf very likely |
| 2 | `313677516795543648` | 86% in g, 23% or more in i | 9 minutes | open: 5.0005 days divided by a whole number, most likely 0.38 to 0.83 days | eclipses and red dwarf sure, white dwarf likely |
| 3 | `170028497739186335` | 100, 84, 48, 33% | 8 to 10 minutes | 0.074328 days (1.78 hours) | period and red dwarf sure, white dwarf very likely. Whether gas flows is open |

- **Star 3 is at least as likely a cataclysmic variable at rest as a quiet pair.** Its red dwarf has [the size](#how-large-is-the-red-star-of-star-3) from which
  gas flows over to the white dwarf, or nearly. Little can flow now.
- **Star 1 was seen in eclipse eight years ago too.** On 2018-01-15 the camera DECam had it 44% fainter in r, and two minutes later 96%
  fainter in g.
- **We know of no earlier report of any of the three.** Where we looked is [below](#are-they-known). SIMBAD itself did not answer.
- **Nothing else in the 16 strips looks like them.** Of 4,178 stars, only these three lose over half of their light in three or more
  exposures in a row and have their normal light within an hour.
- **The exposure in g on MJD 61351 that the first review names is no eclipse of star 2.** The star lay 3 pixels from the edge of a chip.

## Where the numbers come from

- **By the script.** [`tools/check/minute_dips.py`](../../tools/check/minute_dips.py) repeats the periods, chance and colours (`stars`),
  the comparison with all strips (`alike`), the places on the chips (`places`), the picture of 2018 (`older`), Euclid's spectra (`spectra`) and
  the numbers for a search (`plan`). It makes its own light curves from the answers of [Fink](https://api.lsst.fink-portal.org) that the search kept. Places come
  from [ALeRCE](https://alerce.science), 2018 from [NOIRLab](https://datalab.noirlab.edu).
- **By hand, once.** The catalogues, Gaia's scatter, Euclid's single visits, and the star that fails so often.
- **Addresses and SHA-256** are in [the last section](#the-data). The script compares them.
- **The light** is that of [note 10](10-sky-channel.md): the star in the reference image plus the change on the difference image. Losses
  are against the star's middle brightness. Magnitudes are AB. Periods use times at the Sun, on the clock TAI.

## The exposures

Each exposure lasts 30 seconds, and on nights with many the next one of the same star comes after 75 seconds.

| Star | MJD | What was seen |
|---:|---|---|
| 1 | 61090.06 | the whole eclipse: i −27, −55, −55, then g −100, −99, −101, −22% |
| | 61091.02 | i −36%, on the way out |
| | 61091.15 | r −49, then seven of −85 to −87% |
| | 61096.08 | z ten of −32 to −33%, with the way in and out |
| | 61097.12 | i −23%, on the way in or out |
| | 61105.12, 61349.23, 61355.25 | g −98, i −57, i −54% |
| 2 | 61091.07 | g −90, −74, −43, −6%, on the way out |
| | 61096.07 | g −11, −46, −74, four of −85 to −86, −71% |
| | 61401.10 | i −23%, alone on its night |
| 3 | 61096.07 | g five of −64 to −68%, measured 0.48″ beside the star, where 67% of a change shows. So all of the light was gone |
| | 61349.08 | g −100% |
| | 61349.23 | g −67% on the way in, and i −48% three minutes later |
| | 61355.25, 61393.23 | i −48% both times |
| | 61382.16 | r −84, z −33% |

**They are not failed exposures.** The 53 exposures over 22% faint lie on many chips: those of star 1 on 19 and 106 pixels or more from
an edge, of star 2 on 8 and 31 or more, of star 3 on 12 and 17 or more. None is on a dead amplifier. Of the other stars around them in the same
exposures 19 of 1,452 lost over 20%.

**Eight other exposures are failures,** and are left out: one of star 1, four of star 2, three of star 3. All eight lie within 8 pixels of an
edge.

**Star 2 lost 90% once and 86% once,** though its light should be the same whenever the white dwarf is hidden. That is a weak riddle. The survey states
an error of 0.4%, but in g the star really scatters by 1.9%, and the 156 stars about as bright by 1.7%. So the two differ by twice the scatter.

## The periods

We tried every period from 0.055 to 2 days. One fits if all faint exposures fall within 20 minutes of each other and no normal one falls
between them. For chance we gave each night the date of another one and tried again.

| | Star 1 | Star 3 |
|---|---|---|
| Exposures in eclipse, and normal | 25, 382 | 12, 232 |
| Periods that fit | 0.136836 days, and twice that | 0.074327 days only |
| Rounds with shuffled nights in which any period fits | 0 of 400 | 1 of 400 (the review of this note: 4 of 1,900) |
| Scatter that is left outside the eclipses with this period | 17% | 11% |
| The same for the best other one of 44,134 periods without a gap | 26% | 22% |

**The last two rows are a second test that does not use the eclipses.** From 0.055 to 2 days the period of the eclipses comes out best for both stars. Both
change all the time, in step with the eclipses:

- **Star 1** changes once a turn, by 3 to 7% to either side. It is brightest half a turn after the eclipse, when we see the side of the red
  star that the white dwarf heats.
- **Star 3** changes twice a turn, by 14 to 15% in i and z. That is what a red star does that its companion pulls out of shape. Without the
  exposure of MJD 61349.08 the period is the same, but chance then finds one in 7 of 200 rounds.

Twice the period of star 1 is wrong: the star was in eclipse on MJD 61091.02 (36% fainter in i, 6 minutes from the middle) and one turn later on
61091.15. The script's limit of 40% in i leaves the first one out.

**2018 sharpens the period of star 1, but does not test it.** Between that eclipse and those of 2026 lie 21,786.8 to 21,787.1 turns, so 21,787. Any other
moment would give a whole number in nearly 4 of 10 cases. The period is then 0.13683657 days, give or take 0.00000005. The other 21 exposures of DECam,
from 2013 to 2018, show normal light, and none is due within 19 minutes of the middle of an eclipse. Eclipses come at the Sun at MJD 61114.4188 and 61253.4227 for stars 1 and 3, plus whole periods.

**Star 2 has only three moments.** Its two eclipses in g are 5.0004 days apart. The exposure in i comes 61.00 times that later, and
23% is close to the 28% that we expect there. Any other moment would fit as well in at most 24 of 100 cases, and in at most 11 for the periods that we keep. All other
exposures leave 17 periods, from 0.185 to 5 days. Two estimates narrow that down:

- Up to 0.31 days the red star would be pulled out of shape and change by 1% or more twice a turn. The star is steady within 0.3 to 0.6%.
- From 1.7 days the stars would be too slow for the way in and out of eclipse. The best shape is off by 4% of the light or more, and by 2%
  for the shorter ones. We tried radii of 0.011 to 0.020 Suns for the white dwarf and 0.25 to 0.40 for the red one.

That leaves 0.385, 0.417, 0.455, 0.556, 0.625, 0.714 and 0.833 days, and perhaps 1.25.

## Do the colours fit?

The light that goes in an eclipse is that of the hidden star, and the light that stays is that of the other one.

| | Star 1 | Star 3 | A model or a usual star |
|---|---|---|---|
| Hidden star: g−r, r−i, i−z | −0.36, −0.30, −0.36 | −0.04, −0.27, −0.47 (z ± 0.2) | white dwarf of 20,000 K: −0.37, −0.31, −0.31; of 10,000 K: −0.06, −0.14, −0.19 |
| Ultraviolet minus g: FUV, NUV | −0.70, −0.34 | no FUV, 0.65 ± 0.25 | 20,000 K: −0.76, −0.41; 10,000 K: 3.8, 0.91 |
| Absolute g | 10.2 (601 to 872 parsecs) | 12.5 (342 to 451 parsecs) | 10.6 and 12.2 |
| The other star: r−i, i−z | 1.49, 0.73 | 1.99, 0.91 | red dwarf M4: 1.51, 0.84; M5: 1.91, 1.05 |
| Its absolute i | 11.0 | 12.3 | M4: 10.5; M5: 11.8 |
| Least radius of the red star, in Suns | 0.22 | 0.18 (0.15 to 0.19) | M4: 0.27; M5: 0.20 |

- **Star 1** fits a white dwarf of about 20,000 K and an M4 dwarf.
- **Star 3** fits a white dwarf of 9,000 to 11,000 K and an M5 dwarf.
- **Star 2** was seen in eclipse in one colour only, so this is weaker. The hidden star has an absolute g of 10.6, and its ultraviolet fits
  16,000 K. If that is right, the other star has r−i 1.29 and i−z 0.63, as an M3 dwarf (1.33, 0.70). Euclid's spectrum fits M4 better. The eclipses should
  take 62% in r, 28% in i and 14% in z.

*Sources.* White dwarfs: [Bergeron's tables](https://www.astro.umontreal.ca/~bergeron/CoolingModels/) (hydrogen, log g 8), of 2026-05-01. Red dwarfs: [Kraus and
Hillenbrand 2007](https://arxiv.org/abs/0708.2719), Table 5, and the radii of [Pecaut and Mamajek](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt).
Both are for the filters of SDSS. We did not convert them to Rubin's, and took no dust away. Ultraviolet: GALEX (VizieR II/335). Distances: 1 over Gaia
DR3's parallax (1.41 ± 0.26, 1.75 ± 0.16 and 2.57 ± 0.36 mas). The least radius assumes 0.6 Suns for the white dwarf, and 0.23 and 0.16 for the red ones.

### What do Euclid's spectra show?

The stars lie in Euclid's Deep Field South. Its spectra of all three, from 1.2 to 1.9 micrometres, are public in the releases Q1 and DR1. We had missed them, and the
review of this note found them. We took off the light that the white dwarf should give there, and compared the rest with 12 dwarfs of the [IRTF library](https://arxiv.org/abs/0909.0818).

| The longest spectrum of each | Star 1 | Star 2 | Star 3 | Known dwarfs |
|---|---:|---:|---:|---|
| Exposure | 4,397 s | 23,635 s | 23,085 s | |
| Light that water takes at 1.4 micrometres | 9% | 11% | 16% | M0 to M3: −1 to 4%; M3.5: 7%; M4 to M6.5: 10 to 15%; M7: 23% |
| How far known dwarfs of M3.5 to M6.5 are off | 5.3 to 6.2% | 1.5 to 3.5% | 2.6 to 4.6% | |
| Those of M0 to M3, and M7 | 5.8 to 8.1% | 3.9 to 6.1% | 4.5 to 8.0% | |
| Hydrogen at 1.282 micrometres, in Å (below 0: it shines) | 2.9 ± 2.6 | 1.3 ± 1.3 | −0.3 ± 1.5 | −0.5 to 0.7 |

- **They show a red dwarf of about M3.5 to M6.5 in each.** For star 1 this is weak, as its spectrum is noisy.
- **They cannot show the white dwarf.** It should give only 3 to 10% of this light. They also add up many hours, so they say nothing of the orbit or the masses.
- **They show no gas that shines.** The two short spectra of star 3 have −9.5 and −4.1 Å at the hydrogen line, but in them places without a line scatter by 3.7 and
  3.1 Å. Ten single visits give 0.1 ± 0.9 Å on average.

### How large is the red star of star 3?

**It fills the space from which gas flows over to the white dwarf, or nearly.** The sign is its wave twice a turn. We computed how much a star changes that is
pulled out of shape. In brackets is the most, with the darkening by gravity of hot stars in place of that of red dwarfs.

| Half the wave's height, of the red star's own light | Seen | It fills that space | 95% of that size | 90% | 80% |
|---|---:|---:|---:|---:|---:|
| i | 27 ± 2% | 21% (41) | 17% (34) | 13% (27) | 8% (17) |
| z | 23 ± 1% | 17% (28) | 13% (22) | 10% (18) | 6% (11) |

- **So it has at least 90 to 95% of that size,** even with the strongest darkening, but only if the wave comes from the red star's shape. Spots, or light from gas on a
  magnetic white dwarf, can also change twice a turn.
- **One thing we cannot explain.** With the usual darkening not even a star that fills the space changes enough. A smaller star makes it worse.
- **So a cataclysmic variable at rest,** or a pair shortly before or between such times, is at least as likely as a quiet pair.
- **Its type alone does not show this.** A usual M5 dwarf (0.20 Suns) would be too large for the 0.18 that fit, but one of M5.5 (0.16) would not.
- **Little gas can flow now.** All light in g goes within about a minute, so it comes from something small. Euclid sees no hydrogen line. eROSITA's
  [first survey](https://arxiv.org/abs/2401.17274) has no X-rays there, though it was a short look. And the Dark Energy Survey had the star as bright between 2013 and 2019: g 20.47 and r 20.26, now 20.41 and 20.27.

### What else could it be?

| Cause | Star 1 | Star 2 | Star 3 |
|---|---|---|---|
| Failed exposures | no: chips, neighbours, several nights | no: two eclipses, smooth ways in and out | no: as star 1 |
| A neighbour | no: Gaia's nearest is 19″ away | no: 25″ | no: 14″ |
| A hot subdwarf in place of the white dwarf | no: those have an absolute magnitude of [about 5](https://arxiv.org/abs/1810.09321), the hidden star 10.2 | no: 10.6 | no: 12.5 |
| Two usual stars | no: the hidden star is as blue as a hot star, and far too faint for one | no, for the same reason | no, for the same reason |
| Two white dwarfs | no: what stays is red | no: the star is too red in i and z | no: what stays is red |
| A pair in which gas flows to the white dwarf | unlikely: smooth light outside | unlikely: steady within 1% in r, i and z | at least as likely as a quiet pair |
| Something dark in front of the star | no: it would not take blue light alone, nor keep time with the rest of the star's changes | very unlikely | no: as star 1 |

**What would settle it:** spectra in visible light that follow each pair through a turn, and for star 2 one eclipse more, best some hours in g on two or three nights.

## Are they known?

| Where | What it says |
|---|---|
| VSX, asked at AAVSO within 3′ | none of the three |
| SIMBAD | did not answer, neither in Strasbourg nor its copy at Harvard. Fink passes on no entry |
| Gaia DR3 | none in the tables of variable stars or of pairs. In its single measurements stars 1 and 3 scatter more than nine in ten stars as bright, star 2 does not |
| White dwarfs in Gaia ([Gentile Fusillo et al. 2021](https://arxiv.org/abs/2106.07669)) | star 1 is listed with a chance of only 8.5% to be one, which is what a pair looks like. 2 and 3 are not listed |
| ZTF, and SNAD's copy | cannot see them: they are at declination −47 to −49, and ZTF ends near −30 |
| DECam, [NSC DR2](https://arxiv.org/abs/2011.08868) | star 1 in eclipse in 2018. For 2 and 3 its database was overloaded each time we asked, and it has 45 measurements of star 3 |
| Euclid | spectra of all three. Its [search for companions of white dwarfs](https://arxiv.org/abs/2611.36036) does not name them, says the review of this note |
| eROSITA's first survey, within 30″ | none of the three (J/A+A/682/A34) |
| Lists at VizieR, within 5″ | none of the three: [cataclysmic binaries](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/cb) (Ritter and Kolb), pairs like these in SDSS (J/MNRAS/458/3808), ASAS-SN (II/366), large changes in Gaia (J/A+A/648/A44) |
| Papers | a web search for their names and for such pairs in Rubin's deep fields found none. The lists that we know of ([ZTF](https://arxiv.org/abs/2105.14028), [43 more](https://arxiv.org/abs/2302.11392)) are of the northern sky |

## Is there more like this?

We took every star of the 16 strips and looked for rows of exposures in one band that all lost over half. "Normal within an hour" means a loss under 10%
before or after. For the control the exposures of each night were put in another order.

| | Stars | Not in VSX | Shuffled | Shuffled, not in VSX and not these three |
|---|---:|---:|---:|---:|
| 3 or more in a row over 50% | 9 | 4 | 9.7 | 3.5 |
| the same, normal within an hour | **3** | 3 | 4.0 | 2.2 |
| the same, only where the star cannot fill a pixel | **3** | 3 | 2.7 | 1.3 |
| 4 or more, normal within an hour, cannot fill a pixel | **3** | 3 | 0.7 | 0.0 |
| 4 or more over 30%, the same | 12 | 5 | 5.2 | 0.7 |
| 4 or more over 50%, the same, but in a row over all bands | 4 | 3 | 0.08 | 0.06 |

- **The three are these three each time.** The other six of the nine are five variable stars of VSX and star 9 of [note 16](16-rubin-dips-by-hand.md), which
  is too bright for the camera in i.
- **Three in a row is not enough by itself.** Shuffled nights give as many. Four in a row is.
- **The last row is the rule that we propose for a search.** The fourth star is a pair of VSX.
- **At 30%** the two others that are not in VSX are the pairs 4 and 11 of note 16.
- **Three more stars have the colours of such a pair** but no eclipse: LSST 313761042352046168, 313765480691138763 and 170032899824812167. The second
  changes by 11% in i, as star 3 does. If two such stars circle each other, most do not pass in front of each other as seen from here.

**A star that fails more than any other.** LSST 170028485846761595 lost over half in 37 of 432 exposures, nearly always one at a time. For a usual star it is
one in 220. We know its place in 276: it was faint in 29 of 96 within 310 pixels of an edge, in 2 of 44 up to 500 pixels, and in none of 136
farther in. So it is the measurement and not the star. We do not know what goes wrong there. The edge itself (8 pixels) explains only three.

## What a search would need

**These 16 strips are no longer unseen.** The limits below were chosen with the three stars known. They have to be written down before the search looks at
nights after MJD 61402.

- **Statistic.** For each star the longest row of exposures that all lost over half and over 5 errors, in the bands in which it cannot fill a pixel, with a
  normal exposure within an hour. A row of four is listed. A second step looks for a period, as above.
- **Tests.** One for each star: about 3,900 in 16 strips. If the order of its 321 exposures meant nothing, four failures in a row would come up in 0.003 of all
  stars together if a star has four of them, and in 0.04 if it has six. For three in a row it is 0.2 and more.
- **Why not the chance of [note 14](14-roman-dips.md) alone.** It takes star 1 (10⁻⁶) and star 2 (10⁻⁵), but star 3 would come up by chance 0.4 times: it has a
  row of 5, and 15 faint exposures in 246. The control counts better, because failures are not spread evenly over the stars.
- **Completeness.** Eclipses with the depth that such a pair has in each band have to be put into real light curves, and counted when they come back. The
  table below is not that.
- **Checks.** Dust and debris around a white dwarf, which also hide it for minutes but without one depth or period ([WD 1145+017](https://arxiv.org/abs/1510.06387)); the edge of a chip and dead amplifiers; stars too bright; another place of measurement; stars around it in the same exposures; catalogues of
  variable stars; a pair, from the period and the depth by colour. An asteroid or a satellite hides a star for seconds, so it cannot fill a row.
- **Known answers.** Star 1 with its period, and published pairs. ZTF rarely looks at a star many times in a row, so there only the period can be tested.
- **Control.** The exposures of a night in another order, as in the last row above.
- **Time.** The light curves are there already, so nothing more is downloaded. All 16 strips with 14 sets of limits and 25 to 100 shuffled rounds took 38 seconds in Python.

**What it would miss.** In 1,000 stars drawn by lot, a loss of so many minutes was put in at the real times of their exposures. The share with four exposures in a row
inside it, and in brackets three:

| Minutes | Once, at any time | Once, on its longest night | Every 1.5 to 6 hours | Every 6 to 24 hours | Every 1 to 5 days |
|---:|---:|---:|---:|---:|---:|
| 3 | 0.1% (0.1) | 14% (28) | 22% (42) | 9% (18) | 3% (6) |
| 5 | 0.1% (0.1) | 38% (59) | 51% (70) | 25% (36) | 7% (10) |
| 10 | 0.1% (0.1) | 68% (76) | 77% (80) | 41% (45) | 13% (16) |
| 30 | 0.2% (0.2) | 83% (85) | 85% (87) | 55% (59) | 18% (20) |
| 60 | 0.2% (0.2) | 81% (83) | 87% (89) | 59% (63) | 26% (27) |

This is the most that can be found. It is no completeness: it takes every loss to be deep enough in every band. Real pairs lose little in i and z, so there
it would find fewer. It would also miss:

- **anything that happens once.** A usual star was watched for 7.3 hours in all, in ten months;
- losses under half, and stars too bright for the camera;
- stars that have only a few exposures a night, and so nearly all of the sky outside the deep fields.

## The data

| What | Address | SHA-256 |
|---|---|---|
| Fink's answers, 366 files | `https://api.lsst.fink-portal.org/api/v1/fp` and `/sources`. The search kept the full address of each beside it, in the file `url-…` | each file is named by its own. That of the sorted names, one on a line: `d589511efd3551e8199ec3e1a05331e048a60be97289e84385840f7d58ea92ed` |
| Those with stars 1, 2 and 3 | the same, `/fp` | `1dbfc88146d45d6c642c96fbe038a1e4bbb74bfa2df18f3a9c81f38620ff2497`, `5a3189b5567e892389cfbd5d6e0e13c9e1f313b213e55e48525221c1fb1d0250`, `eab119970c3cb4617c14395e0cc489f25ca820bef802573ff26a4a77c6b5cf2b` |
| Places on the chips, two answers | `https://tap.alerce.online/tap/sync`, query in `places` | `37ec07b48360ad6a41374da4f68eb98526db8750be174d4a87434b94e3eba1c4`, `49a2dcc0fd6cd1cb5e2414d7acbd229fc3424410192e5e9fb6686e97d80eb335` |
| DECam, star 1 | `https://datalab.noirlab.edu/tap/sync`, query in `older` | `6cf6a91ce6d7eb9009d0e9cd3277ff017f76722c543cc16c47196f02678b2886` |
| Euclid DR1, star 1 | `https://eas.esac.esa.int/sas-dd/data?ID=dr1%20-626479903467729571&SCHEMA=dr1&RETRIEVAL_TYPE=SPECTRA_RGS` | `924536c6e35e29d58d9e04dd3451abd2a19e47f739a0bac7b65321a3303b80af` |
| star 2 | the same with `-633183042470018826` | `186d00ccd43c35b9093697a4581a422c72182a3c44676d61b8d1be7c207d91f5` |
| star 3 | the same with `-629288042485874443` | `1c7d3a5a5fc60ceebb75e322950115007baf93adb2c41f605a4298564ae3a0ea` |
| Five shorter spectra of Euclid, 12 dwarfs of the IRTF | in the script, `EUCLID` and `KNOWN` | in the script |
| White dwarfs | `https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_DA` | `85017c5d59255aa81d378b7e7ad32b8c3345bc07b3e01a5ced4dadcc97fa342b` |
| Radii of red dwarfs | `https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt` | `1de2edeec17bb3346e0e4e70b999de5ee29947df38474e64cddb7cfacc164b7f` |

- **DECam's two exposures of 2018,** as NOIRLab's database is often overloaded: MJD 58133.15413, r 20.305, and 58133.15552, g 22.984. The times are the starts in UTC.
- **Euclid's data may not be used commercially** ([CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/)). The credits are "ESA Euclid/Euclid Consortium/NASA/Q1-2025"
  ([terms](https://www.cosmos.esa.int/web/euclid/q1-data-credits)) and "ESA Euclid/Euclid Consortium/NASA/DR1-2026" ([terms](https://www.cosmos.esa.int/web/euclid/dr1-data-credits)).
  This work has made use of the Euclid Q1 and DR1 data from the Euclid mission of the European Space Agency (ESA), 2025, https://doi.org/10.57780/esa-2853f3b, and
  2026, https://doi.org/10.57780/esa-d079c51.
- **Single rows of catalogues** were looked up by hand and have no sum here: Gaia DR3, GALEX (VizieR II/335), the Dark Energy Survey (II/371), and the lists in
  which we found nothing. VizieR writes the time of the question into its answers, so a sum would not come back. The numbers are in the script or above.
