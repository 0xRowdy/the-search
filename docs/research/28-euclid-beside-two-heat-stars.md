# 28. Euclid's pictures beside two of the open heat stars

Our heat search leaves 15 stars open ([note 13](13-heat-stars-by-hand.md)). For two of them Euclid's first data release, public since 2026-11-12, has sharper pictures
([issue 152](https://github.com/0xRowdy/the-search/issues/152)). The question is whether something ordinary beside the star, most of all a dusty galaxy, can explain the extra light at 12 and
22 µm. Euclid sees neither wavelength. So it can find an explanation, but it cannot clear a star.

**In short** (2026-12-31, repaired on 2027-01-01 after a review, by an AI agent):

- **Star 5: no likely explanation, and the pictures do not decide.** Nothing that we find in the circle where a galaxy would have to be is brighter than H 23.9. Of the 47 real galaxies that could give this heat none is fainter than H 22.6.
  But only 52 to 72% of such galaxies would have been found, and 40 to 57% of those as red as the heat. The gap is close to the star: farther than 1.5″ from it 92 to 99% would have been found, nearer only 15 to 47%.
- **Star 8: a galaxy is a possible explanation.** A broad source lies 0.8″ from the star, in the circle where a galaxy would have to be. It is in all nine exposures of three visits, with VIS 21.5 ± 0.1 and half of its light within 0.25″, and we could not make it
  go away. A galaxy as bright lies in that circle by chance in 2 to 3% of cases, and half of the galaxies that could give this heat are brighter. **Nothing here shows that it gives the heat.** The first version of this note called it a leftover. That was wrong.
- **Star 8's second object is a star**, most likely a white dwarf that belongs to it. Euclid sees a point, and Gaia's fourth release has it moving across the sky with the star. Such a white dwarf gives no heat at 12 and 22 µm.
- **Both stars stay open.** For star 5 a dusty galaxy is less likely than before, not ruled out. For star 8 it is more likely than before, not shown. A person should look again with a picture near 12 or 21 µm.

| | Gaia DR3 | Place (2016) | G |
|---:|---|---|---:|
| 5 | `2956570141274256512`, candidate F of [Hephaistos II](https://arxiv.org/abs/2405.02927) | 78.44380 -25.18653 | 16.33 |
| 8 | `4679238604089329152`, with a second object about 0.6″ south | 65.60249 -57.48004 | 17.43 |

## The plan, written on 2026-12-31 before we opened a picture

What stands in this section is not changed afterwards. We had read the list of files, three headers and catalogues of other telescopes, and no pixel.

### What others have seen already

**Star 5 is not unseen.** The issue says that nobody has looked. That was so as far as we knew, but somebody had: the repository [rpinho/aliens](https://github.com/rpinho/aliens/tree/main/codex/lifelong),
public since 2026-12-15 and not peer reviewed, has looked at it in Euclid's DR1. We read its report before we wrote this plan, so for star 5 the plan is not blind. It says:

- Nothing stands out in visible light at the one place where [Ren et al. 2026](https://arxiv.org/abs/2607.03619) put the light at 12 µm, 0.9″ from the star. A SIMULATED point with 0.3% of the star's light would have
  been seen there in 99% of cases. A blurred one or one up to 0.5″ beside that place would have been missed in about 85%.
- It has no limit for the area around that place. In Y, J and H the star's middle is saturated, and it draws no conclusion from them.
- Euclid's catalogue lists nothing else within 4″, and the next object is 6.2″ away.

What is left to do for star 5 is the area and not the one place, the infrared pictures outside the saturated middle, and how bright a galaxy has to be to matter. For star 8 we found nothing by anybody. Searched on
2026-12-31: the web by name and place, and the papers on the Hephaistos stars to the newest we know, [Rodríguez 2026](https://arxiv.org/abs/2612.25796) of 16 December. It calls F the only one still viable, without new
data on it. arXiv's own search lists no newer one under "Hephaistos" and "Dyson", and did not answer to other words.

### Where a galaxy could be

If one galaxy gives all the extra light and the star keeps its own, the shifts of note 13 say where it is. At 12 µm about half of the light is the star's (47% and 53%), so the galaxy is about twice as far out as the
shift. This is the same chi-square as in note 13, and it gives the same value at the star (3.0 and 4.9).

| | Middle, east and north of the star in 2010 | 68% within | 95% within | 99% within | A galaxy has moved against the star since 2010 by |
|---:|---|---:|---:|---:|---|
| 5 | -0.2″ -0.5″ | 1.9″ | **3.1″** | 3.9″ | -0.17″ +0.30″ |
| 8 | +0.9″ -2.5″ | 2.3″ | **3.6″** | 4.5″ | -0.05″ +0.12″ |

The circles are around the middle and not around the star. "The zone" below is the 95% circle, moved as in the last column. What lies within 6″ of the star is listed in any case, as the issue asks.

### How bright it would be

The extra light is 0.34 ± 0.11 mJy at 12 µm and 3.2 ± 0.7 at 22 for star 5, and 0.17 ± 0.06 and 1.7 ± 0.5 for star 8. We asked in two ways how bright such a galaxy is for Euclid (AB magnitudes).

- **The galaxies beside candidates D and E**, from JWST's three magnitudes ([Table 2](https://arxiv.org/abs/2607.09460)) and the galaxy spectra of [Polletta et al. 2007](https://arxiv.org/abs/astro-ph/0703255), which that
  paper uses too. Of 25 spectra the five that fit best give **H 17.6 to 19.8 and VIS 19.8 to 22.9 for D, and H 18.1 to 18.8 and VIS 19.3 to 20.0 for E**. None fits D well (0.5 magnitudes off at best), E fits to 0.1. As a check,
  the DESI Legacy Surveys list z 20.2 beside D. Made as faint as the heat of our two stars they have H 17.0 to 22.3 and VIS 19.1 to 25.4.
- **Real galaxies with that much light at 24 µm.** [COSMOS2015](https://arxiv.org/abs/1604.02350) has 381 sources above 0.9 mJy that are not stars, in clean parts. We scale each to the heat of our star and keep those that add less than 10%
  to the star's light at 4.6 µm, because neither star has extra light there. 47 are left for star 5 and 75 for star 8. VIS is taken as the mean of r and i.

| | Band | 5% are brighter than | Half | 90% | 95% |
|---:|---|---:|---:|---:|---:|
| 5 | VIS | 19.2 | 21.7 | 24.2 | 24.7 |
| 5 | H | 18.4 | 20.0 | 21.5 | **22.1** |
| 8 | VIS | 19.6 | 21.5 | 24.3 | 25.1 |
| 8 | H | 18.6 | 20.1 | 22.2 | **22.3** |

Galaxies as red from 8 to 24 µm as this heat is are up to 1.2 magnitudes fainter in the middle, and up to 0.6 at the 95%. The galaxies in the table are "the sought galaxies" below. We take 24 µm for WISE's 22. How deep
the pictures go we measure in them, far from stars and close to ours.

### What we measure

1. **Pictures.** The mosaics in VIS, Y, J and H, 0.1″ a pixel, of tiles 102048111 and 102013156. Of each we read the 1,800 rows around the star. Star 8 lies just outside the other tile that the issue counts.
2. **Comparison stars.** All stars in these rows within 1 magnitude of ours in G, with no other star up to 4 magnitudes fainter within 8″. There should be 20 to 25 for each.
3. **The star's light** is taken away as the mix of comparison stars that fits it best from 0.5 to 6″. Each comparison star is treated in the same way, with itself left out of the mix. Pixels that are zero or flagged as saturated do not count.
   Where more than half of the light of a source would fall on such pixels, we say that we are blind.
4. **Finding.** What is left is smoothed with the shape of a faint star. The noise at each distance is the scatter of the same at that distance from the comparison stars. 5 times that is a find.
5. **How bright a galaxy has to be.** SIMULATED galaxies are hidden beside the comparison stars, in the same pictures: points, and discs with half of their light within 0.3″ and 0.6″. The result is the magnitude that is found in half and in 90% of
   the cases, for each distance. And one number for each star: of the sought galaxies, with places drawn from the circles above, **which share would have been found**.
6. **Star or galaxy.** A find is called extended if it is broader than 99% of SIMULATED points of the same brightness at the same distance from comparison stars. And its colour VIS-H is compared with that of the stars in the picture.
7. **Chance.** The same search beside the comparison stars and at empty places of the same picture says how often something as bright in H lies in a zone of that size.

### What counts as what

For each find in the 99% circle we take two numbers. *Chance* is how many things as bright in H or brighter are expected by chance in the zone. *Ratio* is how much more often a sought galaxy has this brightness and place than an
unrelated one has: q(H) f / n(H), with q the share of sought galaxies per magnitude, f the chance per square arcsecond to be at that place, and n the number of unrelated things per magnitude and square arcsecond
([Sutherland & Saunders 1992](https://ui.adsabs.harvard.edu/abs/1992MNRAS.259..413S)).

- **A likely explanation:** not a star, chance below 5% and ratio above 10.
- **A possible one:** not a star, and either of the two fails.
- **None:** it is a star by size and colour. A star has no such heat either, unless it has dust.
- **Nothing found:** we give the share of sought galaxies that would have been found. If it is 90% or more, a galaxy of this kind is an unlikely explanation. If it is less, the pictures do not decide.

In no case is a star cleared. Something faint is expected by chance: with about 20 galaxies to H 22 in a square arcminute, one zone in five has one. So a find fainter than about H 20.5 cannot be more than possible.

## What the pictures show

### Star 5

Everything in the 99% circle that is found in any band, and everything within 6″ that is found in two. Places are arcsec east and north of the star, magnitudes are AB and as for a point, or for something 0.5″ wide where we say so. "-" means under 5 errors.

| Place | From the star | VIS | Y | J | H | What it is |
|---|---:|---:|---:|---:|---:|---|
| +2.4 -0.8 | 2.5″ | - | - | 24.6 | 23.9 | **in the 95% circle.** Very faint: 5 errors in J and 7 in H. Perhaps a leftover of the star's light: 2 of 21 comparison stars show as much there in H |
| +0.4 -3.8 | 3.8″ | 24.9 | 24.0 | 23.8 | 23.9 | in the 99% circle. Real, but we cannot say whether it is a star or a small galaxy. H is from the mosaic; the exposure that we search has 2 errors there |
| -1.7 -4.4 | 4.7″ | 23.7 | 22.4 | 22.1 | 22.2 | the galaxy that note 13 names |
| -2.7 +5.3 | 5.9″ | 23.0 | 22.7 | 22.2 | 21.6 | a galaxy, in VIS as 0.5″ wide |
| +2.6 +2.8 | 3.8″ | 26.5 | - | - | 23.9 | outside the circles. 9 errors in VIS and 8 in H. The first version left it out |
| -5.6 +2.5 | 6.1″ | 23.7 | 23.7 | 23.3 | 23.4 | faint, in VIS as 0.5″ wide; just outside 6″ |

In one band only, and weak (5 to 8 errors):

- **VIS, in the 95% circle:** +1.6 +1.2 (23.8 if it is 0.5″ wide), -0.3 -1.8 (26.3) and +1.5 -0.6 (26.1). In the 99% circle: -3.2 -2.5 (26.8).
- **J, in the 95% circle:** +1.0 -2.3 (24.1), -1.2 +2.2, -2.5 -2.3 and -1.9 -1.7 (24.5 to 24.6). **H:** +2.4 +0.8 (24.2).
- **Y, in the 99% circle:** -3.7 +0.6 (24.3). H has 23.0 about 0.4″ from there, with 18 errors, but 44% of that light is in one pixel. Of 97 faint stars none has more than 34%, so it is not a star or a galaxy.
  J, taken just before H, has ten flagged pixels there, up to 70% as bright as the star's own middle and with sharp edges: a cosmic ray. What H shows may be its afterglow. **J is blind at this place.**

**Nothing of this is a likely explanation.** By chance 0.4 things down to H 24 lie in the 95% circle and 0.6 in the 99% circle, counted on 80 square arcminutes of the same picture. None of the 47 sought galaxies is fainter than H 22.6, so the ratio of
the plan is zero for the finds in H. By the letter of the plan what is not shown to be a star stays "possible". The one we can say least about is +1.6 +1.2: a galaxy that is seen there in VIS and missed in H would be as faint in H as the faintest four of the 47.

The galaxies at 4.7″ and 5.9″ lie outside the circles. Note 13's finer sum gives 28 for the first, where the star gives 3.0. **Both together are not tested.** They lie on opposite sides, so their pulls could cancel. But of a galaxy that far away
WISE's fit to the star counts only about half (4.7″) or a third (5.9″) of the light at 12 µm, so together they would have to be brighter than the one galaxy we looked for.

### Star 8

- **The second object** is at -0.03″ -0.58″ from the star, VIS 20.10. The star has 16.97. What it is comes below.
- **A broad source** is at +0.31″ -0.74″ from the star, VIS 21.5, in the 95% circle and in the 68% one. It has [its own section](#the-source-085-from-star-8). The search lists it at +0.2 -0.8 with 18 errors, because it takes away only the star and the second object.
- **One more thing shows in two bands**, outside the circles: at -4.0 -4.3 (5.9″ from the star) J has 23.2, and H 22.9 in the mosaic only.
- **In J only, in the 95% circle:** -0.1 -2.0 (23.8, 6 errors) and +0.7 -2.4 (22.5 if 0.5″ wide, 5.6 errors). VIS, Y and H have about 2 errors or less at both. The second lies near the middle of the circle, but 3 of 19 comparison stars show as much there.
  In J, which leaves the plan, 0.36 and 0.15 things as bright are expected in the circle by chance, and the ratio is 0.4 and 4. The sought galaxies with J near 22.5 have H 21.8 to 22.2, and H shows nothing there. So both may be noise, and by the letter of the plan they stay "possible".
- Y has a cosmic ray at +1.6 -1.3.

**Euclid's own catalogue is no help this close to a bright star.** Beside star 8 it lists four things within 6″ (+3.8 -3.3, -0.8 -4.3, -3.0 -3.0 and -3.4 +2.9). We find at most 2 errors at each, in all four bands. And it leaves out what is there: the two
galaxies and the object 3.8″ south of star 5, and the second object of star 8 and the broad source beside it.

### How bright a galaxy had to be

The magnitude down to which SIMULATED galaxies beside the comparison stars are found, in half / in 90% of the cases, **with the error of our star's own glare**. "Disc" has half of its light within 0.6″. The script prints Y, J and the other shapes.

| | Band | Shape | 0.6″ | 1.0″ | 1.5″ | 2″ | 3″ | 5″ |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 5 | VIS | point | 22.9 / 22.5 | 24.5 / 24.2 | 26.0 / 25.7 | 26.6 / 26.3 | 27.0 / 26.7 | 27.2 / 27.0 |
| 5 | VIS | disc | 21.0 / 20.7 | 22.5 / 22.2 | 23.7 / 23.4 | 24.4 / 24.0 | 24.8 / 24.5 | 25.0 / 24.8 |
| 5 | H | point | 18.6 / 18.2 | 20.1 / 19.7 | 21.4 / 21.1 | 23.1 / 22.9 | 24.3 / 24.1 | 24.3 / 24.0 |
| 5 | H | disc | none | 17.7 / 16.9 | 20.1 / 19.7 | 21.7 / 21.5 | 23.2 / 23.0 | 23.2 / 23.0 |
| 8 | VIS | point | 22.4 / 22.0 | 24.3 / 24.0 | 25.5 / 25.3 | 26.1 / 25.8 | 26.2 / 25.9 | 26.2 / 25.9 |
| 8 | VIS | disc | 20.1 / 19.1 | 22.0 / 21.8 | 23.2 / 23.0 | 23.8 / 23.6 | 24.1 / 23.9 | 24.1 / 23.8 |
| 8 | H | point | 17.9 / 17.2 | 19.3 / 18.7 | 21.2 / 20.2 | 23.4 / 22.7 | 23.4 / 22.9 | 23.4 / 23.0 |
| 8 | H | disc | none | 17.1 / 16.2 | 20.0 / 19.2 | 22.1 / 21.6 | 22.2 / 21.8 | 22.2 / 21.8 |

The first version used the glare of the comparison stars. They are as bright as ours in G, but ours are red, so in H they are fainter, by the review's measurement 1.45 magnitudes (star 5) and 2.2 (star 8). That made the limits near the star up to 2 magnitudes too deep. From 2.5″ on hardly anything changes.

### The one number: how many of the sought galaxies would have been found

Found means in two bands or more, because one band alone leaves something weak beside most comparison stars too. Nearer than 0.6″ we count everything as missed. The places are 120 draws from the circles, which makes each share uncertain by about 4 points.
"As red as the heat" are those that are more than 20 times as bright at 24 µm as at 8: 8 of the 47 and 9 of the 75. So that column rests on few galaxies.

| | Half of the light within | All | Nearer than 1.5″ to the star | Farther | As red as the heat | In one band or more, all | The first version said, all |
|---:|---|---:|---:|---:|---:|---:|---:|
| 5 | a point | **72%** | 47% | 99% | 57% | 88% | 85% |
| 5 | 0.3″ | **65%** | 35% | 97% | 50% | 81% | 79% |
| 5 | 0.6″ | **52%** | 15% | 92% | 40% | 74% | 63% |
| 5 | 1.0″, added later | 42% | 4% | 82% | 30% | 63% | 48% |
| 8 | a point | **92%** | 47% | 99% | 87% | 96% | 95% |
| 8 | 0.3″ | **87%** | 38% | 95% | 68% | 92% | 91% |
| 8 | 0.6″ | **78%** | 23% | 87% | 51% | 88% | 82% |
| 8 | 1.0″, added later | 67% | 11% | 76% | 34% | 76% | 70% |

- **Hidden beside our star itself** they give 68, 61 and 48% for star 5 and 93, 89 and 83% for star 8 (point, 0.3″, 0.6″). That leaves out the quarter of the places where something real is.
- **The review's own code first gave less for star 5**: 59% for points and 41% for 0.6″. For 0.6″ that was the review's fault, for points a part of it: it had scaled up the sky noise of fainter comparison stars, left the cosmic ray in J, and drew more places near the star. Repaired, and at our places, it gives 64 and 50%, where we have 72 and 52%.
  The rest, for points nearer than 1.5″, is not understood. Who wants to be careful takes 50 to 65% for star 5.

The plan asks for 90% before it calls a galaxy unlikely. **Star 5 misses that at every size**, so for it the pictures do not decide. About half of the chance for star 5 lies within 1.5″ of the star, where its light is hardest to take away; for star 8 it is 13%.
The odds of such a galaxy against any other cause fall to between 28 and 48% of what they were for star 5. For star 8 we give no such number, because there something was found.

## The second object of star 8

- **It is a point.** With a point the picture fits to chi-square 12.8 a pixel, with a disc of half-light radius 0.05″ to 15.2, and without a second object to 445. None is good, as the star is so bright. So we made 16 SIMULATED pairs, each out of
  two real stars. Of those, 14 came out as points and 2 as 0.05″. Of 16 with a true 0.05″ none came out as a point.
- **It moves with the star.** [Gaia DR4](https://www.cosmos.esa.int/web/gaia/data-release-4), out this month, lists it as `4679238608383643264`, G 20.09. DR3 does not.

| | East | North | Parallax |
|---|---:|---:|---:|
| The star, mas a year | +4.90 ± 0.03 | -8.80 ± 0.03 | 4.55 ± 0.05 |
| The second object | +5.35 ± 0.31 | -9.25 ± 0.23 | 2.18 ± 0.33 |
| The same in Gaia's solution for close pairs, `4679238604089329155` | +4.10 ± 0.04 | -8.76 ± 0.15 | 3.26 ± 0.07 |

- None of the other 1,519 stars of Gaia DR3 in the same 0.3 square degrees moves within 1 mas a year like it. Of 19,917 stars of DR4 with G 19 to 21 within 1.5° 37 others do. That makes one within 0.6″ by chance a matter of 5 in 10 million.
  A galaxy would stand still, and that is 44 errors away in the first solution.
- **Euclid's place**, 7 years after Gaia, is 0.016″ from where it would be if it moved with the star, and 0.083″ from where it would be if it stood still. When the broad source below is not fitted too, the first is 0.028″ (the review has 0.023″ that way). So a part of that gap was the source.
  The rest is about 3 errors, and the answer changes by 0.01″ with the shape of a star that we use. We do not know what it is.
- **The parallaxes do not agree**, by 7 errors in the first solution and by 15 in the one for close pairs (`gaiadr4.gaia_source_environment`, which the first version missed). Why we still think that the two belong together: for a pair this close that is usual.
  The review took 1,947 pairs like it from that table, which move alike, and 47% of them have parallaxes at least as far apart in errors. We did not repeat that count. So the errors that Gaia gives for such pairs seem too small, and we take the motion as the better test.
- **It is most likely a white dwarf.** At the star's distance, 220 pc, it has an absolute G of 13.4 and is 125 au from the star. With g 20.3 and r 20.0 (note 13) it is far too blue for a red dwarf that faint. A hydrogen white dwarf of log g 8 has this G near
  7,000 K, and then g 20.3 and r 20.2 ([Bergeron's tables](https://www.astro.umontreal.ca/~bergeron/CoolingModels/)). Nobody has a spectrum of it alone.
- **It does not give the heat.** Bare, it would have about magnitude 19.2 at 12 µm, where the star has 12.4. Its blue light makes the star look bluer than it is. Without it the extra light is 2.6 errors instead of 2.7 at 12 µm, and 3.5 as before at 22.

## The source 0.85″ from star 8

The first version of this note called a find at +0.2 -0.8 "a leftover of the second object". The review of the pull request fitted star and second object both, and found a broad source of VIS about 21.5 at +0.33 -0.83 that stays. It asked for a repeat.

### The tests, written on 2026-12-31 before we ran them

What stands here is not changed afterwards. We had the review's numbers and had seen the mosaic. Of the single exposures we had read lists, headers and Gaia's stars on them, and no pixel.

**What is new here: Euclid's single exposures are public** (IRSA, `VIS_QUAD`). Star 8 is on nine of them, in three places of the camera:

| Visit | Detector and quadrant | 561 s | 90 s | Direction of north, by visit |
|---|---|---:|---:|---:|
| 2770 | 6-6, quadrant F | 2 | 2 | 48.7° |
| 2770 | 6-6, quadrant G | 2 | - | 48.7° |
| 2828 | 1-4, quadrant H | 1 | 1 | 50.6° |
| 2827 | 6-1, quadrant E | 1 | - | 50.6° |

- No public exposure of the star has another orientation: the list of ESA's archive has none within reach whose angle differs by more than 2°. So a thing that is fixed to the telescope's directions, such as a spike, cannot be told from the sky by turning.
- But quadrants E and F are read out towards one edge of the detector and G and H towards the other. What the readout does to a star lies on opposite sides in them.
- In the long exposures the middle of star 8 is saturated by our sum (about three times), in the short ones not. Light spills along the columns of a saturated star. **The source lies 18° from the direction of the columns, seen from the star.** That makes this test needed.

**How we measure.** In the original pixels of each exposure, without resampling. The shape of a star comes from Gaia's stars on the same detector in the same exposure, on a grid of half a pixel, and it may change with the colour BP-RP. How many terms it has is decided
by how well it predicts stars that are left out, not by star 8. Then star, second object (with a colour of its own, 0.5, that of a white dwarf of 7,000 K) and a third light are fitted together. Flagged pixels do not count.

**1. The colour of the second object.** SIMULATED pairs out of two real stars on the same exposures, put together at whole pixels: a red star (BP-RP above 2) and, as bright against it and as far away as the real one, a blue star (BP-RP below 1.0) in half of them and a red one in the other
half. At least 20 with a blue one. They are fitted like ours. *Colour explains the source if* the pairs with a blue star show on average a third of its light or more at the same place, or if 5% of them show as much as ours. And we look at the light around the second object at 0.3 to
0.55″ from it: *it is a ring and not a source if* the side opposite to the source has half as much or more.

**2. The camera.** *It is an artefact if* one of these is so:

- the third light is on another side, or differs by more than a factor of two, between quadrants F and G, which are read out in opposite directions;
- it is missing in the short exposures: less than a third of its light in the long ones, by 3 errors;
- its place against the star differs by more than 0.1″ between the three detectors, by 3 errors. Ghosts and the shape of a star change across the camera;
- more than 5% of other stars on the same detectors show as much at the same place, as a share of their light.

**3. The single exposures.** *It is there if* in at least five of the six long ones the third light is more than in all pairs and other stars of that exposure, and the places agree.

**4. Size, brightness and place** from all exposures together, with errors from a SIMULATED source of the same kind hidden in the pairs. *It is broad if* a disc fits better than a point by more than in 99% of SIMULATED points. Else we say that star or galaxy is not decided.

**5. Y, J and H:** the fitted light at that place or a limit, with the star's own glare.

**6. Chance and ratio** as in the plan. If H gives only a limit we use VIS, which leaves the plan.

**What counts as what.** *An artefact*, if 1 or 2 says so. *A possible explanation*, if 1 and 2 do not, 3 says that it is there, and it is not shown to be a star; *a likely one* only with chance below 5% and ratio above 10. *Not decided* in all other cases, also if the pairs cannot be
made. Nothing here can show that it gives the heat. That needs a picture at 12 or 21 µm.

### What came out

**It is there, it is broad, and it is on the sky. By the plan it is a possible explanation.** Everything here is from [`tools/check/euclid_exposures.py`](../../tools/check/euclid_exposures.py) if nothing else is said.

One shape for all colours predicts left-out stars best (chi-square 1.8 to 10 a pixel in the nine exposures, with a term for colour 1.7 to 18, with one more 1.9 to 29). So that is what we used, and the version with colour is the check. Places are from the star itself, for a disc with half of its light within 0.25″.

| Exposure | Quadrant | Light, of the second object's | Of the star's | East, north | Half of the light within | Most in a SIMULATED pair | Most in another star |
|---|---|---:|---:|---|---:|---:|---:|
| 2770-00, 561 s | F | 26% | 1.5% | +0.28 -0.72 | 0.24″ | 17% of 16 | 24%, a double star |
| 2770-01, 561 s | F | 27% | 1.6% | +0.37 -0.78 | 0.32″ | 4% of 14 | 0.3% of 19 |
| 2770-02, 561 s | G | 26% | 1.4% | +0.33 -0.73 | 0.26″ | 6% of 14 | 0.5% of 11 |
| 2770-03, 561 s | G | 24% | 1.4% | +0.28 -0.77 | 0.22″ | 4% of 11 | 0.1% of 6 |
| 2828-00, 561 s | H | 30% | 1.4% | +0.32 -0.74 | 0.26″ | 23% of 16 | 0.1% of 8 |
| 2827-03, 561 s | E | 23% | 1.4% | +0.28 -0.75 | 0.22″ | 4% of 14 | 0.1% of 5 |
| 2770-00, 90 s | F | 26% | 1.4% | +0.31 -0.76 | 0.22″ | 11% of 16 | 31%, the same double star |
| 2770-01, 90 s | F | 26% | 1.3% | +0.31 -0.73 | 0.23″ | 4% of 14 | 0.5% of 17 |
| 2828-00, 90 s | H | 27% | 1.3% | +0.27 -0.72 | 0.25″ | 3% of 16 | 0.1% of 27 |

**1. The colour does not explain it.** 65 SIMULATED pairs with a blue second star, made from 15 stars with BP-RP 0.1 to 1.0, show on average 0.5% of the second object's light at the place, and at most 5%. Ours shows 26%. 66 pairs with a red one show 1.5% on average.
Four of those reach 11 to 17%, all with the double star below in them. One reaches 23%, and that one we cannot explain. And it is no ring: 0.3 to 0.55″ from the second object, the side towards the source has 0.5% of its light in each pixel, and the opposite side nothing.

**2. The camera does not explain it.**

- Quadrants F and G, read out in opposite directions, show it on the same side with the same light (1.6 and 1.4% of the star's).
- The short exposures, where star 8 is not saturated, show as much as the long ones (1.3 and 1.5%).
- On the three detectors the places agree to 0.04″.
- Of 82 other stars on the same detectors one shows as much there. Gaia has a second star 0.67″ from it. All others stay below 1%, and the usual is 0.0 ± 0.1%. So it is not fixed to the telescope, and no spike or ghost that every star has.

**3. It is in each exposure.** In five of the six long ones it is more than in every pair and every other star. In the sixth only the double star has more.

**4. What it is like.** VIS **21.5 ± 0.1** (21.6 in the exposures, 21.5 in the mosaic, where it has 36 errors and none of 18 comparison stars shows as much). Half of its light within **0.25 ± 0.03″**. Place **+0.31 -0.74, ± 0.03″**, which is 0.80″ from the star. As a point it would be at +0.30 -0.78; the review has +0.33 -0.83, 0.85″ from the star as in the heading.
In all nine exposures a disc beats a point by more than it does for any SIMULATED point there (in eight of nine with the version that knows colour). 131 SIMULATED points as bright as the source come out with half of their light within 0.17″ or less in 99% of cases, and SIMULATED discs of 0.25″ with 0.24″. Two faint stars side by side would look the same to us.

**5. Y, J and H do not measure it.** The fit gives Y 20.3, J 20.1 and H 19.4, each with about 4 errors, and 1, 2 and 1 of 19 comparison stars show as much. We ask for 5. So we only say that it is not brighter than Y 19.9, J 19.6 and H 19.0 (that light and 2 errors more). The sought galaxies with this VIS have H 19.7 to 21.2, so that fits and proves nothing.

**6. Chance and ratio, in VIS, because H gives only a limit. That leaves the plan.** COSMOS2015 has 2.1 galaxies as bright in a square arcminute. That makes 0.024 in the 95% circle by chance. Our own pictures have 2.1 broad things as bright around star 5 and 2.9 around star 8, which makes 0.03.
The ratio is **11 ± 3**: 9 to 12 by how we count, and it rests on 13 of the 75 sought galaxies. 49% of the sought are brighter. The shifts of WISE's pictures fit the place better (chi-square 3.1) than the second object (3.8) or the star (4.9).
The review first had chance 0.11 and ratio 6 to 8, with stars and cosmic rays in the count. Repeated with galaxies only, it has 0.024 and 11 ± 3 too. The plan says "unrelated things": with Gaia's stars counted as well, chance is 0.04 to 0.05 and the ratio about 9. We count galaxies, because the source is broad.

**What it counts as.** Chance is below the plan's 5%. The ratio lies on its line of 10, within the error. So we call it **possible**, at the edge of likely, and not likely.

**How sure we are.** That there is a broad source on the sky: very sure. Two codes, written apart, found it, the review's in the mosaic and ours in the single exposures. That it is a galaxy: fairly sure, as nothing else that broad is common, but we have no colour. Dust that the star lights, 0.25″ or 55 au wide, was not tested. That it gives the heat: not known.
The exposures are of 23 and 26 July 2024. So it is no asteroid, but we cannot say whether it moves with the star. All of them are turned by the same angle, so only the other stars rule out something fixed to the telescope, and not turning.

## Where we left the plan

- **Infrared from single exposures.** In the mosaics of Y, J and H 30 to 60% of the pixels within 2″ of star 5 have no data, and stripes across star 8. So the search there uses the stacked exposures of the same visits, 0.3″ a pixel. They have light everywhere, also in the pixels that are flagged.
  Those (22 to 47% near the stars) show the same sky and scatter as the rest. We left out only what is clearly a cosmic ray. The comparison stars keep theirs, so their count of finds in Y, J and H is too high, and our limits there are cautious.
- **A second filter.** After Euclid's catalogue named a faint wide object we added a search for things 0.5″ wide. It runs on the comparison stars and the SIMULATED galaxies too.
- **The second object of star 8** is taken away together with the star, because it is known.
- **Stars for comparison.** Within 1.2 magnitudes for star 8 in the infrared, and 1.5 for the size of its second object. Their number is 18 to 21.
- **Point or not** is judged with 16 pairs of real stars, not with 99% of SIMULATED points. The colour VIS-H of the second object is not used: its infrared magnitudes (Y 20.4, J 21.1, H 19.6) cannot be trusted, as the same fit beside other stars scatters as much.
- **A disc of 1.0″** was added at the end, after the other shares were known.
- **VIS in place of H** for chance and ratio of the source beside star 8, and J for the two finds there, because H shows neither.
- **Only two things were tested for being broad**, the second object of star 8 and the source beside it. The weak finds were not.

**What the first version had wrong, found by the review of this pull request:**

- It called the source beside star 8 "a leftover of the second object" and said that no galaxy was found there.
- It hid the SIMULATED galaxies in the glare of stars that are fainter than ours in Y, J and H. So its shares were too high: 63 to 85% for star 5 in place of 52 to 72%.
- It missed Gaia's solution for close pairs, the faint thing at +2.6 +2.8 beside star 5, and that J is blind at the cosmic ray.

## What stays open

- **Star 5:** a galaxy nearer than 1.5″ to the star, a dust disk of its own, noise (rare at S/N 4.5), two galaxies together. No comparison here tests the last.
- **Star 8:** whether the source 0.8″ away gives the heat, and what colour it has. Noise is enough for the heat too: 2.6 errors at 12 µm and S/N 3.7 at 22.
- **A cheap next step for star 8:** an exposure by Euclid or anybody else with another orientation, or years later. It would show again that the source is on the sky, and whether it moves with the star.
- **What would settle both** is what note 13 says: a picture near 12 or 21 µm sharper than 0.5″, by Webb's MIRI.
- **The sizes of the sought galaxies** are not known, and the share depends on them most.
- **The circles are a little too small.** They leave out the error of the light at 12 µm itself. With it the 95% circles hold 92 to 93%, and the 99% ones 97 to 98%.
- **The heat may be fainter than measured.** Then the galaxy is too, and more would be missed. The same galaxies scaled to a smaller heat were not run.

**Is a check in the program worth it?** We think not now. Euclid's first release covers [about 1,900 square degrees](https://irsa.ipac.caltech.edu/data/Euclid/docs/overview_dr1.html), 5% of the sky, and 2 of our 15 open stars. The cheap way, one question to its catalogue, would
have missed everything in the circles that is real, the source beside star 8 too. The pictures need about 200 MB for each star and a fit like this one. Gaia DR4 is the better next step: one question finds close pairs such as this one. But the program's check "second source in the beam" calls
any second Gaia source an explanation, and for star 8 that would be wrong.

## The data

| What | Address | SHA-256 |
|---|---|---|
| Pictures, 22 pieces, 434 MB | in [`tools/check/euclid_stars.py`](../../tools/check/euclid_stars.py), `PIECES`, with the bytes that we read | in the script |
| Pieces of nine single exposures, 273 MB | in [`tools/check/euclid_exposures.py`](../../tools/check/euclid_exposures.py), `EXPOSURES` | in the script |
| Gaia DR3 for the single exposures | `https://irsa.ipac.caltech.edu/TAP/sync`, query in the same script | `0a76083ab116d7b749f3b6375b72016d938c30aeb21382ec0ccf6cbb292b7ee2` |
| Mosaic in H beside star 5, bytes 152232000 to 290471999 | `https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/MER/102048111/NISP/EUC_MER_BGSUB-MOSAIC-NIR-H_TILE102048111-13F66C_20250816T195305.523058Z_00.00.fits` | `c7858aa36f8495d953a86689df421fe7f9498b2eaed2a771117a0923713b1abd` |
| The same beside star 8, bytes 721320000 to 859559999 | `https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/MER/102013156/NISP/EUC_MER_BGSUB-MOSAIC-NIR-H_TILE102013156-4EE140_20250803T061229.735210Z_00.00.fits` | `ccbe8494853d3b2af7eac4f87ec7c9b8874a542b4c01fe8d85b9d31473d4090e` |
| Gaia DR3 around star 5 | `https://gea.esac.esa.int/tap-server/tap/sync`, query in the script | `25e685c259560b0b2fccd86008d3b47b1ef9a4686cf57b2c31bdb1da80cff630` |
| Gaia DR3 around star 8 | the same | `3c54343e7a68d00a0be09cf6c21ebe03339b3cd9859dd7cb10662a7b8c8dcbb6` |
| Gaia DR4, star 8 and its second object | the same | `a277160ad0589bd22a6f54340e5b2c3738965923e5d31f76e2d660b441f26850` |
| Gaia DR4, its solution for close pairs | the same | `da46e3acbb9989673e118374d6445772a2954e20a84867c5e36689a861f37592` |
| COSMOS2015, the sought galaxies | `https://irsa.ipac.caltech.edu/TAP/sync`, query in the script | `25087e05cd1468451b0a6a5eef4e77edb90cc131449836e699ddc1988f749fbb` |
| COSMOS2015, all to i 23, on 1.38 square degrees (its Table 7) | the same | `7de081128e9c6ea8191d09f47853ec199dbf771625a9d7a4191ce0e0a4eb3e79` |
| Galaxy spectra, for D and E | `http://www.iasf-milano.inaf.it/~polletta/templates/data/swire_library.tar.gz` | `34cce03a16fde1b3f0da0a39b84ac38ba5c1d526697200d72beed0fed3f9b48c` |
| White dwarfs | `https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_DA` | `85017c5d59255aa81d378b7e7ad32b8c3345bc07b3e01a5ced4dadcc97fa342b` |

All were read on 2026-12-31 or the night after. The archives may send the rows of a list in another order, and then its sum changes; the scripts do not depend on it. The pictures were all fetched twice, with the same sums.

- **By the scripts:** both searches, the depths, the shares, the circles, the motion, and everything about the source beside star 8 but the counts in our own pictures. About four minutes each once the pieces are there.
- **By hand, once:** the size of the second object and its place without the source, the counts of chance in our own pictures, the H magnitudes from the mosaics, the cosmic ray, Euclid's catalogue, the galaxies beside D and E, the heat without the white dwarf, and the two trials about the review's lower shares.
- **Euclid's data may not be used commercially** ([CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/)). The credit is "ESA Euclid/Euclid Consortium/NASA/DR1-2026" ([terms](https://www.cosmos.esa.int/web/euclid/dr1-data-credits)). This work has
  made use of the Euclid DR1 data from the Euclid mission of the European Space Agency (ESA), 2026, https://doi.org/10.57780/esa-d079c51. That is the DOI that ESA asks for; on 2026-12-31 it led to a page that is not there. We link to the pictures and do not copy them here.
