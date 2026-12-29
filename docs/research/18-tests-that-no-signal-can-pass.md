# 18. Tests that no signal can pass

A detection gets the top status, `FollowUp` ("a person should look"), only if every check on it ran and none explained it. This note asks
of every check in the five channels: is there any real input, with data the program can get today, that passes it? Measured on 2026-12-28 with
the code of commit `1377081` and the reports of the release [results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3). It
changes nothing in the program. [ADR 0006](../adr/0006-a-check-that-needs-a-new-observation.md) proposes what to change.

**In short:**

- **In four of five channels no signal can reach the top, however good it is.** That goes for all 4,930,568 stars of the heat search, all 10
  planets, all 3,278 stars of Rubin and all 203,334 of Roman. So zero detections "for a person to look at" was the only answer they could give.
- **In radio it is possible on paper on 118 of 4,359 MHz (2.7%)**, where nobody may transmit. In our real scans a second check, `lookalikes`,
  passed none of 538 tones. So we know of no place in them where a perfect tone would have got through.
- **There are two locks, not one.** The first is a check that can only be `NotRun`. The second is that heat, Rubin and the gas search give no
  chance that noise did it, and without one nothing gets past `Unvetted`. We set every check of a perfect heat star to `Survived`, and it was
  still `Unvetted`.
- **We did not notice, because completeness asks something else.** It counts signals that are found, or found and not explained. Nobody counted
  how many pass every check.
- **Simply letting such checks pass would be useless.** It lifts 221 Roman dips, which look like stars that eclipse each other ([note 14](14-roman-dips.md)).
  What tells a perfect signal from these is a number: how many ordinary cases like it a search of this size brings. We
  recommend that a check which only a new observation can settle has to give that number. Today's results would then stay as they are.

Everything called "perfect" below is SIMULATED. Nothing here is about whether any detection is real.

## How we looked

1. **Read the code** of every check for a way to `Survived`.
2. **Built a perfect signal for each channel** and sent it through the public functions, in throwaway tests. They are in the
   [appendix](#appendix-how-to-repeat-this). `status` gives simulated data at best `Unvetted`, so what counts is which checks stay open. For
   the status itself the made-up data were labelled real inside those tests, and nowhere else.
3. **Counted how each check ended** in the 25 reports of results-3: 2,812 detections, of which 378 are open (nothing explains them, and they are not noise).

Each check that cannot be passed is of one of three kinds:

- **(a)** public data that we do not fetch could answer it;
- **(b)** it can be answered in part, such as by how often the ordinary cause comes up;
- **(c)** only a new observation can tell. Then it is not a fault of the check. It is the reason why a person should look.

## What a perfect signal gets today

| Channel | The perfect signal (SIMULATED) | Status | What stays open |
|---|---|---|---|
| Radio | S/N 60 in each scan of the target, drifting, nothing elsewhere, in an empty band of 105 MHz, at 1420 or 2695 MHz | **FollowUp** | nothing |
| Radio | the same at 1500, 1540, 1590, 1621, 1680, 1800 or 2400 MHz | Unvetted | known-transmitters |
| Radio | the same at 2295 or 8420 MHz | **Rejected** | explained by known-transmitters |
| Heat | a star like the Sun, 250 pc away, half its light sent out again at 300 K, S/N 100, nothing beside it | Unvetted | background galaxy, published follow-up, dust disk; no chance given |
| Air, bands | a bump of 200 ppm in two transits, each reduced twice | Unvetted | Binning, Star, Cloud or haze, Another gas, and the ways without life |
| Air, gases | every fit wants the gas, ln B 99, for 13 gases on 3 kinds of planet | at best Unvetted, by the code | Star, Detector offset, and for each gas its way without life, unless that explains it; no chance given |
| Rubin | 40% fainter for 10 days, measured every night with every flag good, 315 nights | Unvetted | eclipsing binary, supernova; no chance given |
| Rubin | the same with 500 nights | Unvetted | eclipsing binary; no chance given |
| Rubin | 20% fainter and staying so, 315 and 600 nights | Unvetted | as the dip with 315 and 500 |
| Rubin | gone for the last 60 nights, 315 and 500 nights | Unvetted | as the dip, and dust |
| Roman | a dip in one run, from the program's own test | Unvetted | pulsating star or pair of stars |

Four tests in the repository even demand the ceiling, such as "the best a detection can reach is unvetted, because WISE cannot rule out a galaxy"
(`heat/checks_tests.blood`). So it was known for single channels. What was missing is the sum.

## Radio

| Check | Can it pass? | Share of the search | In results-3: passed, explained, not run | Kind |
|---|---|---|---|---|
| known-transmitters | only at 1400–1427, 2690–2700, 10680–10700, 15350–15400, 23600–24000 and 31300–31500 MHz (`radio/bands.blood`) | 118 of 4,359.4 MHz, 2.7% | 1, 3, 534 | (b), then (c) |
| lookalikes | only if the tone moves enough and nothing else in the band moves alike by accident | none measured | 0, 7, 531 | (b) |
| false-alarms-nearby | if no tone passes with target and elsewhere swapped in the same band | differs by band | 173, 0, 365 | (b) |
| off-source | yes: seen, left and seen again twice, and loud enough to be heard elsewhere | all, for loud tones | 21, 500, 17 | – |
| through-the-receiver | never, but it is only there where the receiver is not known to hear | the rest of the file | 0, 0, 19 | – |
| seen-every-time, fixed-to-the-ground | yes | all | 538 and 307 passed | – |

**known-transmitters.** Our five searches cover 902.344 MHz three times (GJ 406, GJ 411, GJ 447), 750 and 902.344 MHz (GJ 699). Protected are 27, 27, 27, 27 and
10 MHz of them. Lists of satellites make it no better, on purpose: "a satellite that our list lacks must not make a tone look better"
(`radio/overhead.blood`). The one tone that passed is at 1400.000000 MHz. It is heard elsewhere too, so a protected band is no proof either.

**It also rejects without looking.** From 2290 to 2300, 8400 to 8450 and 31,800 to 32,300 MHz every tone is `Explained`, because
spacecraft may send there. That is 10 MHz of our search. A tone from a star there would be thrown away. The table says "who may
transmit, not who did", and `Explained` says more than that.

**lookalikes.** It passes if no other signal moves as the tone does. A real band is so full that some always do. For 212 tones the report
gives how many: 19 at the least, then 94. [Note 09](09-copies-by-chance.md) found that for 15 of the 16 tones of Ross 128 that were
open then this is no more than accident brings. The check can hardly explain anything there either: of tones with SIMULATED copies put into those scans it explained 0 to 5 of 60.

**What is open in the 21 open tones:** known-transmitters and lookalikes in all, false-alarms-nearby in 20, off-source in 5.

## Heat

| Check | Can it pass? | In results-3: passed, explained, not run | Kind |
|---|---|---|---|
| background galaxy | **never**: the code has no way to `Survived` | 0, 0, 1,808 | (b), rarely (a), then (c) |
| dust disk | **never** | 0, 0, 1,808 | (b), then (c) |
| published follow-up | **never**: it is `Explained` or `NotRun` | 0, 5, 1,803 | not an ordinary cause, but a task |
| galaxy in sharper pictures | where the DESI Legacy Surveys have pictures | 240, 20, 1,548 | coverage |
| radio source | where the radio surveys reach, LoTSS only in the north | 142, 15, 1,651 | coverage |
| young star | if Gaia measured H-alpha | 907, 0, 901 | coverage |
| heat beside the star, second source in the beam | yes; not looked up for the 1,526 stars that the nebula check explains | 30 and 249 passed | – |
| the other six | yes | 282 to 1,808 passed | – |

**Coverage.** Of the 282 stars that were looked up, 260 (92%) have sharper pictures, and the radio check ran for 157 (56%). Gaia has an H-alpha value for 907 of all 1,808 (50%).
Of the 15 open stars, 5 lack only the three that never pass. The others also lack one or two of the three that depend on coverage.

## Air

| Check | Can it pass? | Kind |
|---|---|---|
| Star | **never**, in either search. The model with spots can explain a gas away but not clear it, because its spots glow like black bodies | (a) |
| Detector offset, gas search | **never**: "every fit lets each detector sit higher or lower by any amount". So the question is in fact answered inside every fit | wording |
| Binning, Cloud or haze, Another gas, band search | **never**. The gas search does run them | (b) |
| the ways without life | **never**, for any gas. Each is `Explained` or `NotRun` (`air/planet.blood`) | (b), then (c) |
| Another reduction, Another transit, One odd point | yes, if there are two | – |

None of the 13 gases came through on any of the 3 planets. For five of them the program holds no rule for how the gas could form without life. And the model takes the rest of
the air to be hydrogen and helium ([results](../results.md)), so an Earth is not even in the search.

## Rubin and Roman

| Check | Can it pass? | Kind |
|---|---|---|
| Rubin: eclipsing binary | only from 11 separate faint times in 315 days, or 12 in 1,200 | (b), then (c) |
| Rubin: supernova, nova or flare | only with 365 days of steady nights; the light curves of results-3 cover up to 314 | time |
| Rubin: dust, for a star that is gone | **never**: a star without light has no colour | (c) |
| Rubin: the other 13 | yes, most of them from three good nights in two colours on. The 11 open dips lack 8 to 10 checks each besides the first two | time |
| Roman: pulsating star or pair of stars | **never**: "One dip in a day tells nothing, so nothing passes this check" (`roman/explain.blood`) | (b), more hours, then (c) |
| Roman: light of a neighbour | yes, 305 of 438 | – |
| Roman: the other 6 | yes | – |

**Rubin's search and its eclipse check hardly go together.** We put bells of 30% into 315 nights. With 1, 2, 3, 5 and 7 of them, far apart, the search reports
the star (log score 5.6 to 3.9, where it needs 3). With 9 and more it does not (2.8 and falling). The eclipse check passes from 11. We found no
number of dips that passes both. That is one shape, one depth and one draw of the noise.

## The second lock: no chance of noise

`Detection.status` gives `Unvetted` if `ln_p_local` is `None` (`evidence/evidence.blood`). Heat, Rubin and the gas search always give `None`:

| Channel | Why, in the code's own words | What could be given |
|---|---|---|
| Heat | "Nobody knows how often chance does this" | its own control says how many: noise leaves 0.3 to 5.9 stars in a search after the checks. It could be counted for stars at least as bright as the one in question |
| Rubin | nights are not independent, and "with as many control stars as stars searched, one false alarm somewhere is never ruled out" | a control 100 times as large as the search: some 330,000 stars with their nights shuffled. Whether that is fair to a slow fade is open |
| Gas search | "A Bayes factor is not a false-alarm chance" | an upper bound. By Markov's inequality noise reaches a Bayes factor of B at most once in B tries ([Vovk & Wang](https://arxiv.org/abs/1912.06116), Proposition 2.2). `air/gases.blood` already sets its line that way. It holds only if the noise is as the model says: with a planet's own noise some gas came up in 7 of 100 trials on TOI-270 d |

A count of false alarms is as good as a chance here. The rule asks for less than one in 100 searches, whichever way it is measured.

## Why nobody noticed

Rule 4 of this project says that a null result needs a completeness number. Every channel gives one. But none asks how many of the signals put in pass every check:

| Channel | What its completeness counts |
|---|---|
| Radio | "followed and not heard elsewhere": two of six checks |
| Heat | "through the cuts". One line of 17 goes "through the checks too (except the pictures)": 68 of 300 swarms were found and not explained |
| Air | found. For small amounts of methane and DMS "we did not run the checks on these, so fewer would really be left" ([results](../results.md)) |
| Rubin, Roman | found and not explained |

A second number would have shown it on the first day: **of the signals we put in, how many passed every check?** In four channels it is 0.
Roman's reports already say it in words: "on these data no dip gets further than not fully checked".

## What could answer these checks

### (a) Public data that we do not fetch

| Check | Source | Terms | Size | What it can do |
|---|---|---|---|---|
| background galaxy | [Euclid DR1](https://irsa.ipac.caltech.edu/data/Euclid/docs/overview_dr1.html), public since 2026-11-12: about 1,900 square degrees, pictures with stars [0.16″ wide](https://arxiv.org/abs/2503.15303) | [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/euclid/euclid-dr1-data-license-and-credits) | 1.8 PB in all; we need cutouts | show a galaxy that ground pictures hide. **It covers 2 of our 15 stars**, 2956570141274256512 and 4679238604089329152 (numbers 5 and 8 of [note 13](13-heat-stars-by-hand.md)). Not looked at here. It takes no pictures at the wavelengths where these stars are too bright, so it can explain a star but hardly clear it |
| known-transmitters | [SatNOGS DB](https://db.satnogs.org/about/), transmitters by satellite | CC BY-SA 4.0 | a few MB, our guess; one satellite's list looked at | explain more tones. A list can never clear one |
| known-transmitters, false-alarms-nearby | every hit in the scans of [Price et al. 2020](https://zenodo.org/records/7600403), `sband2019.tar.gz` | CC BY 4.0 | 2.67 GB | give the number below. [Note 12](12-what-others-found-in-the-same-scans.md) has already read it |
| Star | the [SPHINX](https://zenodo.org/records/7416042) grid of cool stars' spectra; for warmer ones [PHOENIX](https://phoenix.astro.physik.uni-goettingen.de/) | SPHINX CC BY 4.0; PHOENIX not found | SPHINX 235 MB | spots with real lines in place of black bodies. Then the check can pass, as far as the grid is right |

We asked [IRSA](https://irsa.ipac.caltech.edu/) about all 15 stars. Three lie in the Herschel survey H-ATLAS, which note 13 has used. None has a
picture from Spitzer. The archive with JWST's pictures (MAST) did not answer in 25 seconds, for any star, so we do not know about JWST.

### (b) How often the ordinary cause comes up

**Radio: one number could answer three checks.** How often does an ordinary tone get as far as this one, in a band as quiet? It does not matter then who sent it.

- **Our own control is too small.** With target and elsewhere swapped 10, 22, 1, 26 and 6 tones pass. In a quiet band one search shows 0, and
  "none seen still allows as many as 3". It also misses satellites, whose tones depend on where the telescope points. [Note 12](12-what-others-found-in-the-same-scans.md)
  found that most tones heard only on the star are theirs.
- **The searches of other stars are many.** Price et al. ([Tables 4 to 6](https://arxiv.org/abs/1906.07750)) made 1,013 at 1.1 to 1.9 GHz and 1,076 at 1.8 to 2.8 GHz. They count
  15,998 and 5,102 tones heard only on the target, satellites included. That is 16 and 5 a search.
- **What we do not know** is how many of these lie in quiet bands. The bands that they call crowded take up 30% of each of our four searches at L band and 40% of the one
  at S band. If fewer than one a search lies in the rest, a perfect tone there stands out. Their S/N and ours differ ([ADR 0004](../adr/0004-radio-noise-is-local.md)), so the count needs care.

**Heat: how many galaxies are as bright as this?** The program prints the same number for a faint star as for a bright one of the same S/N:
it takes 15,000 galaxies per steradian, whatever their brightness. But bright galaxies are rare. With the counts at 24 µm of
[Papovich et al. 2004](https://arxiv.org/abs/astro-ph/0406035) (Table 2), and 8.284 Jy for magnitude 0 in W4
([Wright et al. 2010](https://arxiv.org/abs/1008.0031)). Beyond 40 mJy we let the counts fall by the power 1.5, as their Section 3 finds above 5 mJy:

| | W4, magnitudes | Blind within | Galaxies of any colour as bright, by chance, among 4,930,568 stars | The program's number |
|---|---:|---:|---:|---:|
| The 5 stars with only these checks open | 7.28 to 8.57 | 1.7 to 3.9″ | 35 to 729 | 16 to 83 |
| All 15 open stars | 6.81 to 9.20 | 1.5 to 4.0″ | 14 to 1,129 | 12 to 87 |
| The perfect star (SIMULATED) | 2.51 | 1.4″ | **0.03** | 10 |

So a chance galaxy may well be the answer for each of the 15, and hardly for the perfect star. Below one galaxy per search means W4 brighter than 5.0 at
1.4″ and than 3.6 at 3.6″. The counts take galaxies of all colours, and few of them look like a swarm, so this is an upper bound. The program has a better number for faint stars,
its own control: 15 to 26 such blends in a search on average.

**Heat: how strong can dust be?** In 2021 the dustiest known star of the main sequence, V488 Per, sent out about [16%](https://arxiv.org/abs/2108.03700) of its light
again as heat. Six others, new [in that year](https://arxiv.org/abs/2103.00568), have 1 to 7%. So 50% would be stronger than any we know of. That is no rate:
[Kennedy & Wyatt 2013](https://arxiv.org/abs/1305.6607) looked at 24,174 stars. Even if none of them had been that dusty, which we did not check, that would still
allow up to 3 in 24,174, or 600 in our search. Of our 15 stars two are above 16%, at 27.9 ± 6.4% and 24.8 ± 5.7%. Neither is by three errors.

**Roman: many pairs are expected.** 74 of the 438 dips are at pairs that OGLE lists ([note 14](14-roman-dips.md)). OGLE knows
[40,204](https://arxiv.org/abs/1612.06394) in the Large Magellanic Cloud, and it misses faint ones. So at least 74 ordinary cases came up in this very search.

**Air: a rule in place of a number.** Known processes without life "cannot easily generate atmospheres rich in CH4 and CO2 with limited CO"
([Thompson et al. 2022](https://arxiv.org/abs/2204.04257)), on a rocky planet of an old star. The program could test for CO. It cannot give a rate, for nobody has one.

### (c) Only a new observation

| Channel | What would tell |
|---|---|
| Radio | the same star again, with another telescope |
| Heat | a picture sharper than 0.5″ in the mid-infrared, and a spectrum near 10 µm. JWST did it for [two candidates of Hephaistos](https://arxiv.org/abs/2607.09460): both were galaxies within about 1″ |
| Air | more transits, and CO and the pressure of the air beside the gas |
| Rubin, Roman | more nights or hours, a second colour during a dip, or a spectrum that shows a companion |

## What each way of saying so would do to today's results

Counted from results-3 with `designs.py` in the appendix. "Needs new" are the checks that would get the new outcome: known-transmitters, the three of heat,
eclipsing binary and supernova for Rubin, and the pair of stars for Roman.

| | Radio | Heat | Air | Rubin | Roman | Lifted |
|---|---:|---:|---:|---:|---:|---:|
| Open today | 21 | 15 | 1 | 11 | 330 | |
| Only "needs new" checks are open | 0 | 5 | 0 | 0 | 221 | |
| **A.** A new outcome, "needs a new observation", that does not hold a detection back | 0 | 0 | 0 | 0 | 221 | **221** to `FollowUp` |
| A, if a missing chance does not hold it back either | 0 | 5 | 0 | 0 | 221 | **226** to `FollowUp` |
| **B.** A status of its own below `FollowUp` | 0 | 0 or 5 | 0 | 0 | 221 | **0** to `FollowUp`, 221 or 226 to the new one |
| **C.** The new outcome, but it has to say how many ordinary cases to expect, and from one on it holds back | 0 | 0 | 0 | 0 | 0 | **0** |

- **A is useless.** It asks a person to look at 221 dips when 74 known pairs of stars dimmed in the same data.
- **B is honest, but the top stays out of reach** in four channels, by construction. And its new status would hold 221 dips and mean little.
- **C lifts nothing today, but not by construction.** Each of the 5 stars has 35 or more galaxies to compete with, and the 221 dips have 74 pairs. The perfect
  star has 0.03 galaxies.

We recommend C. The ADR says how, and what is unsure about it.

## A test for each channel: a perfect signal reaches the top

Each test sends one signal through the channel's public functions, and asserts that no check holds it back. Where that cannot be so yet, it asserts exactly which
checks do. Then the ceiling is written down, and a change that raises or lowers it is seen.

| Channel | The perfect signal | Where it is described | What has to come first |
|---|---|---|---|
| Radio | a narrow tone that drifts, in every scan of the star and in none elsewhere, put into the **real** scans of Ross 128 in a quiet band, not into an empty one | [Enriquez et al. 2017](https://arxiv.org/abs/1709.03491) and [Price et al. 2020](https://arxiv.org/abs/1906.07750) for ON and OFF; [Sheikh et al. 2021](https://arxiv.org/abs/2111.06350) for what else to ask | the rate of ordinary tones, for known-transmitters and lookalikes |
| Heat | a star that hides half its light and sends it out at 300 K, bright enough that no galaxy is expected (W4 below 5) | [Suazo et al. 2024](https://arxiv.org/abs/2405.02927), whose models have 0.1, 0.5 and 0.9 at 300 K | galaxies by brightness, the limit for dust, a chance of noise |
| Air | methane and CO2 with little CO on a rocky planet with air of nitrogen | [Thompson et al. 2022](https://arxiv.org/abs/2204.04257). Earth itself as a transiting planet: [Lustig-Yaeger et al. 2023](https://arxiv.org/abs/2308.14804) | air of nitrogen in the model, spots with lines, a rule for CO |
| Rubin | dips up to 20% deep, lopsided, 5 to 80 days long and at no regular time | [Boyajian et al. 2016](https://arxiv.org/abs/1509.03622), KIC 8462852. It is a real star, and that paper prefers comets. What structures might look like: [Wright et al. 2016](https://arxiv.org/abs/1510.04606) | a chance of noise, a part answer for pairs, a year of data |
| Rubin, gone | a star seen for a year and then missing in deep pictures | [Villarroel et al. 2020](https://arxiv.org/abs/1911.05068) | the same, and dust put as (c) |
| Roman | the transit of a triangle, or of several bodies one after the other | [Arnold 2005](https://arxiv.org/abs/astro-ph/0503580) | more than 28 hours of data. Until then the test asserts that the top is out of reach |

Only the radio test in an empty protected band would pass today.

A twin of Voyager 1 is no perfect signal here. It sends at 8.4 GHz, where every tone is `Explained`. That is right for Voyager.

## Seen on the way

- **A star that is gone is reported less often the longer it is gone.** SIMULATED, 500 nights: with 10, 60, 150 and 300 of them dark, 40, 29, 21 and 13 of
  40 stars are reported. One night after the last sighting that lies three errors above zero by chance is enough to drop the star (`There.missing_after` in
  `sky/fade.blood`). This should be mended on its own.
- **`false-alarms-nearby` passes too easily.** It says `Survived` after 0 tones in one control and adds that up to 3 may be expected. The one open tone that passed it,
  1694.587128 MHz, is [not from the star](12-what-others-found-in-the-same-scans.md).

## What was not checked

- **No perfect tone was put into a real scan.** The empty band flatters the program. That `lookalikes` would stop a tone in a real one follows from the 538
  tones and note 09, not from a test of ours.
- **Roman's perfect dip was not built anew.** We read the code and ran the test that is there: "a star that dims is found, told and never more than not fully checked".
- **The perfect gases skip the fits.** We gave the checks the best answers a fit could give. Whether real data can give them was not asked.
- **Nobody checked the counts of galaxies at 22 µm.** We used those at 24 µm. Beyond 40 mJy they are our extension.
- **The perfect signals are our choice.** Another shape or strength may fare differently.
- **Euclid's pictures of the two stars were not opened.** That belongs in note 13.
- **JWST's archive did not answer**, and the terms of PHOENIX were not found.

**How far the papers were read.** All links were opened on 2026-12-28. Read in part: Price 2020 (Tables 4 to 6), Papovich 2004 (Section 3, Table 2), Vovk & Wang (Section 2),
Kennedy & Wyatt 2013 (Sections 2 and 3), Hephaistos IV (Section 5.1), Suazo 2024 (the models), Wright 2010 (the zero points). Of the others only the abstract.

## Appendix: how to repeat this

**The counts.** Download the 25 JSON files of [results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3) into a folder and check them with its `SHA256SUMS`. Then run
`python3 -I designs.py FOLDER`:

<details><summary><code>designs.py</code></summary>

```python
"""Counts for note 18 from the reports of results-3. Usage: python3 -I designs.py DIR   (DIR holds the 25 JSON files)"""
import collections, json, math, pathlib, re, sys
NEW = {"Radio": {"known-transmitters"}, "Heat": {"background galaxy", "dust disk", "published follow-up"}, "Air": set(),
       "Sky": {"eclipsing binary", "supernova, nova or flare"}, "Roman": {"pulsating star or pair of stars"}}
# W4 of the 15 open stars, magnitudes, from AllWISE through Gaia's archive: the last answer that heat.json names for each star.
W4 = {"2956570141274256512": 8.498, "3496509309189181184": 6.811, "3162645863294782592": 8.28, "6913401804588339456": 8.473,
      "1371107973547799168": 8.686, "3790857776059211392": 8.314, "1161002781927857024": 7.279, "3839298551822333568": 7.662,
      "3842760462966350080": 7.813, "388496769931215104": 8.73, "1150288006756417792": 8.58, "932266120962123136": 8.568,
      "2146092735729226112": 8.935, "2685938170277590656": 8.429, "4679238604089329152": 9.196}
# Papovich et al. 2004, Table 2, columns 4 and 5: log10 of mJy, and galaxies per steradian brighter than that at 24 micrometres.
COUNTS = [(-.05, 1.2e6), (.1, 7.1e5), (.25, 4.1e5), (.4, 2.3e5), (.55, 1.3e5), (.7, 7.7e4), (.85, 5.2e4), (1., 3.4e4), (1.15, 2e4), (1.3, 1.3e4), (1.45, 7.3e3), (1.6, 4.4e3)]

def galaxies(w4, arcsec, stars):
    x = math.log10(8284 * 10 ** (-.4 * w4))  # 8.284 Jy at magnitude 0: Wright et al. 2010
    n = COUNTS[-1][1] * 10 ** (-1.5 * (x - 1.6))
    for (a, p), (b, q) in zip(COUNTS, COUNTS[1:]):
        if a <= x < b: n = p * (q / p) ** ((x - a) / (b - a))
    return n * math.pi * math.radians(arcsec / 3600) ** 2 * stars

def kind(c): return c["outcome"] if isinstance(c["outcome"], str) else "NotRun"

seen, ends = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.json")):
    r = json.loads(f.read_text())["report"]
    r = r if "detections" in r else next(v for v in r.values() if isinstance(v, dict) and "detections" in v)
    name = "Roman" if f.name.startswith("roman") else r["channel"]
    for d in r["detections"]:
        n = seen[name]; n["detections"] += 1
        for c in d["checks"]: ends[name, c["name"]][kind(c)] += 1
        if any(kind(c) == "Explained" for c in d["checks"]): continue
        p = d["ln_p_local"]
        if p is not None and p + math.log(d["trials"]) > math.log(.01): n["noise"] += 1; continue
        n["open"] += 1; n["open, a chance is given"] += p is not None
        left = {c["name"] for c in d["checks"] if kind(c) == "NotRun"}
        only = left <= NEW[name]; n["only 'needs new' open"] += only; n["the same, a chance is given"] += only and p is not None
        n[f"{len(left - NEW[name])} other checks open"] += 1
        if name == "Heat":
            i = d["target"]["name"].split()[-1]; t = next(c["detail"] for c in d["checks"] if c["name"] == "background galaxy")
            arc, ours = float(re.search(r"within ([\d.]+) arcsec", t)[1]), float(re.search(r"roughly, ([\d.]+) of", t)[1])
            print(i, "only 'needs new' open" if only else "other checks open too", f'W4 {W4[i]}, blind within {arc}", program {ours}, by 24 um counts {galaxies(W4[i], arc, r["targets"]):.0f}')
for k, v in seen.items(): print(k, dict(v))
for k, v in ends.items(): print(*k, dict(v), sep=" | ")
print("perfect star, W4 2.51, 1.4 arcsec:", round(galaxies(2.51, 1.4, 4930568), 3))
for arc in (1.4, 3.6): print("one galaxy a search within", arc, "arcsec at W4", next(m / 100 for m in range(1200) if galaxies(m / 100, arc, 4930568) >= 1))
```

</details>

**Which archives cover the 15 stars.** For each star: `https://irsa.ipac.caltech.edu/SIA?POS=circle RA DEC 0.0015&COLLECTION=euclid_dr1_DpdVisStackedFrame&RESPONSEFORMAT=CSV`,
and the same with `spitzer_sha` and `herschel_hatlas`. As a check, a place in Euclid's Deep Field South (61.24, −48.42) does list Euclid's pictures.

**The perfect signals.** Save each of these as `zz_probe_tests.blood` in the folder of its package, at commit `1377081`. They use helpers of the tests that are there. They fail on purpose,
because that is how a package without a terminal can print. Then run `blood test --release -k "zz probe"` (12 tests, 15 seconds on one core), and delete them.

<details><summary><code>radio/zz_probe_tests.blood</code>: six scans of a made-up band</summary>

```text
namespace radio

// PROBE, not for the repository. A made-up perfect tone: only in the three scans of the target, drifting, S/N 60 in each, in an otherwise empty
// band of 104.9 MHz with the tone in its middle, at several frequencies.
priv fn perfect_at(cases: Vec<(str, f64)>) -> str needs { std.tasks.Tasks } fails { Bad } {
    let said = ""
    for (what, mhz) in cases {
        // Channel 26,250 of 0.0016 MHz is 42 MHz above the first.
        let tone: Vec<(f64, f64, f64)> = [(26_250.0, 9.0, 60.0)]
        let files = [wider(mhz - 42.0, 0.0016, 320.0 * i.to_f64(), if i % 2 == 0 { tone.view_of() } else { tone.view_of()[0..0] }, 1 + i) for i in 0..6]
        let r = surveyed_to(files, .Real, FEW)?
        for d in r.detections {
            let open = [c.name.clone() for c in d.checks if !(c.outcome is .Survived)]
            said.push("\nPROBE radio ${fixed(mhz, 0)} MHz ($what): ${r.status(d)}; not survived: $open")
        }
    }
    said
}
test "zz probe radio 1" { provide { std.tasks.PoolTasks } { std.test.fail_msg(perfect_at([("protected", 1420.0), ("aircraft telemetry", 1500.0), ("geostationary phones", 1540.0)])?) } }
test "zz probe radio 2" { provide { std.tasks.PoolTasks } { std.test.fail_msg(perfect_at([("GPS", 1590.0), ("Iridium", 1621.0), ("GOES", 1680.0)])?) } }
test "zz probe radio 3" { provide { std.tasks.PoolTasks } { std.test.fail_msg(perfect_at([("not in the table", 1800.0), ("not in the table", 2400.0), ("deep space", 2295.0)])?) } }
test "zz probe radio 4" { provide { std.tasks.PoolTasks } { std.test.fail_msg(perfect_at([("protected", 2695.0), ("deep space, as Voyager 1", 8420.0)])?) } }
```

</details>

<details><summary><code>heat/zz_probe_tests.blood</code>: a made-up star</summary>

```text
namespace heat

// PROBE, not for the repository. A star like the Sun, 250 parsecs away, with a swarm at 300 K that takes half of its light, seen at S/N 100, with
// nothing beside it in any catalogue or picture, and nobody who has followed it up.
test "zz probe heat" {
    let sun = two_templates()[0]
    let s = star_of(with_swarm(sun.mag, 1.0, 0.5, 300.0), .None)
    s.epoch3 = 2016.0
    s.pc = 250.0
    s.dec = 20.0
    s.snr3 = 100.0
    s.snr4 = 100.0
    s.halpha = .Some((0.3, 0.02))
    let around = Surroundings {
        w3: .Some(Image { dec0: 20.0, ..spot(0.0, 0.0, 100.0, 6.5) }), w4: .Some(Image { dec0: 20.0, ..spot(0.0, 0.0, 100.0, 12.0) }),
        near: whole([Near { catalogue: "I/355/gaiadr3", arcsec: 0.0 }]), haze: .Some(0.5),
        survey: .Some(.Seen { ra: 0.0, dec: 20.0, saturated: false, others: [] }), lotss: .Some(.Seen { near: [], noise: 0.1 }), made_up: .None,
    }
    let usual = usual_flicker(Vec.filled(20, s.clone()))
    let c = Excess { star: s.clone(), fit: Fit { rmse: 0.02, template: 0, kelvin: 300.0, cover: 0.5, models: 9, mean_kelvin: 300.0, sd_kelvin: 10.0, mean_cover: 0.5, sd_cover: 0.02 } }
    let source = evidence.Source { url: "https://example.org/a", sha256: "ab".repeat(32), bytes: 1 }
    for searched in [4930568.0f64] {
        let d = report_on(c, .None, two_templates(), around, usual, searched, [source.clone()])
        let said = "\nPROBE heat, $searched stars searched: ${d.status()}; ln_p_local ${d.ln_p_local}; ${d.checks.len()} checks; apparent W3 ${show(s.mag[W3] + modulus(s), 2)}, W4 ${show(s.mag[W4] + modulus(s), 2)}"
        for x in d.checks { if !(x.outcome is .Survived) { said.push("\n    ${x.name}: ${x.outcome} | ${x.detail}") } }
        // The same with every check passed.
        for i in 0..d.checks.len() { d.checks[i].outcome = .Survived }
        said.push("\n    with every check survived: ${d.status()}")
        std.test.fail_msg(said)
    }
}
```

</details>

<details><summary><code>air/zz_probe_tests.blood</code>: made-up fits and bumps</summary>

```text
namespace air

// PROBE, not for the repository. Every fit says "gas" with ln B 99, in each reduction, in three transits, with haze, spots, other bins and
// without any one point, and nothing else fits. For each gas of the library, on three kinds of planets.
test "zz probe air gases" {
    let seen: Vec<(str, str, f64)> = []
    for name in ["Another reduction", "Another transit", "Another transit", "Another transit", "One odd point", "Binning", "Star", "Cloud or haze"] { seen.push((name.clone(), "way", 99.0)) }
    let said = ""
    let earth = Body { star_radius: 6.957e8, star_temp: 5772.0, radius: 6.371e6, mass: 5.972e24, temp: 255.0 }
    for (what, p) in [
        ("rock, air of nitrogen", Planet { body: .Some(earth), ..planet("rock") }),
        ("K2-18 b, 284 K, hydrogen", Planet { hydrogen: .Some("arXiv:2309.05566"), body: .Some(Body { temp: 284.0, ..cool() }), ..planet("k2") }),
        ("1100 K, hydrogen", Planet { hydrogen: .Some("a paper"), body: .Some(Body { temp: 1100.0, star_radius: 6.957e8, star_temp: 5772.0, radius: 7.1492e7, mass: 1.8982e27 }), ..planet("hot") }),
    ] {
        said.push("\nPROBE air, $what")
        for gas in ["CO2", "CH4", "H2O", "SO2", "CO", "O3", "N2O", "PH3", "DMS", "CH3Cl", "C2H6", "NH3", "O2"] {
            let checks = gas_checks(gas, 99.0, seen, [("N2", -99.0)], 9.0)
            for w in without_life(p, gas, 40.0) { checks.push(w.clone()) }
            let open = [c.name.clone() for c in checks if c.outcome is .NotRun(_)]
            let gone = [c.name.clone() for c in checks if c.outcome is .Explained]
            said.push("\n    $gas: not run $open; explained $gone")
        }
    }
    std.test.fail_msg(said)
}

test "zz probe air bands" {
    let said = "\nPROBE air bands: a bump of 200 ppm in two reductions of each of two transits, on one detector"
    for i in 0..3 {
        let bins = made_up_in(bands()[i], 200.0, 10.0)
        let v = [Version { detectors: .MeetAt(9.0), ..version(name, transits, bins) } for (name, transits) in [("a", "1"), ("b", "1"), ("c", "2"), ("d", "2")]]
        for d in one("p", v).detections { said.push("\n    ${d.id}: ${d.status()}; ln_p_local ${d.ln_p_local}; not survived ${[c.name.clone() for c in d.checks if !(c.outcome is .Survived)]}") }
    }
    std.test.fail_msg(said)
}
```

</details>

<details><summary><code>sky/zz_probe_tests.blood</code>: made-up light curves</summary>

```text
namespace sky

// PROBE, not for the repository. A star that Rubin measures well once a night in g, r and i, with every flag it has, at magnitude 20, in nJy, and
// ten steady neighbours. `left` says which share of its light is left on a day.
priv fn seeded(id: str, dec: f64, nights: u64, seed: u64, left: f64 -> f64) -> Star {
    let r = std.rand.seeded(seed)
    let s = Star { id: id.clone(), ra: 10.0, dec, points: [], forced: true }
    let no: Listing = .NotListed { found: "not in SIMBAD" }
    s.catalogue = Catalogue { variable: no.clone(), young: no.clone(), galaxy: no.clone(), transient: no.clone() }
    let usual: f64 = 36307.8
    for band in [Band.G, .R, .I] { s.references.push(Reference { band, flux: usual }) }
    for i in 0..nights {
        for (band, later) in [(Band.R, 0.0f64), (.G, 0.01), (.I, 0.02)] {
            let share = left(i.to_f64())
            let flux = usual * share + 0.005 * usual * r.normal()
            s.points.push(Point {
                mjd: 61000.0 + i.to_f64() + later, band, flux, err: 0.005 * usual, streak: .Some(false), dipole: .Some(false), saturated: .Some(false),
                place: .Some((10.0, dec)), visit: .Some(flux), reference: .Some(usual), seeing: .Some(0.9 + 0.02 * r.normal()),
            })
        }
    }
    s
}

/// What the first draw of the noise that is reported at all ends as, and what keeps it down.
priv fn ends(what: str, nights: u64, left: f64 -> f64) -> str {
    let field = Vec.from_fn(10) { i => seeded("other $i", 20.0 + 0.003 * (i + 1).to_f64(), nights, 3) { _ => 1.0 } }
    let source = evidence.Source { url: "https://example.org/x", sha256: "ba".repeat(32), bytes: 3 }
    let said = "\nPROBE sky, $what, $nights nights:"
    for seed in 3..40 {
        let s = seeded("star", 20.0, nights, seed, left)
        let events = look(s, Limits.rubin())
        if events.is_empty() { continue }
        for e in events {
            let d = detection(s, e, field, 1.0, [source.clone()])
            said.push(" draw $seed, ${d.id}: ${d.status()}, ${d.checks.len()} checks, not survived ${[c.name.clone() for c in d.checks if !(c.outcome is .Survived)]}")
            for i in 0..d.checks.len() { d.checks[i].outcome = .Survived }
            said.push("; with every check survived: ${d.status()}")
        }
        return said
    }
    "$said never reported"
}
test "zz probe sky dip" { std.test.fail_msg("${ends("40% fainter for 10 days", 315) { t => if t >= 150.0 && t < 160.0 { 0.6 } else { 1.0 } }}${ends("40% fainter for 10 days", 500) { t => if t >= 400.0 && t < 410.0 { 0.6 } else { 1.0 } }}") }
test "zz probe sky gone" { std.test.fail_msg("${ends("gone for the last 60", 315) { t => if t >= 255.0 { 0.0 } else { 1.0 } }}${ends("gone for the last 60", 500) { t => if t >= 440.0 { 0.0 } else { 1.0 } }}") }
test "zz probe sky fade" { std.test.fail_msg("${ends("20% fainter from one day on", 315) { t => if t >= 165.0 { 0.8 } else { 1.0 } }}${ends("20% fainter from one day on", 600) { t => if t >= 450.0 { 0.8 } else { 1.0 } }}") }

/// Bells of 30%, 2.5 days wide, on these days.
priv fn bells(days: Vec<f64>, t: f64) -> f64 {
    let sum: f64 = 0.0
    for at in days { let u = (t - at) / (2.5 / 2.355); sum += 0.3 * std.f64.exp(-0.5 * u * u) }
    1.0 - sum
}
test "zz probe sky score against eclipses" {
    let said = "\nPROBE sky, bells of 30% in 315 nights: how many, separate times it went faint, log score, reported, eclipse check"
    // Far apart, at least 14 days and at no regular time; and crowded, 8 to 11 days apart.
    let r = std.rand.seeded(11)
    for (how, step, more) in [("far apart", 14.0f64, 8.0f64), ("crowded", 8.0, 3.0)] {
        for n in [1u64, 2, 3, 5, 7, 9, 11, 13, 15] {
            let days: Vec<f64> = []
            let at: f64 = 15.0
            for _ in 0..n { at += step + std.f64.floor(more * r.unit()); if at < 305.0 { days.push(at) } }
            let s = seeded("star", 20.0, 315, 3) { t => bells(days, t) }
            let .Some(x) = search_in(s, (.R, .G), Limits.rubin()) else { continue }
            let events = look(s, Limits.rubin())
            let (o, times) = eclipses(s.nights(.R))
            said.push("\n    $how ${days.len()}: ${x.dips.len()} peaks, log score ${places(std.f64.log10(x.score), 2)}, skew ${places(x.skew, 2)}, reported ${events.any({ e => e.kind is .Dip })}, eclipses ${if o is .Survived { "Survived" } else if o is .Explained { "Explained" } else { "NotRun" }} ($times)")
        }
    }
    std.test.fail_msg(said)
}
test "zz probe sky gone for longer" {
    let said = "\nPROBE sky, a star that is gone: of 40 draws of the noise it is reported"
    for gone in [10.0f64, 60.0, 150.0, 300.0] {
        let n: u64 = 0
        for seed in 0..40 { if look(seeded("star", 20.0, 500, 100 + seed) { t => if t >= 500.0 - gone { 0.0 } else { 1.0 } }, Limits.rubin()).any({ e => e.kind is .Vanished }) { n += 1 } }
        said.push("; gone for ${places(gone, 0)} nights: $n")
    }
    std.test.fail_msg(said)
}
```

</details>

**Roman, and the tests that demand a ceiling:**
`blood test --release -k "never more than not fully checked" -k "the best a detection can reach" -k "a galaxy behind the star is never ruled out" -k "only what a paper models"`.
