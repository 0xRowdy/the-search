# 28. Euclid's pictures beside two of the open heat stars

Our heat search leaves 15 stars open ([note 13](13-heat-stars-by-hand.md)). For two of them Euclid's first data release, public since 2026-11-12, has sharper pictures
([issue 152](https://github.com/0xRowdy/the-search/issues/152)). The question is whether something ordinary beside the star, most of all a dusty galaxy, can explain the extra light at 12 and
22 µm. Euclid sees neither wavelength. So it can find an explanation, but it cannot clear a star.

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
