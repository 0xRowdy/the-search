# 18. Tests that no signal can pass

A detection gets the top status, `FollowUp` ("a person should look"), only if every check on it ran and none explained it. This note asks
of every check in the five channels: is there any real input, with data the program can get today, that passes it? Measured on 2026-12-28 with
the code of commit `1377081` and the reports of the release [results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3). It
changes nothing in the program. [ADR 0006](../adr/0006-a-check-that-needs-a-new-observation.md) says what changes. Both were corrected after a
[review](https://github.com/0xRowdy/the-search/pull/150#issuecomment-8172956113); [what was wrong](#what-the-first-version-had-wrong) is listed below.

**In short:**

- **In four of five channels no signal can reach the top, however good it is.** That goes for all 4,930,568 stars of the heat search, all 10
  planets, all 3,278 stars of Rubin and all 203,334 of Roman. [The results](../results.md) already say so. New here are the proof, check by check, and the second reason below.
- **In radio it is possible on paper on 118 of 4,359 MHz (2.7%)**, where nobody may transmit. A second check, `lookalikes`, let none of the 212 tones pass that it could be asked about.
  *Added for results-6:* nor any of 4,578 simulated tones that were found there in five whole bands ([results](../results.md#how-far-could-a-signal-have-got)).
- **There are two reasons, not one.** Some checks can only be `NotRun`. And heat, Rubin and the gas search give no chance that noise did it, and without one nothing gets past
  `Unvetted`. For Rubin the second reason is the one that counts: a made-up star passes all 16 checks and is still `Unvetted`.
- **Letting such checks pass would be useless.** It lifts 221 Roman dips, which look like stars that eclipse each other ([note 14](14-roman-dips.md)). What tells a
  perfect signal from these is a number: how many ordinary cases as strong as it are expected.
- **For heat no such number is in sight.** Known stars send out up to 46% of their light again from dust. A count that clears a star of dust would take 74 million stars without one as strong.

Everything called "perfect" or "made up" below is SIMULATED. Nothing here is about whether any detection is real.

## What a perfect signal gets today

We built the best signal we could for each channel and sent it through the public functions. `status` gives simulated data at best `Unvetted`, so the made-up data were labelled
real inside these tests, and nowhere else. The tests are in [#153](https://github.com/0xRowdy/the-search/pull/153): when a check is repaired, one fails until its list is shorter.

| Channel | The perfect signal (SIMULATED) | Status | What stays open |
|---|---|---|---|
| Radio | S/N 60 in each scan of the target, drifting, nothing elsewhere, alone in a band of 105 MHz, at 1420 or 2695 MHz | **FollowUp** | nothing |
| Radio | the same at 1500, 1540, 1590, 1621, 1680, 1800 or 2400 MHz | Unvetted | known-transmitters |
| Radio | the same at 2295 or 8420 MHz | **Rejected** | explained by known-transmitters |
| Heat | a star like the Sun, 250 pc away, half its light sent out again at 300 K, S/N 100, nothing beside it | Unvetted | background galaxy, dust disk (and until 2026-12-30 published follow-up); no chance given |
| Air, bands | a bump of 200 ppm in two transits, each reduced twice | Unvetted | Binning, Star, Cloud or haze, Another gas, and the ways without life |
| Air, gases | every fit wants the gas, ln B 99, for 13 gases on 3 kinds of planet | at best Unvetted, by the code | Star (and until 2026-12-30 Detector offset), and for each gas its way without life, unless that explains it; no chance given |
| Rubin | 40% fainter for 10 days and 30% fainter on 12 other nights, 500 nights, every flag good (the reviewer's star) | Unvetted | **no check**; no chance given |
| Rubin | the same with 315 nights | Unvetted | supernova; no chance given |
| Rubin | a single dip, or a fade that stays, 500 or 600 nights | Unvetted | eclipsing binary; no chance given |
| Rubin | gone for the last 60 of 500 nights | Unvetted | eclipsing binary, dust; no chance given |
| Roman | a dip in one run | Unvetted | pulsating star or pair of stars |

**In real scans.** The band above is empty but for the tone, which flatters the program. So we also put 40 tones at a time into real scans of the Green Bank Telescope, in those of
the target only: S/N 60 in each, drifting by 0.03 to 3.8 Hz/s, spread over the band. All were followed.

| Scans | Where | What held them back |
|---|---|---|
| GJ 447 (Ross 128), 2016 | 1411.9 to 1414.9 MHz, where nobody may transmit | `lookalikes` alone for 39. `off-source` rejected one: on its track the scans elsewhere have S/N 4.2, by chance |
| Voyager 1, 2020 | 8418.5 to 8421.4 MHz, used by spacecraft | `known-transmitters` explained all 40, and `lookalikes` was open |
| the same, with 1413 MHz written into the header (the reviewer's test) | as if nobody might transmit there | `lookalikes` alone |
| the same, with 2400 MHz | as if no table said who sends there | `known-transmitters` and `lookalikes` |

`lookalikes` could not run because these pieces are 3 MHz wide and it needs 100. For a few slow tones another signal also moved alike by accident. So **even where nobody may transmit, a perfect tone
gets to the top only in a wide band**, and now and then noise elsewhere rejects it.

## Which checks cannot be passed

In the last column: **(a)** public data that we do not fetch could answer it. **(b)** It can be answered in part, such as by how often the ordinary cause comes up. **(c)** Only a new observation can
tell. Then it is not a fault of the check. It is the reason why a person should look.

| Channel | Check | Can it pass? | Kind |
|---|---|---|---|
| Radio | known-transmitters | only at 1400–1427, 2690–2700, 10680–10700, 15350–15400, 23600–24000 and 31300–31500 MHz (`radio/bands.blood`) | (b), then (c) |
| Radio | lookalikes | only if the tone moves enough, 100 MHz of the band have data in every scan, and nothing else in it moves alike by accident | (b) |
| Heat | background galaxy | **never** | (b), rarely (a), then (c) |
| Heat | dust disk | **never** | (c) |
| Heat | published follow-up | **never** when this was measured: it was `Explained` or `NotRun`. Since 2026-12-30 it is a line of advice where nothing is known. It is still open where a paper or a note of ours leaves the star open, or where the list of them did not answer | no ordinary cause, but a task |
| Air | Star | **never**. The model with spots can explain a gas away but not clear it, because its spots glow like black bodies | (a) |
| Air | Detector offset, gas search | **never** when this was measured, though every fit already lets each detector shift. Since 2026-12-30 it says so, and passes | wording |
| Air | Binning, Cloud or haze, Another gas, band search | **never**. The gas search does run them | (b) |
| Air | the ways without life | **never**, for any gas (`air/planet.blood`). For 5 of 13 gases the program holds no rule at all | (b), then (c) |
| Rubin | eclipsing binary | only from 11 separate faint times in 315 days, or 12 in 1,200 | (b), then (c) |
| Rubin | supernova, nova or flare | only with 365 days of steady nights; those of results-3 cover up to 314 | time |
| Rubin | dust, for a star that is gone | **never**: a star without light has no colour | (c) |
| Roman | pulsating star or pair of stars | **never** (`roman/explain.blood`) | (b), more hours, then (c) |

All others can pass. In heat three more depend on whether a catalogue covers the star, and **a star may be too bright**: WISE saturates at magnitude 3.8 in W3. With half its light at 300 K a star has
to have W4 between about 2.2 and 3.8 to be neither saturated nor one of too many galaxies as bright, at the limit of 0.2 that the [ADR](../adr/0006-a-check-that-needs-a-new-observation.md#the-limit)
sets. That is 12% of 2,705 random stars within 300 pc, by a rough estimate (8% are too bright, the rest too faint). At a limit of 1 it would be 5.0 and 23%.

**Radio also rejects without looking.** From 2290 to 2300, 8400 to 8450 and 31,800 to 32,300 MHz every tone is `Explained`, because spacecraft may send there. That is right for Voyager 1, but a
tone from a star there would be thrown away. The table says "who may transmit, not who did", and `Explained` says more than that.

## No chance of noise

`Detection.status` gives `Unvetted` if `ln_p_local` is `None` (`evidence/evidence.blood`). Heat, Rubin and the gas search always give `None`. We set every check of the perfect heat star to
`Survived`, and it was still `Unvetted`.

| Channel | Why, in the code's own words | What could be given |
|---|---|---|
| Heat | "Nobody knows how often chance does this" | its own control: noise leaves 0.3 to 5.9 stars in a search after the checks. It could be counted for stars at least as bright as the one in question |
| Rubin | nights are not independent, and "with as many control stars as stars searched, one false alarm somewhere is never ruled out" | a control 100 times as large as the search: some 330,000 stars with their nights shuffled. Whether that is fair to a slow fade is open |
| Gas search | "A Bayes factor is not a false-alarm chance" | made-up spectra with the planet's own noise. With those some gas came up in 7 of 100 trials on TOI-270 d. Our models have free parameters, so 1 in B is no safe bound ([Vovk & Wang](https://arxiv.org/abs/1912.06116), appendix A.1) |

## How often the ordinary cause comes up

**Galaxies behind a star.** The program takes 15,000 galaxies per steradian, whatever their brightness. But bright ones are rare:

| | W4, magnitudes | Blind within | Galaxies of any colour as bright, by chance, among 4,930,568 stars |
|---|---:|---:|---:|
| The 5 stars on which only checks of kind (b) and (c) are open | 7.28 to 8.57 | 1.7 to 3.9″ | 35 to 729 |
| All 15 open stars | 6.81 to 9.20 | 1.5 to 4.0″ | 14 to 1,129 |
| The perfect star (SIMULATED) | 2.51 | 1.4″ | **0.03** |

The first two rows are from the counts at 24 µm of [Papovich et al. 2004](https://arxiv.org/abs/astro-ph/0406035) (Table 2), with 8.284 Jy for magnitude 0 in W4
([Wright et al. 2010](https://arxiv.org/abs/1008.0031)). For the star of 7.28 AllWISE itself gives 30 and 33, in two samples of the sky. The 0.03 is from
IRAS: 465 galaxies send 0.82 Jy or more at 25 µm more than 5° from the Milky Way's plane ([Sanders et al. 2003](https://arxiv.org/abs/astro-ph/0306263), chosen at 60 µm, so perhaps a few too low).

**Colour makes the count smaller, and harder to read.** That star is unusually red. In the 52% of the sky with little dust 16 to 18 galaxies are as bright, and only 0.5 to 0.7 as bright and as red (to 0.5 magnitudes). But
about 2 galaxies there have a count as low as that, because each is unusual in its own way. The [ADR](../adr/0006-a-check-that-needs-a-new-observation.md#what-as-strong-as-this-one-means) says what follows.

**Dust.** [Theissen & West 2017](https://arxiv.org/abs/1702.08465) list 584 small stars with extreme infrared light, for which they suggest dust from colliding planets. 14 of them send
out more than 16% of their light again (column `Lir` of [their table 4](https://vizier.cds.unistra.fr/viz-bin/VizieR-3?-source=J/AJ/153/165/table4)), the strongest 46%, and five of the 14 are within 300 pc. Some may be
blends. How many that makes in our search depends on what one divides by:

| Out of | Above 16%, in 4,930,568 stars | Above 50%: they saw none, which allows up to |
|---|---:|---:|
| 20,502 stars that WISE saw at 12 µm. Too high a share, because dust makes a star easier to see there | 3,400 | 720 |
| 390,006 stars with J up to 17, as the authors count | 180 | 38 |
| all such stars there should be, by their model of the Galaxy (0.02% with any extreme excess) | 24 | 5 |

Our own search allows 130 above 50%: "fewer than 1 star in 38000" has a swarm at 200 K that takes half the light. So no count rules out dust, not even for the perfect star.

**Radio tones: one number could answer three checks.** How often does an ordinary tone get as far as this one, in a band as quiet? It does not matter then who sent it.

- **Our own control is too small.** With target and elsewhere swapped 10, 22, 1, 26 and 6 tones pass in our five searches. It also misses satellites, whose tones depend on where the telescope points,
  and [note 12](12-what-others-found-in-the-same-scans.md) found that most tones heard only on the star are theirs.
- **The searches of other stars are many.** Price et al. ([Tables 4 to 6](https://arxiv.org/abs/1906.07750)) made 1,013 at 1.1 to 1.9 GHz and 1,076 at 1.8 to 2.8 GHz. They count
  15,998 and 5,102 tones heard only on the target, satellites included. Every hit in both bands is [public](https://zenodo.org/records/7600403) (2.67 GB, CC BY 4.0).
- **What we do not know** is how many of these lie in quiet bands. Their S/N and ours differ ([ADR 0004](../adr/0004-radio-noise-is-local.md)), so the count needs care.

**Roman: many pairs are expected.** 74 of the 438 dips are at pairs of stars that OGLE lists. At least 3 of these dim as deeply as each open dip, and at least 2 as deeply and as long.

**Air.** Nobody has a rate for gases made without life. A rule may do: known processes "cannot easily generate atmospheres rich in CH4 and CO2 with limited CO"
([Thompson et al. 2022](https://arxiv.org/abs/2204.04257)), on a rocky planet of an old star. The program could test for CO.

## Public data that we do not fetch

- **[Euclid DR1](https://irsa.ipac.caltech.edu/data/Euclid/docs/overview_dr1.html)**, public since 2026-11-12, has far sharper pictures of 2 of our 15 open stars. They can show a galaxy that ground pictures
  hide. They are not at the wavelengths where these stars are too bright, so they can hardly clear one ([issue 152](https://github.com/0xRowdy/the-search/issues/152)).
  Since then we looked, and both stay open. Beside one of them there is now a possible galaxy ([note 28](28-euclid-beside-two-heat-stars.md)).
- **[SatNOGS DB](https://db.satnogs.org/about/)** (CC BY-SA 4.0) lists transmitters by satellite. It could explain more tones, and never clears one.
- **[SPHINX](https://zenodo.org/records/7416042)** (CC BY 4.0, 235 MB) has spectra of cool stars with real lines in place of black bodies. With them the check on spots could pass.

## What the first version had wrong

- **The perfect heat star was no way out.** We wrote that 50% is more than any known star, with 16% as the record. The program itself uses a table with 14 stars above that, up to 46%. "Stronger than any
  known" is also no number, so the ADR no longer lets it pass.
- **"One of W4 1.6 would pass"** at a limit of 0.01. It is too bright for WISE in W3, at 3.25.
- **"No number of dips passes both" Rubin's search and its eclipse check.** We had tried dips of one length only.
- **"None of 538 tones" passed `lookalikes`.** 326 of them move too little to be asked. It is none of 212.
- **"We did not notice."** [The results](../results.md) said it before this note did.
- **The limit was per search.** Then the same star is held back in a search to 300 pc and let go in one to 200 pc.

## What was not checked

- **No tone was put into a real band of 100 MHz or more.** That takes several GB. So we do not know how often `lookalikes` would pass a perfect tone there.
- **The perfect gases skip the fits.** We gave the checks the best answers a fit could give. Whether real data can give them was not asked.
- **The perfect signals are our choice**, or the reviewer's. Another shape or strength may fare differently.
- **JWST's archive did not answer**, so we do not know whether it has pictures of the 15 stars.

**How far the papers were read.** All links were opened on 2026-12-28. Read in part: Price 2020 (Tables 4 to 6), Papovich 2004 (Section 3, Table 2), Vovk & Wang (Section 2, appendix A.1), Theissen & West 2017
(Sections 3, 4 and 6), Wright 2010 (the zero points). Of the others only the abstract, and of Sanders 2003 the table.

## How to repeat this

- **The counts:** [`tools/check/ordinary_cases.py`](../../tools/check/ordinary_cases.py) with the 25 JSON files of results-3 in a folder. It also prints how every check ended. With `fetch` and
  `galaxies` it counts AllWISE's galaxies by brightness and by colour, in 24 fields of the sky, and with `bright` the stars that are bright enough for a perfect swarm.
- **The perfect signals:** `blood test --release -k perfect`, in `perfect_tests.blood` of each channel ([#153](https://github.com/0xRowdy/the-search/pull/153)).
- **The real scans:** [`tools/check/perfect_tones.py`](../../tools/check/perfect_tones.py), with the piece of GJ 447 that `tools/check/gj447_cut.py OUT 172 172` fetches (310 MB) and the six files of
  Voyager 1 that `cli/verify.blood` names (302 MB).
