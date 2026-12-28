# 12. Stars that dim for hours in Roman's light curves

`the-search roman 1018` joins the catalogues of the Roman Space Telescope into light curves of about 100,000 stars of
the Large Magellanic Cloud, and searches them for stars that dim. Measured on 2026-12-28. The plan, with every limit, was
[written down](https://github.com/0xRowdy/the-search/issues/89) before the program looked for anything.

**What came of it.** Two of the 18 detectors were searched, 200 of 795 exposures each. The search lists 438 dips. 119 have
an ordinary cause that was found, and 319 are not fully checked. By every measure below those look like more of the same:
pairs of stars that eclipse each other, too faint for the catalogue that lists the brighter ones. One filter over 28 hours
cannot prove that for any single one. So nothing here can get further than "not fully checked", and no star stands out as
one that a person should look at first.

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

For each star and each run with ten measurements or more:

1. A point is **faint** if it lies three times the noise below the star's median in that run. The noise is the star's own
   scatter, or that of the 50 stars on each side of it in brightness if that is larger.
2. The longest row of faint points is the **dip**: `L` in a row, of `f` faint ones among `n`. How deep it is does not count.
3. If the order of the exposures meant nothing, `(n-L+1) f!(n-L)! / (n!(f-L)!)` rows this long would be expected. That is the
   chance given with the dip, and it is never too small.
4. It is listed if a search of this many stars and runs would show one like it by chance less than once in a hundred.

The channel is `Sky`, since the question is the same as for Rubin's and ZTF's stars, and so are the size of a point that
counts, the shape of a made-up dip, the comparison with neighbours and the check of a catalogue: those are shared, not
copied. The dip search of the [sky channel](10-sky-channel.md) itself does not fit. It counts nights, asks for a second
colour and was made for dips of days to years. These data have two nights and one colour.

## Known answer

OGLE has watched this field for decades from the ground and lists 82 pairs of stars on detector 1 that eclipse each other,
each with its period and the time of one eclipse ([Glowacki et al. 2024](https://arxiv.org/abs/2503.15596), Acta Astron. 74,
241). `the-search verify roman` looks at these places in 48 exposures, 12 more than it read before (about 70 MB). 25 of the
81 stars found there dim, 22 of them within 2% of a period of a predicted eclipse. If every prediction is moved by a quarter
of a period, none does.

In the full search, 74 of the dips are at one of OGLE's pairs:

| | Dips at a listed pair | At a predicted eclipse | By chance |
|---|---:|---:|---:|
| Detector 1 | 36 | 34 | 3.1 |
| Detector 2, never looked at before | 38 | 32 | 2.5 |

The last column takes the mean over predictions moved by 5% to 45% of a period. The other eight are eclipses too, as far as we can tell. For
seven, OGLE's own light curve of the star is fainter at that very phase. In five of them Roman's run began after the middle
of an eclipse (13301, 13363, 13975, 47940) or ended before it (13045). In two the orbit is no circle, so the
second eclipse does not come half a period after the first (13272, 13601). For the eighth, 13184, OGLE has no light curve
in this collection.

## What the search found

The limits were set on detector 1, after looking at its light curves. Detector 2 was searched once, with those limits.

| | Detector 1 | Detector 2 |
|---|---:|---:|
| Stars searched | 105,056 | 98,278 |
| Dips | 215 | 223 |
| Explained | 61 | 58 |
| Not fully checked | 154 | 165 |
| A person should look | 0 | 0 |
| The same, light curves upside down | 2 | 0 |
| The same, exposures in random order | 0 | 0 |

With `--exposures 100`, which is the default, detector 1 gives 112 dips, 34 of them explained, and none in either control.

**The two that pass upside down** are stars that brighten: OGLE-LMC-ECL-13780, a pair of stars that fades by 8% over ten
hours, and one of AB 20.9 that gains 9% within a quarter of an hour and loses it over four hours, as a flare does.

**How each check came out**, over both detectors. A dip can have more than one cause:

| Ordinary cause | Explains | Finds nothing | Could not run |
|---|---:|---:|---:|
| Detector, ice or telescope: a third of the 30 nearest stars dim too | 0 | 438 | 0 |
| Light of a neighbour within 4″ that dims or brightens more | 11 | 427 | 0 |
| Two stars taken for one: the place moves by more than 5 mas | 12 | 426 | 0 |
| Edge of the detector, within 0.5″ | 0 | 438 | 0 |
| Saturation or a bad fit during the dip | 0 | 438 | 0 |
| Exposures that STScI advises against | 0 | 438 | 0 |
| Known variable star of OGLE within 0.5″ | 79 | 359 | 0 |
| Pulsating star or pair of stars: the light repeats within the run | 31 | 0 | 407 |

"Known variable" takes in eclipsing pairs, RR Lyrae and delta Scuti stars and all kinds of Cepheids. 74 of the 79 are eclipsing pairs
and five are RR Lyrae stars. Moved by 5″ or 8″, none of the dips of detector 1 lies at one of OGLE's stars.

**The last check never passes.** It would take a second colour or a second eclipse to rule out a companion star. So it is
"not run" unless it explains the dip, and no dip can get beyond `Unvetted`.

**What the 319 open ones look like.** In the middle case the star has AB 21.4 and loses 16% of its light at most.
Two lose just over half (53% at most).

- **They follow on from the known ones.** Dips are about as common among faint stars as among bright ones, but nine in ten of
  OGLE's pairs are brighter than its magnitude I = 20, which is about AB 21 here:

  | AB magnitude | Stars | Dips | For each 10,000 stars | At a star that OGLE lists |
  |---|---:|---:|---:|---:|
  | 17 to 19 | 16,157 | 15 | 9 | 14 |
  | 19 to 20 | 9,798 | 34 | 35 | 24 |
  | 20 to 21 | 28,603 | 123 | 43 | 38 |
  | 21 to 22 | 85,281 | 207 | 24 | 3 |
  | 22 to 23 | 61,240 | 59 | 10 | 0 |

- **They are as steep on the way in as on the way out.** 254 of them lie wholly within a run. Folded about their middle, the
  two halves differ by no more than 1.3 times the noise of one point in 95 of 100. We looked at 50 of detector 2 by
  eye: each is a smooth V or U, or the part of one that the run caught. Several stars also swell and shrink over the day, as
  close pairs do.

That is what eclipses look like. It is not a check, and the program does not count it as one.

**An independent program finds the same dips.** `tools/check/roman_dips.py` shares no code with ours: other software reads
and joins the same bytes, and the chances are counted with exact fractions. On detector 1 it finds 215 dips, 214 of them ours, and on
detector 2 the same 223. For five of them it puts one or two exposures more or fewer into the dip. For the rest number, time and
depth agree, and the natural log of the chance within 0.75.

## What is missed

Made-up dips were added to real light curves in which nothing was found, 100 of each kind, at any time in either run. One
counts as found if it passes the search and no check explains it away. Points that become fainter than what the catalogues
list are taken out. Found again, in percent, on detector 1 and on detector 2:

| Width at half its depth | 5% deep | 10% | 20% | 40% | 80% |
|---|---:|---:|---:|---:|---:|
| 1 hour | 4, 11 | 49, 48 | 73, 63 | 70, 64 | 56, 57 |
| 2 hours | 7, 17 | 55, 55 | 77, 66 | 75, 67 | 71, 63 |
| 4 hours | 4, 12 | 45, 43 | 65, 65 | 62, 62 | 55, 52 |
| 8 hours | 1, 1 | 11, 8 | 20, 21 | 21, 24 | 23, 20 |

Each number is uncertain by up to 10. With 100 exposures it is at best 61%, and at 5% depth never more than 9%.

- **Long dips are lost** because a star that is faint for much of a run has no usual brightness left to compare with.
- **Deep dips are not found more often than shallow ones.** Most stars are faint, and when one loses 80% of its light the catalogues
  no longer list it. Nothing here searches for stars that go missing. [Issue 69](https://github.com/0xRowdy/the-search/issues/69)
  is about why a star lacks a point.
- **What lasts days is lost altogether**, since the two runs cannot be compared.
- Only one dip is listed for each star, the least likely one.

## What was left out, and why

- **Gaia's variable stars.** Eight of the dips of detector 1 are at one, and OGLE lists all eight. Gaia's terms forbid
  commercial use, and would then cover every Roman report.
- **VSX and other lists at CDS.** The service did not answer on the day this was made.
- **The other 16 detectors and programmes.** Nothing keeps the command from reading them. Outside the Large Magellanic Cloud no
  list of variable stars is read, and that check is then "not run".

If STScI's page of recommended visits does not answer, the command says so and reads from all 865 exposures. That happened
once here: detector 1 then gave 197 dips, 139 of them open, and 3 upside down, with the check of the exposures "not run".

## How to get these numbers again

    bin/the-search verify roman
    bin/the-search roman 1018 --detector 1 --exposures 200 --json > d1.json    # 1.1 GB the first time, then a minute
    bin/the-search roman 1018 --detector 2 --exposures 200 --json > d2.json
    uv run --no-project --with pyarrow --with scipy python3 -I tools/check/roman_dips.py d1.json data

The reports hold the tables under "What the search found" and "What is missed". The section "What can be seen", the
comparison with OGLE's times and phases, the count by brightness and the look at the shapes were made with scripts that are not kept here.
