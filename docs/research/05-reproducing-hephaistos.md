# 05. Reproducing Project Hephaistos

What the `heat` channel reproduces from [Hephaistos II](https://arxiv.org/abs/2405.02927) (Suazo et al.
2024) and [Hephaistos III](https://arxiv.org/abs/2607.25701) (Contardo et al. 2026), what it does not,
and why. Numbers are from real data fetched on 2026-12-27. `the-search verify` repeats the first table.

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
| Little glow from cold dust | the classifier's work | 290 |
| By eye; ours by the checks | 7 | 19 |

- 7% more stars pass our fit. The number depends on the template stars: with a quarter of ours, between
  7,371 and 8,761 pass.
- The paper called 328 of its last 368 stars blends, 89%. Our picture check finds the heat beside the star
  for 263 of the last 290, 91%.
- All seven candidates are among our 1,808. The checks explain B, C, D, E and G, and A by the radio source
  3.6″ from it, which the literature calls suggestive and not settled. F is one of the 19 left.
- The 19 are not findings. About 49 of the stars searched have a dusty galaxy within 3″ by chance, too
  close for WISE to tell. D and E were such galaxies.
- The control found nothing: no star passes when its infrared surprise is turned around. That speaks only
  for noise and poor templates. It says nothing about blends, which make stars brighter and never fainter,
  and a star made fainter is less likely to be detected in W3 and W4 at all.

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
  light from the Solar System and from far galaxies and reads 0.6 to 1.5 lower at the seven candidates.
  Our limit is therefore 4.4. At 4.0 it would explain away candidate C, at 4.13, which nobody thinks is a
  nebula.
- **Looking at the pictures.** The paper dropped 361 of its last 368 stars by eye, 328 of them as blends.
  We ask instead whether the W3 or W4 light is centred on the star, whether Gaia sees a second source
  within the W3 beam of 6.5″, and whether a radio survey sees anything within 10″.

### WISE's magnitude system

The swarm's magnitudes use the WISE team's own zero, which is tied to a source whose light falls as the
inverse square of frequency, and the full response curves. Blackbodies of 141 to 566 K then have the colours
in Table 1 of [Wright et al. 2010](https://arxiv.org/abs/1008.0031) to within 0.006 mag. The tests check this.

## How the checks behave on ordinary stars

- **Heat beside the star.** Tried on 180 ordinary stars without any excess. At most 7 of them (4%) would
  be explained away wrongly: 3 look shifted by three errors, and for 4 the search for a centre walks
  away from the star. A true swarm could be lost the same way.
- **Background galaxy.** WISE cannot rule this out for any star. Within 1″ about 6 of 5 million stars have
  a dusty galaxy behind them by chance ([Hephaistos IV](https://arxiv.org/abs/2607.09460)). The check is
  always `NotRun`, and no star can get past `Unvetted` on WISE data alone.

## What the search misses

Made-up swarms were put around 5,443 random stars within 300 pc. Of the 5,443 with a swarm at 200 K:

| | 10% hidden | 50% hidden | 90% hidden |
|---|---|---|---|
| Come through every cut | 1,721 (32%) | 2,815 (52%) | 2,944 (54%) |
| No clean W3 and W4 detection | 2,106 | 1,129 | 994 |
| Too little signal in W3 or W4 | 465 | 127 | 27 |
| No model fits | 256 | 421 | 544 |
| Doubtful positions, variable, extended or maybe not a star | 723 | 766 | 747 |
| H-alpha in emission | 172 | 185 | 187 |

939 of them, 17%, carry an image-fault flag and are lost whatever the swarm. Below a cover of 10% the
paper's first grid has no model. At 5% only 170 stars (3%) come through, and at 3% almost none. Candidate
F, at 3 to 6%, is one of the few that do.

The checks cost more. Of 300 random stars given a swarm at 200 K hiding 50%, 90 (30%, 95% range 25 to 35%)
come through the cuts and then the checks. Another 73 pass the cuts and are then explained away wrongly: 67
by the limit on glowing dust, which closes off the sky near the Milky Way's plane, 5 by a second source in
the beam and 1 by a radio source. The pictures are not part of this number, because a made-up swarm is in no
picture: the 4% above comes on top.

## Limits of the archive

ESA's Gaia archive stops an anonymous question after 60 seconds. The sample is therefore asked for in 243
pieces by parallax, and the distance limit is applied here, not there. H-alpha is asked for only the
stars that are left.

Of the two working copies of VizieR, the one at CfA lost its database during our run. It then answers with an
empty table and an error inside, and status 200. The search refuses such an answer and asks the copy at IDIA.
