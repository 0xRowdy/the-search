# 05. Reproducing Project Hephaistos

What the `heat` channel reproduces from [Hephaistos II](https://arxiv.org/abs/2405.02927) (Suazo et al.
2024) and [Hephaistos III](https://arxiv.org/abs/2607.25701) (Korn et al. 2026), what it does not,
and why. Numbers are from real data fetched on 2026-12-27. `the-search verify` repeats the first table from
[recorded answers](https://github.com/0xRowdy/the-search/releases/tag/data-heat-1) of the archives, and
`the-search verify --live` asks the archives again. The radio sources come from VizieR, whose terms for
copies we could not find, so only `--live` checks those. The same goes for the DESI Legacy Surveys. IRSA's map of the
dust that glows is checked only there too, in one field where [Sanders et al. 2007](https://arxiv.org/abs/astro-ph/0701318)
print its brightness. The counts of stars are those of
[results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2), and the text says where a later change to the
search gives others.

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
| Place of the active galaxy beside G ([Ren et al. 2025](https://arxiv.org/abs/2501.05152), table 3) | LoTSS DR3 has it 0.28″ from there |
| JWST's place for the galaxy behind D ([Hephaistos IV](https://arxiv.org/abs/2607.09460), last table) | the DESI Legacy Surveys list one 0.40″ from it, [farther from the star](#candidate-d-the-surveys-put-the-galaxy-farther-out-than-jwst) |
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
| By eye; ours by the checks | 7 | 16 |

- 7% more stars pass our fit. The number depends on the template stars: with a quarter of ours, between
  7,371 and 8,761 pass.
- 2,848 rows of Gaia's answers lack a value we need, mostly the BP and RP magnitudes, and are left out. 2,482
  of them are within 300 pc.
- The paper called 328 of its last 368 stars blends, 89%. Our picture check finds the heat beside the star
  for 252 of the last 282, also 89%.
- All seven candidates are among our 1,808. The checks explain B, C, D, E and G. F is one of the 16 left. In results-2
  the radio source 3.6″ from A explained it too. It does not any more: its place is too blurred to say that it is not
  the star ([note 15](15-radio-beside-heat-stars.md)). Sharper radio pictures exist and did not settle it. The literature calls it
  suggestive.

### The 16 that no check explains

They are not findings. Chance alone could account for them, see the next section.
[Note 13](13-heat-stars-by-hand.md) looks at each by hand.

**Since results-2 it is 15.** The search asks a deeper radio survey, and a radio source explains the heat only if the
heat can come from there. That explains `326460090507878656` and `1473407875425581312`, and candidate A is open again
([note 15](15-radio-beside-heat-stars.md)). What follows is about the 16.

There were 20 until the search asked the [DESI Legacy Surveys](https://www.legacysurvey.org/dr11/), whose
pictures are about five times as sharp as WISE's. The
[first review](https://github.com/0xRowdy/the-search/pull/12#issuecomment-8117308335) had found galaxies there
beside two of our stars, and the [second](https://github.com/0xRowdy/the-search/pull/12#issuecomment-8118249852)
a likely blend. A star is now explained if the surveys list an extended object brighter than 21 in z, at least 1″
from it now and less than 3″ from where it was when WISE looked.

| Now explained | Extended object in z | Distance when WISE looked |
|---|---|---|
| `1424177207932416384` | 19.7 | 1.9″ |
| `6575714845663713920` | 18.5, and another of 20.3 | 1.2″ and 1.4″ |
| `2631872774062629120` | 20.5 | 2.7″ |
| `3091475510718083584` | 20.8 | 2.4″ |

- **We set all three limits after seeing what lies beside the 20.** The rate says more, though the limits flatter
  it too: 4 of the 18 stars with pictures have such an object. Of ordinary stars it is 10 of 442 (2.3%) in our
  count and 8 of 949 (0.8%) in [the review's](https://github.com/0xRowdy/the-search/pull/23#issuecomment-8120522599),
  so less than one of 18. `tools/heat_check/neighbours.py random` repeats ours.
- Something beside a star is not proof that the heat is its. The surveys also share out WISE's W3 light between the
  star and its neighbours, and `neighbours.py split` works out the errors. Only for `1424177207932416384` is the
  answer clear: the neighbours have it, by 10 errors. For `2631872774062629120` it is 79 ± 55 nanomaggies beside the
  star and 62 ± 68 at it, which says nothing.
- **12 of the 16 pass this check. For 4 it could not run.** 2 are outside the pictures. `3842760462966350080` has
  something extended 0.9″ away that may be light of the star itself. `2146092735729226112` has something at 1.6″ with
  less than no light in z, so its brightness is not known. It may be light of the star too, but the surveys give it
  118 ± 46 nanomaggies in W3, and the star 150 ± 48.
- Two of the 12 are borderline. `3162645863294782592` has a galaxy of z 19.7 at 4.2″ and a point of 19.5 at 3.8″, both
  under WISE's W3 beam. Its W3 light is 2.2 ± 1.2″ off, and the review saw it to be on the galaxy's side. But the
  surveys give most of it to the star: 155 ± 52 nanomaggies against 51 ± 43. `1473407875425581312` has a faint
  neighbour at 3.4″ that may carry its W3 light, at 3.6 errors.
- **6 of the 16 are too bright for the surveys' z pictures**, F among them, and the report says so for each. Close to
  such a star the surveys may miss something, or list light of the star as an object. The review found more objects
  within 1.5″ of such stars than of others. In our 442, 1 to 3″ away, it is 4 of 170 against 6 of 272.
- The check misses galaxies. It does not find the one JWST saw behind E, nor anything at the radio sources beside
  B and G. It finds the one behind D only because the surveys put it farther out than JWST does, see
  [below](#candidate-d-the-surveys-put-the-galaxy-farther-out-than-jwst).
- The W3 light of the 16 is off centre by chi-square 46 for 32 degrees of freedom. If all were at the centre, that
  much would come up in 5.2% of cases. For the 20 it was 60 for 40, or 2.1%. So some of the 16 may well share their
  beam with another source.
- Two were published before: F, and `3839298551822333568` among the stars with extreme infrared light of
  [Theissen & West 2017](https://arxiv.org/abs/1702.08465), who suggest dust from colliding planets. So was
  `1424177207932416384`. The report names the paper.

### What the controls measure, and what not

**Light from elsewhere.** The false alarm that matters most is something that happens to lie behind a star. We took
the 10,296 sources that AllWISE sees in W3 and W4 around 40 random places, and put them beside 5,443 real stars at
random, up to one W3 beam (6.5″) away. The search then judges each of 300,000 such pairs as it judges a star.

| Stars where little dust glows | By chance, on average | By chance, in one search | Ours | Chance gives as many or more |
|---|---|---|---|---|
| Look like a swarm, and no shift is seen | 15 to 26 | 11 to 31 | 30 | in 5.0% of searches |
| Look like a swarm, but the heat is visibly beside the star, under 6.5″ | 27 to 46 | 23 to 53 | 60 | in 0.4% of searches |

All ranges are 95%. The first is how well we know the average. One search scatters around it, by about the square root
of the number, and the second range holds both.

**So chance alignments alone could give all of the 30** (the 16, and 14 that other checks explain). It would take some
luck, so there may also be something the control does not know. That is no sign of swarms, and the control cannot show
that there are none.

The second row is a test of the control. Hardly any of those 60 can be a swarm: the picture check is wrong for 1.6% of
[ordinary stars](#how-the-checks-behave-on-ordinary-stars). Here luck is not enough. The control really does miss some
blends.

What it does not get right:

- It has no sources that AllWISE does not list by themselves, such as faint ones beside brighter ones. So it counts
  too few pairs.
- It has no heat more than 6.5″ from the star. That is most of what the picture check finds: 192 of 252 stars.
- It takes every pair for one point. AllWISE lists some pairs as two sources and marks others as extended, and the
  search drops those. So it also counts some pairs too many.

How it is done:

- The light of a pair is centred where the picture check would find it, by the same steps.
- Gaia has to match the pair with the star. Its rule is that the two places are at most 5.361 errors apart
  ([Marrese et al. 2019](https://arxiv.org/abs/1808.09151), second filter), and AllWISE's errors differ from star to
  star. The pair starts from the star's real distance. We found the rule after the comparison with the search had
  shown that something was wrong, but nothing in it can be tuned.
- Marrese et al. describe Gaia DR2. In DR3 the rule has an exception: if AllWISE's one source is several stars for
  Gaia and the rule finds no match, another procedure is used
  ([DR3 documentation, 15.2](https://gea.esac.esa.int/archive/documentation/GDR3/Catalogue_consolidation/chap_crossmatch/sec_crossmatch_algorithm/)).
  Bit 4 of `xm_flag` marks those sources. Of 6,073 random stars with RUWE under 1.4, 200 (3.3%) are matched farther away
  than the rule allows, and 199 of these have the flag. Of the 90 stars in the table it is 1, with the flag.
  `tools/heat_check/places.py` repeats these numbers.
- The range of the average covers how much the 40 places differ and how well we know the share of the sky with little
  dust. Neither range covers what the control does not get right.
- To see what a choice does, change it in `heat/chance.blood` and search again. Without Gaia's rule (`MATCHED` 1000)
  the first row is 25 to 40 on average, and the second 162 to 255 where the search has 60: that cannot be right. With
  pairs out to 10″ (`REACH` 10) the first is 13 to 24, and the second 49 to 92 where the search has 96.

Our first version said 35. It measured the centre in a simpler way, and took any pair whose W1 light is centred
within 0.5″ of the star. The review showed that many of its 35 were pairs of a kind the search does not have.

We do not use the simpler estimate from the number of dusty galaxies in the sky. Hephaistos IV (section 5.1) says that
it "does not represent a reasonable estimate of the actual contamination rate".

**Noise at 22 µm.** The cut asks for S/N 3.5 there. Noise does that about once in 8,000 stars, and there are millions. The control
takes the 5,443 random stars, whether WISE sees them at 22 µm or not. Each keeps all that was measured of it but its light
at 22 µm. That becomes the light of the bare star and made-up noise. The search's own cuts and checks then judge it.

| Stars where little dust glows | On average | In one search | Ours |
|---|---|---|---|
| Come through the cuts | 0.5 to 9.3 | 0 to 12 | 282 |
| Left by the checks | 0.3 to 5.9 | 0 to 8 | 16 |

All ranges are 95%, around 4.9 and 3.1. **So about 3 of the 16 may be nothing but noise**, and this does not say which. It comes
on top of the neighbours in the first table: where no shift is seen at 12 µm, it adds 3.8 stars on average to their 15 to 26.

**Dusty places are left out.** Noise is stronger there and lets more stars through. The review looked at five dusty fields: the width of
the noise is 1.1 to 2.4 there, and 0.91 in 15 fields with little dust. So the control uses the dust map and the limit of the check, and
counts only stars below it. That loses nothing for the second row. The check sets all stars above the limit aside, and all of the 16 lie
below it, at 0.5 to 3.8 MJy/sr where the limit is 4.2. Of the 1,808 stars in all, 1,526 lie in dust.

*How strong the noise is matters most.* `tools/check/noise_22.py stars` works the first row out in another way: it finds every
flux at 22 µm that some model would take, and adds up the bell curve over them. The last column is in stars.

| Noise, in the errors that AllWISE lists | Width | Middle | Link with 12 µm | Through the cuts |
|---|---:|---:|---:|---:|
| as the program takes it (the program itself: 4.89) | 0.92 | 0 | 0.055 | 4.88 |
| one error wider | 0.94 | 0 | 0.055 | 6.6 |
| its middle one error higher | 0.92 | +0.03 | 0.055 | 5.5 |
| its link one error stronger | 0.92 | 0 | 0.075 | 5.9 |
| no link | 0.92 | 0 | 0 | 3.0 |
| a link of 0.1 | 0.92 | 0 | 0.1 | 7.4 |
| as wide as most of the noise | 0.88 | -0.02 | 0.055 | 2.3 |
| as the review measured it at red dwarfs | 0.926 | +0.087 | 0.045 | 7.0 |
| the catalogue's own errors | 1 | 0 | 0 | 9.5 |

The program's range holds the errors of width, middle and link, and that only 68 of the random stars there count at all (by the script).

- **Where the noise comes from.** AllWISE's fluxes can go below zero, and only noise does that. `noise_22.py width` asks for 52,752
  stars around 20 places where random stars of the search lie, and takes off each star's own light. Little dust glows in all 20.

  | Below, in errors | Seen | With width 0.88 | With width 0.92, as the program | With the catalogue's errors |
  |---:|---:|---:|---:|---:|
  | -1.5 | 2,369 | 2,424 | 2,724 | 3,524 |
  | -2 | 666 | 640 | 788 | 1,200 |
  | -2.5 | 141 | 127 | 175 | 328 |
  | -3 | 25 | 19 | 30 | 71 |
  | -3.4 | 9 | 3 | 6 | 18 |

- **The width** of most of the noise is 0.88, but large noise is more frequent than a bell curve of that width says. The stars that count
  need noise of 3.3 errors. It goes that far below its middle for 9 stars, as a bell curve of width 0.921 does (0.895 to 0.941). So
  the program takes 0.92 with an error of 0.02. The review had 63,219 stars in 15 other fields, and at 3.38 errors 10 where 0.906 gives 7.5.
- **The link.** Noise at 12 and 22 µm goes together a little, and the stars that noise can lift are too bright at 12 µm: by 2.0 errors in
  the middle, and nine in ten by 0.7 to 3.6. For each error at 12 µm the noise at 22 moves by 0.053 ± 0.009 errors, measured on the stars
  that are too faint at 12. The review has 0.040 ± 0.012 and 0.052 ± 0.013, the two ways round. We take 0.055 with an error of 0.02, so
  that its range goes from 0.015 to 0.095. Stars 2 errors too bright at 12 µm confirm it: the lower part of their fluxes at 22 lies as far
  up as the link says. At 2.5 to 3.5 errors it lies 0.3 errors higher than that. This is probably real light and not noise: there are 527
  such stars, and only 254 are as far too faint. If all of it were noise, 8.4 stars would come through the cuts (the review: 8.7, and 4.5
  through the checks). The ranges hold it either way.
- **The middle** is that of stars with nothing extra at 12 µm: -0.02 for all, and +0.03 for the redder ones. We take 0 with an error of
  0.03. Our first version had +0.12 and no link. It was measured on 9,510 red dwarfs picked by colour, and faint galaxies among them had
  pulled it up. Of those with nothing extra at 12 µm it is +0.02 ± 0.02.
- **Is noise above zero like that below?** There real sources hide it, so it can only be shown to be no stronger. The search's stars
  with S/N 3.5 at 12 µm, nothing extra there and hardly any light of their own at 22 are listed 861 times with S/N 3 to 3.5. This
  noise would do it about 690 times, which leaves room for real sources. With a middle of +0.12 it would be about 1,020, and with the
  catalogue's errors 1,320: both are more than there are.
- **Why the review has more.** It gets 6.4 stars through the cuts and 4.2 through the checks (1 to 14 and 0 to 10 in one search) where we
  have 4.9 and 3.1. The reason is its middle of +0.087, from red dwarfs with those that are too bright at 12 µm among them: with its
  noise our script gives 7.0. Each result lies inside the other's range.
- **Why not the stars searched?** AllWISE lists a brightness only from S/N 2, and what is listed is a choice made by noise and by real
  light. Noise drawn anew for the listed stars, even with that choice allowed for, would bring 40 through the cuts, five times as many. That
  is too many: WISE lists 12,822 stars that some light at 22 µm would make fit, where noise alone would list about 4,400. The rest have
  real light there, from dust and neighbours. The random stars hold those that are not listed, too.
- **Stars without a brightness at 22 µm.** AllWISE gives them a limit: what it measured, or zero if that was less, plus two errors. Half
  of the limit is an error that is too large, by 5% in the middle and 20% on average, and would give about a quarter more stars. The
  control draws what noise did the first time and takes it out. That brings the errors to those of the listed stars (the middle values
  agree to 1%).
- **The checks** ask archives about the places of these stars. The program's draws lift 87, and 55 of them lie where little dust glows. A second
  source explains 4 of the 55, and a galaxy in sharper pictures 2. The picture at 12 µm is real, and shows the light of 12 beside the
  star. The one at 22 µm holds no made-up noise and is left out. That may cost 1% of them.

What it does not get right:

- A faint galaxy of S/N 1 to 3 that noise lifts over the cut is in neither control. So the two together are too low.
- That noise follows the bell curve so far out rests on few stars: 9 below -3.3. Above zero nobody sees it.
- The noise differs from place to place: its width scatters by 0.04 where counting alone would give 0.02. The control uses one width.
- It says nothing about noise where dust glows, and so nothing about the 1,526 stars there.

The counts of listed stars, the 40, the quarter and the 1% were worked out once, by the author of the control, from the archives' answers
behind results-2. The repository has no script for them. The 40 and the 4,400 are for the first version's noise.

**Surprises turned around.** This one turns each star's infrared surprise around, so that too faint becomes too
bright. None passes, but that was close to certain, as the first review pointed out. To pass, a star must be about
2.5 magnitudes too faint in W4 and still have S/N 3.5 there. Only 4,100 of the 326,455 stars are bright enough for
that at all, noise would have to take away 32 standard deviations, and the faintest real case is 1.7 magnitudes.
So it only shows that WISE lists no wildly wrong W4 magnitudes.

## What differs

### Candidate G: 133 K and 6.6%, not 100 K and 13.1%

Only a coarse grid gives the printed numbers. If the smallest cover on offer is 10%, as in the paper's
first grid, the mean model is 109 ± 8 K with 10%: 0.8 and 1.1 errors from the printed value. The fine
grid, which the paper says it used for its final seven, reaches lower covers and finds a much better
model there: 0.086 mag off at 134 K and 5.4%, against 0.191 at the printed values. So the printed
numbers for G look like the coarse grid's. This is our reading and not something the paper says.

`verify` compares G on the coarse grid and prints both. The search reports the fine grid's values.

### Candidate D: the surveys put the galaxy farther out than JWST

In 2016 the surveys' galaxy was 1.16″ from the star. JWST's place for it is 0.81″ from the star. Under 1″ our check
says `NotRun`, because there the surveys cannot tell a galaxy from light of the star. So with JWST's place the check
would not have explained D, and `verify heat-galaxy --live` prints both distances.

The two places are 0.40″ apart, 9 times the error the surveys give for theirs. Hephaistos IV reports another extended
object north-east of the galaxy. The surveys' object may be a mix of the two.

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
  within the W3 beam of 6.5″, whether the DESI Legacy Surveys list something extended within 3″, and whether a radio
  survey sees something beside the star [from which the heat can come](15-radio-beside-heat-stars.md).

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
- **Galaxy in sharper pictures.** 10 of 442 random stars (2.3%) would be explained away wrongly, and for up to 8
  more the check cannot tell. These stars have G from 14.5 to 19.5 and lie more than 25° from the Milky Way's plane.
  The review counted 8 of 949 (0.8%) in 14 other places.
- **Radio source.** 0.12% of the stars that LoTSS covers would be explained away wrongly by it, and for 0.04% the check
  cannot tell ([note 15](15-radio-beside-heat-stars.md)).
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

The checks cost more. Of 300 random stars given a swarm at 200 K hiding 50%, 67 (22%, 95% range 18 to 27%)
come through the cuts and then the checks. Another 72 pass the cuts and are then explained away wrongly: 61
by the limit on glowing dust, which closes off the sky near the Milky Way's plane, 8 by a second source in
the beam, 2 by a galaxy in sharper pictures and 1 by a radio source. WISE's pictures are not part of this number,
because a made-up swarm is in no picture: the 1.6% above comes on top. Since results-2 the radio source no longer explains
that one star, so 68 come through.

### How rare that makes them

No check explains 16 stars. Suppose that all 16 had a swarm. By Poisson's distribution as many as 24.3 can then be expected (95%
limit). Of 4,930,568 stars with a swarm at 200 K that hides 50%, at least 18.0% come through the cuts and the checks, and the pictures
lose at most 2.2% of those, if noise alone moves their light. So:

    24.3 / (4,930,568 x 0.180 x 0.978) = 2.8e-5

**Fewer than 1 star in 35,000 within 300 pc has a swarm of that kind**, if swarms are as we model them and any star is as likely to have
one as any other. The report says so, worked out from its own numbers.

The limit is for that kind only, the easiest to find. None of the 16 looks like one: their fits take 5 to 28% of the light, and
those of the made-up swarms that pass the cuts 32 to 65%. They are counted all the same, because leaving them out would be a choice made
after seeing them. If the checks treat all kinds alike, which nobody has measured, the cuts give 1 in 25,000 for 10% at 200 K, 1 in
14,000 for 5% at 120 K and 1 in 160 for 3% at 200 K
([review](https://github.com/0xRowdy/the-search/pull/62#issuecomment-8129612924)). And if only the faintest quarter of the stars had
swarms, the limit would hold in 29% of such searches and not in 95%, because fewer of those are found.

With the 15 stars and the 68 of 300 since results-2 it is 1 in 38,000.

Four more stars left the count through the check for galaxies in sharper pictures, whose limits were set after seeing them. With
them it is 1 in 30,000.

[Hephaistos I](https://arxiv.org/abs/2201.11123), Table 1, has 4.8e-4 for the same distance and the same 50%, at 300 K: 1 star in 2,100. That
is the share of stars whose colours would fit a swarm, with no look at each one. It also counts stars that WISE did not detect, where a
swarm could hide under its limit. Ours is 17 times lower because the checks explain nearly all
of them. For 90% hidden the paper has 8.6e-5. We measured the way through the checks only for 200 K and 50%, so the report gives no other
limit. 16 stars that nobody has explained are no sign that swarms exist: see the control above.

## Limits of the archive

ESA's Gaia archive stops an anonymous question after 60 seconds. The sample is therefore asked for in 241
pieces by parallax, and the distance limit is applied here, not there. H-alpha is asked for only the
stars that are left.

A copy of VizieR in trouble leaves catalogues out of its answer, or lists them without their rows, and still
says it examined them all. On 2026-12-27 the copy at CfA did this in 203 of 394 answers and the one at IDIA in
none of 386. Every star we ask about is in Gaia, so the search refuses an answer that does not list the star
itself, takes from the other copy what one leaves out, and reports a check as not run if both leave it out.

The DESI Legacy Surveys are asked through their [sky viewer](https://www.legacysurvey.org/viewer/urls), one box of
30″ for each star. It finds the star by its Gaia id. Of the 282 stars with little dust it has pictures of 272. Next
to something very bright it lists everything as a point, so a galaxy there would not show, and the check is
`NotRun`. We found no terms for passing on its answers, so none is in this repository.
