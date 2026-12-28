# 13. The 16 heat stars that were left open, looked at by hand

The heat search leaves 16 stars whose extra light at 12 and 22 µm no check explains (`Unvetted` in `heat.json` of
[results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2)). For each we looked at the pictures and at
catalogues the program does not ask ([issue 94](https://github.com/0xRowdy/the-search/issues/94)). Done on 2026-12-27
and 28.

**In short.** Six most likely share their beam with something else, mostly a galaxy. Two are most likely noise. Eight
stay open, and for three of those noise is enough. Two of the open ones have heat that is surely real: number 10 and
number 11. Dust around the star or a galaxy hidden behind it would do for both.

| | Gaia DR3 | Most likely ordinary cause | How sure | What would settle it |
|---:|---|---|---|---|
| 1 | `3162645863294782592` | a galaxy 4.2″ east | likely | A |
| 2 | `1371107973547799168` | unknown; a red object is 2.0″ away | open | A |
| 3 | `388496769931215104` | something to the north | open | A |
| 4 | `1150288006756417792` | noise at 22 µm would be enough | open | B |
| 5 | `2956570141274256512` (candidate F) | unknown | open | A |
| 6 | `6913401804588339456` | noise at 22 µm would be enough | open | B |
| 7 | `2685938170277590656` | noise, or something hidden beside it | open | B |
| 8 | `4679238604089329152` | a second object 1.0″ south | object sure, heat likely its | A |
| 9 | `326460090507878656` | a galaxy with radio light, 2.2″ away | likely | A |
| 10 | `1161002781927857024` | a dust disk, or a galaxy behind the star | open | C |
| 11 | `3839298551822333568` | a galaxy behind the star, or a dust disk | open | D |
| 12 | `3842760462966350080` | a galaxy full of cold dust, about 3″ away | galaxy sure, heat likely its | A |
| 13 | `932266120962123136` | noise at 22 µm | likely | B |
| 14 | `2146092735729226112` | a galaxy with weak radio light, about 3″ away | likely | A |
| 15 | `1473407875425581312` | a galaxy with radio light, 3.4″ south | sure at 12 µm, likely at 22 | A |
| 16 | `3790857776059211392` | noise at 22 µm | likely | B |

- **A**: a picture near 12 or 21 µm sharper than 0.5″ (Webb's MIRI). It shows whose the heat is.
- **B**: any picture near 22 µm deeper than WISE's. Noise will not be there again.
- **C**: a spectrum from 5 to 28 µm (MIRI). Dust of rock has broad features near 10 µm, a galaxy has lines at its
  redshift.
- **D**: a sharp picture today, best in the near infrared. The star has moved 2.4″ since WISE looked in 2010, so what
  was behind it then now stands beside it.

## The numbers

Extra light at 12 µm is what is left after the star's own, in errors. The star's own is W1 and the usual W1-W3 of our
template stars within 0.3 mag of its colour. Shifts are those that the program measures in the [AllWISE
pictures](https://irsa.ipac.caltech.edu/Missions/wise.html), here with their direction: arcsec east and north of the
star's place in 2010, and the error along each axis. The last column is the [LoTSS
DR3](https://arxiv.org/abs/2602.15949) radio survey at 144 MHz: mJy a beam and distance, or 5 times the error there if
it lists nothing.

| | 12 µm extra | S/N at 22 µm | Shift at 12 µm | Shift at 22 µm | LoTSS |
|---:|---:|---:|---|---|---|
| 1 | 2.3 | 3.5 | +1.9 +1.2 (1.2) | +2.2 -2.7 (2.4) | 4.60 at 6.5″, 33 in all |
| 2 | 4.6 | 4.1 | +1.8 -0.5 (0.9) | +0.4 +1.3 (2.0) | < 0.4 |
| 3 | 4.0 | 3.6 | -0.4 +2.4 (0.9) | +2.0 +1.7 (2.3) | 0.31 at 10.0″ |
| 4 | 3.0 | 4.1 | +1.3 +0.5 (1.1) | +1.1 +0.5 (2.0) | < 0.4 |
| 5 | 3.0 | 4.5 | -0.4 +0.7 (0.9) | +0.5 -2.8 (1.9) | not covered |
| 6 | 3.1 | 3.6 | -0.8 +1.1 (1.3) | +4.3 -0.8 (2.3) | not covered |
| 7 | 2.2 | 3.5 | +3.2 +1.2 (1.3) | +3.7 +3.3 (2.4) | < 1.5 |
| 8 | 2.7 | 3.7 | +0.6 -1.9 (0.9) | +0.4 -0.1 (2.3) | not covered |
| 9 | 4.9 | 3.7 | -1.2 -0.6 (0.8) | -1.3 +0.6 (2.2) | **0.87 at 2.2″** |
| 10 | 6.5 | 13.7 | +0.2 -0.1 (0.6) | +0.2 +0.2 (0.7) | < 0.6 |
| 11 | 10.8 | 6.6 | -0.5 +0.1 (0.6) | +1.2 +2.7 (1.3) | < 1.4 |
| 12 | 4.6 | 5.0 | +1.9 -0.3 (0.9) | +0.1 +1.1 (1.7) | < 1.3 |
| 13 | 2.9 | 3.5 | 0.0 +1.7 (1.1) | -3.2 -1.9 (2.4) | < 0.4 |
| 14 | 9.8 | 3.9 | -0.3 +0.6 (0.6) | +1.2 -0.4 (2.1) | **0.24 at 3.0″** |
| 15 | 2.6 | 4.0 | +0.6 -1.7 (1.0) | +2.5 +1.8 (2.1) | **2.35 at 2.9″** |
| 16 | 1.7 | 3.6 | +0.5 -0.2 (1.1) | -0.7 +1.6 (2.3) | < 8 |

## Two tests for all of them

[`tools/check/heat_by_hand.py`](../../tools/check/heat_by_hand.py) repeats both, and the colour test of number 8. It
shares no code with the program.

### Noise at 22 µm: about 5 to 8 of the 16

The search looks at 326,455 stars and asks for S/N 3.5 at 22 µm. So many stars give noise many chances, and the
program has no control for that: the one it has counts only [galaxies behind stars](05-reproducing-hephaistos.md).

We took the noise from AllWISE itself, at 6,953 stars like ours in 12 fields. Its fluxes can go below zero, and
nothing but noise does that. The noise is a little smaller than the catalogue says: 61 stars are below -2 errors where
its errors predict 158. Then we gave such noise to random stars within 300 pc and let the search's cuts judge them.

| Noise | Stars it brings through the cuts | S/N 3.5 to 4 | 4 to 4.5 | above 4.5 |
|---|---:|---:|---:|---:|
| with the catalogue's errors | 16.1 | 13.1 | 3.0 | 0.00 |
| 0.92 times those, as we measured | 10.0 | 8.5 | 1.5 | 0.00 |

Of 139 made-up swarms that pass the cuts, 67 also pass [the
checks](05-reproducing-hephaistos.md#what-the-search-misses). If the checks treat noise the same way, that leaves 5 to
8. It says how many, not which. What we know of the stars that noise brings in: a quarter have 3 errors or more of
extra light at 12 µm, 4% have 4 or more, none has 5. So noise alone is unlikely for 2, 3, 9 and 12 and ruled out for
10, 11 and 14. In the table five have noise as the first guess, and it could have made 1 and 5 too.

- This takes the noise above zero to be like that below. Faint sources in the beam make the upper side larger.

### Radio: three where chance gives 0.03

LoTSS DR3 lists [13.7 million sources](https://arxiv.org/abs/2602.15949) over 46% of the sky, far more than the
surveys the program asks. It covers 13 of the 16. Three have a source within 3.5″. The sources within 10 arcmin of
each star say how many that would be by chance: 0.025.

Does a source there mean a galaxy that gives the heat? We asked the same of 156 stars whose heat WISE itself shows
beside the star, so that something else must be there:

| Within | Stars with a LoTSS source, of 156 | By chance |
|---|---:|---:|
| 3.5″ | 6 | 0.5 |
| 5″ | 9 | 1.1 |
| 10″ | 36 | 4.4 |

So yes, mostly. The other way round it proves little. Number 12 has a sure galaxy and LoTSS does not see it.

Galaxies that form stars have about as much radio light as heat. The logarithm of the ratio of 24 µm to 1.4 GHz is
[0.84 ± 0.28](https://arxiv.org/abs/astro-ph/0406030). We took 22 µm for 24, and 144 MHz times 0.20 for 1.4 GHz (a
spectral index of -0.7). That gives 1.1 for number 9, 0.7 for 15, 1.6 for 14, and more than 1.9 for number 10.

## Star by star

"The surveys" are the [DESI Legacy Surveys DR11](https://www.legacysurvey.org/dr11/). Each number links to their
pictures, for 3 and 4 to [Pan-STARRS](https://ps1images.stsci.edu/). Chi-square is for the shifts at 12 and 22 µm
together, 4 numbers: about 4 is a good fit.

**[1][s1].** The surveys list a galaxy of z 19.7 at 4.2″ east and a point of z 19.5 at 3.8″ south-east. The heat is
shifted to that side. It fits the galaxy's place (chi-square 3.1) a little better than the star's (5.6). LoTSS
has 33 mJy spread over the same side, far more than a galaxy that only forms stars would give, so probably an active
one.

**[2][s2].** With the star taken away, the surveys' pictures show something 2.0″ north-east in g, r and z, at 3 to 4.5
times the scatter at that distance. z is about 21.6. Their catalogue does not have it. The heat does not point at it:
chi-square 6.3 there, 4.8 at the star. The light at 12 µm is too strong for noise to be likely.

**[3][s3].** The surveys have no picture. Pan-STARRS shows something extended of i 21.0 at 6.1″ north-east, and
[CatWISE](https://cdsarc.cds.unistra.fr/viz-bin/cat/II/365) lists sources 6.2″ north-west and 7.4″ north. The light at
12 µm is shifted north by 2.7 errors. Which of them it would be we cannot say.

**[4][s4].** Pan-STARRS shows nothing beside it, but is not deep. CatWISE has a very red source (W1-W2 1.26) 7.3″
west. The heat is not shifted that way.

**[5][s5].** Candidate F of [Hephaistos II](https://arxiv.org/abs/2405.02927). A galaxy of z 21.5 is 4.9″ south, but
the heat is not there (chi-square 14.4, at the star 3.1). S/N 4.47 at 22 µm is about the most that noise can do. [Ren
et al. 2026](https://arxiv.org/abs/2607.03619) find its light at 12 µm elongated, which speaks for two sources.

**[6][s6].** Nothing close in the surveys' pictures, and nothing else that speaks for a cause. Without its strongest
single exposure the S/N at 22 µm is 3.1.

**[7][s7].** At 12 and at 22 µm the light is shifted the same way, north-east. Together that has a chance of 2.3%, so
among 16 stars it is no surprise. The pictures of the Dark Energy Survey show nothing there.

**[8][s8].** Not one point. In blue light it sits farther south than in red: 0.179″ from z to g, where 10 other stars
in the picture show 0.013 with a scatter of 0.009. With the star taken away a bluer object of about r 21.5 is left,
1.0″ south. Gaia saw two peaks in 9% of its passes. The light at 12 µm is shifted south by 1.9 ± 0.9″. The object may
be a galaxy or a cool white dwarf. A white dwarf would not give the heat.

**[9][s9].** LoTSS has a source 1.9″ west and 1.2″ north, at 10 times its error. By chance that has odds of 1 in 280.
Its radio light is what a galaxy with this much heat should have. The heat at 12 µm fits its place within 2 errors.

**[10][s10].** The best measured of all. The heat is there in both of WISE's visits, 181 days apart, so it is no
asteroid. It is 1.4 mJy at 12 µm, about half of it the star's, and 10.3 mJy at 22. At 4.6 µm there is no extra.
Nothing else is within 12″, but closer than about 1″ the star outshines everything.
- *A dust disk* fits all of this. About [0.05% of old red dwarfs](https://arxiv.org/abs/1702.08465) in the field have
  such extra light. Nothing says that this one is young.
- *A galaxy* would have to be within about 1.2″ and very red. AllWISE has 0.3 such sources per square degree (11
  fields, 34.6 square degrees; a twelfth at RA 150, Dec +20 is full of artefacts and left out). So by chance about 0.8
  of the 4.93 million stars searched has one within 1.5″. It would also have to be quiet in radio: less than a tenth
  of the usual ratio.

**[11][s11].** Too bright already at 4.6 µm (W1-W2 is 0.298, for such stars 0.114 ± 0.043). [Theissen & West
2017](https://arxiv.org/abs/1702.08465) knew it and suggest dust from colliding planets, at 165 ± 60 K.
- The Hyper Suprime-Cam's deeper picture shows nothing within 3″, but the star's middle is saturated.
- At 22 µm its light lies 3.0″ north, 2.3 errors. At 12 µm, where it is measured best, it is centred.
- Herschel's survey [H-ATLAS](https://arxiv.org/abs/1606.09615) lists nothing within 67″, so less than about 30 mJy at
  250 µm (4 times its noise). A galaxy like that of number 12 would show.
- We hoped its motion would tell, as light from behind stays where it is. In 273 exposures from 2014 to 2024 it moves
  135 mas a year to the west, for Gaia 144. But for 101 stars as bright within 25′, WISE and Gaia differ by 5 to 7. It
  says nothing.

**[12][s12].** Herschel has a source 2.9″ away,
[J090720.2-002900](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/MNRAS/462/3146), with 58 ± 7 mJy at 250 µm, 35 ± 8 at
350 and 136 ± 45 at 100. The 131 K that the search fits would give 1 mJy at 250. So this is cold dust, a galaxy's. The
Hyper Suprime-Cam shows a faint one about 3.8″ north-west. What speaks against: at 12 µm the light is shifted 2 errors
to the other side.

**[13][s13].** The heat at 22 µm hangs on one exposure. Without it S/N falls from 3.7 to 2.7, and the two halves of
the exposures give 3.9 and 1.4. Two red galaxies of z 21.7 and 22.0 are 4.4″ north and 4.9″ south-west.

**[14][s14].** The extra at 12 µm is sure, and 4.6 µm has some too (W1-W2 is 2.9 scatters above the usual). LoTSS has
a weak source, 3 times its error, 1.7 ± 1.3″ west and 2.5 ± 1.1″ north. By chance that has odds of 1 in 560. **The
extended object that the surveys list at 1.6″ is doubtful.** They give it g 22.9 and r 22.7, but with the star taken
away their own pictures show less than half of that there, no more than elsewhere around the star.

**[15][s15].** The radio source lies on a faint galaxy (r 23.9) that the surveys list 3.4″ south, within 0.6″. The
light at 12 µm is shifted there as it should be, and the surveys give the galaxy two thirds of it. The light at 22 µm
is 2.3 errors off, to the other side, so some of that may be noise.

**[16][s16].** At 12 µm there is hardly any extra. Galaxies of z 19.3 at 4.3″ and z 21.2 at 5.6″ are not where the
heat is. The spectrum of SDSS is that of an M dwarf.

## Tested for all 16, and no help

- **Asteroids.** In AllWISE's single exposures no star owes its heat to one short passage.
- **Artefacts.** No flag for ghosts, spikes or extended light. Moonlight touched at most a tenth of the exposures of
  6, 7, 9 and 15, and none of the others.
- **Known stars.** [SIMBAD](https://simbad.cfa.harvard.edu/) has 5, 11 and 16, none as young, double or a giant.
  Gaia's RUWE is 0.92 to 1.29. The program had already checked H-alpha, brightness for the colour, and variability.
- **Other archives.** No picture by Hubble, Webb or Spitzer ([MAST](https://mast.stsci.edu/)), and none pointed there
  by ESO's telescopes. Herschel's and Spitzer's catalogues have nothing within 60″ of the others, mostly because they
  did not look.
- **Not checked:** SPHEREx, the Keck archive, RACS at 1.4 GHz, VLASS pictures by eye, the pictures of 2MASS and
  SkyMapper, young moving groups, and the papers SIMBAD lists for the three (its server did not answer).

## What this says about the search

| Test | Settles, of 16 | Could the program do it? |
|---|---|---|
| LoTSS DR3 | 9, 15, and 14 less surely | Yes: one question for each star at [ASTRON](https://vo.astron.nl/tap) |
| Noise at 22 µm | none by itself, but 5 to 8 in number | Yes, as a second control beside that for galaxies |
| Herschel's catalogues | 12 | Yes, but they cover little of the sky |
| Place by colour | 8 | Only where the star is not saturated in two of the bands |
| Single exposures at 22 µm | 13, not surely | Yes, for little gain |

**LoTSS is the best of them.** The rule: explained if LoTSS DR3 lists a source within 5″. It would have settled 3 of
the 16, or 2 if the peak must be 5 times its error. An ordinary star would be lost in 0.44% of cases, 1% where LoTSS
is deepest. South of its reach, and over about half of the sky, the check is `NotRun`. That is [issue
104](https://github.com/0xRowdy/the-search/issues/104).

The noise control comes next. Without it the report compares 30 stars with 15 to 26 galaxies by chance, and does not
say that noise adds some.

[s1]: https://www.legacysurvey.org/viewer?ra=113.9307&dec=13.0551&layer=ls-dr11&zoom=16
[s2]: https://www.legacysurvey.org/viewer?ra=235.8490&dec=34.1591&layer=ls-dr11&zoom=16
[s3]: https://ps1images.stsci.edu/cgi-bin/ps1cutouts?pos=8.1709+44.3383&filter=color&size=240
[s4]: https://ps1images.stsci.edu/cgi-bin/ps1cutouts?pos=116.3639+85.4372&filter=color&size=240
[s5]: https://www.legacysurvey.org/viewer?ra=78.4438&dec=-25.1865&layer=ls-dr11&zoom=16
[s6]: https://www.legacysurvey.org/viewer?ra=310.9195&dec=-5.9401&layer=ls-dr11&zoom=16
[s7]: https://www.legacysurvey.org/viewer?ra=320.3240&dec=-1.5871&layer=ls-dr11&zoom=16
[s8]: https://www.legacysurvey.org/viewer?ra=65.6025&dec=-57.4800&layer=ls-dr11&zoom=16
[s9]: https://www.legacysurvey.org/viewer?ra=33.2486&dec=34.9266&layer=ls-dr11&zoom=16
[s10]: https://www.legacysurvey.org/viewer?ra=224.3898&dec=7.2319&layer=ls-dr11&zoom=16
[s11]: https://www.legacysurvey.org/viewer?ra=140.7198&dec=-0.2607&layer=ls-dr11&zoom=16
[s12]: https://www.legacysurvey.org/viewer?ra=136.8353&dec=-0.4837&layer=ls-dr11&zoom=16
[s13]: https://www.legacysurvey.org/viewer?ra=119.7408&dec=45.3810&layer=ls-dr11&zoom=16
[s14]: https://www.legacysurvey.org/viewer?ra=282.7380&dec=52.5048&layer=ls-dr11&zoom=16
[s15]: https://www.legacysurvey.org/viewer?ra=201.8679&dec=35.4125&layer=ls-dr11&zoom=16
[s16]: https://www.legacysurvey.org/viewer?ra=169.4931&dec=-1.8107&layer=ls-dr11&zoom=16
