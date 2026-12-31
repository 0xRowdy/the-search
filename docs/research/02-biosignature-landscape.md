# 02: Biosignatures in exoplanet atmospheres with JWST

Checked 2026-12-26 against papers, source repositories and archives. Every URL marked "200" or
"206" answered a small request that day. **UNVERIFIED** means we looked and could not confirm.
**Computed by us** means a throwaway Python script (numpy and scipy) made for this document, not
the project's code. Those numbers are independent of the Blood implementation, so they can be
test vectors for it.

## What this means for our design

**The state of the field.** No exoplanet atmosphere has an accepted biosignature. The best-known
claim, DMS on K2-18 b, did not survive re-analysis. No rocky planet has a confirmed atmosphere from
transmission spectra. What this channel can do well is measure molecular bands, say how sensitive it
was, and show which claims depend on analysis choices.

1. **Build it in two stages.** Stage A needs no opacities: a flat-line chi-squared test plus band
   contrasts on published spectra. It already separates WASP-39 b (CO2 band +1129 ± 55 ppm) from
   nulls (section 4.4). Stage B adds the forward model and nested sampling.
2. **Known answers, in order of trust:**
   - *Must find:* CO2 at 4.3 µm in WASP-39 b, NIRSpec PRISM
     ([26 sigma in the discovery paper](https://arxiv.org/abs/2208.11692)). SO2 at 4.05 µm is the
     harder second target.
   - *Must not find:* any molecule in L 98-59 c, which is flat in all four published versions.
   - *Must refuse:* DMS in K2-18 b. The right answer is "CH4 yes, DMS not identified".
   - Do not use raw TRAPPIST-1 spectra as flat nulls. TRAPPIST-1 b and c fail a flat-line test
     (p about 1e-5 and 1e-6). Published analyses blame the star, not the planet.
3. **Statistics to use:** ln B, `p(null) = 1/(1+B)`, flat-line chi-squared with its p-value, and
   false-alarm and completeness rates measured by injection.
4. **Statistics to avoid:** converting a Bayes factor to "sigma". The
   [usual formula gives an upper limit](https://arxiv.org/abs/2506.05392), and
   [Thorngren et al.](https://arxiv.org/abs/2510.00169) call the conversion invalid. ln B = 3 is
   often printed as "3 sigma", but at even prior odds it leaves a 5% chance the null is right.
5. **A detection must be unique, not just preferred.** Test each gas against a wide library, count
   the library as Trials, and report every gas that fits as well.
6. **Run every detection through at least three reductions**, with free offsets between detectors
   and more than one binning. If the answer changes, the check is `Explained`, not `Survived`.
7. **Opacities: use R = 1000 k-tables, not R ~ 1000 cross-sections.** Cross-sections averaged
   to R = 1000 are wrong by up to 2,575 ppm in the CO2 band of a WASP-39 b-like planet (section 5.1). The ExoMolOP k-tables on Zenodo are CC-BY-4.0.
8. **Expect `Unvetted`, rarely `FollowUp`.** The checks that rule out non-living sources (surface
   fluxes, stellar UV, surface pressure) cannot run on today's data. They must be `NotRun`. That is
   the honest result, not a gap to hide.
9. **Do not compute a probability of life.** That agrees with ADR 0003. Encode the
   [five standards-of-evidence questions](https://arxiv.org/abs/2210.14293) and the
   [falsification fields](https://arxiv.org/abs/2612.31440) as checks instead.
10. **Accept a model floor of 20 to 40 ppm.** That is how far
    [three established codes disagree](https://arxiv.org/abs/2002.01063) on the same input.

---

## 1. Existing retrieval and forward-model codes

Dates and licences come from the GitHub, GitLab and PyPI APIs on 2026-12-26.

| Code | Language | Licence | Last activity | What it does, and its speed as its authors state it |
|---|---|---|---|---|
| [petitRADTRANS](https://gitlab.com/mauricemolli/petitRADTRANS) | Python, Fortran | MIT | 2026-12-22, v3.4.0 | Transmission and emission. k-tables at R = 1000 or line-by-line at R = 1e6. Spectra ["within a few seconds"](https://arxiv.org/abs/1904.11504) |
| [TauREx 3](https://github.com/taurex-space/taurex3) | Python | BSD-3 | 2026-12-20, v3.4.0 | Modular retrieval framework. [10 times faster forward model, 6 times shorter retrievals](https://arxiv.org/abs/1912.07759) than its predecessor |
| [POSEIDON](https://github.com/MartianColonist/POSEIDON) | Python | BSD-3 | 2026-12-07 | 1-D, 2-D and 3-D retrievals with PyMultiNest. [1-D forward model 70 ms](https://arxiv.org/abs/2410.18181) |
| [PLATON](https://github.com/ideasrule/platon) | Python | GPL-3.0 | 2026-11-23, v7.0 | Fast equilibrium and free retrievals. [Forward model well under 1 s](https://arxiv.org/abs/1811.11761). [v6](https://arxiv.org/abs/2410.22398) adds GPU, centred-log-ratio priors and PSIS-LOO |
| [CHIMERA](https://github.com/mrline/CHIMERA) | Python | none declared | 2020-07-13 | Correlated-k retrievals. Dormant |
| [PICASO](https://github.com/natashabatalha/picaso) | Python | GPL-3.0 | 2026-12-15, v4.1 | [Transmission, emission, reflected light and climate](https://arxiv.org/abs/2208.07836) |
| [NEMESIS](https://github.com/nemesiscode/radtrancode) | Fortran | none detected | 2026-12-11 | Correlated-k, from solar-system work |
| [archNEMESIS](https://github.com/juanaldayparejo/archnemesis-dist) | Python | GPL-3.0 | 2026-12-21, v1.2.0 | [Python re-implementation of NEMESIS](https://arxiv.org/abs/2501.16452) |
| [NEMESISPY](https://github.com/Jingxuan97/nemesispy) | Python | BSD-3 | 2026-01-14, v1.0.2 | Smaller NEMESIS port |
| [BeAR](https://github.com/NewStrangeWorlds/BeAR), formerly HELIOS-r2 | C++, CUDA | GPL-3.0 | 2026-11-27 | GPU nested sampling. [About 26.5 ms per model](https://arxiv.org/abs/1910.01070) |
| [ExoJAX](https://github.com/HajimeKawahara/exojax) | Python, JAX | MIT | 2026-12-25 | [Differentiable, computes opacities from line lists](https://arxiv.org/abs/2410.06900) |
| [Pyrat Bay 2.0](https://github.com/pcubillos/pyratbay) | Python | GPL-2.0 | 2026-11-30 | [New paper in 2026](https://arxiv.org/abs/2608.07128). MultiNest, stellar contamination, vertically varying abundances |
| [Exo Skryer](https://github.com/ELeeAstro/Exo_Skryer) | Python, JAX | AGPL-3.0 | 2026-12-14 | [New in 2026](https://arxiv.org/abs/2602.19687). Its example retrievals take 9 hours to 2.3 days |
| [Aurora](https://arxiv.org/abs/2103.08600) | not stated here | no public repository found (UNVERIFIED) | n/a | Retrieval for both hydrogen-rich and hydrogen-poor atmospheres |
| SCARLET | not stated here | no public repository found (UNVERIFIED) | n/a | Used in the [Luque](https://arxiv.org/abs/2505.13407), [Hu](https://arxiv.org/abs/2507.12622) and [Benneke](https://arxiv.org/abs/2403.03325) papers |

For cross-checks, prefer petitRADTRANS, ExoJAX (MIT), TauREx and POSEIDON (BSD-3). We can run a GPL
code as an external program and compare numbers. We must not port its source without taking on its
licence.

### 1.1 Where the codes disagree

- [Barstow et al. 2020](https://arxiv.org/abs/2002.01063) compared TauREx, NEMESIS and CHIMERA. The
  spectra agree to 20 to 40 ppm. With 30 ppm error bars, even that small difference can shift
  retrieved values by several sigma. The larger exceptions include the CH4 band near 3.3 µm.
- [Barstow et al. 2022](https://arxiv.org/abs/2203.00482) compared five codes for Ariel. One was
  discrepant only because it *sampled* the same line lists differently.
- [Niraula et al. 2022](https://arxiv.org/abs/2209.07464) found opacity-model choices limit
  abundances to 0.5 to 1.0 dex and can cause biases above 5 sigma while the fit still looks good.
- [Niraula et al. 2025](https://arxiv.org/abs/2506.12144) retrieved Titan. Hydrocarbon "detections" from the 3.3 µm
  band were not reliable, and model choice moved CH4 by about 0.5 dex.

### 1.2 Bayesian-evidence pitfalls

- **Evidence is relative.** ln B says which of two models is better, not that either is right.
  [Welbanks et al.](https://arxiv.org/abs/2504.21788) make this point with K2-18 b.
- **Sigma inversion.** The formula in common use is `B <= -1/(e p ln p)`. Solving it for p gives the
  *largest* sigma compatible with B ([Kipping & Benneke](https://arxiv.org/abs/2506.05392)).

| ln B | B | `1/(1+B)` | Largest sigma from the inversion |
|---|---|---|---|
| 1.0 | 2.7 | 0.269 | 2.0 |
| 2.5 | 12.2 | 0.076 | 2.8 |
| 3.0 | 20.1 | 0.047 | 3.0 |
| 5.0 | 148 | 0.0067 | 3.6 |

  The table is computed by us. It assumes equal prior odds, which is generous to any exotic gas.
- **Published cases, recomputed by [Thorngren et al.](https://arxiv.org/abs/2510.00169):** SO2 on
  WASP-39 b at "3.67 sigma" has p(null) = 0.0044. DMS/DMDS on K2-18 b at "3 sigma" has 0.042.
- **Sampler noise.** Repeat nested-sampling runs [disagree by 0.61 in ln Z](https://arxiv.org/abs/2611.38159)
  and take 2.5 to 11 hours per spectrum. Treat |ln B| below about 1 as nothing.
- **Many tries.** Testing hundreds of gases one at a time will turn up some with ln B above 2. See
  section 2.1.

---

## 2. The state of the claims, December 2026

| Planet | What is secure | What is not |
|---|---|---|
| WASP-39 b | CO2, H2O, SO2, Na, K. Hot gas giant, so no bearing on life | Exact abundances |
| K2-18 b | CH4. CO2 is likely | DMS, DMDS, a liquid ocean |
| TOI-270 d | CH4 and CO2 | Mean molecular weight, CS2, C2H6, DMS |
| GJ 1214 b | Thick aerosols | CO2 and CH4 need confirmation |
| L 98-59 b, d | Nothing confirmed | SO2 on b, H2S or SO2 on d |
| L 98-59 c | Featureless | n/a |
| LHS 1140 b | Not hydrogen-rich | Any atmosphere |
| TRAPPIST-1 b, c | No thick atmosphere | A thin one on c |
| TRAPPIST-1 d, e, f | Not hydrogen-dominated | Any atmosphere |

3I/ATLAS is a comet, not a transiting planet, so it does not belong in this channel.

### 2.1 K2-18 b

**The claims.**
- [Madhusudhan et al. 2023](https://arxiv.org/abs/2309.05566), NIRISS and NIRSpec: CH4 at 5 sigma,
  CO2 at 3 sigma. DMS was 2.4 sigma with no detector offsets and below 1 sigma with them.
- [Madhusudhan et al. 2025](https://arxiv.org/abs/2504.12267), MIRI: DMS and/or DMDS at "3 sigma",
  ln B = 2.85 to 4.22.
- [Pica-Ciamarra et al.](https://arxiv.org/abs/2505.10539) searched 661 molecules and found DMS the
  only one consistently at ln B of 2 or more. The near-infrared part depends on offsets.

**The re-analyses.**

| Paper | Result |
|---|---|
| [Schmidt et al.](https://arxiv.org/abs/2501.18477) | 60 data treatments and over 250 retrievals. CH4 about 4 sigma. No significant CO2 or DMS |
| [Welbanks et al.](https://arxiv.org/abs/2504.21788) | Reproduces the 3 sigma, then shows propyne alone does as well and a flat line fits the MIRI data |
| [Taylor](https://arxiv.org/abs/2504.15916) | In 5 of 6 tests a flat line fits the MIRI data better than bumps do (reduced chi-squared 1.06). In the sixth, two bumps where DMS and DMDS absorb, ln B is 1.21 |
| [Luque et al.](https://arxiv.org/abs/2505.13407) | Joint 0.6 to 12 µm fit. All three reductions prefer much CH4. ln B for DMS/DMDS at most 2.3 to 2.8. Ethane fits equally well. About 25 more MIRI transits needed for 3 sigma |
| [Stevenson et al.](https://arxiv.org/abs/2508.05961) | MIRI result depends on binning. 87.5% of retrievals with their preferred binning do not favour DMS |
| [Hu et al.](https://arxiv.org/abs/2507.12622) | Four new NIRSpec transits. CH4 and CO2 robust in three codes. Bayes factor for DMS 0.9 to 2.0 |
| [Jaziri et al.](https://arxiv.org/abs/2509.13932) | Hazes match the MIRI feature near 7 µm |
| [Fernández-Rodríguez et al.](https://arxiv.org/abs/2510.18098) | 12 versions of the spectrum. CH4 always above 4 sigma. DMS vanishes in most complete models |
| [Lavvas et al.](https://arxiv.org/abs/2603.26474) | A metal-rich hazy hydrogen atmosphere explains the data with no extra gas |
| [Tsai et al.](https://arxiv.org/abs/2603.19803) | New laboratory DMS and DMDS opacities. DMS not needed |
| [Binet et al.](https://arxiv.org/abs/2609.05264) | Over 150 species. 10 reach ln B of 2 in both original reductions, led by chloroethane, not DMS |

**Consensus.** CH4 is secure. CO2 is likely, and robust with the Hu data. DMS and DMDS are not
detected. Whether there is an ocean is unresolved. [Haqq-Misra](https://arxiv.org/abs/2612.31440)
(18 December 2026) classes the DMS claim as open and testable, neither refuted nor supported.

**Why the DMS claim failed**, as failure modes our checks should reproduce:

| Failure | Evidence |
|---|---|
| Model set too small | DMS won because few rivals were tried. Propyne, ethane, 2-butene and ethyl mercaptan do as well or better |
| Evidence turned into sigma | ln B near 3 was printed as "3 sigma" |
| No absolute fit test | A flat line gives reduced chi-squared 1.06 (p = 0.38) and 1.16 (p = 0.26). We reproduced both |
| Reduction dependence | The bin at 5.125 µm is 2858, 3006 or 3242 ppm in [three reductions](https://zenodo.org/records/15685551) of the same data |
| Detector offsets | DMS fell from 2.4 to below 1 sigma once offsets were free |
| No non-living source ruled out | [Hu et al.](https://arxiv.org/abs/2507.12622) make DMS photochemically in hydrogen-rich air. It is also in [a comet](https://arxiv.org/abs/2410.08724) and in [interstellar gas](https://iopscience.iop.org/article/10.3847/2041-8213/adafa7) |

One warning on the flat-line test: it depends on the reduction too. The three Luque MIRI spectra are
*not* flat (reduced chi-squared 2.8 to 2.9, p below 1e-5, computed by us). Dropping the first bin
still leaves p at or below 0.0013. Stevenson et al. report correlated noise in these data, which this test ignores.

### 2.2 TRAPPIST-1

- **b and c.** [Phase curves](https://arxiv.org/abs/2509.02128) disfavour atmospheres of 1 bar or
  more on both. b looks airless. c may keep a thin one. For b alone, a
  [CO2 atmosphere with hazes](https://arxiv.org/abs/2412.11627) also fits its two-band emission.
- **c, a good template for our null test.** [Rathcke et al.](https://arxiv.org/abs/2609.37722) fit a
  template amplitude plus a noise model per epoch, calibrated on 17 transits of airless b. They
  report a 95% limit of 90 ppm on CO2, and a persistent false H2O signal of 55 ± 34 ppm.
- **d.** [Star-induced slopes of 500 to 1000 ppm](https://arxiv.org/abs/2508.08416). Flat within 100
  to 150 ppm once corrected.
- **e.** Four transits ([data](https://arxiv.org/abs/2509.05414),
  [interpretation](https://arxiv.org/abs/2509.05407)). Hydrogen-dominated air is ruled out above
  3 sigma. Bare rock and nitrogen with traces of CO2 or CH4 both fit. A
  [15-transit programme](https://arxiv.org/abs/2512.07695) pairs e with b to remove the star. We
  found no final result from it.
- **f.** [Five NIRISS visits](https://arxiv.org/abs/2608.17207) exclude more than 20 mbar of
  hydrogen. **h:** [a flat spectrum is favoured](https://arxiv.org/abs/2612.29605).

### 2.3 Other planets

- **LHS 1140 b.** [NIRISS](https://arxiv.org/abs/2406.15136) shows unocculted faculae at 5.8 sigma
  and a 2.3 sigma hint of nitrogen. [NIRSpec](https://arxiv.org/abs/2403.13265) shows no CH4 or CO2.
  A ground-based helium claim was not confirmed by
  [three](https://arxiv.org/abs/2608.13470) [separate](https://arxiv.org/abs/2608.13473)
  [analyses](https://arxiv.org/abs/2608.19120) of JWST data.
- **TOI-270 d.** [Benneke et al.](https://arxiv.org/abs/2403.03325): CH4 9.4 sigma, CO2 4.8 sigma.
  [Holmberg & Madhusudhan](https://arxiv.org/abs/2403.03244): 3.8 to 4.9 and 2.9 to 3.9, by
  analysis. [Felix et al.](https://arxiv.org/abs/2504.13039) could not tell CS2 from CH3Cl or CH3F.
  [Constantinou et al.](https://arxiv.org/abs/2511.13830) see C2H6 and/or DMS at only 2.1 to 2.5
  sigma. [MIRI](https://arxiv.org/abs/2607.00950) shows absorption that none of 203 species pins down.
- **L 98-59.** On [b](https://arxiv.org/abs/2501.18680), SO2 is "3.6 sigma" by evidence, yet an
  airless model fits adequately. [c](https://arxiv.org/abs/2409.07552) is featureless. For d, the
  JWST case is [one transit](https://arxiv.org/abs/2408.15707) with
  [2.6 to 5.6 sigma depending on reduction](https://arxiv.org/abs/2408.15855). A
  [ground-based study](https://arxiv.org/abs/2603.02209) reports H2S at up to 3.9 sigma.
- **GJ 1214 b.** [CO2 and CH4 are preferred at 3.3 and 3.6 sigma](https://arxiv.org/abs/2410.10183)
  over a flat line. [Ground-based data](https://arxiv.org/abs/2604.15292) hint at CO2.
- **WASP-39 b, our known answer.** [CO2 at 26 sigma](https://arxiv.org/abs/2208.11692).
  [SO2 at 2.7 sigma (PRISM) and 4.5 sigma (G395H)](https://arxiv.org/abs/2211.10490), made by
  starlight-driven chemistry. The [benchmark paper](https://arxiv.org/abs/2407.13893) finds PRISM
  offset from other modes by -124 ± 6 ppm (NIRISS), 132 ± 13 (NIRCam) and 17 ± 11 (G395H).

---

## 3. Evidence frameworks

### 3.1 The CoLD scale

[Green et al. 2021](https://doi.org/10.1038/s41586-021-03804-9), wording from Table 1 of
[Arthur et al.](https://arxiv.org/abs/2504.18431):

| Level | Requirement | Can our software judge it? |
|---|---|---|
| 1 | Detection of a signal known to result from biological activity | Partly: gas identified, uniqueness tested |
| 2 | Contamination ruled out | Partly: star, detector, reduction |
| 3 | Demonstration or prediction of biological production in the environment of detection | No |
| 4 | All known non-biological sources shown to be implausible in that environment | No. List each one as `NotRun` |
| 5 | Additional independent signal from biology | No |
| 6 | Future observations that rule out later alternatives | No |
| 7 | Independent follow-up of predicted biological behaviour | No |

**Do not print a CoLD level as a result.** Print which requirements have evidence and which do not.
A number invites the overclaiming our first rule forbids.

### 3.2 Standards of evidence

[Meadows et al. 2022](https://arxiv.org/abs/2210.14293) ask five questions. Haqq-Misra keeps the
first two and [rewrites the rest](https://arxiv.org/abs/2612.31440) so they can fail:

| | Original | Revised | Our field |
|---|---|---|---|
| Q1 | Authentic signal? | unchanged | checks on noise, reduction, star |
| Q2 | Adequately identified? | unchanged | uniqueness against the gas library |
| Q3 | Abiotic sources? | Which abiotic sources have been proposed, and has each been tested and excluded? | one `Check` per source |
| Q4 | Is life likely to do this here? | What observation would make you withdraw the claim, and can it be done? | required text, never empty |
| Q5 | Independent lines of evidence? | Has the life hypothesis made a prediction that could have failed, and did it hold? | required text, usually "none yet" |

Haqq-Misra applied these to 11 past claims. None had ruled out every non-living source. Every
refuted claim failed at Q1 or Q2, which are the two our software can test.

### 3.3 Bayesian frameworks

[Catling et al. 2018](https://arxiv.org/abs/1705.06381) define
`P(life|D,C) = P(D|C,life) P(life|C) / P(D|C)`, with levels from "very likely" (90 to 100%) to "very
unlikely" (0 to 10%). The prior `P(life|C)` is unknown and the likelihoods need full planet models,
so do not encode this. Later work moves towards something testable:
[Wogan et al.](https://arxiv.org/abs/2604.21848) infer surface gas fluxes rather than abundances,
and [Constantinou et al.](https://arxiv.org/abs/2505.01512) use a system's uninhabitable planets as
the non-living baseline.

### 3.4 Which false-positive rules can be code

| Gas | Rule | Source | Applies to |
|---|---|---|---|
| CH4 + CO2 | CH4 above 1e-3 is "potentially biogenic", above 1e-2 "likely biogenic", if CO is not abundant | [Krissansen-Totton 2018](https://arxiv.org/abs/1801.08211) | Rocky, habitable-zone planets without much hydrogen |
| CH4 + CO2 | Supporting: rocky density, heavy atmosphere, old star. CO/CH4 near 0.1 supports biology; abiotic sources give about 100 times more | [Thompson 2022](https://arxiv.org/abs/2204.04257) | Same |
| O2 or O3 | Explained if CO is present and CH4 absent, which points to CO2 photolysis | [Meadows 2018](https://arxiv.org/abs/1705.07560) | Mainly M dwarfs |
| O2 or O3 | Explained if O2-O2 bands at 1.06 and 1.27 µm show a massive O2 atmosphere, which points to a lost ocean | same | M dwarfs, mostly M4 and later |
| O2 or O3 | Explained if water is absent, or background gas such as N2 is scarce | same | Any star |
| O3 alone | Up to 10% of Earth's column can form with no O2 build-up | same | M dwarfs |
| CH4 + O3 | Not sufficient near ultracool stars. It can arise without life | [Sneed 2026](https://arxiv.org/abs/2606.05451) | TRAPPIST-1-like stars |
| N2O | 30 ppm needs 10 Tmol/yr on TRAPPIST-1 e. False positives: chemodenitrification, stellar activity | [Schwieterman 2022](https://arxiv.org/abs/2210.01669) | Rocky planets |
| PH3 | Needs 1e10 to 1e14 molecules/cm²/s. No known non-living source reaches that on rocky planets | [Sousa-Silva 2020](https://arxiv.org/abs/1910.05224) | Not hydrogen-rich planets |
| DMS | Never sufficient by itself. Explained in a hydrogen-rich planet near 284 K, where a model of K2-18 b makes it without life | [Hu 2025](https://arxiv.org/abs/2507.12622), section 2.1 | 213 to 355 K |
| CO2 | Explained in a hydrogen-rich planet near 1100 K, where heat alone makes it | [JWST ERS 2022](https://arxiv.org/abs/2208.11692) | 825 to 1375 K |
| H2O | Explained in the same kind of planet: the same models have water, CO and H2S beside CO2 | same | 825 to 1375 K |
| SO2 | Explained in the same kind of planet, where starlight makes it from H2S | [Tsai 2022](https://arxiv.org/abs/2211.10490) | 825 to 1375 K |
| CH4 | Explained in a hydrogen-rich planet cooler than 700 K, where heat alone makes it | [Fortney 2020](https://arxiv.org/abs/2010.00146) | up to 700 K |

**What `Explained` takes.** Something measured on this very planet: a published spectrum that shows its air is mostly
hydrogen, a temperature in the range above, and a bump no higher than 5 scale heights of hydrogen. Without all three the
check is `NotRun` with the reason. The papers for CO2, H2O and SO2 model WASP-39 b only, and the one for DMS K2-18 b only, so a quarter either way
of their temperatures is our own choice, and so is the limit of 5 scale heights. For PH3, N2O and O3 the check is always
`NotRun`: the rules above need gas flows from the ground, flares or other gases that these spectra do not give. A gas without
a rule gets a `NotRun` that says so.

**First rule to run:** if the planet is hydrogen-rich (K2-18 b, TOI-270 d), none of the CH4, PH3 or
N2O rules apply. Return `NotRun` with that reason. No rocky planet has a confirmed gas
detection today, so these rules have nothing real to act on yet. Test them on published model atmospheres.

---

## 4. Machine-readable spectra

### 4.1 NASA Exoplanet Archive

- **Listing, no login (200).** TAP table `spectra`: 1,898 rows, 413 from JWST.
  `https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name,instrument,bibcode,spec_path+from+spectra+where+facility+like+'%25Webb%25'&format=csv`
- **The listing has no spectra, and the files have no stable URL.** To fetch one:
  1. GET `https://exoplanetarchive.ipac.caltech.edu/cgi-bin/atmospheres/nph-firefly?atmospheres`
  2. Take the first match of `/workspace/TMP_[A-Za-z0-9_]+`
  3. GET `https://exoplanetarchive.ipac.caltech.edu<workspace>/atmospheres/tab1/data/<spec_path>`
- **Consequence:** `fetch_pinned` cannot use these URLs, because they change per session. Fetch
  live, then check the SHA-256 below. Prefer the Zenodo copies where one exists.
- **Format:** IPAC table. Wavelength and bin width in µm, `PL_TRANDEP` **in percent** (multiply by
  1e4 for ppm). `null` means missing. The author column contains spaces, so splitting on whitespace
  is only safe for the leading numeric columns.
- **Licence:** no explicit licence found (UNVERIFIED). The archive asks for an acknowledgement and a
  citation of the original paper.

| Spectrum | `spec_path` | Points | Bytes | SHA-256 |
|---|---|---|---|---|
| WASP-39 b PRISM, Carter | `40/24/96/78/WASP_39_b_3.11466_5502_6.tbl` | 147 | 84,119 | `3359e371ec0364d381be808534ab2b9e1ca92e793f35d02b8daf20266afb65e3` |
| WASP-39 b PRISM, Rustamkulov | `48/21/79/45/WASP_39_b_3.11466_5087_1.tbl` | 207 | 130,857 | `135d6f22f6cf04f6d5a757d8570fbb50a0b2a0ef9f1f347dbaabef6a18e863e7` |
| WASP-39 b G395H, Alderson | `90/40/28/43/WASP_39_b_3.11466_5077_1.tbl` | 344 | 191,631 | `673864e0da003115352d832c686a6b50abb975f21b6b6368fee61f771ce2a7a8` |
| WASP-39 b MIRI, Powell | `39/42/53/41/WASP_39_b_3.11466_5352_1.tbl` | 28 | 17,768 | `51285c7a53b75ae15125f14f9ca6f4937f64a3358986c8f768bc3d627a1e38b6` |
| K2-18 b NIRSpec, M23 | `53/95/71/99/K2_18_b_3.11793_5255_1.tbl` | 3,401 | 1,886,598 | `38f3d22ca12bf7a41206929ab1aa5d909918df80ceaff17eb5d668687b207a84` |
| K2-18 b NIRISS, M23 | `42/18/18/80/K2_18_b_3.11793_5255_2.tbl` | 1,010 | 562,003 | `70123cee16e036be77f98f49fd72d3fec724778b58fd3ea6e98daffbe73a8a35` |
| K2-18 b MIRI, M25 JExoRES | `82/49/11/80/K2_18_b_3.11793_5638_1.tbl` | 29 | 18,665 | `da76c097c48c60201ee02bf312020f0f1a26872301000767aac726183ee06245` |
| K2-18 b MIRI, M25 JexoPipe | `22/00/77/70/K2_18_b_3.11793_5638_2.tbl` | 29 | 18,666 | `d969a1cca8bf3f8314c9bc1b8dde7cb2bb44e2fe2e3a6e34b3bd5c9bbc9a3c61` |
| TOI-270 d NIRSpec, Holmberg | `00/08/96/61/TOI_270_d_3.12406_5949_1.tbl` | 34 | 21,723 | `d66803a137ecfef23032dc0169ddf6447f51e4ee2b6ddd0e99ec9b894a3c1d4b` |
| TOI-270 d NIRSpec, Felix | `66/97/58/60/TOI_270_d_3.12406_5800_2.tbl` | 3,474 | 1,916,655 | `7b49330932dd9977982e07465a62097a8e9d713597ddc8f09bbdc4fd14bcfba4` |
| TOI-270 d NIRISS, Felix | `86/01/55/03/TOI_270_d_3.12406_5800_1.tbl` | 2,037 | 1,124,857 | `6ff51f2c077e3d93c956c393ecb3e338f009c586e40ee0d3b8f2816671370097` |
| LHS 1140 b NIRISS | `99/51/35/59/LHS_1140_b_3.12019_5422_1.tbl` | 142 | 80,692 | `0bde36991a27cc1c9f094d6c75008ce2c6f19d4968620fdfb312dfb61c7282d5` |
| LHS 1140 b G235H | `02/33/10/72/LHS_1140_b_3.12019_5435_1.tbl` | 39 | 23,934 | `72fb0cb1b13da9296802486c69a1b1bbe00b0d52aa95b0018cc876da3b3fefea` |
| LHS 1140 b G395H | `59/93/04/78/LHS_1140_b_3.12019_5435_2.tbl` | 37 | 22,832 | `68bfa2a1737c2b99e9b6eac99719bb87b39d2cf50a4917993f1c3345c39df9dd` |
| L 98-59 c, version 1 | `41/06/60/13/L_98_59_c_3.12373_5503_1.tbl` | 106 | 61,541 | `fca4b5bbd8c5d58940343387c8d44dcfe2c550d05a4b90a00c2563433e692f4d` |
| L 98-59 c, version 2 | `93/29/31/64/L_98_59_c_3.12373_5503_2.tbl` | 106 | 61,541 | `b766ad8023354e85cc14a60819f96445040177be996e0f5e66bd9420096b3789` |
| L 98-59 c, version 3 | `94/98/01/69/L_98_59_c_3.12373_5503_3.tbl` | 109 | 63,216 | `16d17cc6a3fbaf98c501dbeb3ca3134b847ce3d8b206ca1b843acb8e3e97739e` |
| L 98-59 c, version 4 | `07/34/84/68/L_98_59_c_3.12373_5503_4.tbl` | 109 | 63,216 | `eebb2ea4d5e5dc4746fd9dab9c9c66a7d2f77703c332b8a393016b7c995a87a2` |
| TRAPPIST-1 b PRISM | `58/69/28/21/TRAPPIST_1_b_3.11876_5704_1.tbl` | 362 | 202,305 | `47e4cba3c67a767448083f58bf42e1a7c2f53b602413f7586ad58ba7fbd95642` |
| TRAPPIST-1 c PRISM | `71/62/86/77/TRAPPIST_1_c_3.11877_5704_2.tbl` | 362 | 202,305 | `907176934370338a9bf21593c1ad553f7032acae8d06da2504893725d00d29bc` |
| TRAPPIST-1 d, 1 of 2 | `99/33/69/46/TRAPPIST_1_d_3.11878_5840_1.tbl` | 24 | 16,313 | `37f0bb81a7a8c2f58dcbdd43642e98f98d7d78b73176f5833799f636b75b83fb` |
| TRAPPIST-1 d, 2 of 2 | `52/97/56/47/TRAPPIST_1_d_3.11878_5840_2.tbl` | 24 | 16,313 | `0393d3acedb392098d30dfc2408d299457fa190a81a112423be05c79e5026cf2` |
| TRAPPIST-1 e, 1 of 4 | `88/64/06/06/TRAPPIST_1_e_3.11990_5756_1.tbl` | 67 | 39,524 | `bd23c5be61c45969263e6e0b9619259c648be9db52ed341a0ca071cd50ddb7e1` |
| TRAPPIST-1 e, 2 of 4 | `40/38/07/00/TRAPPIST_1_e_3.11990_5756_2.tbl` | 67 | 39,524 | `277ba54b03c3f413b41595ac93edcfc91c94e2e77d8c2f15584af82b8344a86e` |
| TRAPPIST-1 e, 3 of 4 | `52/45/05/46/TRAPPIST_1_e_3.11990_5756_3.tbl` | 67 | 39,524 | `f99f6fbd2b34491a6d39a476bb7cfe3207ed0d919f09e79a53af3b31c8efb285` |
| TRAPPIST-1 e, 4 of 4 | `73/78/08/08/TRAPPIST_1_e_3.11990_5756_4.tbl` | 67 | 39,524 | `2710c554c86c848b666bc14231556c25ffe087fd965c779af7a7b5fc01f475f5` |
| TRAPPIST-1 f, combined | `09/58/62/33/TRAPPIST_1_f_3.11991_6157_6.tbl` | 50 | 29,840 | `cf2002cbed84ac3c59dc1efa541bc20b1a25c90c5b4ad7ad5b858949007592e0` |

The archive lists five more versions of the Holmberg spectrum of TOI-270 d (`..._5949_2` to `_6`). They are other settings of
the same reduction, and we do not read them.

### 4.2 Zenodo: stable, and CC-BY-4.0

Pattern: `https://zenodo.org/api/records/<id>/files/<name>/content`. It honours HTTP byte ranges
(206), so one small spectrum can be pulled out of a multi-gigabyte zip. The bytes are raw DEFLATE
and need inflating. `archive` has no range option today. Without one, commit the inflated files with
attribution, which the licence allows.

We tested this end to end for the first row: 6,302 bytes fetched, 147 points, values equal to the
NASA copy.

| Spectrum | Record and byte range | Size | SHA-256 after inflating |
|---|---|---|---|
| **WASP-39 b PRISM** (`bins_scale1.csv`) | [10161743](https://zenodo.org/records/10161743), `ERS_DataSynthesis_Zenodo.zip`, 1738001396-1738007697 | 15,206 | `dd6d808a931fbb55ea4377f76a9bac8765d5b2af55d63914c68a5c23a154e422` |
| WASP-39 b best-fit model | same, 161614499-161648091 | 80,551 | `7305a2497f5891b011e3ef24d946ce1c8036ee7a63cea3cfd457e63a128f1e59` |
| K2-18 b MIRI, SPARTA | [15685551](https://zenodo.org/records/15685551), `Zenodo_transmission-spectrum-and-retrievals_Luque2025.zip`, 2923912792-2923913733 | 1,931 | `fe2774eca949516e575ab07f421de9fb652d1ecc78425f626966be03ef872ce7` |
| K2-18 b MIRI, exoTEDRF | same, 2923913877-2923914535 | 1,392 | `34342ab8090a7c1c1ba8a38e8fb1d552d59343a81586924407b33d7dacd9f293` |
| K2-18 b MIRI, Eureka | same, 2923915760-2923916713 | 1,942 | `bb081551d389f98b3c202d624ebbc09a7a68b171fdddb5035c103b66c3bcea22` |
| K2-18 b NIRISS R100 | same, 2923906042-2923912123 | 12,244 | `6c515630ef872cfa4cebeed1318fecc03e7dc0c6740fe98cca9a618ce381a89f` |
| K2-18 b NRS1 R200, exoTEDRF | same, 2923923394-2923925782 | 4,728 | `fa73e452d4b3b4d52d3706f2eccf6b64226116ea7d01574d4a5b152d341de83c` |
| K2-18 b NRS2 R200, exoTEDRF | same, 2923928850-2923931237 | 4,709 | `25b3235a5a0b911f3e37116bdff6d5fe6a9a8555d929c60cc9111606e065728d` |

The WASP-39 b file stores the radius ratio, not the depth, so square it. Small files that need no
byte range:

| File | Record | Bytes | MD5 (published, matched) |
|---|---|---|---|
| TRAPPIST-1 f `combined_transit_spectrum.ecsv` | [14501417](https://zenodo.org/records/14501417) | 5,923 | `344bb22c27b1139e5da78ef720a3daa1` |
| L 98-59 c `vis1_eureka_spectrum.csv` | [13363863](https://zenodo.org/records/13363863) | 7,998 | `eb4f6f45eb45913501aecb7f798e6836` |
| TOI-270 d `TOI-270d_transit_spectra.zip` | [15228454](https://zenodo.org/records/15228454) | 104,480 | `b57c87ca5cd1460310179b7968de434e` |

Also useful: [14735689](https://zenodo.org/records/14735689) (K2-18 b, Schmidt: several pipelines and
binnings, 448 MB) and [16125662](https://zenodo.org/records/16125662) (TRAPPIST-1 e, per visit and
per reduction, 51.9 MB). Zenodo is not peer review: check that a record belongs to a published paper.

### 4.3 MAST, for raw and calibrated data

- Search, no login (200): POST to `https://mast.stsci.edu/api/v0/invoke`, service
  `Mast.Caom.Filtered`. Programmes 1366 (WASP-39), 2722 and 2372 (K2-18) and 6456 (TRAPPIST-1) list
  public products.
- Download, no login (206):
  `https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:JWST/product/<file name>`
- The product-listing service `Mast.Caom.Products` timed out twice (UNVERIFIED).
- **Do not start here.** One WASP-39 PRISM file of extracted spectra is 1.3 GB, and turning it into a
  transmission spectrum is a separate project.
- STScI [asserts no copyright](https://www.stsci.edu/copyright) on its own material unless stated.

### 4.4 Stage A test vectors, computed by us

Weighted-mean flat line, symmetric errors (mean of upper and lower), degrees of freedom N - 1. Band
contrast is the weighted mean inside the band minus the weighted mean of the reference windows.

- CO2: 4.18-4.39 µm, against 3.75-3.94.
- CH4: 3.30-3.49 µm, against 3.67-3.75.
- SO2: 3.94-4.13 µm, against 3.75-3.94. Water and hot CO2 absorb there too, so it is only a rough guide.

**Where the windows come from.** They follow a rule applied to the ExoMolOP k-tables of section 5.2 at 600 K and
0.01 bar, averaged over 11 bins (R = 90). A band is where the gas absorbs at least a tenth as much as at its strongest
wavelength near 4.23 µm (CO2), 3.33 µm (CH4) or 3.99 µm (SO2). The wavelengths beside it are where none of H2O,
CO2, CH4, CO and SO2 reaches a tenth of the weakest of those peaks, SO2's: 3.67 to 3.94 µm. That stretch is cut at
3.75 µm, inside the gap between NIRSpec's two detectors, so that a band and its surroundings are always on one detector.

An earlier version of this section used 4.2-4.5, 3.15-3.45 and 3.98-4.10 µm. Those were set by hand with no source, the
CO2 one matched WASP-39 b's own bump, and one CO2 reference, 4.8-5.2 µm, lies where CO absorbs. The rule above does not
use any planet, but whoever wrote it had seen the earlier table. The change matters: K2-18 b's CH4 contrast went from
+78 ± 26 ppm to -4 ± 38, because the old reference was on the other detector.

| Spectrum | Reduced chi-squared | p | CO2 (ppm) | CH4 (ppm) | SO2 (ppm) |
|---|---|---|---|---|---|
| WASP-39 b PRISM, Carter | 33.50 | 0 | +1128.8 ± 55.3 | +216.7 ± 66.7 | +115.2 ± 53.4 |
| WASP-39 b PRISM, Rustamkulov | 20.02 | 0 | +1207.3 ± 60.9 | +135.3 ± 65.3 | +168.6 ± 59.5 |
| WASP-39 b G395H, Alderson | 4.95 | 7e-178 | +1125.0 ± 55.2 | +253.3 ± 62.0 | +275.5 ± 52.6 |
| K2-18 b NIRSpec, M23 | 1.07 | 2.5e-3 | +60.8 ± 32.4 | -4.2 ± 38.3 | +0.7 ± 30.7 |
| K2-18 b G395H, three transits, Hu | 1.40 | 1.3e-9 | +31.4 ± 15.9 | +24.2 ± 19.9 | -15.6 ± 15.1 |
| K2-18 b G235H, two transits, Hu | 1.62 | 7.4e-12 | n/a | n/a | n/a |
| K2-18 b MIRI JExoRES | 1.06 | 0.38 | n/a | n/a | n/a |
| K2-18 b MIRI JexoPipe | 1.16 | 0.26 | n/a | n/a | n/a |
| TOI-270 d, Holmberg | 3.90 | 3e-13 | +34.0 ± 24.2 | +123.0 ± 29.5 | -22.4 ± 23.0 |
| TOI-270 d, Felix | 1.10 | 3.3e-5 | +77.4 ± 22.0 | +86.3 ± 27.9 | -8.8 ± 21.5 |
| L 98-59 c, version 1 | 0.96 | 0.60 | -18.7 ± 19.2 | +18.6 ± 24.3 | -12.0 ± 18.2 |
| L 98-59 c, version 2 | 1.19 | 0.09 | +25.5 ± 19.1 | -36.0 ± 24.1 | -0.6 ± 17.9 |
| L 98-59 c, version 3 | 1.23 | 0.055 | -14.3 ± 18.6 | +25.8 ± 23.5 | -2.2 ± 17.6 |
| L 98-59 c, version 4 | 1.19 | 0.082 | +24.3 ± 18.5 | -19.0 ± 23.2 | +5.4 ± 17.5 |
| LHS 1140 b G395H | 0.92 | 0.60 | -15.8 ± 30.3 | -31.8 ± 37.1 | +18.7 ± 28.0 |
| LHS 1140 b NIRISS | 1.96 | 7e-11 | n/a | n/a | n/a |
| TRAPPIST-1 b PRISM | 1.34 | 1.4e-5 | +42.3 ± 86.5 | -100.6 ± 102.1 | -90.1 ± 81.4 |
| TRAPPIST-1 c PRISM | 1.38 | 2.5e-6 | -137.5 ± 84.1 | +4.5 ± 98.3 | +46.3 ± 79.1 |
| TRAPPIST-1 e, visit 1 | 0.99 | 0.49 | -106.1 ± 111.5 | n/a | +101.3 ± 102.2 |
| TRAPPIST-1 e, visit 3 | 2.37 | 2.7e-9 | -149.7 ± 102.1 | n/a | +8.9 ± 86.7 |

- The two K2-18 b MIRI rows match the values Welbanks et al. published, including the 2848 ppm mean
  depth for JexoPipe. That checks our reader against an independent source.
- The four L 98-59 c versions are two transits, each reduced by two pipelines (Eureka! for 1 and 2, ExoTiC-JEDI for 3
  and 4). So they are two independent looks, not four.
- Among the rocky planets in this table (L 98-59 c, LHS 1140 b and TRAPPIST-1), no contrast is above 1.4 sigma.
- WASP-39 b's CH4 contrast is not evidence for CH4. Water absorbs there too. Band contrasts flag a
  bump; only Stage B can name the gas.

### 4.5 OSF: K2-18 b by Hu et al. 2025, without a licence

[Hu et al.](https://arxiv.org/abs/2507.12622) name [osf.io/hpu8g](https://osf.io/hpu8g/) (doi:10.17605/OSF.IO/HPU8G)
as the place of their spectra. It holds one zip of 275,602 bytes, `https://osf.io/download/j6p7r/`. OSF publishes its
SHA-256, `4ee5cb6ad42015bd8fb10f64e54329d250137ab1fa129c89a14830946adc8f18`, and ours is the same. An earlier version
of this note said that there were no such spectra: we had looked on Zenodo and at NASA only, and at NASA there still
are none (2026-12-28).

| File in `spectra/nirspec_combined/` | Bytes in the zip | Size | SHA-256 of these bytes, then after inflating |
|---|---|---|---|
| `K2_G395H_NRS1_ave3_shifted.dat` | 194581-202002 | 26,249 | `3316d12701f48f533e81f552962e53bcbd9fc2d8b037ebe08b083d76a450254b` `0837913712ef6aee5df328a7632b6ae2e918972a11a88c8a211c04890a7dfae8` |
| `K2_G395H_NRS2_ave3_shifted.dat` | 202213-213867 | 41,874 | `9796a195eb3c033b4351b29bdbc5d49c7b4375b70212705e52ee17baa0b08748` `dae57f569166ab12caa81ddcbf571bd17a313f1fdde6dc96e2c7d34ab3e837e5` |
| `K2_G235H_NRS1_ave2_shifted.dat` | 233169-237852 | 16,249 | `8ad1b19126d36a527a1a3190fa1475327615b4331134b8b4644b75713cec88de` `9cdebd5fa35881c42547f02e44a82eb05be26200a161fad66e24053c49241729` |
| `K2_G235H_NRS2_ave2_shifted.dat` | 225797-232958 | 25,000 | `0b73510de7ed655357513279f4d5f940714280e878f8d6468c94fb88c98ca3e6` `4e8f0c73570661c7a3d285aa6e3fa0bf0b52d2e62b89849187b5043b456a7323` |

- **No licence is stated**, on the page or in OSF's own field for it (`node_license` is empty). Without one all rights
  stay with the authors. We may read and cite what they published, and nothing says that we may pass it on. So the
  program fetches these bytes and checks them, and no copy is in this repository or in a release.
- **OSF is the only source, and it can be down.** On 2026-12-28 it answered with error 500 for some minutes. Then
  `air` and `verify` say so and stop, unless the files are in `data/` from an earlier run.
- **Format.** Five columns without names: both edges and the centre of a bin (µm), depth and error. The depth is the
  share of the light, not the radius ratio: it is 0.0030, and the ratio in table 2 of the paper is 0.0545, the root of
  that. Bins are 0.004 µm wide.
- **Which visits.** Reduced with Eureka!. G395H is the average of 2023-01-20, 2024-05-28 and 2024-12-12, and G235H
  that of 2024-01-18 and 2025-01-14. We averaged the spectra of the single visits in the same zip: three visits give
  the published errors to 0.5 ppm in the median, any two miss them by 8 to 26. The first G395H visit is that of
  [Madhusudhan et al.](https://arxiv.org/abs/2309.05566), so the average takes the place of their spectrum and never
  stands beside it.
- The average is not quite that of the published visits: single bins differ by up to 262 ppm. The median differs by 1
  to 6. We do not know why.
- **Offsets: the visits did not agree at first.** Against the second visit with the same grating, the reduced
  chi-squared was 1.97 (G235H), 1.34 and 1.79 (G395H). So before averaging the authors moved the second detector of
  2025-01-14 by +60 ppm and that of 2024-05-28 by -50, both chosen by hand, then each visit to the common mean. After
  that it was 1.05, 1.06 and 1.15 (their appendix B). They fitted spots on the star to each visit and think it unlikely
  that these are the reason. With averages without the shifts (`direct`, also in the zip) they get nearly the same gases.
  Within one detector the two differ by a constant, give or take 5 ppm. Our fits free the offset of each detector, as
  for every other spectrum here, and that takes up the constant.
- The zip also holds every visit alone, from two pipelines, and their own reduction of the NIRISS transit. We do not
  read those.

---

## 5. Opacities

### 5.1 Why not R ~ 1000 cross-sections

[ExoMolOP](https://arxiv.org/abs/2009.00687) advises sampling about 100 times finer than the
data, and [PICASO's opacity record](https://zenodo.org/records/14861730) says the same. JWST data
are binned near R = 100, so R = 15,000 is roughly the minimum.

We tested it on real CO2 tables: an isothermal 1100 K WASP-39 b-like planet, CO2 at 1e-4, binned to
R = 100 over 0.6 to 12 µm. One scale height is 397 ppm. Differences are from the R = 15,000 table:

| Method | RMS | Largest |
|---|---|---|
| Cross-section averaged to R = 1000 | 284 ppm | +2,575 ppm |
| Cross-section sampled at R = 1000 | 93 ppm | 1,148 ppm |
| Cross-section sampled at R = 3000 | 48 ppm | 442 ppm |
| k-table at R = 1000 | 45 ppm | -296 ppm |

The k-table row is not all k-table error. The two tables agree closely at 1 bar and split only at low
pressure, where lines are narrow. That points to the R = 15,000 table undersampling the line
cores, which makes the k-table the better reference. We have not confirmed this with a line-by-line
run. **Before fixing test tolerances, compare against petitRADTRANS at R = 1e6.** The error scales
with scale height, so it is far smaller on temperate planets.

### 5.2 Main source: ExoMolOP

k-tables at R = 1000 with 16 quadrature points, and cross-sections at R = 15,000. Both cover 0.3 to
50 µm, 22 pressures (1e-5 to 100 bar) and 27 temperatures (100 to 3400 K), in cm² per molecule,
broadened by H2 and He.

**Licence depends on where you download.** The [ExoMol site](https://www.exomol.com/data/licence/)
says CC BY-SA 4.0. The ExoMol team's Zenodo copies say **CC-BY-4.0**, which suits us better. MD5 values are
as published by Zenodo:

| Gas | Zenodo record | k-table MD5 (petitRADTRANS format) | R = 15,000 cross-section MD5 |
|---|---|---|---|
| H2O | [5722861](https://zenodo.org/records/5722861) | `fb8a63a6965456a7fb09574c50b063dc` | `9016bce82a894411ea2c2f45bd2a0f92` |
| CO2 | [5716786](https://zenodo.org/records/5716786) | `2ca8ea06b8bd78b82664f8bde66e62d4` | `b79b2aa19801f50ea3ee7de8c902a38c` |
| CH4 | [5716864](https://zenodo.org/records/5716864) | `5e53001a33e77f3e45e1c8569b7e26c5` | `c027068a6f12437c2909ba2a082aba09` |
| CO | [5716770](https://zenodo.org/records/5716770) | `d96eeecd861c354d2b6ac34087da77c3` | `7c9009f46c654a89582618f899886893` |
| SO2 | [5716834](https://zenodo.org/records/5716834) | `ebcdffa5c827b0c7a1cb164e6c4b27d5` | `f9305ea086f1901601c4a3184320099e` |
| NH3 | [5716876](https://zenodo.org/records/5716876) | `93562271479e4d4feb10707e71a99a1e` | `d465cdf303aaa9ce7786f5085d8756d7` |
| HCN | [5716828](https://zenodo.org/records/5716828) | `b885504e195a7701642ad3a425747472` | `5bc7e9627593be94f4686074b751d974` |
| PH3 | [5716882](https://zenodo.org/records/5716882) | `ea2d30d9adf9eb2d4d3f93f8d2b38d5b` | `6753d9f412fa13d163c53d0eb900796d` |

Each k-table is 389 MB (petitRADTRANS HDF5) or 243 MB (NEMESIS binary), and each cross-section file 365 MB.

- **N2O and O2** are only on exomol.com (200), so CC BY-SA:
  `https://www.exomol.com/db/N2O/14N2-16O/TYM/14N2-16O__TYM.R1000_0.3-50mu.ktable.petitRADTRANS.h5`
  and the same pattern for `O2/16O2/HITRAN`.
- **O3** has no ExoMol dataset. petitRADTRANS
  [lists one derived from HITRAN](https://petitradtrans.readthedocs.io/en/latest/content/available_opacities.html).
  Its [host](https://keeper.mpdl.mpg.de/d/ccf25082fda448c8a0d0/) answers (200), but we found no data
  licence (UNVERIFIED).

**Format.** The arrays are plain, uncompressed 64-bit floats in HDF5. In the CO2 k-table the data
start at byte 94,848 with shape (22 pressures, 27 temperatures, 5115 bins, 16 points). In the
cross-section file they start at byte 622,736 with shape (22, 27, 76744). So Blood can read them with
an offset and no HDF5 library. Confirm the offset for each file.

### 5.3 DMS and DMDS

There is no line list. All tables trace to one laboratory set (Sharpe et al. 2004) at 1 bar in
nitrogen, near room temperature. [Luque et al.](https://arxiv.org/abs/2505.13407) note that this
biases abundances low. [Tsai et al.](https://arxiv.org/abs/2603.19803) measured new ones in 2026.

- [Zenodo 15299348](https://zenodo.org/records/15299348): DMS, DMDS, CH4 and CO2 at R = 10,000, 0.5 to
  15 µm, 1.46 GB, CC-BY-4.0, MD5 `75ae821eb05df52719c9612e1dda4d8a`.
- [HITRAN](https://hitran.org/xsc/) has the originals, but they need a login.

### 5.4 Collision-induced absorption and Rayleigh scattering

HITRAN serves these with no login (200), at `https://hitran.org/data/CIA/`:

| File | Bytes | SHA-256 |
|---|---|---|
| `alternate/H2-H2_eq_2018.cia` | 2,113,010 | `4eb35fec6c237c5cf267cf35dd9a8243ccdfbcadc52b722f3bf70ccce75d8307` |
| `main/H2-H2_2011.cia` | 24,824,179 | `14f56ff889a474402136be721fcc286921a1b47ce5f7c3dff90af2d4c74b20e5` |
| `alternate/H2-He_eq_2011.cia` | 535,170 | `5b02fb3ff8469d53591f183221bc6e6b8a18f594568e6a2c245f463c74b7da25` |
| `main/H2-He_2011.cia` | 146,854,122 | not downloaded |
| `main/CO2-CO2_2024.cia` | 2,115,361 | `9db0856cb008cb147728e3a945f818c60a02370442d492c38d7f8884c9cfadca` |
| `main/N2-N2_2021.cia` | 5,692,968 | `f0525f75c667802e8dbbfd7054a0a7e07863d8a4ffdb449fe80666bc658c849d` |

- Format: a header line, then wavenumber (cm⁻¹) and coefficient (cm⁵ per molecule²).
- `H2-H2_2011` covers 20 to 10,000 cm⁻¹ from 200 K. Below 1 µm we have no source yet. The 2018 file
  starts at 40 K but stops at 2,400 cm⁻¹, so it only covers wavelengths longer than 4.2 µm.
- The small H2-He file also stops at 2,400 cm⁻¹. The 147 MB `main/H2-He_2011.cia` reaches 20,000 cm⁻¹
  (0.5 µm) from 200 K, so crop that one.
- **HITRAN terms:** free to use, and it asks for a citation of
  [HITRAN2024](https://doi.org/10.1016/j.jqsrt.2026.109807). We found **no statement allowing
  redistribution** (UNVERIFIED), so fetch these and never commit them. The TauREx project does
  redistribute a set as CC-BY-4.0 ([Zenodo 15495830](https://zenodo.org/records/15495830), 39 MB,
  MD5 `80fca8905537397764284996e5f035ef`).
- **H2 Rayleigh:** `sigma = 2.3e-27 cm² x (lambda / 430 nm)^-4`
  ([Lecavelier des Etangs et al. 2008](https://arxiv.org/abs/0805.0595)). We have not collected
  sources for He, N2, CO2 or H2O.

[DACE](https://dace.unige.ch/opacityDatabase/) offers very fine tables but states no redistribution
terms, so we should not depend on it.

### 5.5 The smallest defensible set

Start with H2O, CO2, CH4, CO, SO2 and NH3, plus H2-H2 and H2-He collisions and H2 Rayleigh. That
covers WASP-39 b and the hydrogen-rich planets. Add HCN, PH3, N2O, O2 and O3 later.

| Form, cropped to 0.6-12 µm, up to 10 bar and 1500 K | Size per gas |
|---|---|
| R = 15,000 cross-section, 32-bit | about 51 MB |
| R = 1000 k-table, 32-bit | about 55 MB |
| R = 1000 k-table, 16-bit log | about 27 MB |
| k-table rebinned to R = 200, 32-bit | about 11 MB |

Sizes are arithmetic from the grid, not files we made. Fetch the originals by digest and crop them
locally. A committed crop at R = 200 is possible under CC-BY if we attribute it and say we changed it.

**What we built.** 20 gases in `air/data/opacity/`, 3.9 MB together: H2O, CO2, CH4, CO, SO2, NH3, HCN, PH3, H2S, C2H2, C2H4,
C2H6, CH3Cl, CH3F, H2CO, N2O, O3, OCS, DMS and DMDS. Each is a k-table at R = 100 from 1.007 to 12.02 µm, with six factors of
ten in pressure, seven temperatures from 200 to 1500 K and eight shares, in 16 bits. The README there lists the sources, digests and
weak spots. C2H6, N2O, O3 and OCS come from [Zenodo 20397663](https://zenodo.org/records/20397663) (CC-BY-4.0), which section 5.2 did
not know. Missing are CS2, propyne, O2, sodium and potassium. H2-H2 and H2-He collisions are fetched from HITRAN by byte range.

---

## 6. Transmission-spectrum physics

SI units, except where noted. `mu` is mean molecular weight in atomic mass units.

### 6.1 Isothermal, one opacity (Heng & Kitzmann 2017)

From [Heng & Kitzmann](https://arxiv.org/abs/1702.02051):

    H     = k T / (mu m_u g)                              scale height
    tau0  = (P0 kappa / g) sqrt(2 pi R0 / H)              optical depth at the reference radius R0
    R     = R0 + H [ gamma + ln(tau0) + E1(tau0) ]        gamma = 0.577216
    depth = (R / Rstar)^2

`kappa` is in m²/kg and `P0` is the pressure at `R0`. For large `tau0` the `E1` term vanishes. The
effective optical depth at `R` is `exp(-gamma)` = 0.5615.

The formula drops terms of order H/R0. For constant gravity and constant `kappa` the exact answer is

    tau(b)  = 2 rho0 kappa b K1(b/H) exp(R0/H),   rho0 = P0 / (g H)
    R^2     = R0^2 + 2 * integral from R0 to infinity of (1 - exp(-tau)) b db

**Test vectors, computed by us.** The exact column was calculated two ways (Bessel function and direct
quadrature) that agree to better than 1e-4 ppm in the three
cases where we ran both. Constants: k = 1.380649e-23, m_u =
1.66053906660e-27, R_Jup = 7.1492e7 m, R_Sun = 6.957e8 m, R_Earth = 6.371e6 m.

| Case | kappa | tau0 | Formula (ppm) | Exact (ppm) | Difference |
|---|---|---|---|---|---|
| A | 1e-5 | 32.179 | 13142.7640 | 13145.7649 | -3.00 |
| A | 1e-3 | 3217.9 | 13869.4303 | 13874.6406 | -5.21 |
| A | 1e-1 | 3.2179e5 | 14615.6485 | 14623.1246 | -7.48 |
| B | 1e-3 | 5886.7 | 23736.6715 | 23760.7372 | -24.07 |
| B | 1e-1 | 5.8867e5 | 25778.1627 | 25812.4146 | -34.25 |
| C | 1e-3 | 987.15 | 5071.1742 | 5071.2244 | -0.05 |

- A: R0 = 1.25 R_Jup, P0 = 10 bar, T = 1500 K, mu = 2.3, g = 10, Rstar = 1.148 R_Sun.
- B: R0 = 1.279 R_Jup, P0 = 10 bar, T = 1100 K, mu = 2.35, g = 4.26, Rstar = 0.932 R_Sun.
- C: R0 = 0.920 R_Earth, P0 = 1 bar, T = 250 K, mu = 44, g = 8.0, Rstar = 0.1192 R_Sun.

Test the formula against the formula column to rounding, and the layered model against the *exact*
column. Do not expect the layered model to match the formula: on a puffy planet they differ by 30 ppm.

The layered path formula in 6.2 converges on the exact column like this (computed by us, layers evenly
spaced in log pressure from 1e-10 bar to P0, error in ppm):

| Case | 50 layers | 100 | 200 | 400 |
|---|---|---|---|---|
| A, kappa 1e-3 | 6.77 | 2.16 | 0.69 | 0.23 |
| B, kappa 1e-1 | 19.18 | 6.10 | 1.95 | 0.63 |
| C, kappa 1e-3 | 0.37 | 0.12 | 0.04 | 0.01 |

### 6.2 Layered model

    d ln P / dr = - mu m_u G M / (k T r^2)                         from (R0, P0), up and down
    tau(b) = 2 * integral from b to infinity of
             [ sum_i n_i sigma_i(lambda, P, T) + sum_ij n_i n_j alpha_ij(lambda, T) ] r dr / sqrt(r^2 - b^2)
    depth  = [ R_bottom^2 + 2 * integral of (1 - exp(-tau(b))) b db ] / Rstar^2

- With layers, the path through shell j at impact radius b is
  `2 [ sqrt(r_top^2 - b^2) - sqrt(r_bottom^2 - b^2) ]`, taking negative arguments as zero.
- Interpolate `log sigma` in `log P` and in temperature.
- **k-tables:** treat different gases as uncorrelated within a bin, so transmissions multiply:
  `Trans(b) = product over gases of sum_g w_g exp(-tau_i,g(b))`. [petitRADTRANS](https://arxiv.org/abs/1904.11504)
  discusses this "product of transmissions" and its limits.
- Average to the data's bins, after convolving with the instrument profile for native-resolution data
  ([Felix et al.](https://arxiv.org/abs/2504.13039)).
- Add one free offset per detector.

### 6.3 Reference radius degeneracy

In the formula, abundance and reference pressure appear only as the product `kappa P0`. Multiplying
the abundance by 10 and dividing `P0` by 10 gives the same spectrum. A small change in `R0` does the
same: an error of `H ln(10)` in `R0` is one dex in abundance. So:

- fix `R0` or `P0` and fit the other, never both with narrow priors;
- report which was fixed;
- test that the model really returns identical spectra under this swap.

Pressure broadening, collisions (which scale as density squared) and Rayleigh scattering by a known
main gas partly break it.

### 6.4 Clouds and hazes

    grey deck:        opaque below pressure P_cloud
    power-law haze:   sigma_haze = a sigma_0 (lambda / lambda_0)^gamma
                      sigma_0 = 5.31e-31 m^2 at lambda_0 = 350 nm
    patchy:           depth = f depth_cloudy + (1 - f) depth_clear

The haze constants are those [Aurora](https://arxiv.org/abs/2103.08600) uses. `gamma = -4` with
`a = 1` is H2 Rayleigh. A high cloud and a heavy atmosphere both flatten a spectrum, so a flat
result does not tell them apart.

### 6.5 Stellar contamination

Unocculted spots and faculae multiply the whole spectrum
([Rackham et al. 2018](https://arxiv.org/abs/1711.05691), equation 3):

    epsilon(lambda) = 1 / [ 1 - f_spot (1 - F_spot/F_phot) - f_fac (1 - F_fac/F_phot) ]
    depth_observed  = epsilon * depth_true

- **Test vector, computed by us:** f_spot = 0.08 with flux ratio 0.7, and f_fac = 0.54 with flux ratio
  1.1, gives 0.970874. With spots only it is 1.024590.
- On TRAPPIST-1 the paper estimates f_spot = 8% and f_fac = 54%, with contamination 1 to 15 times
  larger than planetary features.
- [Sumida et al.](https://arxiv.org/abs/2601.02621) show this simple form can be off by up to 400 ppm
  in the visible but under 10 ppm in the near infrared.
- For TRAPPIST-1, stellar models [cannot reproduce](https://arxiv.org/abs/2509.05407) the
  contamination. Use a flexible noise term or the airless planet b as a reference.

### 6.6 Published known-answer cases

| Case | Inputs | Expected | Source |
|---|---|---|---|
| HD 209458 b benchmark | R0 = 1.25 R_Jup at 10 bar, Rstar = 1.148 R_Sun, g = 10 m/s², 1500 K, 90 layers from 0.1 nbar, H2 0.85, He 0.15, H2O 4.5e-4 | Formula and numerical model agree on average to 0.11% (13 ppm), at worst 0.61% (73 ppm) | [Heng & Kitzmann](https://arxiv.org/abs/1702.02051), Table 2 |
| Same at 1000 K and 500 K | as above | Mean 0.29 to 0.47%, at worst 1.79% | same |
| Three-code comparison | 1.162 M_Jup, 1.138 R_Jup, 0.781 R_Sun, 1500 K, 300 ppmv H2O, 350 ppmv CO, mu = 2.3, clear or 10 mbar cloud | 20 to 40 ppm between codes | [Barstow 2020](https://arxiv.org/abs/2002.01063) |
| Warm Neptune version | 0.02 M_Jup, 0.238 R_Jup, 0.216 R_Sun, 400 K, 800 ppmv H2O, 400 CH4, 100 NH3 | same | same |
| WASP-39 b | [published best-fit model](https://zenodo.org/records/10161743) | About 10 times solar metallicity, C/O 0.35 | [Carter & May 2024](https://arxiv.org/abs/2407.13893) |

### 6.7 Stage B as built

The code is `air/model.blood` (the model), `air/fit.blood` (the likelihood), `air/nested.blood` (the sampler) and
`air/gases.blood` (the search).

**The model** is section 6.2 with one temperature and one mixture at all heights, hydrogen and helium filling up what the
gases leave, a grey cloud top, and H2 Rayleigh scattering and collisions. It cuts the air into 16 layers from 1e-8 bar down
to the cloud. The planet's radius is taken to be at 10 mbar. Haze (section 6.4) and a spotted star (section 6.5, black bodies)
are added only to test a gas that was found.

**What is free.** Each range is our own choice and wide on purpose; every gas starts with the same one.

| Unknown | Range |
|---|---|
| Temperature | 0.5 to 1.5 times the planet's |
| Cloud top | 1e-6 to 10 bar, even in the logarithm |
| Share of each gas | 1e-10 to 1, even in the logarithm |
| Offset of each detector on each visit | any; averaged out exactly |
| Noise that the error bars miss, for each detector and visit | 1 to 1000 ppm, even in the logarithm; averaged out over 40 steps |
| Haze, if tried | strength 1e-4 to 1e8, slope -20 to 2, as [MacDonald & Madhusudhan](https://arxiv.org/abs/1701.01113) |
| Star, if tried | dark and bright shares of 0 to 1 that together cover no more than the star, at 0.5 to 1 and 1 to 1.5 times its temperature. A limit of a half would leave out the 54% of section 6.5 |

The missing-noise term matters. Without it a model that fits poorly makes any gas that helps a little look certain.

**Checked against other programs.**

- 400 layers reach the exact column of section 6.1 to within 1/200 of a scale height in all six cases.
- A separate numpy integration in 4000 layers gives 96.50 ppm for a made-up band on K2-18 b, and the 16 layers give 96.18.
- [TauREx](https://github.com/ucl-exoplanets/TauREx3) 3.4.0, run as an outside program (`air/data/taurex/`), over all 248 bins:

| Case | Mean difference (ppm) | Scatter around it (ppm) | One scale height (ppm) |
|---|---|---|---|
| K2-18 b, H2O 1e-3 | -6.8 | 1.6 | 25 |
| K2-18 b, the same with collisions | -6.9 | 0.8 | 25 |
| K2-18 b, H2O 1e-3, CO2 1e-2, CH4 1e-2 (R = 15,000 cross-sections) | -5.9 | 2.9 | 20 |
| L 98-59 c, CH4 1e-2 | -9.8 | 1.5 | 59 |
| WASP-39 b, H2O 3e-3 | -71 | 8.6 | 366 |
| WASP-39 b, H2O 3e-3, CO2 1e-4, CH4 1e-6 (R = 15,000 cross-sections) | -64 | 28 | 366 |
| WASP-39 b, H2O 3e-3, cloud at 1 mbar | -26 | 9.0 | 366 |

  The mean does not matter, because every fit frees it. It is there because 16 layers are few: with 24 the scatter on the cool planets with one gas is a
  quarter to a half smaller, and a fit takes twice as long. The two rows against cross-sections hold the sampling error of section 5.1 as well.

**The sampler** drops the worst of 60 guesses at a time and draws a better one from an ellipsoid or, once that wastes most
draws, by a random walk. Against shapes whose evidence is known, 100 runs each, `Z` comes out too low or high by:
two thin shells in 10 dimensions ([Feroz et al. 2009](https://arxiv.org/abs/0809.3437)) -5%; in 8 dimensions with half the unknowns at a
wall -4%, all in a corner -10%. **All 10 unknowns in a corner: -46%**, or 0.6 in ln Z. Its claimed error matches the scatter between runs.
Walks that bounce off the walls of the cube are wrong by far more, so steps through a wall are refused.

**The search.** Start with no gas and weigh all 20, one at a time. The best one joins the model if its ln B is at least ln 99, and the
search goes on beside it. If no single gas gets there but one helps, every other gas is tried beside that one. This second try is
needed: a made-up spectrum by TauREx with CO2 and CH4 equally strong showed neither, because each hid the other. At the end
every gas in the model is weighed again against the best model without it.

**The line.** By Markov's inequality, noise that the model describes gives a Bayes factor above k in at most one case in k. With N
tests, a gas therefore counts as found from ln B = ln(100 N). What a test is was written down before it was tried
([issue 92](https://github.com/0xRowdy/the-search/issues/92#issuecomment-8146546679)):

- **One question is one gas on one planet.** Several reductions of the same transits are several answers to it, not
  several chances. So the answer is the mean of the Bayes factors over all looks at the planet (of B, not of ln B). If
  the gas is not there, B is 1 on average in each look, and so is the mean, however much noise the looks share ([Vovk
  & Wang 2021](https://arxiv.org/abs/1912.06116), section 3). That pays for the choice: a gas that only one of K looks
  shows loses ln K, and one that all show equally loses nothing. The best look is the one that is shown and checked,
  but it does not decide.
- **A gas weighed again beside other gases is another test.** Noise can pass in any of these tries. A planet counts as
  many tests as one of its looks has weighings: the mean over its looks, rounded up.

Until 2026-12-28 every weighing of every version counted. That would be 1,296 now and a line of 11.8, and each new
reduction of one planet would make the line stricter for all others. Now there are 525 tests and the line is 10.9.

**Second tries are not fully paid for.** The gas that all others are tried beside is the best of 20 on the same data, and
the 19 tries beside it count as 19 tests. Strictly each pair of gases is a test: 190, so 210 with the 20 alone on each
planet, and not 39.
That would put the line at about 12.3. It would change no verdict: the weakest find has a mean of 14.4 (SO2 on
WASP-39 b), and the strongest gas that is not found 8.5. The report says this too.

The line holds for noise of the kind the model allows, on average over the ranges of its unknowns (Vovk & Wang, appendix
A.1). So false alarms are also counted with each planet's own noise (section 6.8), and the report gives the highest of these
counts beside the promise of 1 in 100. The re-weighing at the end of a search and the checks of a find are not counted:
they ask again what was counted already. With the re-weighing the line would go from 10.87 to 10.88.

**Gases that one spectrum cannot tell apart.** A gas in the model is weighed beside the others in it, so two gases that do the
same work both look weak. The program therefore also lists, for every set of spectra, the ln B of each gas alone beside the
found ones. If the best leads another by less than 5, it says that the spectrum cannot tell them apart. 5 (150 to 1) is where
evidence becomes strong on the usual scale ([Trotta 2008](https://arxiv.org/abs/0803.4089), table 1). Below 1 that scale calls it
inconclusive, so a gas under 1 is not listed.

**The height of a gas** is that of its own band: the spectrum of this air against that of the same air with this gas made
transparent, at the point where they differ most less the point where they differ least. An earlier version compared with air
without the gas. Much of a heavy gas makes the air denser and flattens the bands of all others, and that was counted as the
height of the gas: what it called 240 ppm of CO2 on TOI-270 d was 142 ppm of CO2, and CH4 bands up to 72 ppm lower.

### 6.8 What Stage B finds

One run of `the-search air`: 525 tests, so the line is ln B 10.9. It takes about 210 minutes on one thread. The
numbers are those of the best look. Where a planet has more than one look, the brackets hold the lowest and the highest
of them, then the mean (the ln of the mean B), which decides. The mean is never far below the highest, so it does not
show whether the looks agree.

| Planet | Found | In the model but below the line, or next best | Status | Published |
|---|---|---|---|---|
| WASP-39 b | CO2 120.1 (116.7 to 120.1, mean 119.4), H2O 88.3 (86.4 to 88.3, mean 87.7), SO2 15.0 (12.6 to 15.0, mean 14.4) | CO 9.0 (4.1 to 9.0, mean 8.3), H2CO 6.9 (5.6 to 6.9, mean 6.5) | `Rejected`: such a planet makes all three without life | CO2 [26 sigma](https://arxiv.org/abs/2208.11692), SO2 [2.7 and 4.5 sigma](https://arxiv.org/abs/2211.10490), H2O seen |
| TOI-270 d | CH4 23.9 (17.3 to 23.9, mean 23.2) | CO2 9.2 (1.5 to 9.2, mean 8.5) | `Rejected`: such a planet makes it without life | CH4 [9.4 sigma](https://arxiv.org/abs/2403.03325) and CO2 4.8, or [6.4](https://arxiv.org/abs/2511.13830) and 3.9 |
| K2-18 b | CH4 29.7 (17.8 to 29.7, mean 28.0) | CO2 4.8 (1.1 to 4.9, mean 4.2), DMS 1.5 (0.5 to 2.0, mean 1.4), DMDS 0.6 (-0.1 to 0.9, mean 0.3) | `Rejected`: such a planet makes it without life | CH4 [5 sigma](https://arxiv.org/abs/2309.05566), [four fits](https://arxiv.org/abs/2507.12622) at ln B 26.6 to 34.4; DMS disputed (section 2.1) |
| L 98-59 c | nothing | CH3Cl 0.1 | none | [nothing](https://arxiv.org/abs/2409.07552) |
| LHS 1140 b | nothing | N2O 0.5 | none | section 2.3 |
| TRAPPIST-1 b, c, d, f | nothing | H2O 2.2 on c, 0.2 or less on the others | none | a false H2O signal on c (section 2.2) |
| TRAPPIST-1 e | nothing | H2CO 8.5 | none | section 2.2 |

- **The rule for the line changed no verdict.** On 2026-12-28 it went from 11.8 to 10.9 (section 6.7). The strongest
  gases that are not found are CO2 on TOI-270 d, H2CO on TRAPPIST-1 e and CO on WASP-39 b, with means of 8.5, 8.5 and
  8.3.
- **K2-18 b.** CH4 is over the line in all eight looks, at 17.8 to 29.7. With one G395H, one NIRISS and one MIRI
  transit it was not: ln B 6.5, under the line of 11.6. Four more transits, in the two averages of Hu et al., made the
  difference. The two of G235H alone, beside the G395H spectrum of 2023, give 21.5.
- **CH4 or DMDS?** The old spectra could not tell, for DMDS alone did nearly as well (4.3 against 6.6). Now CH4 alone
  gives 26.1, DMDS 12.1 and DMS 11.3 with the main set, and 18.8, 8.2 and 7.2 with the G395H spectrum of Luque et al.
  in it. A search for DMDS only would have passed the line with it. DMS and DMDS add at most 2.0 and 0.9 to the best
  model. In six of the eight looks the program still says that it cannot tell which gas comes second: beside CH4, CO2
  leads DMS by 0.7 to 2.4 only.
- **K2-18 b against Luque et al.** They write that all their reductions prefer much CH4. Without the spectra of Hu et
  al., CH4 and DMDS do equally well in our fits with their G395H spectrum (4.0 and 4.2, which `verify` repeats). Their
  baseline model always holds CH4, so they ask how much of it there is, and not whether DMDS could stand in its place.
- **K2-18 b against Hu et al.** Their table 4 weighs each gas in a model with nine of them, in three programs and four
  fits. `verify` does the same with eight, for our library has no CH3SH, and with their two NIRSpec averages and the
  published NIRISS spectrum. Two more things differ. Three of the four fits in the paper also allow spots on the star,
  and the paper has its own reduction of the NIRISS transit, where ours is that of Madhusudhan et al.:

  | Taken out | Table 4, ln B | Ours, error bars trusted as there | Ours with the extra noise of every other fit here |
  |---|---|---|---|
  | CH4 | 26.6 to 34.4 | 33.7 | 20.7 |
  | CO2 | 4.9 to 7.3 | 5.3 | 3.6 |
  | DMS | -0.1 to 0.7 | -0.4 | -0.2 |

  The margin, within 2 of the paper's range, was set before the first of these fits. With the extra noise CH4 does not
  keep it. That is why the fits without it were run, and there all three do. So the extra noise makes our answer
  lower, and not the model of the air.
- **The size and mass of K2-18 b.** Until 2026-12-28 they were those of Sarkis et al. 2018, with a star 8% too small.
  The values of Benneke et al. 2019 and Cloutier et al. 2019 change little here: CH4 on the spectra of 2023 goes from
  6.9 to 7.0, and on those of Hu et al. from 28.6 to 29.0, with six gases in the model.
- **K2-18 b against the paper of 2023.** Its 5 sigma for CH4 is about ln B 10.7 by the usual formula. Ours, 7.0, is
  lower for the same reason: the reviewer of pull request 13 got 11.0 without the extra noise and 5.8 with it, for
  NIRSpec and NIRISS.
- **TOI-270 d.** G395H alone fits CH3F better than CH4 (ln B 22.8 against 16.9, each with CO2 beside it). [Felix et al.](https://arxiv.org/abs/2504.13039)
  met the same trap. With their NIRISS spectrum CH4 wins, 29.7 against 19.8. That is why every find is also tried against pairs of
  stand-ins, and why CH3F, 9.6 worse, still leaves "Another gas" at `NotRun`.
- **TOI-270 d's CO2** is in one reduction only: 9.2 with the G395H spectrum of Felix et al., and 1.5 with that of Holmberg et al.
  It also depends on where the 1% bins start: the reviewer got 5.0, 6.0, 6.9 and 8.4 for four starts. The printed
  error, 0.4, is the sampler's alone. The gas is under the line each time.
- **TRAPPIST-1 e.** Formaldehyde at 8.5 is no find, and should not be read as one. The same bump alone gives CH3F 4.8, C2H6 4.3, DMS 4.2 and
  DMDS 3.9, and beside H2CO all four are below 0. The star alone puts slopes of 500 to
  1000 ppm into spectra of TRAPPIST-1 d (section 2.2), and the model holds no spectra of spots.
- **WASP-39 b's SO2** is stronger than published because three spectra are fitted together. Alone, PRISM gives 3.7,
  G395H 7.1 and MIRI 2.5. The other reduction of PRISM, alone, gives 1.2. Without its best point SO2 falls to 11.3,
  and in points twice as wide to 10.7: the second would not count as found. [Powell et
  al.](https://arxiv.org/abs/2407.07965) detect it in the MIRI spectrum itself.

**How much it would have missed.** Each gas was mixed into the best model of each planet's air until its own band had this height (section 6.7).
That spectrum got the planet's own noise, 100 times over. The first number says how often the gas passed the line. The numbers in
brackets are the lowest and the highest rate in four other airs that fit the planet, drawn by how well they fit. They are left out where
all rates are the same. Each mark (') is one of the four that cannot show such a height, and a dash means that the best air cannot. The
last column is false alarms: how often any of the 20 gases passed with nothing added.

| Planet | CO2 60, 120, 240 ppm | CH4 60, 120, 240 ppm | DMS 60, 120, 240 ppm | DMDS 60, 120, 240 ppm | Nothing added |
|---|---|---|---|---|---|
| WASP-39 b | 0 (0-1), 5 (1-9), 45 (30-46) | 0, 0, 10 (5-11) | 0, 0, 65 (50-57) | 0, 0, 58 (41-58) | 0 |
| K2-18 b | –, –, – | 11 (11-90), 97 (99-100), – | 4 (2-5), –, – | 3 (0-3), –, – | 0 |
| TOI-270 d | 10 (10-12), 27 (24-28), – | 2 (1-4), 94 (71-97), 100' | 0 (0-1), 20 (15-45), 100 (99-100) | 1 (0-1), 29 (15-42), 98 (98-100) | 7 |
| LHS 1140 b | 0, 0 (0-12), 89 (82-98)' | 0 (0-42), 66 (46-100), 100' | 0, 22 (18-50), 98 (97-100) | 0, 29 (21-79), 99 (99-100) | 0 |
| L 98-59 c | 9 (4-6), 98 (97-98), 100 | 28 (26-33), 100, 100 | 38 (44-48), 100, 100 | 6 (10-22), 100 (99-100), 100 | 0 |
| TRAPPIST-1 b | 0, 0, 0 | 0, 2, 4 (4-7) | 0, 0, 4 (4-5) | 0, 0, 4 (4-5) | 0 |
| TRAPPIST-1 c | 0, 1, 4 (4-5) | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| TRAPPIST-1 d | 0, 0, 0 | 0, 0, 0 (0-8) | 0, 0, 0 | 0, 0, 0 | 0 |
| TRAPPIST-1 e | 0, 0, 35 (35-37) | 0, 21 (5-12), 99 (78-98) | 0, 6, 50 (46-49) | 0, 7 (6), 68 (50-62) | 1 |
| TRAPPIST-1 f | 0, 0, 0 | 0, 0, 2 (15-29) | 0, 0, 7 (8-10) | 0, 0, 10 (13-18) | 0 |

- **The other 16 gases have no such number.** For them, finding nothing means nothing.
- **DMS and DMDS on K2-18 b.** A band of 60 ppm is missed at least 95 times in 100. The air that fits best cannot show
  one of 120 ppm: it has 200 K and 31% CH4, which makes it nearly three times as heavy as hydrogen and helium, so all
  bands in it are low. Only one of the four other airs can, and there DMS is found 94 times in 100. So "not
  identified" says very little about a weak band of DMS. CO2 is the same: even 60 ppm shows in one of the five airs
  only, and is found 8 times in 100 there.
- **How much CH4 K2-18 b has is not measured here.** 31% is the best single guess of one fit. The four other airs, drawn
  from the same fit, have 1 to 40%. Hu et al. get 7 to 10% in three programs, with errors that reach from 3 to 15%.
- **"CH4 60 ppm" is not the CH4 that was found.** Two amounts of CH4 make a band of the same height, because much of it
  makes the air heavy, and that flattens every band. The program always adds the smaller. In the best air of K2-18 b,
  60 ppm is 0.7 parts of CH4 in a million: 60 ppm high at 3.3 µm and at most 16 in any other band. The air that was
  found, with 31%, has a band of 85 ppm (75 with CO2 in the model) and 57 or more in every other. Of 100 noises, 85 ppm
  as the program adds it (6 parts in a million) is found 64 times, and the best air as it is 98 times. We counted these
  two with the program's own code in a changed copy, for the table has fixed heights.
- On TRAPPIST-1 b, c and d even 240 ppm is missed at least nine times in ten, and on f at least seven times in ten.
  Finding nothing there says little.
- **One rate holds for one air.** CH4 at 60 ppm on K2-18 b is found 11 times in the best air and 90 times in another
  that fits. The best air is at 1.48 times the planet's temperature or more on L 98-59 c and TRAPPIST-1 b, c, d and f.
  The 95% limits that the program prints count only the 100 noises, not the choice of the air.
- **The added spectrum is one that such air makes.** Temperature, cloud and the other gases are those of the best
  model. A cloud too high for the gas to show that much comes down until it can. An earlier version shrank the
  spectrum of 1% gas to the height wanted. No air looks like that, and it was found far too often: CO2 at 120 ppm on
  TOI-270 d 61 times where the right way gave 25 at the line of that time.
- **How the noise is made.** The best model with only the gases that were *found* is taken away. What is left is
  multiplied by random numbers, in blocks of five points. So a band that nobody found stays in the noise and can raise
  a false alarm.
- **7 of 100 on TOI-270 d is more than the 1 in 100 that the line promises.** All seven are CO2, from the bump that
  gives 9.2 there. With CO2 in the model there are none. In the other reduction there is 1 of 100, and it is H2O. So a
  bump in one reduction raises these alarms, and that does not show that it is a band of CO2. The one on TRAPPIST-1 e is
  H2CO, the bump of 8.5, and with H2CO in the model it is gone. These three counts are from a changed copy of the program.
- **What "0 false alarms" does not show.** Noise that keeps its shape over more than five points is broken up, so it
  is not counted. The reviewer added smooth noise to flat spectra: up to twice the error bars nothing passed, and at
  three times 4 of 15 did on L 98-59 c and 1 of 15 on LHS 1140 b. They also counted with longer blocks, at a line of
  11.6. False alarms of 100, for blocks of 5, 10 and 20 points: TRAPPIST-1 c 0, 2, 3; TRAPPIST-1 e 0, 0, 1; TOI-270 d
  6, 1, 0; none on six others (WASP-39 b was not tried). And the count uses one set of versions for each planet, while
  the search takes the mean over up to eight.
- **One look in the table, the mean in the search.** We tried what that changes, in a changed copy of the program with
  the same air and the same random numbers in every look of a planet (2026-12-28). Found of 100 in the main look, then
  for the mean: CH4 at 60 ppm on L 98-59 c 28 and 40; on TOI-270 d DMS at 120 ppm 20 and 23, CO2 at 120 ppm 27 and 31,
  CH4 at 120 ppm 94 and 98; DMS at 60 ppm on K2-18 b 4 and 5. So the mean lost nothing in these five. But the height of
  a band is measured at the points of a spectrum. If each look on L 98-59 c gets its own 60 ppm in its own best air, the
  two others hold less CH4 than the main one: 55 and 84% of its share, and 45 and 41% of what it has above the clouds.
  Then the mean finds 18. And a gas that only one look shows is missed more often than the table says.
- **One fit for 100 noises.** The spectrum without noise is fitted once, and the guesses on the way are scored again
  for each noise. Against full fits of 324 spectra on six planets this gave the same answer, found or not, every time.
  With 400 more, in the five airs of K2-18 b, TOI-270 d and LHS 1140 b, 19 of 20 counts were the same and one was 9
  instead of 10 of 20. All 100 share the error of that one fit. On WASP-39 b, where it is largest, earlier runs at a
  line of 11.6 gave CO2 40, DMS 63 and DMDS 43 at 240 ppm where this one gives 42, 56 and 51 at that line. The count
  asks only whether the gas itself passes, not whether another gas would take its place.
- Turned upside down, the spectra of the seven planets without a find give none either (20 gases each). WASP-39 b,
  K2-18 b and TOI-270 d are left out.

**What it cannot see.** Temperature and mixture that change with height, patchy clouds, heavy air other than by a large share of
one of the 20 gases, night and day sides, lines of cool star spots, and every gas that is not in the library. DMS and DMDS rest on one laboratory spectrum each.

**Nitrogen is not in the model.** Hydrogen and helium fill up what the 20 gases leave. So where no gas is found, air that
is mostly nitrogen can be neither shown nor ruled out. The spectra of LHS 1140 b ([a hint at 2.3
sigma](https://arxiv.org/abs/2406.15136), section 2.3) and TRAPPIST-1 e ([nitrogen with traces of CO2 and
CH4](https://arxiv.org/abs/2509.05407)) still allow it. The report says so in every run.

The three planets with a find are another matter: their bands are too high for air that heavy. We gave the fits of the
main set of each planet an invisible gas of mass 28, and weighed "more than half of the air is that gas" against "less
than half", in a changed copy of the program (2026-12-28). The gas has the mass of nitrogen, and not its scattering or
collisions. The answer depends on which gases stand beside it, so here are both: only those that were found, and all of
the best model.

| Planet | ln B for more than half, beside the found gases | Beside the best model's gases |
|---|---|---|
| WASP-39 b | -75 (CO2, H2O, SO2) | -88 (and CO, H2CO) |
| TOI-270 d | -9 (CH4) | -14 (and CO2) |
| K2-18 b | -11 (CH4) | -15 (and CO2, DMS) |
| TRAPPIST-1 e | +0.3 (none) | +1.8 (H2CO) |
| the six others | +0.2 to +0.3 each (none) | not tried |

With other random draws and up to four times the live points, the numbers of these three planets that we ran again moved
by less than 2. The reviewer of pull request 120 did the same with a driver of their own, and found -83, -13 and -16
beside the found gases, -147, -27 and -24 beside the best model's, and the same +0.3 and +1.8 on TRAPPIST-1 e. So how
large these numbers are is uncertain. That heavy air fits the three planets with a find far worse is not.

Nitrogen as a second filler would need its collisions, its Rayleigh scattering, line widths in nitrogen, one more
unknown in every fit and all of this section measured again. And a search that asks which gas is needed would still
not show it, for nitrogen [has no strong lines of its own](https://arxiv.org/abs/1507.07945), only a band of colliding
pairs near 4.15 µm.

---

## 7. Suggested checks for the atmosphere channel

Stage A looks at a band, Stage B at a gas in a fit. "Gone" means that ln B for the gas falls below ln 99 = 4.6.

| Check | `Explained` when | `NotRun` when |
|---|---|---|
| Flat line | A: a flat line fits the band and the wavelengths beside it, in points half as wide as the band. B: no model beats a flat line by 4.6 | never |
| Another reduction | A: it contradicts the band (the difference has p < 0.01). B: ln B is below -1 with it, fitted without the spectra that were reduced only once | None is published, or it is too weak to tell |
| Another transit | A: as above. B: never | None is published, or (B) fewer than two show the gas alone |
| Doubted spectrum (B) | The gas is gone without the spectra whose noise or offset is in dispute | not listed if there are none |
| One odd point | The gas is gone without the point that carries it most | never |
| Binning | The gas is gone when every two neighbours are one point | A: only one binning published |
| Star | The gas is gone when the star may have spots and bright patches | B: in every other case. They glow like black bodies here, and real ones have bands. The review of pull request 13 put patches 200 to 300 K hotter, from PHOENIX star spectra, on a star of 3100 K whose planet has no air: H2CO came out at up to 14.9 |
| Cloud or haze | The gas is gone when haze is allowed | never |
| Detector offset | Never in Stage B: the fit that finds a gas frees the offset of each detector | A: one detector. A and B: nobody said which detectors made the spectrum |
| Detector slope or jump (B) | The gas is gone when each detector may have a slope or a jump of 50 ppm (1 sigma). That is an upper limit for NIRSpec's gratings and NIRISS from differences between published spectra, rounded up. MIRI gets 150, a best guess, and PRISM none ([note 27](27-errors-inside-a-detector.md)) | It is gone only if 200 ppm (MIRI 370) are allowed. Too few spectra were compared to rule that out, and for PRISM no size could be measured. Or nobody said which instrument took the spectrum |
| Another gas | A gas, or two together, fits within 1 in ln B in its place | One fits within the line of a find, or the literature names a stand-in that the library lacks (CS2 for CH3F and CH3Cl) |
| Source without life, one per known route | The rule in section 3.4 says so | Planet type or data are outside the rule |

The threshold of 1 in ln B for uniqueness is our judgement, based on the 0.61 sampler scatter in
section 1.2. Calibrate it by injection.

A check that leaves a gas standing (above 4.6) but under the line of a find says so in its text.

**Completeness:** mix a gas into the model of the planet's air, add the planet's own noise, and count how often it is found, as
Rathcke et al. (section 2.2) do. Results are in section 6.8.

## 8. What we could not verify

- Whether Aurora and SCARLET have public code.
- An explicit licence for NASA Exoplanet Archive spectra, petitRADTRANS tables, DACE tables or HITRAN
  files.
- The MAST product-listing service, which timed out.
- H2 collision opacity below 1 µm, and Rayleigh sources for gases other than H2.
- Our reading that R = 15,000 sampling, not the k-table, causes the CO2 mismatch in section 5.1.
- Anything behind a HITRAN login, including the original DMS files.
