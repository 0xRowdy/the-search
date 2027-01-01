# 13. The 16 heat stars that were left open, looked at by hand

The heat search leaves 16 stars whose extra light at 12 and 22 µm no check explains (`Unvetted` in `heat.json` of
[results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2)). For each we looked at the pictures and at
catalogues the program does not ask ([issue 94](https://github.com/0xRowdy/the-search/issues/94)). Done on 2026-12-27
and 28, and corrected after an [independent review](https://github.com/0xRowdy/the-search/pull/105).

**In short.** Two most likely share their beam with a galaxy (9 and 15), and one is most likely noise (16). Two have a
sure neighbour, but nothing shows that the heat is its (8 and 12). Eleven stay open, and for five of those noise is
enough (1, 4, 6, 7 and 13). Three of the open ones have extra light at 12 µm that is far too strong for noise: 10, 11
and 14.

| | Gaia DR3 | Most likely ordinary cause | How sure | What would settle it |
|---:|---|---|---|---|
| 1 | `3162645863294782592` | a galaxy 4.2″ east, or noise | open | A |
| 2 | `1371107973547799168` | unknown | open | A |
| 3 | `388496769931215104` | something to the north | open | A |
| 4 | `1150288006756417792` | noise at 22 µm would be enough | open | B |
| 5 | `2956570141274256512` (candidate F) | unknown; Euclid finds no likely galaxy ([note 28](28-euclid-beside-two-heat-stars.md)) | open | A |
| 6 | `6913401804588339456` | noise at 22 µm would be enough | open | B |
| 7 | `2685938170277590656` | noise, or something hidden beside it | open | B |
| 8 | `4679238604089329152` | noise, or perhaps a galaxy: Euclid sees something broad 0.8″ away. The second object 0.6″ south is most likely a white dwarf, which gives no such heat ([note 28](28-euclid-beside-two-heat-stars.md)) | object sure, heat open | A |
| 9 | `326460090507878656` | a galaxy with radio light, 2.2″ away | likely | A |
| 10 | `1161002781927857024` | a dust disk, or a galaxy behind the star | open | C |
| 11 | `3839298551822333568` | a galaxy behind the star, or a dust disk | open | D |
| 12 | `3842760462966350080` | a dusty galaxy about 3″ west: perhaps at 22 µm, not at 12 | galaxy sure, heat open | A |
| 13 | `932266120962123136` | noise at 22 µm would be enough | open | B |
| 14 | `2146092735729226112` | a galaxy with weak radio light about 3″ away, or a dust disk | open | A |
| 15 | `1473407875425581312` | a galaxy with radio light, 3.4″ south | likely | A |
| 16 | `3790857776059211392` | noise at 22 µm | likely | B |

- **A**: a picture near 12 or 21 µm sharper than 0.5″ (Webb's MIRI). It shows whose the heat is.
- **B**: any picture near 22 µm deeper than WISE's. Noise will not be there again.
- **C**: a spectrum from 5 to 28 µm (MIRI). Dust of rock has broad features near 10 µm, a galaxy has lines at its
  redshift.
- **D**: a sharp picture today, best in the near infrared. The star has moved 2.4″ since WISE looked in 2010, so what
  was behind it then now stands beside it.

## Where the numbers come from

- **By the script.** [`tools/check/heat_by_hand.py`](../../tools/check/heat_by_hand.py) repeats both tables of the next
  section (`place`), the radio sources (`radio`), the noise (`noise`) and the place by colour of number 8 (`colour`).
  It uses only Python's standard library and shares no code with the program.
- **By hand, twice.** By the AI agent that wrote this note and by the reviewer, each with their own code: what the
  surveys, CatWISE and Herschel list; the two points fitted to number 8; the pictures of 2, 9 and 12; the single
  exposures of 6, 10 and 13.
- **By hand, once.** By the agent alone: the pictures of the other stars, with the star taken away where it is not
  saturated; the other single exposures; the red sources counted for 10 and the motion of 11; SIMBAD, SDSS, MAST and
  ESO.

## Where the heat is centred

Extra light at 12 µm is what is left after the star's own, in errors. The star's own is W1 and the usual W1-W3 of our
template stars within 0.3 mag of its colour. Shifts are measured in the
[AllWISE pictures](https://irsa.ipac.caltech.edu/Missions/wise.html) that the program used: arcsec east and north of
the star's place in 2010, and the error along each axis. Chi-square says how well both shifts fit light at the star: 4
numbers, so about 4 is good. The last column is the [LoTSS DR3](https://arxiv.org/abs/2602.15949) radio survey at 144
MHz: mJy a beam and distance, or 5 times the error there if it lists nothing.

| | 12 µm extra | S/N at 22 µm | Shift at 12 µm | Shift at 22 µm | Chi-square | LoTSS |
|---:|---:|---:|---|---|---:|---|
| 1 | 2.3 | 3.5 | +1.9 +1.2 (1.2) | +2.2 -2.7 (2.4) | 5.6 | 4.60 at 6.5″, 33 in all |
| 2 | 4.6 | 4.1 | +1.8 -0.5 (0.9) | +0.4 +1.3 (2.0) | 4.7 | < 0.4 |
| 3 | 4.0 | 3.6 | -0.3 +2.4 (0.9) | +2.0 +1.6 (2.3) | 8.8 | 0.31 at 10.0″ |
| 4 | 3.0 | 4.1 | +1.3 +0.5 (1.1) | +1.1 +0.5 (2.0) | 1.8 | < 0.4 |
| 5 | 3.0 | 4.5 | -0.4 +0.7 (0.9) | +0.5 -2.8 (1.9) | 3.0 | not covered |
| 6 | 3.1 | 3.6 | -0.8 +1.1 (1.3) | +4.3 -0.8 (2.3) | 4.7 | not covered |
| 7 | 2.2 | 3.5 | +3.2 +1.2 (1.3) | +3.7 +3.3 (2.4) | 11.3 | < 1.5 |
| 8 | 2.7 | 3.7 | +0.6 -1.9 (0.9) | +0.4 -0.1 (2.3) | 4.9 | not covered |
| 9 | 4.9 | 3.7 | -1.2 -0.6 (0.8) | -1.3 +0.6 (2.2) | 3.4 | **0.87 at 2.2″** |
| 10 | 6.5 | 13.7 | +0.2 -0.1 (0.6) | +0.2 +0.2 (0.7) | 0.3 | < 0.6 |
| 11 | 10.8 | 6.6 | -0.5 +0.1 (0.6) | +1.2 +2.6 (1.3) | 5.7 | < 1.4 |
| 12 | 4.6 | 5.0 | +1.9 -0.3 (0.9) | +0.1 +1.1 (1.7) | 4.6 | < 1.3 |
| 13 | 2.9 | 3.5 | 0.0 +1.7 (1.1) | -3.2 -1.9 (2.4) | 5.1 | < 0.4 |
| 14 | 9.8 | 3.9 | -0.3 +0.7 (0.6) | +1.2 -0.4 (2.1) | 1.8 | **0.24 at 3.0″** |
| 15 | 2.6 | 4.0 | +0.6 -1.7 (1.0) | +2.5 +1.8 (2.1) | 5.3 | **2.35 at 2.9″** |
| 16 | 1.7 | 3.6 | +0.5 -0.2 (1.1) | -0.7 +1.6 (2.3) | 0.8 | < 8 |

The same for everything we name near a star. Here the extra light sits at the neighbour and the star keeps its own, and
the error of the neighbour's place counts too.

| | Neighbour, place from the star in 2010 | At 12 µm | At 22 µm | Together | At the star |
|---:|---|---:|---:|---:|---:|
| 1 | galaxy, +4.2 +0.2 | 1.8 | 2.2 | 4.0 | 5.6 |
| 1 | radio source, +6.5 +0.3 | 12.5 | 4.8 | 17.3 | 5.6 |
| 2 | faint light, +1.0 +1.6 | 5.0 | 0.1 | 5.1 | 4.7 |
| 3 | best of three sources, -4.2 +4.5 | 20.5 | 8.3 | 28.8 | 8.8 |
| 4 | red source, -7.4 +0.8 | 56 | 17 | 73 | 1.8 |
| 5 | galaxy, -1.5 -4.7 | 25.9 | 2.1 | 28.1 | 3.0 |
| 6 | faint point, -3.5 +2.0 | 4.1 | 13.0 | 17.1 | 4.7 |
| 8 | second object, +0.1 -0.6 | 3.5 | 0.1 | 3.6 | 4.9 |
| 9 | radio source, -1.7 +1.0 | 2.7 | 0.1 | 2.8 | 3.4 |
| 12 | galaxy in the picture, -4.1 +1.2 | **19.9** | 4.6 | 24.5 | 4.6 |
| 12 | Herschel's source, -2.9 +0.9 | 8.6 | 1.9 | 10.5 | 4.6 |
| 13 | better of two galaxies, -0.7 +4.3 | 3.6 | 7.9 | 11.5 | 5.1 |
| 14 | radio source, -1.5 +2.7 | 2.8 | 2.7 | 5.5 | 1.8 |
| 15 | galaxy, +0.5 -3.1 | 0.2 | 6.3 | 6.4 | 5.3 |
| 16 | nearest of three, +1.7 -2.9 | 1.0 | 4.6 | 5.7 | 0.8 |

**The shifts can rule a neighbour out, but never prove one.** The largest gain is 1.6, at number 1.

## Noise at 22 µm: on average 5 to 8 stars, in one search 1 to 14

The search looks at 326,455 stars and asks for S/N 3.5 at 22 µm. So many stars give noise many chances, and the program
had no control for that then: the one it had counts only [galaxies behind stars](05-reproducing-hephaistos.md).

We took the noise from AllWISE itself, at 6,953 stars like ours in 12 fields. Its fluxes can go below zero, and nothing
but noise does that. 61 stars are below -2 errors where the catalogue's errors predict 158, so the noise is 0.92 times
what it says. The reviewer finds 0.95 in 12 other fields. Then we gave such noise to random stars within 300 pc and let
the search's cuts judge them.

| Noise | Stars it brings through the cuts | S/N 3.5 to 4 | 4 to 4.5 | above 4.5 |
|---|---:|---:|---:|---:|
| with the catalogue's errors | 16.2 | 13.1 | 2.8 | 0.3 |
| 0.92 times those, as we measured | 10.0 | 8.7 | 1.2 | 0.1 |

Of 139 made-up swarms that pass the cuts, 67 also pass
[the checks](05-reproducing-hephaistos.md#what-the-search-misses). If the checks treat noise the same way, 5 to 8 stars
are left on average. One search scatters around that: 1 to 14 (95%, Poisson). It says how many, not which. Of the stars
that noise brings in, 24% have 3 errors or more of extra light at 12 µm, 4% have 4 or more, none has 5. So noise alone
is unlikely for 2, 3, 9 and 12 and ruled out for 10, 11 and 14.

- **What this assumes.** Below the cut each star has only its own bare light at 22 µm. A faint galaxy of 1 to 3 errors
  that noise lifts over the cut is in neither this count nor the one for galaxies. And the noise above zero is taken to
  be like that below. So 10 to 16 is more likely too low than too high.
- **Since then the search measures this itself:** where little dust glows, 0 to 12 stars through the cuts and 0 to 8 through the
  checks, in one search ([note 05](05-reproducing-hephaistos.md#what-the-controls-measure-and-what-not)). All of the 16 lie in such
  places. It is less than here for two reasons. In 20 places picked at random the middle of the noise is zero once the star's own light
  is taken off, and not 0.18, as we took it above, if one leaves out faint galaxies. And the picture at 12 µm explains some of these stars too.
- **Taking exposures away does not tell noise from steady light.** Both lose S/N when the strongest exposure goes. It
  only shows a single bad exposure or an asteroid.

## Radio: three where chance gives 0.03

LoTSS DR3 lists 13.7 million sources over 46% of the sky, far more than the surveys the program asks. It covers 13 of
the 16. Three have a source within 3.5″, where chance gives 0.025, by the sources within 10 arcmin of each star. We
chose 3.5″ after seeing the three. It does no harm: within 5″ it is 3 against 0.05, within 10″ 4 against 0.21.

Does a source there mean a galaxy that gives the heat? Mostly yes. Of 156 stars whose heat WISE itself shows beside the
star, 6 have a LoTSS source within 3.5″ (by chance 0.5), 9 within 5″ (1.1) and 36 within 10″ (4.4). The other way round
it proves little: LoTSS does not see the sure galaxy at number 12. Galaxies that form stars have about as much radio
light as heat: the logarithm of 24 µm over 1.4 GHz is [0.84 ± 0.28](https://arxiv.org/abs/astro-ph/0406030). We took 22
µm for 24, and 144 MHz times 0.20 for 1.4 GHz (a spectral index of -0.7). That gives 1.1 for number 9, 0.7 for 15, 1.5
for 14 and more than 1.9 for 10. So it speaks against a galaxy at 10, and a little at 14.

LoTSS DR3 (Shimwell et al. 2026, with LOFAR) is served by [ASTRON](https://vo.astron.nl/) under CC BY-SA 3.0.

## Star by star

"The surveys" are the [DESI Legacy Surveys DR11](https://www.legacysurvey.org/dr11/). Each number links to their
pictures, for 3 and 4 to [Pan-STARRS](https://arxiv.org/abs/1612.05560).

- **[1][s1].** The surveys list a galaxy of z 19.7 at 4.2″ east and a point of z 19.5 at 3.8″ south-east. The heat is
  shifted to the galaxy's side, but fits its place only a little better than the star's. Against it: the surveys give
  most of the W3 light to the star, 155 ± 52 nanomaggies against 51 ± 43 ([note 05](05-reproducing-hephaistos.md)), and
  the 33 mJy radio source lies 2.3″ farther out than the galaxy, where the heat is not. Noise would do as well.
- **[2][s2].** With the star taken away, something faint is left 2.0″ north-east in g, r and z. It is 3 to 6 times the
  scatter around this star, but in r and z only 0.5 to 2 times what other stars leave there. The surveys do not list
  it. It may be a leftover of the star.
- **[3][s3].** The surveys have no picture. Pan-STARRS has something extended 6.3″ north-east (i 21.0),
  [CatWISE](https://cdsarc.cds.unistra.fr/viz-bin/cat/II/365) sources 6.2″ north-west and 7.4″ north. The light at 12
  µm is shifted 2.7 errors north, but too little for any of them alone.
- **[4][s4].** Pan-STARRS shows nothing beside it, but is not deep. The heat is not at the very red source (W1-W2 1.26)
  that CatWISE has 7.3″ west.
- **[5][s5].** Candidate F of [Hephaistos II](https://arxiv.org/abs/2405.02927). The heat is not at the galaxy of z
  21.5 that is 4.9″ south. S/N 4.47 at 22 µm is rare for noise. [Ren et al. 2026](https://arxiv.org/abs/2607.03619)
  find its light at 12 µm elongated, but no source close enough to explain it. **Added on 2027-01-01:** nor do we in Euclid's
  sharper pictures ([note 28](28-euclid-beside-two-heat-stars.md)). They would miss 53 to 85% of the
  galaxies that matter if they are nearer than 1.5″ to the star.
- **[6][s6].** The surveys list a faint point (r 22.9) 4.2″ west. The heat at 22 µm lies on the other side. The single
  exposures add up to S/N 4.0, and to 3.1 without the strongest. For a steady source that would be 3.4.
- **[7][s7].** At 12 and at 22 µm the light is shifted the same way, north-east. Together that has a chance of 2.3%, so
  among 16 stars it is no surprise. The [Dark Energy Survey](https://arxiv.org/abs/2101.05765) shows nothing there.
- **[8][s8].** Not one point. In blue light it sits farther south than in red: 0.179″ from z to g, where 10 other stars
  in the picture show 0.013 with a scatter of 0.009. Two points fit far better than one, the second 0.55 to 0.60″ south
  with g 20.3 and r 20.0 (the reviewer: 0.6 to 0.7″, 20.5 and 20.3). It may be a galaxy or a cool white dwarf, and a
  white dwarf would not give the heat. The shift does not decide, and noise fits too. **Added on 2027-01-01:** it is most
  likely a white dwarf. Gaia DR4 has it moving with the star, and for Euclid it is a point. **And there is a third
  thing:** Euclid has something broad, VIS 21.5, 0.31″ east and 0.74″ south of the star. A galaxy there is a possible
  explanation of the heat, not a shown one ([note 28](28-euclid-beside-two-heat-stars.md#the-source-085-from-star-8)).
- **[9][s9].** LoTSS has a source at 10 times its error, 1.9″ west and 1.2″ north. By chance that has odds of 1 in 280.
  Its radio light is what a galaxy with this much heat should have. **The galaxy is inferred, not seen:** the surveys
  have only a z picture there, and it shows nothing sure down to about 21.
- **[10][s10].** The best measured of all. The heat is there in both of WISE's visits, 181 days apart. It is 1.4 mJy at
  12 µm, about half of it the star's, and 10.3 mJy at 22. At 4.6 µm there is no extra. Nothing else is within 12″, but
  closer than about 1″ the star outshines everything. *A dust disk* fits all of this. About
  [0.02% of old red dwarfs](https://arxiv.org/abs/1702.08465) have such extra light. Nothing says that this one is
  young. *A galaxy* would have to be within about 1.2″ and very red: W4 below 7.4, W3-W4 above 3.6 and W2 above 14.9,
  or it would show at 4.6 µm. AllWISE lists 10 such with S/N above 5 in 11 of our fields (34.6 square degrees; the
  twelfth, at RA 150, Dec +20, is full of artefacts). So by chance about 0.8 of the 4.93 million stars searched has one
  within 1.5″. It would also be 12 times quieter in radio than usual.
- **[11][s11].** Too bright already at 4.6 µm (W1-W2 is 0.298, for such stars 0.114 ± 0.043).
  [Theissen & West 2017](https://arxiv.org/abs/1702.08465) knew it and suggest dust from colliding planets, at 165 ± 60
  K. [Hyper Suprime-Cam](https://arxiv.org/abs/2108.13045)'s deeper picture shows nothing within 3″, but the star's
  middle is saturated. At 22 µm its light lies 2.9″ off, 2.2 errors. At 12 µm, where it is measured best, it is
  centred. Herschel's survey [H-ATLAS](https://arxiv.org/abs/1606.09615) lists nothing within 67″, so less than about
  30 mJy at 250 µm (4 times its noise). A galaxy like that of number 12 would show. Its motion in WISE, 135 mas a year
  to the west where Gaia has 144, says nothing: for 101 stars as bright within 25′ the two differ by 5 to 7.
- **[12][s12].** Herschel has a source 2.9″ away,
  [J090720.2-002900](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/MNRAS/462/3146), with 58 ± 7 mJy at 250 µm, 35 ± 8 at
  350 and 136 ± 45 at 100. The 131 K that the search fits would give 1 mJy at 250. So this is cold dust, a galaxy's.
  Hyper Suprime-Cam shows a faint arc from 3″ north-west to 5″ west that may be it. **But the light at 12 µm is on the
  other side of the star**, 4.5 errors from where this arc would put it (the reviewer: 5). At 22 µm the galaxy may give
  the heat. The extra light at 12 µm has no explanation yet.
- **[13][s13].** The single exposures add up to S/N 3.7, and to 2.7 without the strongest. For a steady source that
  would be 3.1, and as low as 2.7 in 2% of cases: no surprise among 16 stars. The heat is at neither of two red
  galaxies 4.4″ north and 4.9″ south-west.
- **[14][s14].** The extra at 12 µm is sure, and 4.6 µm has some too (W1-W2 is 2.9 scatters above the usual), as warm
  dust would give. LoTSS has a source, which by chance has odds of 1 in 560. But it is only 3.2 times its error, the
  heat fits the star better, and it is weak for so much heat. The extended object that the surveys list 1.6″ north-west
  (g 22.9, r 22.7) is doubtful: with the star taken away their own pictures show about half of it in g and nothing sure
  in r.
- **[15][s15].** The radio source, 31 times its error, lies within 0.6″ of a faint galaxy (r 23.9) that the surveys
  list. The extra light at 12 µm is weak, 2.6 errors, but shifted there as it should be, and the surveys give the
  galaxy two thirds of it. The light at 22 µm is 2.5 errors off, to the other side, and the surveys give the galaxy
  none of it. So that may be noise.
- **[16][s16].** At 12 µm there is hardly any extra. The nearest object is a blue point (g 21.6, z 21.2) 3.4″
  south-east. The heat fits neither that nor the galaxies of z 19.3 and 21.2 at 4.6″ and 5.2″. The
  [SDSS spectrum](https://arxiv.org/abs/2112.02026) is that of an M dwarf.

## Tested for all 16, and no help

- **Asteroids.** In AllWISE's single exposures no star owes its heat to one short passage.
- **Artefacts.** No flag for ghosts, spikes or extended light. Moonlight touched at most a tenth of the exposures of 6,
  7, 9 and 15, and none of the others.
- **Known stars.** [SIMBAD](https://simbad.cfa.harvard.edu/) has 5, 11 and 16, none as young, double or a giant. Gaia's
  RUWE is 0.92 to 1.29.
- **Other archives.** No picture by Hubble, Webb or Spitzer ([MAST](https://mast.stsci.edu/)), none pointed there by
  [ESO's telescopes](https://archive.eso.org/). Herschel's and Spitzer's catalogues have nothing within 60″ of the
  others, mostly because they did not look.
- **Not checked:** SPHEREx, the Keck archive, RACS at 1.4 GHz, VLASS pictures by eye, the pictures of 2MASS and
  SkyMapper, young moving groups, and the papers SIMBAD lists for the three (its server did not answer).

## What this says about the search

- **LoTSS told most.** It points at 9, 15 and, weakly, 14. As a check it would find about 5% of the blends that WISE
  shows, for 0.44% of ordinary stars lost. The three suggested the rule, so they are no test of it. What it needs
  before it may say `Explained` is in [issue 104](https://github.com/0xRowdy/the-search/issues/104).
  **Since then the search asks LoTSS itself**, and explains 9 and 15 by it, but not 14, whose source is too weak. It takes
  0.12% of ordinary stars ([note 15](15-radio-beside-heat-stars.md)).
- **The report needed a control for noise.** It compared 30 stars with 15 to 26 galaxies by chance, and did not say
  that noise adds some. Since [issue 106](https://github.com/0xRowdy/the-search/issues/106) it does.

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
