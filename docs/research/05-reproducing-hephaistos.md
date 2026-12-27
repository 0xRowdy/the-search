# 05. Reproducing Project Hephaistos

What the `heat` channel reproduces from [Hephaistos II](https://arxiv.org/abs/2405.02927) (Suazo et al.
2024) and [Hephaistos III](https://arxiv.org/abs/2607.25701) (Contardo et al. 2026), what it does not,
and why. Numbers are from real data fetched on 2026-12-27. `the-search verify` repeats the first table from
[recorded answers](https://github.com/0xRowdy/the-search/releases/tag/data-heat-1) of the archives, and
`the-search verify --live` asks the archives again. The radio sources come from VizieR, whose terms for
copies we could not find, so only `--live` checks those.

## What agrees

| Published | Ours |
|---|---|
| 220,745 and 6,216,900 models | the same |
| Temperature and cover of candidates A to F, H, I, J | within 1.1 combined errors, all nine |
| A to G pass every cut; H, I, J fail on S/N | the same |
| About 5 million stars within 300 pc | 4.93 million |
| About 320,000 with clean W3 and W4 detections | 330,000 ± 17,000 |
| How much A to G vary | within 17% |
| W3 light of A to F sits 0.70 to 3.77″ from the star ([Ren et al. 2026](https://arxiv.org/abs/2607.03619)) | within 1.1 combined errors, all six |
| Radio source beside A, B and G, none beside C to F ([Ren et al. 2024](https://arxiv.org/abs/2405.14921)) | the same |
| The three ids Hephaistos III prints rounded | Gaia knows none of them |

The two star counts are estimates from 2 million random Gaia sources, so they carry counting errors.

### The funnel

One full run of `the-search heat`:

| After | Published | Ours |
|---|---|---|
| Within 300 pc | ~5,000,000 | 4,930,000 (estimate) |
| Clean W3 and W4 detections | ~320,000 | 326,455 |
| Model within 0.2 mag | 11,243 | 12,020 |
| Image classifier | 5,732 | not possible, see below |
| Extended, variable, doubtful positions, maybe not a star | 5,137, with H-alpha | 10,378 |
| S/N at least 3.5 in W3 and W4 | 368 | 1,895 |
| H-alpha in emission | counted above | 1,808 |
| Little glow from cold dust | the classifier's work | 282 |
| By eye; ours by the checks | 7 | 20 |

- 7% more stars pass our fit. The number depends on the template stars: with a quarter of ours, between
  7,371 and 8,761 pass.
- 2,848 rows of Gaia's answers lack a value we need, mostly the BP and RP magnitudes, and are left out. 2,482
  of them are within 300 pc.
- The paper called 328 of its last 368 stars blends, 89%. Our picture check finds the heat beside the star
  for 252 of the last 282, also 89%.
- All seven candidates are among our 1,808. The checks explain B, C, D, E and G, and A by the radio source
  3.6″ from it, which the literature calls suggestive and not settled. F is one of the 20 left.

### The 20 that no check explains

They are not findings, and several must be galaxies.

- As a group their heat is beside them. No single shift in W3 reaches three errors, but together they give
  chi-square 60 for 40 degrees of freedom, and chance gives that much in 2.1% of cases.
- By chance, very roughly 49 of the stars searched have a dusty galaxy within 3″, too close for WISE to
  tell. D and E were such galaxies. The number is worth little: Hephaistos IV (section 5.1) says this
  calculation "does not represent a reasonable estimate of the actual contamination rate". It counts galaxies
  that the other cuts would remove, and only those with W3−W4 between 2.84 and 3.25, a colour that 6 of the
  20 have.
- `1424177207932416384` is most likely one. The [review](https://github.com/0xRowdy/the-search/pull/12#issuecomment-8117308335)
  found an extended object 1.9″ east of it in the DESI Legacy Surveys, on the side where the W3 light sits.
- `2631872774062629120` is most likely a blend. The [second review](https://github.com/0xRowdy/the-search/pull/12#issuecomment-8118249852)
  found a source 6.9″ south-west of it in the DESI Legacy Surveys, which measure 208 ± 41 nanomaggies in W3
  there and 62 ± 40 at the star, in DR9. We read the same numbers there, and DR10 agrees. The W3 light is
  off centre to that side, though by less than one error. Gaia does not list the source.
- The search does not ask that survey yet, and nobody has looked there at the other 18.
- Three were published before: F, and `1424177207932416384` and `3839298551822333568` among the stars with
  extreme infrared light of [Theissen & West 2017](https://arxiv.org/abs/1702.08465), who suggest dust from
  colliding planets. The report names the paper.

### What the control measures, and what not

The control turns each star's infrared surprise around, so that too faint becomes too bright. None passes, but
that was close to certain, as the review pointed out. To pass, a star must be about 2.5 magnitudes too faint
in W4 and still have S/N 3.5 there. Only 4,100 of the 326,455 stars are bright enough for that at all, noise
would have to take away 32 standard deviations, and the faintest real case is 1.7 magnitudes. So it only shows
that WISE lists no wildly wrong W4 magnitudes.

It does not measure how often a galaxy lies behind a star by chance, the false alarm that matters most here.
Nothing in the search measures that yet.

## What differs

### Candidate G: 133 K and 6.6%, not 100 K and 13.1%

Only a coarse grid gives the printed numbers. If the smallest cover on offer is 10%, as in the paper's
first grid, the mean model is 109 ± 8 K with 10%: 0.8 and 1.1 errors from the printed value. The fine
grid, which the paper says it used for its final seven, reaches lower covers and finds a much better
model there: 0.086 mag off at 134 K and 5.4%, against 0.191 at the printed values. So the printed
numbers for G look like the coarse grid's. This is our reading and not something the paper says.

`verify` compares G on the coarse grid and prints both. The search reports the fine grid's values.

### What the printed errors mean

The paper does not say where "138 ± 6 K" comes from. The closest single model does not reproduce the
printed values. The mean and the scatter of *all* models within 0.2 mag do, so that is what we report.
The scatter is not a measurement error. It says how wide a range of swarms would pass.

### Our templates are not theirs

The paper gives the rules for its 265 template stars but not the list. Ours follow the same rules (see
`heat/templates.blood`) but are other stars, so no number can agree exactly.

The paper says it considered WISE's saturation limits. Within 100 pc every star brighter than about
absolute G 4 is above them, so templates that bright cannot be free of saturation, in either list. It
costs up to 0.2 mag in W2 and less elsewhere.

### Two steps nobody can repeat

- **The image classifier.** Its weights are not published. We use the sky's glow at 100 micrometres in
  its place: above 5 MJy/sr WISE takes knots of dust for stars
  ([Kennedy & Wyatt 2012](https://arxiv.org/abs/1207.0521)). Their number is for the IRIS map. The map we
  can ask, from [Schlegel et al. 1998](https://ui.adsabs.harvard.edu/abs/1998ApJ...500..525S), leaves out
  light from the Solar System and from far galaxies, so the same place reads lower there. See below for how
  much.
- **Looking at the pictures.** The paper dropped 361 of its last 368 stars by eye, 328 of them as blends.
  We ask instead whether the W3 or W4 light is centred on the star, whether Gaia sees a second source
  within the W3 beam of 6.5″, and whether a radio survey sees anything within 10″.

### WISE's magnitude system

The swarm's magnitudes use the WISE team's own zero, which is tied to a source whose light falls as the
inverse square of frequency, and the full response curves. Blackbodies of 141 to 566 K then have the colours
in Table 1 of [Wright et al. 2010](https://arxiv.org/abs/1008.0031) to within 0.006 mag. The tests check this.

### The dust limit was first set after seeing the answer

Our first limit was 4.4, chosen when we knew that candidate C reads 4.13 and that a limit of 4.0 would
explain it away. So it proved nothing that C passed. The limit now comes from places that have nothing to do
with the candidates. We asked for both maps at 320 random points of the sky, and got both at 281. Where IRIS
shows 4 to 6 MJy/sr (36 points), the other map shows 0.81 less: that is the middle value, and two thirds lie
between 0.61 and 1.01. We chose this rule before we looked. So 5 becomes 4.2.

C still passes, by 0.07. That is no evidence for the limit. 8 more stars are now explained by dust.

## How the checks behave on ordinary stars

- **Heat beside the star.** Tried on ordinary stars without any excess. Of the 124 with S/N 3.5 in both W3
  and W4, 2 (1.6%) would be explained away wrongly. A true swarm could be lost the same way.
- **Background galaxy.** WISE cannot rule this out for any star. Within 1″ about 6 of 5 million stars have
  a dusty galaxy behind them by chance ([Hephaistos IV](https://arxiv.org/abs/2607.09460)). The check is
  always `NotRun`, and no star can get past `Unvetted` on WISE data alone.

## What the search misses

Made-up swarms were put around 5,443 random stars within 300 pc. Of the 5,443 with a swarm at 200 K:

| | 10% hidden | 50% hidden | 90% hidden |
|---|---|---|---|
| Come through every cut | 1,718 (32%) | 2,404 (44%) | 1,096 (20%) |
| Too faint for Gaia or 2MASS to list | 422 | 1,055 | 2,924 |
| No clean W3 and W4 detection | 1,697 | 793 | 509 |
| Too little signal in W3 or W4 | 459 | 6 | 0 |
| No model fits | 249 | 221 | 126 |
| Doubtful positions, variable, extended or maybe not a star | 727 | 784 | 641 |
| H-alpha in emission | 171 | 180 | 147 |

A swarm that hides 90% makes its star 2.5 magnitudes fainter, and a star that Gaia or 2MASS does not list is
never searched. We count a star as listed down to G 21 and, in 2MASS, to the limits its paper promises for the
whole sky. In most places 2MASS goes deeper: 6% of the real stars are fainter than our rule allows. So these
rates are on the low side. With G 21 and J 17 instead, 50% hidden gives 51% and 90% hidden gives 30%. Not
counted at all: Gaia measures the distance of a fainter star less well.

939 of the stars, 17%, carry an image-fault flag and are lost whatever the swarm. Below a cover of 10% the
paper's first grid has no model. At 5% only 170 stars (3%) come through, and at 3% almost none. Candidate
F, at 3 to 6%, is one of the few that do.

The checks cost more. Of 300 random stars given a swarm at 200 K hiding 50%, 69 (23%, 95% range 19 to 28%)
come through the cuts and then the checks. Another 70 pass the cuts and are then explained away wrongly: 61
by the limit on glowing dust, which closes off the sky near the Milky Way's plane, 8 by a second source in
the beam and 1 by a radio source. The pictures are not part of this number, because a made-up swarm is in no
picture: the 1.6% above comes on top.

## Limits of the archive

ESA's Gaia archive stops an anonymous question after 60 seconds. The sample is therefore asked for in 241
pieces by parallax, and the distance limit is applied here, not there. H-alpha is asked for only the
stars that are left.

A copy of VizieR in trouble leaves catalogues out of its answer, or lists them without their rows, and still
says it examined them all. On 2026-12-27 the copy at CfA did this in 203 of 394 answers and the one at IDIA in
none of 386. Every star we ask about is in Gaia, so the search refuses an answer that does not list the star
itself, takes from the other copy what one leaves out, and reports a check as not run if both leave it out.
