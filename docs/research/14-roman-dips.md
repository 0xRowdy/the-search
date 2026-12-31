# 14. Stars that dim for hours in Roman's light curves

`the-search roman 1018` joins the catalogues of the Roman Space Telescope into light curves of about 100,000 stars of
the Large Magellanic Cloud, and searches them for stars that dim. Measured on 2026-12-28. The plan, with every limit, was
[written down](https://github.com/0xRowdy/the-search/issues/89) before the program looked for anything.

**What came of it.** Two of the 18 detectors were searched, 200 of 795 exposures each. The search lists 438 dips. For 108 an
ordinary cause fits, and 330 are not fully checked. 79 of the 438 are at a star that OGLE's catalogue of variable stars lists, and
74 of those are pairs of stars that eclipse each other. The others may be more of the same, too faint for that catalogue. One
filter over 28 hours cannot show that for any single one: one of the checks can never pass on these data. So no dip could have
become one that a person should look at, and none stands out among the rest.

## What can be seen in these data

Measured with Python (`pyarrow`, no code of ours) on 237 exposures of detector 1 through F146.

- **Stars:** 104,948 have enough points and a steady place, 98 in 100 of them between AB 16.8 and 22.7. A star fades out of
  the catalogues there: at AB 22.25 to 22.5 one exposure in five does not list it, at 22.75 to 23 two in five.
- **Noise:** one exposure scatters by 0.6% at AB 18, 0.9% at 20 and 1.7% at 22. The means of five exposures scatter by
  0.96 to 1.16 times what they would if each exposure were independent of the last.
- **Time:** two runs, of 7 and 21 hours, 12 days apart. All 795 exposures are 2 minutes apart, 200 of them 8.
- **The two runs cannot be compared.** Of 95,562 stars measured in both, half differ by more than 1%, 7,637 (one in 13)
  by more than 5%, 2,172 by more than 10% and 19 by more than 40%. The telescope had turned by 13 degrees in between. We
  think, and have not shown, that stars were then separated from their neighbours differently. So each run is judged
  against its own usual brightness, and a star that is faint for a whole run is missed.
- **Some stars jump between two levels** from one exposure to the next. A search for a low mean over a few exposures found
  3,579 dips of 5% or more, and 4,915 in the same data upside down. So it found nothing.

## The search

For each star and each run:

1. A point is **faint** if it lies three times the noise below the star's median in that run. The noise is the star's own
   scatter, or that of the 50 stars on each side of it in brightness if that is larger.
2. The longest row of faint points is the **dip**: `L` in a row, of `f` faint ones among `n`. How deep it is does not count.
3. If the order of the exposures meant nothing, `(n-L+1) f!(n-L)! / (n!(f-L)!)` rows this long would be expected. That is the
   chance given with the dip, and it is never too small.
4. It is listed if a search of this many stars and runs would show one like it by chance less than once in a hundred.

**A run needs enough measurements to be searched at all.** The row that is hardest to get by chance holds all faint points, and
these are nearly half of all. With 199,255 stars and runs to search, even that row passes only from 32 measurements on. So a star
is searched only in runs in which it was measured that often, the number follows from how many stars and runs are left, and
the report gives each run with how many stars were searched in it, and says how many runs were left out and how long the longest of
them is. With none left the program says that nothing was searched, and ends with 1.

| Exposures read | 7-hour run | 21-hour run |
|---|---|---|
| 100 (the default) | 28 exposures: not searched | 72: all stars but a few |
| 200 | 55: 88,908 of 105,056 stars on detector 1, 66,436 of 98,278 on detector 2 | 145: all stars but a few |

The default stays at 100: that is enough to search the 21-hour run, and 200 double a download of 1.2 GB. They do find more, 215 dips
and not 115 on detector 1. Nearly all of the gain is in the 21-hour run, and only 11 of the 215 are in the other.

The channel is `Sky`, since the question is the same as for Rubin's and ZTF's stars, and so are the size of a point that
counts, the shape of a made-up dip, the comparison with neighbours and the check of a catalogue: those are shared, not
copied. The dip search of the [sky channel](10-sky-channel.md) itself does not fit. It counts nights, asks for a second
colour and was made for dips of days to years. These data have two nights and one colour.

## Known answer

OGLE has watched this field for decades from the ground and lists 82 pairs of stars on detector 1 that eclipse each other,
each with its period and the time of one eclipse ([Glowacki et al. 2024](https://arxiv.org/abs/2503.15596), Acta Astron. 74,
241). `the-search verify roman` looks at these places in 48 exposures, 12 more than it read before (about 40 MB). 25 of the
81 stars found there dim, 22 of them within 2% of a period of a predicted eclipse. To see what chance does, it moves the
times of every pair by a random share of its period, 1000 times: 5.3 of the 25 are then at an eclipse on average, and never more
than 12.

In the search of 200 exposures, 74 of the dips are at one of OGLE's pairs:

| | Dips at a listed pair | At a predicted eclipse | By chance |
|---|---:|---:|---:|
| Detector 1 | 36 | 34 | 8.4 |
| Detector 2 | 38 | 32 | 7.7 |

With 100 exposures it is 52 dips, 47 at a predicted eclipse and 11.0 by chance.

The last column is the sum of 2 × (length / period + 0.04) over the dips, which is what random times give on average. The first
version of these notes gave 3.1 and 2.5 here. It had left out the shifts that land on an eclipse, which are most of what chance does
([review](https://github.com/0xRowdy/the-search/pull/102#pullrequestreview-6529221222)).

The other eight are eclipses too, as far as we can tell. For seven, OGLE's own light curve of the star is fainter at that very
phase. In five of them Roman's run began after the middle
of an eclipse (13301, 13363, 13975, 47940) or ended before it (13045). In two the orbit is no circle, so the
second eclipse does not come half a period after the first (13272, 13601). For the eighth, 13184, OGLE has no light curve
in this collection.

## What the search found

The limits were set on detector 1, after looking at its light curves. Detector 2 was then searched once, with those limits, and
gave 223 dips. **It is no longer unseen.** After a [first review](https://github.com/0xRowdy/the-search/pull/102#pullrequestreview-6529221222) the rule for short
runs was changed, and after that and a [second one](https://github.com/0xRowdy/the-search/pull/102#pullrequestreview-6529907498) the check of neighbours,
with these results known. The search lists the same 223 dips. Of these, 58 were explained before, and 52 are now.

| | Detector 1 | Detector 2 |
|---|---:|---:|
| Stars searched | 105,056 | 98,278 |
| Stars and runs searched | 193,941 | 164,701 |
| Dips in the 7-hour run | 11 | 6 |
| Dips in the 21-hour run | 204 | 217 |
| An ordinary cause fits | 56 | 52 |
| Not fully checked | 159 | 171 |
| A person should look | 0 | 0 |
| The same, light curves upside down | 2 | 0 |
| The same, exposures in random order | 0 | 0 |

**The numbers in this table are those of the release [results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3)**, made
with version 0.2.0. The same dips had been found before. Ten of them, 4 and 6, had been explained by an older check of neighbours
alone. The check as it is now explains nothing, so they are open.

What follows was measured with the default of 100 exposures. All dips are in the 21-hour run:

| | Detector 1 | Detector 2 |
|---|---:|---:|
| Stars searched | 103,472 | 97,199 |
| Dips | 115 | 137 |
| An ordinary cause fits | 32 | 29 |
| Not fully checked | 83 | 108 |
| A person should look | 0 | 0 |
| Upside down, and in random order | 0, 0 | 0, 0 |

**What the controls do not show.** Random order makes the exposures independent, so it tests whether the chance is worked out right,
not whether one exposure tells something about the next. Upside down, a fault that only takes light away cannot show. A reviewer
[looked for such a fault](https://github.com/0xRowdy/the-search/pull/102#pullrequestreview-6529221222) on detector 2, among the 185 dips at none of OGLE's pairs. They do not cluster on the detector or in
time, and are no nearer to its edge than all stars. One exposure of a star goes with the next by 0.02 to 0.05.

**The two that pass upside down** are stars that brighten: OGLE-LMC-ECL-13780, a pair of stars that fades by 8% over ten
hours, and one of AB 20.9 that gains 9% within a quarter of an hour and loses it over four hours, as a flare does.

**How each check came out** with 100 exposures, over the 252 dips of both detectors. A dip can have more than one cause:

| Ordinary cause | Explains | Finds nothing | Could not run |
|---|---:|---:|---:|
| Detector, ice or telescope: a third of the 30 nearest stars dim too | 0 | 252 | 0 |
| Light of a neighbour within 1″ that dims or brightens as much | never | 175 | 77 |
| Two stars taken for one: the place moves by more than 5 mas | 7 | 245 | 0 |
| Edge of the detector, within 0.5″ | 0 | 252 | 0 |
| Saturation or a bad fit during the dip | 0 | 252 | 0 |
| Exposures that STScI advises against | 0 | 252 | 0 |
| Known variable star of OGLE within 0.5″ | 55 | 197 | 0 |
| Pulsating star or pair of stars: the light repeats within the run | 1 | 0 | 251 |

With 200 exposures two stars taken for one fit 12 of the 438 dips, a known variable star 79 and light that repeats 31. The detector, its
edge, a bad fit and the exposures explained none there either.

**How far light is shared.** OGLE's variable stars show it: when one changes, how much of that change does a star beside it show?
Measured on the default exposures of both detectors, against stars that lie as close to one that is not known to vary:

| Distance | Beside a variable star, detector 1 | Detector 2 | Light curves | Beside other stars |
|---|---:|---:|---:|---:|
| 0.5 to 0.75″ | 0.91 ± 0.10% | 0.76 ± 0.09% | 135 | −0.07, −0.05% |
| 0.75 to 1″ | 0.46 ± 0.06% | 0.44 ± 0.08% | 163 | −0.01, 0.01% |
| 1 to 1.5″ | 0.16 ± 0.03% | 0.18 ± 0.04% | 594 | 0.03, −0.02% |
| 1.5 to 2″ | 0.12 ± 0.03% | 0.09 ± 0.03% | 751 | 0.00, −0.03% |
| 2 to 3″ | 0.05 ± 0.02% | 0.02 ± 0.02% | 2,131 | −0.02, 0.00% |
| 3 to 4″ | 0.01 ± 0.02% | −0.02 ± 0.02% | 2,977 | 0.00, −0.01% |

Closer than 0.5″ there are seven light curves, too few to say. Beyond 1″ it is about 0.2% or less, so a neighbour there would have to
lose some 500 times as much light as the star. The check therefore asks only about neighbours within 1″. Up to the second review it asked
within 4″. It is still cautious: it leaves a dip open for a neighbour that may have lost as much light as the star, while at 0.5 to 1″ one
would have to lose 100 times as much or more.

**A neighbour never explains a dip.** That would need one that changes about as much as the star, by more than its own scatter. Such a neighbour
is no more common beside the dips than beside other stars as bright at the same times, whatever the distance:

| Neighbours within | Would explain | By chance | Cannot have done it | May have |
|---|---:|---:|---:|---:|
| 4″ | 5 | 5.9 | 9 | 239 |
| 2″ | 1 | 1.9 | 61 | 191 |
| **1″** | 0 | 0.5 | 176 | 77 |
| 0.5″ | 0 | 0.3 | 229 | 24 |

These are the 253 dips that the independent program below lists. "May have" says that a neighbour is so noisy, or so seldom listed then, that it
could have lost as much light as the star, or gained half of it, within three times the error of its medians. The check is then "not
run". Otherwise it finds nothing.

"Known variable" takes in eclipsing pairs, RR Lyrae and delta Scuti stars and all kinds of Cepheids. 74 of the 79 are eclipsing pairs
and five are RR Lyrae stars. With 100 exposures it is 52 and three. Moved by 5″ or 8″, none of the dips of detector 1 lies at one of OGLE's stars.

**The last check never passes.** It would take a second colour or a second eclipse to rule out a companion star. So it is
"not run" unless it explains the dip, and no dip can get beyond `Unvetted`.

**A star can lose more light than any measurement of it shows.** It is not always listed while it is faint. In 26 of the 252 dips, 13
on each detector, it was not measured in some of the exposures. Inside the dips that is so for 58 of 3,120 exposures, outside
them for 27 of 15,096. So most of these points are probably missing because the star was too faint. The report says for each such dip
in how many exposures the star was not measured, and that it may have lost more. With 200 exposures it concerns 77 of the 438.

**What the open ones look like.** Of the 191 with 100 exposures, the star in the middle case has AB 21.3, and has lost 18% of its light at its
faintest measurement. The largest such loss is 51%.

Two things were seen with 200 exposures:

- **They follow on from the known ones.** Dips are about as common among faint stars as among bright ones, but nine in ten of
  OGLE's pairs are brighter than its magnitude I = 20, which is about AB 21 here:

  | AB magnitude | Stars | All dips | For each 10,000 stars | At a star that OGLE lists |
  |---|---:|---:|---:|---:|
  | 17 to 19 | 16,157 | 15 | 9 | 14 |
  | 19 to 20 | 9,798 | 34 | 35 | 24 |
  | 20 to 21 | 28,603 | 123 | 43 | 38 |
  | 21 to 22 | 85,281 | 207 | 24 | 3 |
  | 22 to 23 | 61,240 | 59 | 10 | 0 |

- **They look like eclipses to the eye.** We looked at 50 of detector 2: each is a smooth V or U, or the part of one that the run
  caught. Several stars also swell and shrink over the day, as close pairs do. That was one look, and no script repeats it.

None of this is a check, and the program does not count it as one.

**An independent program finds the same dips.** `tools/check/roman_dips.py` shares no code with ours: other software reads
and joins the same bytes, and the chances are counted with exact fractions. On detector 1 it finds 215 dips, 214 of them ours, and on
detector 2 the same 223. For five of them it puts one or two exposures more or fewer into the dip. For the rest number, time and
depth agree, and the natural log of the chance within 0.75. The reviewer's own program found the same 223 on detector 2.
With 100 exposures the script finds the same 115 on detector 1, and on detector 2 our 137 and one more.

## What is missed

Made-up dips were added to real light curves in which nothing was found, 100 of each kind in each run, at any time in it. One
counts as found if it passes the search and no check explains it away. Points that become fainter than what the catalogues
list are taken out. The dips go in after the exposures were joined and levelled and the steady stars picked, so what is lost
there is not counted. Only stars that were measured often enough in the run get one: see the table above for how many are not.

Found again in the **21-hour run** with 200 exposures, in percent, on detector 1 and on detector 2:

| Width at half its depth | 5% deep | 10% | 20% | 40% | 80% |
|---|---:|---:|---:|---:|---:|
| 1 hour | 9, 19 | 52, 56 | 74, 75 | 73, 70 | 61, 59 |
| 2 hours | 18, 31 | 68, 73 | 83, 78 | 82, 74 | 72, 70 |
| 4 hours | 13, 20 | 53, 64 | 81, 82 | 81, 77 | 71, 68 |
| 8 hours | 1, 2 | 6, 12 | 22, 28 | 23, 28 | 23, 21 |

In the **7-hour run** with 200 exposures. It is nearly blind to dips of four hours and more:

| Width at half its depth | 5% deep | 10% | 20% | 40% | 80% |
|---|---:|---:|---:|---:|---:|
| 1 hour | 0, 0 | 13, 15 | 49, 55 | 60, 55 | 35, 37 |
| 2 hours | 0, 0 | 5, 10 | 28, 47 | 48, 56 | 38, 37 |
| 4 hours | 0, 0 | 0, 0 | 0, 1 | 2, 3 | 0, 4 |
| 8 hours | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |

With the default of 100 exposures the 7-hour run is not searched. In the 21-hour run:

| Width at half its depth | 5% deep | 10% | 20% | 40% | 80% |
|---|---:|---:|---:|---:|---:|
| 1 hour | 0, 0 | 0, 0 | 4, 6 | 28, 32 | 24, 21 |
| 2 hours | 7, 5 | 48, 45 | 80, 68 | 76, 63 | 62, 53 |
| 4 hours | 8, 11 | 49, 52 | 84, 74 | 82, 68 | 74, 59 |
| 8 hours | 1, 1 | 8, 5 | 19, 18 | 26, 19 | 21, 16 |

By the star's brightness, for dips 2 hours wide and 10% deep:

| AB magnitude | 21-hour run, 200 exposures | 7-hour run, 200 | 21-hour run, 100 |
|---|---:|---:|---:|
| 17 to 19 | 92, 94 | 24, 25 | 85, 77 |
| 19 to 20 | 92, 93 | 15, 15 | 80, 84 |
| 20 to 21 | 84, 90 | 7, 13 | 64, 75 |
| 21 to 22 | 70, 80 | 5, 9 | 35, 44 |
| 22 to 23 | 37, 52 | 1, 1 | 4, 10 |

Each number is uncertain by up to 10.

- **Long dips are lost** because a star that is faint for much of a run has no usual brightness left to compare with.
- **Deep dips are not found more often than shallow ones.** Most stars are faint, and when one loses 80% of its light the catalogues
  no longer list it. Nothing here searches for stars that go missing. [Issue 69](https://github.com/0xRowdy/the-search/issues/69)
  is about why a star lacks a point.
- **What lasts days is lost altogether**, since the two runs cannot be compared.
- Only one dip is listed for each star, the least likely one.

## Light curves in the report

Up to version 0.5.0 the report held light curves of 20 stars: the ten that vary most and the ten that vary least. Nobody could look at a dip. Since then it also
holds, under `stars` with `--json`, one value and its error for each exposure of

| | Detector 1 | Detector 2 | |
|---|---:|---:|---|
| the stars that dim | 215 | 223 | in the order of the detections, each with the first and last exposure in which it was faint |
| pulsating stars that OGLE lists | 82 | 59 | with OGLE's name and type. 102 of the 141 are RR Lyrae stars |
| ordinary stars | 200 | 200 | 20 for each half magnitude from AB 18 to 23, picked by chance from the half that scatters neither most nor least, searched and without a dip, and in no list |

**A dip that is cut off is marked.** The report said so in words if a dip began or ended with its run. It now also says so if the star was not measured in its run before the
dip, or after it, which holds for four more. With these, 71 of the 330 open dips are cut off. 253 of the others lie in the 21-hour run. The mark says only that the star was not measured on one
side. A dip without it can still lack its end: in 14 of the 253 the light never comes back, on one side, to within its usual scatter ([review](https://github.com/0xRowdy/the-search/pull/245#issuecomment-8236600283)). Half of the 330 are at stars fainter than AB
21.4, and 95 in 100 at stars brighter than AB 22.3.

**What it costs.** A star takes 4 KB, against 29 KB for one of the twenty, because what belongs to an exposure stands once for all. A report with 200 exposures grows from 5.7 to 7.6 MB
(detector 1) and from 6.0 to 7.9 MB (detector 2). The search takes as long as before, and the web page does not show the light curves and is as large as before. Everything else in the two
reports of [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5) comes out the same.

Why a star has no value in an exposure is only looked up for the twenty.

## What was left out, and why

- **Gaia's variable stars.** Eight of the dips of detector 1 are at one, and OGLE lists all eight. Gaia's terms forbid
  commercial use, and would then cover every Roman report.
- **VSX and other lists at CDS.** The service did not answer on the day this was made.
- **The other 16 detectors and programmes.** Nothing keeps the command from reading them. Outside the Large Magellanic Cloud no
  list of variable stars is read, and that check is then "not run".

If STScI's page of recommended visits does not answer, the command says so and reads from all 865 exposures. That happened
once here: detector 1 then gave 197 dips, and 3 upside down, with the check of the exposures "not run".

## How to get these numbers again

    bin/the-search verify roman
    bin/the-search roman 1018 --detector 1 --exposures 200 --json > d1.json    # 2.4 GB the first time, then a minute
    bin/the-search roman 1018 --detector 2 --exposures 200 --json > d2.json
    curl -O https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/ident.dat -O https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/ecl.dat
    curl -o rrlyr.dat https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/rrlyr/ident.dat
    uv run --no-project --with pyarrow --with scipy python3 -I tools/check/roman_dips.py d1.json data ident.dat ecl.dat rrlyr.dat

Leave out `--exposures 200` for the default. The reports hold what the checks and the made-up dips gave. The script gives the dips at
OGLE's pairs and by chance, those by brightness, those with missing points, what neighbours do beside other stars and how far light is
shared. The section "What can be seen", OGLE's light curves of the eight exceptions and the look at the
shapes are not in it. The numbers here were made without the closer look at missing points, which reads two thirds of the 2.4 GB and does
not change them.
