# 16. The 11 open dips in Rubin's deep fields, looked at by hand

`the-search sky` went through all 16 strips of the fields that Rubin watches most closely (the reports of the release
`results-3`). In 3,278 stars it found 18 dips. For 7 a check found an ordinary cause, and 11 are open (`Unvetted`). For
each we looked at every exposure, at the pictures, and at catalogues and older surveys that the program does not ask.
Done on 2026-12-28, by one AI agent. Nobody has checked it yet.

**In short.** For all 11 an ordinary cause fits, though for one we do not know what went wrong. Five are pairs of stars
that eclipse each other, four of them surely. Six are faults of the measurement: three stars that are too bright for the
camera when the images are sharp, one star with failed exposures on two nights, one whose place of measurement moved,
and one that shows nothing beyond the usual scatter. For the star that "lost 99% for 12 days" it is sure that it did
not, but not why those exposures failed.

| | LSST | Strip | The report says | Most likely ordinary cause | How sure | What would settle it |
|---:|---|---:|---|---|---|---|
| 1 | `170028485864587376` | 1 | 5%, 20 days, i and r | usual scatter of the measurement | likely | A |
| 2 | `313985345528004656` | 5 | 68%, 20 days, r and z | too bright for the camera in sharp images | sure | B |
| 3 | `170032912155541564` | 6 | 14%, 28 days, i and z | too bright for the camera in sharp images | likely | B |
| 4 | `313875416844075106` | 6 | 42%, one night, r and i | eclipsing pair, 0.5192 days | sure | C |
| 5 | `313985345560510491` | 8 | 72%, 12 days, r and z | too bright for the camera, and one failed exposure | likely | B |
| 6 | `313888627065094216` | 8 | 15%, 10 days, z and r | eclipsing pair, 0.3307 days or twice that | sure | C |
| 7 | `313875416100110385` | 9 | 8%, 13 days, g and r | the place at which it is measured moved | likely | A |
| 8 | `313893021760356431` | 11 | 23%, 18 days, i and g | eclipsing pair, 0.9698 days | sure | C |
| 9 | `170028488501755932` | 12 | 99%, 12 days, g and r | three failed exposures on two nights | sure that it is no dip of 12 days; why they failed is open | D |
| 10 | `313893022817321009` | 13 | 17%, 124 days, i and r | eclipsing pair, about 0.25 or 0.50 days | likely | C |
| 11 | `313831458469838911` | 14 | 35%, 5 days, g and i | eclipsing pair, 0.404, 0.673 or 2.019 days | pair sure, period open | C |

- **A**: the brightness in Rubin's next data release, measured again with the star's own motion.
- **B**: brightness from a smaller telescope on such a night, or from Rubin itself in blurred images. ZTF shows 3 and 5
  steady for seven years.
- **C**: some hours of measurements at the time that the period predicts, or spectra that show two stars moving.
- **D**: the pictures of those three exposures, which the brokers do not have, or another telescope's measurement of
  2026-10-30 and 2026-11-09. At magnitude 16 all-sky surveys can see it.

## Where the numbers come from

- **By the script.** [`tools/check/rubin_dips.py`](../../tools/check/rubin_dips.py) repeats the comparison with chance
  (`chance`), the faint exposures of all 18 stars, the periods and the moved place (`dips`), the light in ZTF (`older`),
  and how much bright stars lose (`bright`). It uses only Python's standard library and shares no code with the program.
  It asks [Fink](https://api.lsst.fink-portal.org) for the 18 stars and [SNAD](https://db.ztf.snad.space) for ZTF's
  release 24. `bright` needs the 4,178 light curves that the search kept.
- **By hand, once.** The pictures (Fink's cutouts: the exposure, the reference picture and their difference); the
  colours, distances and motions from [Gaia DR3](https://gea.esac.esa.int/archive/); the catalogues of variable stars;
  the stars next to a failed exposure; which of several periods fits best for 10 and 11.
- **The search itself** was run again from its saved answers for the nine strips with the open dips. The reports came
  out the same, byte for byte.
- **Catalogues of variable stars.** VSX, the periodic stars of ZTF and of Catalina, ASAS-SN, ATLAS and Gaia's own tables
  list none of the 11 within 5″. They do list the known ones among the seven explained.
- **Did not answer or was not asked.** SIMBAD did not answer us, so all we have of it is what Fink passes on: none of
  the 11. The archive with older exposures of the southern stars (NOIRLab's) did not answer in time. TESS, and the light
  curves of ASAS-SN and ATLAS, were not asked.

All changes are given against the star's middle brightness in that band. Magnitudes are AB. MJD 61172 is 2026-05-12.

## What chance gives

The reports count how many dips come up if the nights are put in random order. Added over the 16 strips:

| | Found | Nights shuffled | The same without the stars that had a dip |
|---|---:|---:|---:|
| Dips | 18 | 11.9 | 8.3 |
| Dips that no check explains | 11 | 7.2 | 5.1 |

For so many open dips or more the chance is 1 in 9 against the first number and 1 in 64 against the second. For all 18
it is 1 in 16 and 1 in 450. So there are more than chance gives, but **about half of such a list is what scatter and bad
nights give by themselves**, and no single dip means anything until somebody has looked at it.

Two things make up the difference, as far as we can tell. Eclipses are real and come at any time, so they also pass with
the nights shuffled. And sharp nights come one after the other: the dips of 2, 3 and 5 all rest on MJD 61172 to 61180.
Shuffling takes such nights apart, so this control cannot count what they do.

## Stars too bright for the camera

This is the main weakness that we found ([issue 126](https://github.com/0xRowdy/the-search/issues/126)). In a sharp
image the light falls on fewer pixels, and those in the middle fill up. The share of exposures in which a star loses
more than 10%, by how wide its image is:

| | 0.7″ | 0.8″ | 0.9″ | 1.0″ | 1.1″ | 1.2″ and more |
|---|---:|---:|---:|---:|---:|---:|
| r, brighter than magnitude 16.5 | 52% | 36% | 19% | 10% | 8% | 4% |
| i, brighter than 16.5 | 39% | 15% | 6% | 3% | 4% | 3% |
| z, brighter than 16.0 | 45% | 27% | 12% | 4% | 3% | 2% |
| the same bands, more than 1.5 magnitudes fainter | 1% | 1% | 1% | 1% | 1% | 1% |

**The check "saturation" cannot see it.** It reads a flag that only an alert carries. These exposures sent no alert: of
the faint exposures that make up 2, 3 and 5, none did. And of 3,391 alerts from stars this bright (r and i 15.5 to 16.5,
z 15 to 16) only 9 have the flag. The check of the camera compares with the nearest stars, and nearly all of those are
fainter and lose nothing.

What does show it is a comparison with stars about as bright in the same exposure:

| Exposure | Band, width | The star | As faint among stars like it | Among stars 2 to 4 magnitudes fainter |
|---|---|---|---:|---:|
| MJD 61172.0047 | z, 0.69″ | number 2: −67% | 8 of 8 | 2 of 247 |
| | | number 3: −14% | 16 of 48 | 0 of 189 |
| | | number 5: −59% | 18 of 27 | 1 of 235 |
| MJD 61178.0051 | z, 0.85″ | number 2: −45% | 4 of 9 | 6 of 252 |
| | | number 5: −39% | 4 of 28 | 6 of 241 |
| MJD 61179.9916 | r, 0.77″ | number 2: −66% | 8 of 17 | 0 of 149 |

"As faint" is a loss of over 15%, and for number 3 of over 8%.

## Star by star

**1.** `170028485864587376`, magnitude 18.2 in r. The dip is one exposure in i with −3.9% (MJD 61371.27), one with −3.2%
(61375.16) and r between them with −1.4%. In those two exposures 18 of 75 and 11 of 95 stars about as bright also lose
over 2%, and so do 31 and 15 of 225 fainter ones. The difference picture shows a dark middle with a bright ring, as two
pictures of different sharpness do, and no missing point of light. Nothing repeats. It is the weakest of the 11.

**2.** `313985345528004656`, 16.0 in r and 15.2 in z. On MJD 61172, 61178 and 61180 it loses 16 to 67% in r and z. In u,
which it does not saturate, it is within 2% of its usual light 3 minutes before the exposure in r of 61178, and 4%
brighter 3 minutes after those of 61180. In images sharper than 0.9″ it lost over 8% in 28 of 60, in the others in 48 of
379. *The star varies by itself too.* In ZTF its light drops by 0.13 to 0.19 magnitudes for about a sixth of every
0.9985 days, in g and in r. That looks like a pair of stars that eclipse, with this period or twice it. We know of no
catalogue that lists it. The nights of Rubin's dip fall outside those times, if the period still holds, so it is not
what the search found. A period this close to a day needs measurements from another longitude.

**3.** `170032912155541564`, 16.1 in i and z. It loses 9 to 25% on MJD 61151.03, 61172.00 and 61178.98, only in images
sharper than 0.9″: in 7 of 37 of those, and in none of 160 others. In u and g it is at its usual light 3 and 10 minutes
after the exposures of 61151. In ZTF it is steady over seven years: 940 exposures in r scatter by 0.017 magnitudes, as
much as their errors. What keeps this at "likely": in the two exposures of 61151 only 1 of 51 stars like it lost as
much. Two exposures in u lost 76 and 98%, with the next one normal within a minute. Those failed.

**4.** `313875416844075106`, a red dwarf (Gaia's G 18.4, absolute 9.2). It loses about half of its light in r, i, z and
y alike, in all exposures of a row, along one smooth curve. The period is 0.51924 days: folded with it 11% of the
scatter is left, with a usual period 85%. The faintest exposures in ZTF, up to six years older, fall into the same
eclipse with 0.51923 days. The picture shows the star in its place, and a clean dark point in the difference.

**5.** `313985345560510491`, a red dwarf of 15.6 in z and 16.2 in i. In z it loses 39 to 59% on MJD 61172.00 and
61178.00, and in i 22 and 25% on 61178.98. In z it did so in 10 of 19 images sharper than 0.9″ and in none of 64 others.
In r there is one exposure with −72%, and 40 seconds later −3%. ZTF has 952 exposures in r over seven years, none more
than 0.09 magnitudes fainter.

**6.** `313888627065094216`, a red dwarf of 19.9 in r. It is flat except for two dips half a turn apart, 15 and 11%
deep, in all bands. The period is 0.33066 days (16% of the scatter is left), or 0.6613 if every second pair of dips
differs. ZTF's errors are too large to see it.

**7.** `313875416100110385`, a red dwarf at 190 parsecs that moves 0.10″ a year. It is 5 to 9% fainter in g and r in
nearly every exposure from MJD 61388 to 61393, on many parts of the camera and in sharp and blurred images. Between two
exposures on 61382 the place at which Rubin measures it moved by 0.116″. At the old place its middle change since 61350
is −3.4% in g and −2.1% in r, at the new one −7.9 and −5.7%. The difference picture shows a bright and a dark spot side
by side, as for a star that has moved, and how much of each is counted depends on the place ([issue
127](https://github.com/0xRowdy/the-search/issues/127)). The rest of the loss came slowly, from February to December.
That may be the motion too, or spots on the star, so we say "likely".

**8.** `313893021760356431`, 19.5 in r. [Note 10](10-sky-channel.md) has it already, with 0.96977 days from ZTF. Our own
search in Rubin's measurements alone gives 0.96978. Half and twice that fit nearly as well.

**9.** `170028488501755932`, a red dwarf of 17.8 in g and 16.5 in r, the "99% for 12 days". What happened, exposure by
exposure:

| MJD | | |
|---|---|---|
| 61343.1411, 61343.1413 | g | −82%, −92% |
| 61343.1433, 61343.1436 | i | 39 and 41% above its middle value, 3 minutes later |
| 61344, 61350, 61352 (twice) | r | −1.5, −2.9, −1.3, −0.3% |
| 61349 | g | −0.7% |
| 61353.2182 | i | 22% above its middle value |
| 61353.2555 | r | −99%, the only exposure in r that night |
| 61355, 61357 | g | −1.6%, −0.7% |

In i it saturates in most sharp images, which pulls the middle value down, so there "above" is its full light. We know
of nothing that takes 92% of a star's light in g and leaves i bright 3 minutes later. The images were not sharp (1.3 and
1.4″ in g, 0.96″ in r), so saturation does not explain a loss of nearly everything. None of the three sent an alert, so
there is no picture. The six nearest stars were normal each time, and none of the stars about as bright lost over 30%
(14 and 16 in g, 3 in r). Such failures are common: 0.50% of 1.3 million exposures of stars fainter than 18 lose more
than half of the light. Here three of them met on one star, and the search joined them ([issue
128](https://github.com/0xRowdy/the-search/issues/128)). In g and r it is as bright as in the [Dark Energy
Survey](https://arxiv.org/abs/2101.05765) years before (17.8 and 16.4).

**10.** `313893022817321009`, 19.6 in r. The dip of 124 days is made of single exposures. But on most nights with many
exposures the star gets 9 to 12% fainter and recovers, each time for about an hour. The best periods lie near 0.251 and
0.502 days, and a quarter of the scatter is left. The picture shows one clean dark point. The star looks double in that
exposure alone, not in the difference, so we take that for the shape of the image.

**11.** `313831458469838911`, a red dwarf (G 18.1, absolute 8.5). Two eclipses, one of 45% and one of 20 to 28%, deeper
in z than in r, as with a cooler companion. They come 1.0096 days apart by turns. That leaves several periods: 0.404,
0.673 and 2.019 days all give one smooth curve. The script, which only asks for little scatter, also lists shorter ones,
which mix the two eclipses. The picture shows the star, and a clean dark point in the difference.

## The seven that count as explained

| LSST | Strip | The program's reason | Do we agree? |
|---|---:|---|---|
| `170028488523776047` | 1 | known variable; also "seeing" | Yes to the first: an eclipsing pair in VSX, 0.2045 days, and Rubin's light repeats with it. No to the second: it is also faint on nights with similar images because it eclipses then too |
| `170028514128429096` | 3 | known variable; also "seeing" | In part. It is a known eclipsing pair (0.4163 days), but most of this dip is a star of 15.7 in r on the sharp nights of MJD 61172 to 61180. In u and g it did lose 11 to 18% on 61172.98 |
| `313853517437599815` | 7 | known variable | Yes. VSX has 1.3284 days, and in z only 8% of the scatter is left |
| `313985345018920985` | 7 | known variable | Yes. VSX has 3.3425 days, and in g only 8% of the scatter is left |
| `313761042215206924` | 11 | known variable | Yes. VSX has 0.3000 days, and in g only 4% of the scatter is left |
| `170028486629523616` | 12 | bad subtraction | Yes. It is a loss of 2%, which means nothing in either case |
| `170028485827362846` | 13 | known variable | Right to reject it, for the wrong reason. The star varies by about 0.2 magnitudes in Gaia, but a loss of 62% at 15.4 in z is most likely saturation: in one exposure in r (−78%) all 8 stars like it lost over 25% |

## What this says about the search

- **Five of 11 are real changes of a star, and all five look like eclipses.** The check for eclipses needs about 11
  separate faint times and could run for none of them. Yet the periods are in Rubin's own measurements: a search for a
  period in all bands together finds it for at least three of the five.
- **Six of 11 are measurements.** Each could have been seen in the same data: from stars as bright in the same exposure,
  from another band minutes away, or from a change of the place.
- **Nearly every check needs three nights that are faint as a whole.** These dips have one or two, so 10 to 12 of the 16
  checks could not run. That is why they are open, and not that they stand out.
- **"Known variable" can hide another cause.** For two of the seven it was right about the star and not about the dip.
- **What this does not show.** We looked only at what the search found. How much it misses is in the reports, and it is
  a lot for short dips: of 100 made-up dips of 10% that last 3 days it finds 2 to 7, depending on the strip.
