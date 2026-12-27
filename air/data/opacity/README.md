# How strongly gases absorb

One file for each gas, 194,432 bytes, made by `make_tables.py` from published tables that are too large to keep here
(389 MB each). `air/library.blood` holds the SHA-256 of each file here.

## Where they come from

The first fourteen are ExoMolOP k-tables for petitRADTRANS: Chubb et al. 2021
([arXiv:2009.00687](https://arxiv.org/abs/2009.00687)), [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). Cite that paper and
the line list.

| File | Zenodo record | Line list | SHA-256 of the input |
|---|---|---|---|
| `H2O.k16` | [5722861](https://zenodo.org/records/5722861) | POKAZATEL | `adf7aef2769ce4c652130d682e36d302e789df78da6ac96c2f55a5c204e47757` |
| `CO2.k16` | [5716786](https://zenodo.org/records/5716786) | UCL-4000 | `88f93904d3fd1fd4af4f6e5848371a850d212196f3ac0f550e06553f5970786d` |
| `CH4.k16` | [5716864](https://zenodo.org/records/5716864) | YT34to10 | `5bfcfd23b94cb961f8ffd609a6c06f0508c6a1940e001787426da2914ec246d6` |
| `CO.k16` | [5716770](https://zenodo.org/records/5716770) | Li2015 | `1334f9d3cc4c2f8d0cde2950aafc7a7ac3e03e942d4f2ce65dad2eeff0c60b8b` |
| `SO2.k16` | [5716834](https://zenodo.org/records/5716834) | ExoAmes | `9ee120820160062d66039de44b37d814349164d56987434663b048cdb5312862` |
| `NH3.k16` | [5716876](https://zenodo.org/records/5716876) | CoYuTe | `cdaeab48044591694077f38e968660e2f3dadb138b0b0f793943fb10864fe418` |
| `HCN.k16` | [5716828](https://zenodo.org/records/5716828) | Harris | `bf94567c6663e8cebe6707703560e07db0f3bb586558f888a6cbc05e4f218771` |
| `PH3.k16` | [5716882](https://zenodo.org/records/5716882) | SAlTY | `5fb0505c3a6c0e554adf7641c2800bc885367a10ce13f8020acb5b0f8f736be4` |
| `H2S.k16` | [5716826](https://zenodo.org/records/5716826) | AYT2 | `8972e44c966170d0a34aa3f65d27d7f3ee0b74511deae3cf877ffd1b819d479b` |
| `C2H2.k16` | [5716842](https://zenodo.org/records/5716842) | aCeTY | `6bf79acc195c0f76c9b40497bc168ea069b0313415d3ee89f27f16bc3fd9a5aa` |
| `C2H4.k16` | [5716846](https://zenodo.org/records/5716846) | MaYTY | `ceffbe85f3ac74861b77453859b1810b32f1f63aa08bf50a575b7903b1af580b` |
| `CH3Cl.k16` | [5716852](https://zenodo.org/records/5716852) | OYT | `558280a7deea04d82d70deb83d3811fbec2240f624e1f7dca0c6639534e984dc` |
| `CH3F.k16` | [5716860](https://zenodo.org/records/5716860) | OYKYT | `74a67f213331f2289582ee1d0689aa47dc7cad1c4e8859b1115ee7f0e20c9b9b` |
| `H2CO.k16` | [5716868](https://zenodo.org/records/5716868) | AYTY | `caada22b096f3e5dfb143ebe19759020d8b3b3e1d85a7616fc06e6ebee79c582` |

`DMS.k16` and `DMDS.k16` are from Wogan 2025, "Resampled Opacity Database for PICASO with DMS, DMDS, CH4 and CO2"
([15299348](https://zenodo.org/records/15299348), CC-BY-4.0): file `lupu_0.5_15_R10000.db` in an archive with SHA-256
`d0e8f4eb21a01d1ad309d539c5643b6e3c88831f24d8d8f72334d5c78c87d207`.

`C2H6.k16`, `N2O.k16`, `O3.k16` and `OCS.k16` are from Wogan et al. 2026, "Resampled Opacity Databases for PICASO from the
Photochem model" ([20397663](https://zenodo.org/records/20397663), CC-BY-4.0): file
`opacities_photochem_0.1_250.0_R15000_v2.db`, SHA-256 `81b286da1b5763bd869ff8e6a780ff2aa3bef74bffa3fa6b4de42888e0fe0a64`. Its authors computed it
from HITEMP (N2O) and HITRAN (the others).

## What was changed

- Wavelengths: 12.02 to 1.007 µm, 248 bins of R = 100. Each merges ten bins of R = 1000.
- Pressures: 1e-5 to 10 bar, one for each factor of ten. Temperatures: 200, 300, 400, 600, 800, 1100 and 1500 K.
- Eight shares of each bin, sorted by opacity: Gauss-Legendre widths, four up to 90% and four above.
- Each number is the natural log of cm² per molecule, `-105 + 0.0012 n`, stored as `n` in 16 bits, little-endian. Order:
  pressure, temperature, bin, share.

## What to know before using them

- **DMS and DMDS are one laboratory spectrum each, at 1 bar and near 300 K.** The source repeats it for every pressure and
  temperature, and it holds nothing below 1.54 µm. In the thin air a transit probes, real lines are narrower.
- **C2H6, O3 and OCS have too few hot lines.** HITRAN is made for the Earth. At 800 K another HITRAN gas in the same
  database, C2H2, comes out 30 times weaker than in its ExoMolOP table. So on a hot planet these three get too little credit.
- The source of those three and N2O has 150 points in each of our bins. At 1 mbar and 300 K, CO2 made from it is within a
  factor of 1.8 stronger and 4 weaker of `CO2.k16` in most bins; at 0.1 bar within a factor of 1.5. SO2 agrees within 6%.
- The ExoMolOP gases assume lines broadened by hydrogen and helium. In air of CO2 or water they would be wider.
- Collisions of hydrogen are not here. HITRAN does not say its files may be passed on, so they are fetched.
