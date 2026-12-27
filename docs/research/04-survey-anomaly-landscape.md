# 04: Survey searches and evidence scales

Written 2026-12-26. Covers searches of large non-radio surveys, target ranking, and how to grade
evidence. Words in this file follow [GLOSSARY.md](../../GLOSSARY.md).

How to read the claims:

- A link is the source. Numbers come from the paper's own text or LaTeX unless marked.
- **[computed]** means we calculated it here from the cited formula.
- **[secondary]** means we read it in a search excerpt or another paper, not in the original.
- **UNVERIFIED** means do not build on it yet.
- arXiv papers are cited as preprints. We did not check the review status of the 2026 ones.

## What this means for our design

**Build in this order.**

| # | Search | Why here | Main risk |
|---|---|---|---|
| 1 | **Waste heat**: Gaia + 2MASS + AllWISE | All inputs are public. The method, every cut and the final list are published, so it has the best known answers of any search here. | Background galaxies. Of seven published objects, two are explained by JWST, one by VLBI, and [only one is still called viable](https://arxiv.org/abs/2612.25796). |
| 2 | **Long dips and fading stars**: ZTF, then Gaia DR4, then Rubin alerts | Public data, [81 published dippers](https://arxiv.org/abs/2508.03964) as known answers, and a published completeness map. | About 90% of what passes the first cut is a camera or calibration fault. |
| 3 | **Odd single transits**: Kepler | [218 systems searched, zero left over](https://arxiv.org/abs/2312.07903). A clean null to reproduce. | Star spots and data gaps. |
| 4 | **Interstellar objects**: Minor Planet Center orbits | Tiny data, public. Few objects. | Outgassing explains 2I and 3I and is the leading idea for 1I. |
| 5 | **Learned anomaly ranking** | Useful only once channels 1 to 3 give it labelled junk. | Most outliers are faults: 68% in [one ZTF study](https://arxiv.org/abs/2012.01419). |
| 6 | **Roman bulge transits** | Public with no waiting period, but survey data had not appeared when we looked. | Nothing to test on yet. |

**Build alongside, because they are small pure functions with exact tests:** habitable-zone limits,
TSM/ESM, the HWO star list, the SETI Ellipsoid, and the trials correction. They choose where to look
first. They are never evidence.

**Do not build now:** single-exposure flashes from Rubin (satellite glints swamp them), 1950s plate
transients (disputed), Roman coronagraph biosignatures (contrast is too poor), or the Earth
Similarity Index as a ranking.

**Seven rules the evidence forces on us:**

1. **Contamination is counted against every star searched, not the stars that passed.** Blending
   lifts stars over the threshold. See [the JWST lesson](#the-jwst-lesson).
2. **"No contaminant found" is not `Survived`.** Two objects looked clean in archives and failed in
   JWST images. If the images are too coarse to see a blend, the check is `NotRun`.
3. **Star ids are `i64`.** A published table was silently rounded through a 64-bit float.
   See [the id trap](#the-id-trap).
4. **Channels stay separate**, as [ADR 0003](../adr/0003-channels-stay-separate.md) says. The
   literature backs this: see [combining evidence](#combining-evidence).
5. **Every detection states what would refute it**, before anyone looks further.
6. **Search the impossible direction too.** Stars with an infrared *deficit* measure the
   false-alarm rate for free.
7. **Pin known answers to Gaia DR3**, even though DR4 is out.

**Is anyone already doing this?** We found no single tested program that runs both kinds of search
over several telescopes. One very new project comes close in scope:
[rpinho/aliens](https://github.com/rpinho/aliens). See [section 7](#7-does-anyone-unify-this).

---

## 1. Waste heat and Dyson spheres

### Who did what

| Work | Sample | Result |
|---|---|---|
| [G-HAT II](https://arxiv.org/abs/1408.1134) | Method | Defines the AGENT energy budget that later waste-heat papers use |
| [G-HAT III](https://arxiv.org/abs/1504.03418) | ~1×10⁵ galaxies, WISE | None reprocess more than 85% of starlight. 50 are consistent with more than 50% |
| [G-HAT V](https://arxiv.org/abs/2608.12458) (2026) | 129 galaxies | 1,419 injections, sensitive down to 4–5% in quiet galaxies. Zero found. Fewer than 2.6% of galaxies host a 25% swarm (95%) |
| [Huang 2026](https://arxiv.org/abs/2601.07297) | 2MRS galaxies, WISE | At most 1.61×10⁻⁴ of nearby galaxies reprocess ≳21% of a Milky Way's light at ~300 K (95%) |
| [Hephaistos I](https://arxiv.org/abs/2201.11123) (2022) | Gaia DR2 + AllWISE | Upper limits only |
| [Hephaistos II](https://arxiv.org/abs/2405.02927) (2024) | ~5×10⁶ stars | 7 objects. **This is the one to reimplement** |
| [Contardo & Hogg](https://arxiv.org/abs/2403.18941) (2024) | 4,898,812 FGK stars | 53 objects, read as likely extreme debris disks |
| [Hephaistos III](https://arxiv.org/abs/2607.25701) (2026) | Spectra of the seven, plus 3 more | Ordinary M dwarfs, no sign of youth |
| [Hephaistos IV](https://arxiv.org/abs/2607.09460) (2026) | JWST images of D and E | Both are background galaxies |

### The model

From [Hephaistos II](https://arxiv.org/abs/2405.02927), equations 1 to 3. The swarm is a blackbody
of temperature `T_DS` that blocks a fraction `γ` of the star equally at all wavelengths.

```text
γ      = L_DS / L_star                                                (Eq. 2)
M_star = M_star,original − 2.5 log10(1 − γ)                           (Eq. 3)
M      = −2.5 log10( 10^(−M_star/2.5) + 10^(−M_DS/2.5) )              (Eq. 1)
```

`M_DS` is the swarm's magnitude in each filter: the blackbody at `T_DS`, scaled to `γ·L_star`, passed
through that filter's response curve.

**Tests [computed]:** dimming from Eq. 3 is 0.1144 mag at γ = 0.1, 0.7526 at γ = 0.5, 2.5 at γ = 0.9.

### The recipe

**Inputs.** Gaia DR3 joined through `allwise_best_neighbour`, `tmass_psc_xsc_best_neighbour` and
`tmass_psc_xsc_join`. Distances are Bailer-Jones 2021 geometric, under 300 pc. W3 and W4 must both be
detections, and WISE contamination flags must be clean.

**Templates.** 265 real main-sequence stars within 100 pc: M_G 0 to 13.6, about 2,800 to 12,500 K,
RUWE < 1.4, no infrared excess, all bands present, with a FLAME luminosity. Left out:

- giants: M_G < 4 and M_G < 7(BP−RP) − 3
- white dwarfs: M_G > 3(BP−RP) + 5
- stars brighter than the WISE saturation limits W1 8.1, W2 6.7, W3 3.8, W4 −0.4 (Vega)

**First grid.** 265 stars × 17 values of γ (0.1 to 0.9) × 49 temperatures (100 to 700 K) = 220,745
models. **Second grid**, for the final seven: 265 × 391 temperatures (10 to 400 K) × 60 values of γ
(10⁻⁴ to 0.4) = 6,216,900.

**Fit.** Take the model with the smallest root-mean-square error over the bands. It is *not* weighted
by measurement error. Keep RMSE ≤ 0.2 mag.

**Nebula filter.** A small image classifier on W3 cutouts, trained on 960 labelled images: accuracy
0.95, recall 0.975, precision 0.93 on 144 test images. The weights are not something we can
reproduce exactly, so this step will not match star for star.

**Further cuts.**

| Cut | Rule |
|---|---|
| Hα emission (young star) | reject if Gaia `ew_espels_halpha` < 0 at 3σ |
| Variable star | reject if G_var > 2 |
| Bad astrometry | keep RUWE ≤ 1.4 |
| Extended source | keep WISE `ext_flag` = 0 |
| Not a star | keep `classprob_dsc_combmod_star` > 0.9 |
| Weak | keep S/N > 3.5 in both W3 and W4 |
| By eye | look at the images |

G_var = [F′ · e(F) · √N] / [F · e′(F) · √N′]. F is G-band flux, e its error and N the number of
observations. Primed values are the median for stars of similar flux.

### Funnel (known answer)

| After | Stars left |
|---|---|
| Within 300 pc | ~5×10⁶ |
| W3 and W4 detected | ~3.2×10⁵ |
| Model fit | 11,243 |
| Nebula filter | 5,732 |
| Further cuts | 5,137 |
| S/N > 3.5 | 368 |
| By eye | **7** |

Of the 368: 328 blends, 29 irregular, 4 nebular, 7 kept. **Nine in ten were blends.**

### The ten objects, and where each stands

Ids are Gaia DR3. We checked photometry, distance and RUWE against the Gaia archive on 2026-12-26.
They agree with the paper, except that C's RUWE is 0.909 in the archive and 1.21 in print. All ten
keep the same id in Gaia DR4, with RUWE 0.97 to 1.06.

| | Gaia DR3 `source_id` | pc | T_DS (K) | γ | S/N W3/W4 | What we know now |
|---|---|---|---|---|---|---|
| A | 3496509309189181184 | 142.9 | 138±6 | 0.08±0.01 | 22.5/16.6 | Offset [radio source 4.9″ away](https://arxiv.org/abs/2405.14921). [Suggestive](https://arxiv.org/abs/2607.03619), not settled |
| B | 4843191593270342656 | 211.6 | 275±40 | 0.06±0.008 | 13.9/3.8 | Radio source at 0.4″. [Significant contamination](https://arxiv.org/abs/2607.03619) |
| C | 4649396037451459712 | 219.4 | 187±16 | 0.14±0.016 | 10.5/5.0 | [Near-infrared companion at 3.50″](https://arxiv.org/abs/2607.03619) |
| D | 2660349163149053824 | 211.5 | 178±20 | 0.16±0.03 | 10.4/4.8 | **Explained.** [JWST: galaxy at z≈0.9](https://arxiv.org/abs/2607.09460), consistent with a Hot DOG |
| E | 3190232820489766656 | 274.7 | 180±26 | 0.08±0.02 | 10.3/3.6 | **Explained.** [JWST: dusty galaxy at z≈0.4](https://arxiv.org/abs/2607.09460) |
| F | 2956570141274256512 | 265.0 | 137±16 | 0.03±0.008 | 5.7/4.5 | No contaminant found. [The only one still called viable](https://arxiv.org/abs/2612.25796) |
| G | 2644370304260053376 | 249.9 | 100±9 | 0.13±0.02 | 5.0/3.5 | **Explained.** [VLBI: radio-loud active galaxy](https://arxiv.org/abs/2501.05152) |
| H | 2437221214075471744 | 270.3 | 130±21 | 0.103±0.027 | 2.4/3.3 | Failed the original S/N cut. Marginal |
| I | 3854090071297359616 | 169.2 | 99±20 | 0.147±0.046 | 2.4/3.3 | Failed the original S/N cut |
| J | 651765552072217216 | 288.2 | 114±28 | 0.058±0.048 | 2.2/2.8 | Failed the original S/N cut. Marginal |

A to G are from [Hephaistos II](https://arxiv.org/abs/2405.02927), H to J from
[III](https://arxiv.org/abs/2607.25701). F being unexplained means only that nobody has looked closely
enough. It has no JWST data that we found.

AllWISE magnitudes (Vega), read from the archive, for a photometry fixture:

| | W1 | W2 | W3 | W4 |
|---|---|---|---|---|
| A | 11.993 | 11.807 | 10.023 | 6.811 |
| B | 14.017 | 13.636 | 11.140 | 9.030 |
| C | 14.434 | 14.193 | 11.260 | 8.457 |
| D | 13.805 | 13.523 | 10.663 | 7.821 |
| E | 13.427 | 13.175 | 10.892 | 8.393 |
| F | 12.752 | 12.680 | 11.728 | 8.498 |
| G | 12.954 | 12.835 | 11.508 | 8.273 |
| H | 13.783 | 13.731 | 12.165 | 8.495 |
| I | 13.459 | 13.259 | 12.316 | 8.489 |
| J | 12.657 | 12.616 | 11.940 | 8.275 |

### The JWST lesson

[Zackrisson et al. 2026](https://arxiv.org/abs/2607.09460) found galaxies about 1″ from D and E. WISE
blurs everything within about 6″ in W3 and 12″ in W4.

- Red galaxies of the right brightness number about 15,000 per steradian. That puts one within 3.25″
  of 1.2×10⁻⁵ of stars, or within 1″ of 1.1×10⁻⁶.
- Multiplied by 5×10⁶ stars, that is about **60 or 6 false objects expected**. Seven were found.
- Multiplied by the 3.2×10⁵ stars with W3/W4 detections, it looks negligible. That is the wrong
  sum, because the galaxy is what made the star detectable.

So the channel must report the expected number of blends next to the number found.

**Centroid shift is a useful check but not enough.** It gave no evidence for D and marginal evidence
for E, and both were blends.
[Ren et al. 2026](https://arxiv.org/abs/2607.03619) give the method: move the Gaia position to the WISE
epoch (~2010) with its proper motion, measure the W1 to W4 centroids, and use
σ ≈ FWHM/(2.355·S/N) with FWHM 6.1, 6.4, 6.5 and 12.0″. Compare the offsets with a Rayleigh
distribution built from clean control stars. They ended with 155 controls.

**The published densities disagree.** [Ren et al. 2024](https://arxiv.org/abs/2405.14921) use Hot DOGs at
9×10⁻⁶ per square arcsecond, which is about 117 per square degree **[computed]**. Hephaistos IV quotes
0.032 per square degree for bright ones, and needs at least 0.5. These are different brightness limits,
but do not copy either number without reading both papers.

### Contardo & Hogg: a data-driven second opinion

[Paper](https://arxiv.org/abs/2403.18941), [code and tables](https://github.com/contardog/NotATechnosignatureSearch).
It predicts infrared colour from other stars, so it needs no physical model.

- **Learn:** random forest (100 trees) predicts Ks−W1 and Ks−W2 from Gaia and 2MASS features. Eight
  folds, each trained on 12.5% of stars. Take the median of seven predictions. Typical error is 0.016
  and 0.023 mag.
- **Cut:** ΔW1+ΔW2 < −0.42 and each < −0.1. Error divided by the scatter of the 30 nearest neighbours,
  summed, < −23.59 and each < −5. Fold scatter < 0.01.

| After | Left |
|---|---|
| Error cut / neighbour cut | 385 / 339 |
| Both | 170 |
| Fold scatter | 127 |
| 5″ crowding | 87 |
| Merit > 4 | 87 |
| Proper motion | 78 |
| AllWISE and unWISE agree | 76 |
| Neighbour distance | 66 |
| Galactic latitude > 10° | 59 |
| Binaries | 55 |
| Duplicates | **53** |

- **Free false-alarm test:** the same cuts run on infrared *deficits*, which should not exist, gave 13
  against 127, so about 10% false. The later cuts removed all 13.
- **Injections:** 4.3 million (about 1,500 stars, 200 to 1,575 K). They test only the first three cuts.
- **Positive control:** Gaia DR3 3004530769758177280, a known extreme debris disk.

### The id trap

Hephaistos III's stellar table prints A as …181440, C as …459584 and D as …053952. Those are exactly
what the true ids become after passing through a 64-bit float **[computed]**. The Gaia archive returns
no rows for them. Parse ids as integers and add these three as a rejection test.

The same paper disagrees with Paper II on F (176 K, γ = 0.167, against 137 K, γ = 0.03). Our rough check
against the archive photometry fits Paper II and not Paper III. H and J are also printed with the same
TIC number. Use Paper II's values.

### Known-answer tests for this channel

1. Grid sizes 220,745 and 6,216,900.
2. The dimming values above.
3. A to G are recovered with T_DS and γ within the printed errors. They carry `Explained` for D, E and G.
4. The funnel: match the exact counts where cuts are exact, and state the difference where the nebula
   filter or eyeballing is involved.
5. H, I and J fail the S/N cut.
6. Contardo & Hogg's 53 rows, from their published CSV.
7. The three rounded ids are refused.

### New public data that helps

- **[Gaia DR4](https://arxiv.org/abs/2612.06191)**, released 2 December 2026 **[secondary]**: 2.8 billion
  sources with full time series. `dr3_neighbourhood` maps old ids to new. We found no WISE or 2MASS
  match tables in the DR4 schema, so keep the DR3 join. The new `gaia_source_environment` table has no
  rows for any of the ten objects. That is not evidence they are clean, since the contaminants are red.
- **[SPHEREx DR1](https://irsa.ipac.caltech.edu/Missions/spherex.html)** (November 2026): 0.75 to 5 µm
  spectra. An [unreviewed AI-made analysis](https://github.com/rpinho/spherex-hephaistos) reports
  contamination below 5 µm for A, B, D, E and G and none seen for F, H, I and J. Worth reproducing,
  not citing as settled.

---

## 2. Rubin-era searches

### What the public gets

From the [alert schema v11.2](https://github.com/lsst/alert_packet), the
[alert docs](https://prompt-products.lsst.io/products/alerts/index.html) and
[Rubin's data page](https://rubinobservatory.org/for-scientists/data-products/recent-data-releases):

| Product | Who can use it |
|---|---|
| Alerts, streaming since 24 February 2026 | Everyone, through brokers. No waiting period |
| Prompt catalogue (PPDB) contents, and solar-system data at the Minor Planet Center | Public. We did not test how an outsider queries the PPDB |
| Data Preview 1 and 2 (DP2 came out 15 December 2026) | Data-rights holders for two years |
| Images | Data rights. Alerts carry small public cutouts |

An alert fires on one ≥5σ change and carries up to 12 months of history.

| Field | Meaning, and the trap |
|---|---|
| `diaSource.psfFlux` | Flux in the **difference** image, in nJy. Not the star's brightness |
| `diaSource.scienceFlux`, `templateFlux` | Brightness in the visit and in the reference. Use these for a dip in percent |
| `midpointMjdTai` | Mid-exposure time in **TAI**, not UTC |
| `reliability` | 0 to 1, a learned guess that the change is real |
| `isNegative`, `isDipole` | Fading, or a bad subtraction |
| `glint_trail`, `trailLength`, `pixelFlags_streak` | Satellite vetoes |
| `prvDiaForcedSources` | Measured flux even when nothing was detected. Essential for fading stars |
| `diaObject` | Has **no parallax or proper motion** in v11.2. Join to Gaia |
| `ssObject` | **Not in the packet.** `ssSource` and `mpc_orbits` are. The docs text suggests otherwise, so trust the schema |

| Search | Public alerts enough? |
|---|---|
| Dips and fades | Yes for a trigger. Long baselines need ZTF or Gaia |
| Vanished stars | Partly. Proving absence needs forced photometry and images |
| Ellipsoid | Yes, with Gaia distances |
| Interstellar objects | Yes, with Minor Planet Center orbits |
| Transit shapes | No. Too few points per night |
| Sub-second flashes | No. The exposure averages them away |

### SETI Ellipsoid

**Idea:** someone who saw supernova 1987A might signal us at that moment. The light from star and
supernova then reaches us together only from stars on an ellipsoid with Earth and the supernova at its
foci. ([Davenport 2022](https://arxiv.org/abs/2206.04092), Eq. 1.)

```text
crossing delay after we saw the event:  t = (d1 + d2 − D) / c
  d1 = Earth to star,  d2 = star to supernova,  D = Earth to supernova
stable form:  c·t = d1 + (d1² − 2·D·d1·cosθ) / (d2 + D)
```

Use the stable form. The first subtracts numbers near 168,000 to get one near 10.

**Tests [computed]**, D = 51.4 kpc = 167,644.378 ly:

| d1 (ly) | θ between star and supernova | delay (years) |
|---|---|---|
| 10 | 90° | 10.0003 |
| 10 | 180° | 20.0000 |
| 100 | 30° | 13.4049 |
| 100 | 60° | 50.0224 |
| 100 | 90° | 100.0298 |

**Published numbers for SN 1987A:**

- [Davenport 2022](https://arxiv.org/abs/2206.04092) (331,000 stars, 51.4±1.2 kpc): 134 stars within 0.1 ly
  of the ellipsoid in mid-2022, about 734 crossing each year, 5,658 crossed during Gaia. No compelling
  alerts.
- [Nilipour 2023](https://arxiv.org/abs/2308.00066) (51.5±1.2 kpc): 465 stars with Gaia light curves, within
  0.1 ly, using four supernovae.
- [Cabrales 2024](https://arxiv.org/abs/2402.11037): 32 TESS stars with timing known to better than half a
  year. No anomalies. Star distance dominates the error (0.193 ly).

**Seto scheme** ([Nilipour 2023](https://arxiv.org/abs/2308.00066)): fixes the sky direction instead of the
distance.

```text
τ = c·t_E / D        θ± = π/4 ± arccos( (1 + τ)/√2 )        closes at τ = √2 − 1
```

For SN 1987A at 2026.985: τ = 2.37628×10⁻⁴, θ− = 0.0136°, θ+ = 89.9864° **[computed]**. For SN 1054 the paper
says the window closes near the year 3620. We get 3661 from the printed 1.93 kpc, so do not use that
one as a test until it is explained.

**Limits.** This picks when to look at a star. It detects nothing by itself, and searching many
supernovae and many stars multiplies the trials. For Rubin, about 90% of stars are too faint for a
precise Gaia distance, so [Gallay 2025](https://arxiv.org/abs/2506.14744) do not expect it to be the most
productive method.

### Dips and fading stars

[Tzanidakis et al. 2025](https://arxiv.org/abs/2508.03964) is the one to reproduce. It searched 63 million FGK
stars in ZTF.

1. At least 50 points in both g and r.
2. Deviation δᵢ = (mᵢ − R)/√(σᵢ² + S²), with R and S the biweight centre and scale (Eq. 1).
3. Peaks with δ > 3, at least 50 detections apart, matched in g within two days.
4. A score built from depth, width, number of points and fit quality (Eq. 2). Read it from the PDF. Our
   text extraction mangled it. It favours symmetric dips, which matters if odd shapes are the goal.
5. Keep log₁₀(score) > 3, at least 3 points in the dip, skewness > 0.6.

**Funnel:** 63 million → 57,729 → 21,607 → **81**. Dips per star: 62 have one, 11 two, 8 three.
**Completeness:** about 100% for dips over 50 days and 40% deep, only 20 to 60% near 10 days.
Dust orbiting the star is the authors' favoured cause.

For Rubin, [Gallay 2025](https://arxiv.org/abs/2506.14744) cut about 1 million alerts a night to fewer than 20
objects, then asked for ≥100 past points and a Kolmogorov-Smirnov p < 0.05.

### Odd transit shapes and megastructures

- [Arnold 2005](https://arxiv.org/abs/astro-ph/0503580): non-round objects give different light curves.
  Seeing it takes about 10⁻⁴ precision for a Jupiter-size object. Rings and oblateness can look alike.
- [G-HAT IV, Wright et al. 2016](https://arxiv.org/abs/1510.04606): ten signs that would set a structure
  apart, and the natural cause of each. **This is our ready-made list of checks.** Dust from a
  disintegrating planet gives a sharp ingress and slow egress, as in KIC 12557548. Dust also dims blue
  light more than red, so depth by colour is the key test.
- [Zuckerman 2024](https://arxiv.org/abs/2312.07903): 39,879 single transits in 218 Kepler
  systems. Flags at 3σ and 5σ in depth and timing. Every flag was explained. Limit: under 2.99 in 218,
  about 1.4%, at 95%.

### Vanishing stars

| Study | Result |
|---|---|
| [Villarroel 2020](https://arxiv.org/abs/1911.05068) | 600 million objects → ~150,000 mismatches → ~24,000 inspected → ~100 red points seen once |
| [Solano 2022](https://arxiv.org/abs/2206.00907) | 298,165 sources seen only on 1950s plates. 288,770 matched elsewhere, 3,592 plate faults, 5,399 unidentified. **None** seen in two epochs and then gone |

The claim that plate flashes were objects in orbit is **contested**.
[Watters et al. 2026](https://arxiv.org/abs/2601.21946) find no significant Earth-shadow deficit and no
nuclear-test link after normalising by observing days. The [original team replies](https://arxiv.org/abs/2602.15171)
that the critique used a skewed subset. Leave it out. For our own fading search, require a source to
be present in at least two epochs before it can count as missing.

### Satellite glints

| Source | Rate |
|---|---|
| [Corbett 2020](https://arxiv.org/abs/2011.02495) | 1,800 (+600/−280) per hour over the sky. Predicts about 1.3 per Rubin night |
| [Karpov & Peloton 2023](https://arxiv.org/abs/2310.17322) | Up to 80,000 per hour over the sky, reaching fainter. At least 20% of isolated one-frame ZTF events |
| [Nir 2021](https://arxiv.org/abs/2011.03497) | 30 to 40 per square degree per day near the equator |

The fainter estimate implies about 19 per hour in a Rubin field **[computed, taking a 9.6 square degree
field]**, far above 1.3 a night. Use neither as a constant. Two rules follow:

- One detection in one exposure is never more than `Unvetted`.
- Flash searches belong **inside Earth's shadow**, where satellites cannot glint. Nir 2021 used that to
  limit real flashes to 0.052 per square degree per day.

A claimed flash from a distant galaxy, GN-z11, is
[plausibly a satellite](https://arxiv.org/abs/2102.04466).

### Interstellar objects

| Object | Oddity | Where it settled |
|---|---|---|
| 1I/ʻOumuamua | Acceleration 4.92×10⁻⁶ m/s² at 1 au, falling as 1/r² ([quoted from Micheli 2018](https://arxiv.org/abs/2103.08788)) **[secondary]**, with [no gas or dust detected](https://arxiv.org/abs/2304.00568) | Natural models exist ([hydrogen from water ice](https://arxiv.org/abs/2303.13698), [nitrogen ice](https://arxiv.org/abs/2103.08788)) but none is agreed. It cannot be seen again |
| 2I/Borisov | None | A comet rich in CO ([review](https://arxiv.org/abs/2304.00568)) **[secondary]** |
| 3I/ATLAS | Acceleration is [real and robust](https://arxiv.org/abs/2603.00782) | A comet. [CO outgassing explains it](https://arxiv.org/abs/2511.07450) |

Radio searches of 3I found nothing:
[Allen Array](https://arxiv.org/abs/2512.18142) (10 to 110 W),
[Green Bank](https://arxiv.org/abs/2512.19763) (0.1 W),
[FAST](https://arxiv.org/abs/2603.19023) (0.003 W).

**Lesson from 3I:** the fitted acceleration depends on the model and on which dates are used. Solutions
from split arcs disagree by ≳4σ, so the formal errors are too small. A channel must fit several models.

[Davenport 2025](https://arxiv.org/abs/2508.16825) lists four things to check: path, colour, shape,
transmissions. Reflected light falls as r⁻⁴ and a lamp as r⁻². Always check for our own hardware first:
the WIND spacecraft was once catalogued as an asteroid.

---

## 3. Roman

**Status.** [Launched 30 August 2026](https://www.stsci.edu/roman/news-and-events/news). Data has
[no proprietary period](https://www.stsci.edu/contents/newsletters/2026-volume-43-issue-01/roman-delivering-data-that-unlocks-discovery),
[as NASA also states](https://science.nasa.gov/mission/roman-space-telescope/frequently-asked-questions/).
Survey science is reported to start by 1 January 2027, from a news site only: UNVERIFIED.

| Idea | Verdict |
|---|---|
| **Transits in the bulge survey** | Worth preparing. [Wilson 2023](https://arxiv.org/abs/2305.16204) predicts 60,000 to 200,000 planets, of which 7,000 to 12,000 are under 4 R⊕. Stars are faint, so expect blends and little follow-up. Final cadence UNVERIFIED |
| **Coronagraph biosignatures** | No. It is a technology demonstration reaching about 3×10⁻⁸ for Jupiter-size targets. An Earth twin needs about 10⁻¹⁰ ([NASA slides](https://ntrs.nasa.gov/api/citations/20250005280/downloads/dsirbu_camos_2025_share.pdf?attachment=true)) |
| **Atmospheric pollution (NO₂)** | Not with Roman. The [published study](https://arxiv.org/abs/2102.05027) assumed a 15 m telescope and about 400 hours |
| **Earth Transit Zone field** | [Proposed](https://asd.gsfc.nasa.gov/roman/white_papers/2023/060_Kerins_GBTDS.pdf): watch stars that could see Earth transit. We found no sign it was adopted |

We found no arXiv paper on near-infrared technosignatures designed for Roman. That is a gap in the
literature or in our search.

---

## 4. Anomaly detection

| Study | Method | Yield |
|---|---|---|
| [SNAD, ZTF DR3](https://arxiv.org/abs/2012.01419) | Four outlier algorithms, 2.25 million objects | 277 outliers: **188 bogus (68%)**, 66 known, 23 uncatalogued |
| [Ishida 2019](https://arxiv.org/abs/1909.13260) | Active anomaly discovery, against plain isolation forest | About 80% more true anomalies on real data |
| [Astronomaly](https://arxiv.org/abs/2010.11202) | Active learning on images | About twice as many in the first 100 |
| [Astronomaly at scale](https://arxiv.org/abs/2309.08660) | ~4 million galaxies | 1,635 anomalies in the top 2,000. Without a person labelling, it was not enough |
| [SNAD PineForest](https://arxiv.org/abs/2507.06217) | Active forest ([code](https://arxiv.org/abs/2410.17142)) | 400 inspected → 6 new variables |
| [Fink, first year](https://arxiv.org/abs/2603.29511) | Top 10 a night to experts | 33 supernovae, 9 dwarf novae, 2 others |

**No method wins everywhere.** A [2026 comparison](https://arxiv.org/abs/2609.36096) counted true anomalies in
the first 100:

| | Protege | PineForest | Astronomaly |
|---|---|---|---|
| Light curves | 83 | 78 | 38 |
| Euclid images | 19 | 70 | 29 |

**What to copy:**

- Start with a plain isolation forest, then an active one trained on people's labels.
- Fix the human budget first, such as 10 a night, and report **purity at that budget**.
- Remove known camera faults before ranking.
- Test by injection, and keep a random sample of what was thrown away.
  [Breakthrough Listen's 2026 paper](https://arxiv.org/abs/2610.04449) recommends both, and warns that
  recovering simulated signals does not prove sensitivity to everything.
- An anomaly score is a queue position. It is not a probability, and it never sets `Status`.

---

## 5. Ranking targets

### Habitable zone

[Kopparapu et al. 2014](https://arxiv.org/abs/1404.5292), Table 1. Valid for 2,600 to 7,200 K.

```text
x = Teff − 5780
S_eff = S0 + a·x + b·x² + c·x³ + d·x⁴
distance (au) = sqrt( (L/L_sun) / S_eff )
```

| Limit | S0 | a | b | c | d |
|---|---|---|---|---|---|
| Recent Venus | 1.776 | 2.136e-4 | 2.533e-8 | −1.332e-11 | −3.097e-15 |
| Runaway greenhouse, 1 M⊕ | 1.107 | 1.332e-4 | 1.58e-8 | −8.308e-12 | −1.931e-15 |
| Runaway greenhouse, 5 M⊕ | 1.188 | 1.433e-4 | 1.707e-8 | −8.968e-12 | −2.084e-15 |
| Runaway greenhouse, 0.1 M⊕ | 0.99 | 1.209e-4 | 1.404e-8 | −7.418e-12 | −1.713e-15 |
| Maximum greenhouse | 0.356 | 6.171e-5 | 1.698e-9 | −3.198e-12 | −5.575e-16 |
| Early Mars | 0.32 | 5.547e-5 | 1.526e-9 | −2.874e-12 | −5.011e-16 |

**Tests [computed]:** S_eff, with the Sun's distance in au in brackets.

| Teff | Recent Venus | Runaway, 1 M⊕ | Max greenhouse | Early Mars |
|---|---|---|---|---|
| 5780 | 1.7760 (0.7504) | 1.1070 (0.9504) | 0.3560 (1.6760) | 0.3200 (1.7678) |
| 3300 | 1.4881 | 0.9275 | 0.2411 | 0.2167 |
| 2600 | 1.4645 | 0.9129 | 0.2228 | 0.2002 |
| 7200 | 2.0797 | 1.2964 | 0.4356 | 0.3916 |

These check our arithmetic, not the paper. Do not use the [2013 coefficients](https://arxiv.org/abs/1301.6674):
the 2014 paper corrects a water-vapour error, and the 2013 numbers exist in more than one version.
The 2013 text does give a known answer for *that* version: 0.99 au (moist greenhouse) and 1.70 au
(maximum greenhouse) for the Sun.

### TSM and ESM

[Kempton et al. 2018](https://arxiv.org/abs/1805.03671). Radius and mass in Earth units, star radius in Sun
units.

```text
TSM = scale · Rp³·Teq / (Mp·Rs²) · 10^(−mJ/5)
Teq = Ts · sqrt(Rs/a) · (1/4)^(1/4)
ESM = 4.29e6 · B(7.5µm, 1.10·Teq)/B(7.5µm, Ts) · (Rp/Rs)² · 10^(−mK/5)
```

| Rp (R⊕) | < 1.5 | 1.5–2.75 | 2.75–4 | 4–10 |
|---|---|---|---|---|
| scale | 0.190 | 1.26 | 1.28 | 1.15 |
| suggested TSM cut | 12 | 92 | 84 | 96 |

The table's scales and cuts are for the general sample. For small temperate planets (under 2 R⊕, 0.2 to 2
times Earth's starlight) the paper uses a scale of **0.167** (footnote of its Tables 2 and 3) and a cut of
TSM 10 (section 4.2).

If mass is unknown: 0.9718·R^3.58 below 1.23 R⊕, and 1.436·R^1.70 from 1.23 to 14.26.

**Known answer:** GJ 1132 b, published ESM **7.5**. With Rp/Rs = 0.0455, a/Rs = 16.54, Ts = 3270 K and
mK = 8.322 ([2MASS via Gaia archive](https://gea.esac.esa.int/archive/)) we get **7.49**, with Teq 568.5 K
**[computed]**.

TSM reproduces too, once the inputs are the unrounded ones of the papers Kempton et al. cite **[computed]**:

| Planet | Ours | Printed | Inputs |
|---|---|---|---|
| LHS 1140 b | 9.796 | 9.8 | R* = 0.186 and Teq = 230 K from [Dittmann et al. 2017](https://arxiv.org/abs/1704.05556); 1.727 R⊕, 6.98 M⊕ and J = 9.612 from [Ment et al. 2018](https://arxiv.org/abs/1808.00485) |
| TRAPPIST-1 f | 23.32 | 23.3 | R* = 0.117 and 1.045 R⊕ from [Gillon et al. 2017](https://arxiv.org/abs/1703.01424); 0.69 M⊕ and starlight 0.36 as printed by Kempton et al. |

From the rounded inputs of Table 2 they come out at 9.03 and 22.5. Two details do not follow from the papers
alone. Gillon et al. give TRAPPIST-1 f 0.68 M⊕ and starlight 0.382, which would make its TSM 24.0. And the mass of
1.05 M⊕ that Table 3 prints for it is not the one used: the rule in the text gives 1.17, and with that the TSM is
13.8 against a printed 13.7. The 20 simulated planets of Tables 2 and 3 agree within the rounding of their inputs.

**Trap:** `Tp` in their Table 4 is already the dayside temperature, 1.10·Teq. Multiplying it by 1.10 again
makes the ESM 15 to 36% too high. Used as it is, it gives 20 of the printed ESMs within about 4%
**[computed]**.

### Habitable Worlds Observatory stars

[Mamajek & Stapelfeldt 2024](https://arxiv.org/abs/2402.12414): 164 stars, chosen from about 800.

| Tier | Inner angle | Planet Rc | Contrast | Companions allowed | Stars |
|---|---|---|---|---|---|
| A | 83 mas | ≤ 30.5 | ≥ 4×10⁻¹¹ | beyond 10″ | 47 |
| B | 72 mas | ≤ 31.0 | ≥ 4×10⁻¹¹ | beyond 5″ | 51 |
| C | 65 mas | ≤ 31.0 | ≥ 2.5×10⁻¹¹ | beyond 3″ | 66 |

```text
r = 1 au · sqrt(L/L_sun)          θ(mas) = 1000 · sqrt(L/L_sun) / d_pc
C = p·φ(α)·(Rp/r)²                φ(α) = ( sin α + (π − α)·cos α ) / π
```

**Known answer:** for C = 2.5×10⁻¹¹, albedo 0.2, 1 R⊕, α = 90°, the paper gets L = 4.6287 L☉. We get 4.6288:
the paper takes 6378 km for Earth's radius, we take 6378.1 **[computed]**.

**Not reproduced:** the paper's tiers count how many of twelve cases (two planet sizes, three orbits, two
phases) a star passes. From the archive's columns, using the full separation, 8 stars pass all twelve in tier A
where the paper names 7; the extra one is 107 Piscium. Using the projected separation gives the 7, but then 3 of
the 164 stars pass fewer than six **[computed]**. We therefore print the paper's own tier and do not work it out.

### Traps in the archive's planet table

Counted in `pscomppars` on 2026-12-27 **[computed]**:

- 1,557 of 6,488 radii were not measured. The archive worked them out from the mass and says so only in
  `pl_rade_reflink` ("Calculated Value"). Masses with `pl_bmassprov` = "M-R relationship" are the reverse.
- 46 values of `pl_insol` are exactly 0, meaning unknown.
- 1,329 values of `pl_insol` were worked out by the archive from the star's luminosity and the orbit. Only
  `pl_insol_reflink` says so.
- Some published `pl_insol` contradict the star's luminosity over the orbit squared: 0.75 against 1.23 for
  Kepler-1649 c, 131.8 against 19.0 for TOI-270 b, and 0.0003 against 0.44 for TOI-6478 b. We asked the star's radius
  and temperature, with the same orbit, which is nearer. Without a published error, `pl_insol` loses 268 of 306
  times. With one, it is close to a toss-up: it loses 294 of 524. So a published value wins only when it has an
  error, and the range always covers both.
- 3,149 eccentricities are exactly 0 without an error. That is usually a paper's assumption, not a measurement. 1,074
  are missing and 300 are only a limit.

The larger community list, [TSS25](https://arxiv.org/abs/2509.20544), has tiers of 164, 495 and 12,285 stars.
A [2026 paper](https://arxiv.org/abs/2606.04105) ranks the 164 by chance of hosting a temperate rocky planet.

### Earth Similarity Index: display at most

[Schulze-Makuch et al. 2011](https://phl.upr.edu/projects/earth-similarity-index-esi), as given by the
Planetary Habitability Laboratory. We did not get the original paper.

```text
ESI = product over properties of ( 1 − |x − x0|/(x + x0) )^(w/n)
```

Weights: radius 0.57, density 1.07, escape velocity 0.70, surface temperature 5.58, with x0 = 1, 1, 1 and
288 K ([table](https://arxiv.org/abs/1702.03678)). We re-derived all four from the published ranges and a
threshold of 0.8 **[computed]**.

Why not to rank with it:

- The authors' own lab says it is ["not a direct measure of habitability"](https://phl.upr.edu/projects/earth-similarity-index-esi).
- Temperature dominates, and nobody has measured a surface temperature for these planets.
- Sources disagree on Mars: 0.70 or 0.73. Changing Mars from 227 to 240 K moves our result from 0.697 to
  0.727 **[computed]**, which would cover the gap.

---

## 6. Grading evidence

### Three scales, three questions

| Scale | For | Shape |
|---|---|---|
| [Rio 2.0](https://doi.org/10.1017/S1473550418000162) | Technosignature claims, for the public | A number, 0 to 10 |
| [CoLD](https://doi.org/10.1038/s41586-021-03804-9) | Biosignature claims | Seven steps |
| [London](https://londonscale.elte.hu/almar.pdf) | Life beyond Earth | A number, 0 to 10 |

### Rio 2.0, in full

[Forgan et al. 2019](https://doi.org/10.1017/S1473550418000162), and its
[calculator](https://dh4gan.github.io/rioscale2).

```text
R = Q · δ        δ = 10^((J − 10)/2)        J = A + B + C − 20
```

Two points of J are a factor of ten. **Tests:** J = 10 → 1, J = 8 → 0.1, J = 6 → 0.01.

**Q, the consequences** (add three parts, never below 0):

| Distance | | Contact possible? | | Do they know of us? | |
|---|---|---|---|---|---|
| under 1 light-day | 4 | two-way already | 4 | certainly | 2 |
| light-days to light-years | 3 | reply within 20 years | 3 | possibly | 1 |
| up to tens of ly | 2 | could study artefacts | 2 | almost certainly not | 0 |
| hundreds to thousands of ly | 1 | none | 0 | extinct | −1 |
| further or unknown | 0 | | | | |

**A, is it real?** 6 if there is >10% doubt that it happened, and stop. Otherwise 7, plus 0 seen once, 1 a
few times, 2 repeated by others, 3 routine. Take off 1 if the claimants had predicted it.

**B, is it the instrument?** 0 if it looks like a known fault, and go to C. Otherwise 7, plus 0 experts not
asked, 1 about 90% likely instrumental, 2 even odds, 3 under 10%.

**C, is it natural or ours?** A hoax sets J = 0. Otherwise 1, plus 0 natural or not asked, 1 common
phenomenon, 3 rare, 6 no known explanation, 8 only technology fits, 9 contains a message or artefact.

Under this scale nothing so far, including the Wow! signal, scores above 1.

### CoLD

[Green et al. 2021](https://doi.org/10.1038/s41586-021-03804-9), shortened:

1. Detect a signal known to come from biology.
2. Rule out contamination.
3. Show biology could make it in that environment.
4. Show all known non-biological sources are implausible there.
5. Find an additional independent signal.
6. Rule out the alternatives proposed after the announcement.
7. Independent follow-up of predicted behaviour.

A result can move back down.

### London

LSI = Q·δ. Q adds life form (1 to 5), evidence type (1 to 6), method (1 to 5) and distance (1 to 4). δ runs
from 0 to 0.5. **Test [secondary]:** the meteorite ALH 84001 scores (2+2+4+4) × 0.3 = 3.6. We do not need
this one.

### Five questions, and a better version

The [2022 community report](https://arxiv.org/abs/2210.14293) asks: is the signal real, is it identified, are
there non-living sources, would life do this here, and are there independent lines of evidence?

[Haqq-Misra, December 2026](https://arxiv.org/abs/2612.31440), applied these to eleven claims from 1906 to
2024, **both biosignatures and technosignatures**. None passed on ruling out non-living sources or on
independent evidence. Claims with the same answers ended differently, so the paper rewrites three questions:

- Which non-living sources were **named and tested**?
- What observation would **refute** this?
- Did the life hypothesis make a prediction that **could have failed**?

These sort claims into *refuted*, *testable* and *stranded* (no decisive test exists now).

**This fits our types.** Our `Check` list already answers the first. The other two are worth adding to a
detection: a required "what would refute this" text, and a "can it be observed again" flag. That changes
`evidence/`, so it needs its own PR.

### Combining evidence

**Refuse to multiply across channels.** [ADR 0003](../adr/0003-channels-stay-separate.md) stands:

- Bayesian frameworks exist, for [biosignatures (Catling 2018) and technosignatures (Lingam 2023)](https://arxiv.org/abs/2612.31440),
  but the prior is subjective, and so is the chance of the data given life.
- Two channels can share one fault. Both a radio source and an infrared excess can come from the same
  background galaxy. For Hephaistos G, and probably B, the second "independent" signal was the
  *explanation*.
- Rio's own terms are deliberately not independent, so multiplying Rio scores means nothing.

**Do combine these, inside one channel:** repeat observations of one source with the same statistic, and
the counts used for a limit.

**Across channels, show them side by side:** what was seen, what could have been seen, what was never
looked at. A match in position and time between channels is a reason to look again. It earns a new check,
not a higher score.

**Look elsewhere.** Three levels, all to be stated:

1. *Within one search.* For N independent places, global p = 1 − (1 − p)^N. For 5×10⁶ stars, a 1% global
   chance needs local p = 2.0×10⁻⁹ **[computed]**.
2. *When neighbouring trials overlap*, use [Gross & Vitells 2010](https://arxiv.org/abs/1005.1891), Eq. 3. For one
   degree of freedom:

   ```text
   P(max > c)  ≤  P(χ²₁ > c) + N(c0) · exp( −(c − c0)/2 )
   ```

   N(c0) is the mean number of upward crossings of a low level c0 in noise-only runs. The paper's example has
   N(0.5) = 4.34. At a local 5σ (c = 25) that gives 2.13×10⁻⁵ against a local 5.73×10⁻⁷, a factor of 37
   **[computed]**. Their large-c formula (Eq. 12) gives 36.
3. *Across channels and re-runs.* Publish how many searches were run, including the ones that found nothing
   and the thresholds that were changed.

**Injection-recovery**, as good papers do it:

- Inject into real data, before the first cut, and run the **whole** chain.
  [Contardo & Hogg](https://arxiv.org/abs/2403.18941) tested only three of their cuts and say so.
- Report a map over signal parameters, not one number.
- Inject shapes the score dislikes, too.
- Zero found gives a limit: rate < 3.00 / (stars × completeness) at 95%.
- Completeness covers only the kinds of signal injected.

**Cautionary case, K2-18 b.** [Stevenson et al. 2025](https://arxiv.org/abs/2508.05961) re-reduced the public JWST
data. How the wavelengths were binned changed the answer, and 87.5% of retrievals with their preferred
binning did not favour DMS/DMDS. They find no statistically significant evidence for biosignatures. So
vary the reduction choices and report how many agree.

### What to do after a detection

The [IAA Declaration, 2026 update](https://iaaspace.org/wp-content/uploads/iaa/Scientific%20Activity/iaasetideclaration.pdf),
dated 1 June 2026, replaces the 2010 text
([committee page](https://iaa-seti-committee.github.io/)). It covers technosignatures only.

| It asks for | So we should |
|---|---|
| Checks by other teams on other instruments | Export a bundle someone else can run |
| Prompt notice when a reported candidate is ruled out | Keep rejected detections public, with the reason |
| Speculation labelled as such | Never print above `FollowUp` |
| Data, methods and code published. Two or more archives in different places, open formats | Pin URL and SHA-256, and archive outside GitHub |
| Tamper-proof records | Append-only log of runs |
| Report confirmed cases to the UN, IAU and others. No reply before consultation | Leave to people. The software sends nothing |

---

## 7. Does anyone unify this?

| Project | Covers | Missing, for our purpose |
|---|---|---|
| [Breakthrough Listen](https://arxiv.org/abs/2610.04449) | Radio, plus optical light curves and interstellar objects | Technosignatures only. The paper calls its diagram a shared pattern "rather than a single deployed pipeline". LLM vetting is early-stage |
| [COSMIC](https://arxiv.org/abs/2501.17997) (SETI Institute, VLA) | Radio. Over 950,000 pointings by September 2024. First search: 511 stars, nothing | One telescope, one signal type |
| [LaserSETI](https://www.seti.org/news/laserseti-stations-in-saudi-arabia/) | Optical flashes. Five locations | We found no published search result or limit |
| [PANOSETI](https://arxiv.org/abs/2610.41775) | Nanosecond optical flashes. The Palomar array also does gamma rays | Its own hardware. No survey data |
| [Galileo Project](https://arxiv.org/abs/2411.07956) | Objects in Earth's sky, from its own cameras | Not archival astronomy |
| [Technosearch](https://technosearch.seti.org/) | A list of past searches | A bibliography, not a search |
| [NExSS](https://science.nasa.gov/wp-content/uploads/2024/08/26-nexss-pac.pdf) | A NASA research network with both biosignature and technosignature groups | People, not software. We found no shared platform **[secondary]** |
| exoplanet.eu | Planet catalogue | Any technosignature or biosignature product: UNVERIFIED |
| [Vidal et al. 2026](https://arxiv.org/abs/2605.21093) | Review arguing for joining the two fields | Says it should happen. Gives a planning template |
| [rpinho/aliens](https://github.com/rpinho/aliens) | **Closest.** 45 AI-assisted studies, both kinds of signature, many archives, blind Earth-as-a-planet controls. Reports 0 confirmed signals | See below |

**About rpinho/aliens.** The repository was created on 15 December 2026, MIT licence. It says it is not
externally peer reviewed. It has frozen plans, positive controls and upper limits, which are the right
habits. From its README it is an index of separate studies rather than one program. We read the README
and one sub-README, not the code or reports. Before we claim to be first at anything, someone should read
it properly. Its results are also good cross-checks for ours.

**What we did not find in any of them:**

1. One tested program, where each channel returns the **same evidence type**.
2. A page per star showing what every channel saw, could have seen, **and never looked at**.
3. Published answers re-checked automatically on every code change.
4. Completeness required before a null can be reported.
5. "This check could not run" recorded as its own outcome.

This is an absence in our search, not proof. Say "we know of no" and never "the first".

---

## What we could not verify

- Roman: survey start date, final bulge cadence, which bulge fields were adopted.
- Gaia DR4: how to fetch epoch photometry in bulk. ESA's page, as excerpted, lists it through DataLink.
- The 30σ significance often quoted for 1I's acceleration. We did not open Micheli 2018.
- The original ESI and London papers. We used the authors' web page and slides.
- Whether Kopparapu 2013's published erratum matches the arXiv coefficients. We avoid them instead.
- The Hot DOG surface density at the faintness that matters for waste heat.
- LaserSETI's current camera count, and any flash limits.
- Rio 2.0's calculator source code. We used the paper and did not compare the two.
