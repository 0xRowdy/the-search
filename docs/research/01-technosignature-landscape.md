# 01: Radio and optical technosignature search: tools, results and test data

Researched 2026-12-26. Labels used below:

- **Measured here**: I downloaded the file and computed the number with my own numpy code. No third-party tool was run.
- **From source**: read in the tool's source code at the commit named in the tool table.
- **Excerpt only**: seen in a search-engine excerpt, not in the paper itself.
- **UNVERIFIED**: could not be confirmed. Do not build on it. The full list is in [section 9](#9-unverified).

"Hit" is what the existing tools call one output row. In our [glossary](../../GLOSSARY.md) it is a **Detection**.

## What this means for our design

**1. Report two S/N values.** turboSETI's S/N is a number everyone quotes, and it is wrong by about 3 to 4 times on
real data ([section 2](#2-known-sensitivity-defects)). We need `snr_turboseti` (exact legacy definition, for parity)
and `snr_local` (bandpass-corrected, robust local noise, for decisions and limits). Never compare S/N across tools
without saying which one it is.

**2. Known-answer gate, small enough for CI** ([section 3](#3-hit-definition-and-parity)):
- Voyager 1, 2015 file: exactly 3 hits at S/N ≥ 10 and ±4 Hz/s. Channel index and drift step must match exactly, S/N to 1e-4.
- Voyager 1, 2020 six-scan cadence: 3/0/3/0/3/0 hits, then **2** events (not 3) under turboSETI's event rule.
- Use drift rates −0.397966 and −0.377557 Hz/s. The widely copied −0.392226 and −0.373093 come from a bug fixed in 2022.

**3. Speed to beat, on a 4.29 GB scan at ±4 Hz/s:** seticore 10.6 s, hyperseti 17.7 s, turboSETI 55 s, bliss 89 s, all on one
NVIDIA RTX A4500. On CPU the bar is turboSETI-rs. A fair race uses the same machine, file, drift range and
threshold, separates start-up and file reading from search time, and states whether the file was already cached.

**4. Sensitivity to beat, which matters more than speed.** Compare **completeness against true injected S/N at a matched
false-alarm rate**. Never compare raw hit counts or each tool's own S/N. Public truth files exist
([section 7](#7-public-test-data)): `setigen/`, `multichirp_setigen/`, `sawtooth_test_files/`.

**5. Where there is room to do better:**
- *Fast drift.* Most tools lose signal as 1/N beyond about 0.15 Hz/s. Sum adjacent channels per drift rate (desmearing).
- *Weak steady signals.* Add the three ON scans along the drift track **before** thresholding, not after.
- *Neighbours.* turboSETI hides everything within ±2.2 kHz of a stronger hit at ±4 Hz/s, and the window grows with the drift range.
- *Edges.* Search across coarse-channel boundaries; turboSETI loses the last 17 channels of each.

**6. Vetting is the product.** Turn each step of the blc1 checklist ([section 4](#4-vetting-and-machine-learning)) into a named `Check`,
`NotRun` with a reason when it cannot run. The two that caught blc1 were "same shape at other frequencies" and
"spacing matches a clock oscillator". ON-OFF filtering alone passed it. Machine learning may rank, never reject alone.

**7. Limits must carry the losses.** Multiply by drift efficiency and use calibrated noise. Many published limits did neither.

**8. Data and licences.** Fetch by URL and SHA-256 and do not redistribute: Breakthrough Listen states no data licence that I could find.
We are Apache-2.0: MIT and BSD-3 code can be ported with notice; do not copy from rawspec or jetsum (no licence), and
ask before copying from hyperseti (metadata says MIT, no licence file).

**9. Build order for file reading:** SIGPROC `.fil` first (a few hundred header bytes, then raw float32). HDF5 is needed for the
small cadence: superblock v0, version-1 B-trees, and bitshuffle+LZ4, all described in [section 8](#8-file-formats).

## 1. Tools

"Last commit" is the default branch when cloned on 2026-12-26.

| Tool | Method | Language, hardware | Licence | Last commit | S/N definition |
|---|---|---|---|---|---|
| [turboSETI](https://github.com/UCBerkeleySETI/turbo_seti) 2.3.2 | Taylor tree in drift blocks | Python; numba CPU or CuPy GPU | MIT | 7d9b4fd, 2022-05-25 | (path sum − median) / std of central 90% of the zero-drift spectrum, one value per coarse channel |
| [seticore](https://github.com/lacker/seticore) 1.0.6 | Taylor tree; also beamforms for MeerKAT and VLA | C++/CUDA, NVIDIA | MIT | 2e67818, 2023-08-03 | Same as turboSETI |
| [seticore2](https://github.com/khouston22/seticore2) | Taylor or fastDD, desmearing boxcars, spectral-kurtosis RFI screen | C++/CUDA; CPU branch `sc2b` | MIT | 4d6b7fc, 2026-11-06 | Flattened spectrum, noise interpolated over 128 sub-bands |
| [hyperseti](https://github.com/UCBerkeleySETI/hyperseti) 2.0.0 (unreleased) | Brute force, desmearing, iterative blanking, optional jetsum kernel | Python/CuPy/CUDA, NVIDIA | `pyproject.toml` says MIT; **no licence file** | 2967099, 2026-12-24 | Local noise |
| [bliss](https://github.com/UCBerkeleySETI/bliss) (from [n-west/bliss](https://github.com/n-west/bliss)) | Direct linear dedrift, bandpass correction, desmearing | C++17/CUDA, also CPU | BSD-3 | 2b98afe, 2026-03-20 | Signal / desmeared noise |
| [turboSETI-rs](https://github.com/MaxIKweeger/turboSETI-rs) | Taylor tree, own HDF5 reader | Rust, CPU threads, optional CUDA | MIT | 8350b45, 2026-11-29 | turboSETI's, with a `--compat-turboseti` mode |
| [octodrift](https://github.com/torlakciksahin/octodrift) | Sums ON scans along the track before thresholding | Python/CUDA | MIT | ac2ba5d, 2026-12-26 | Own; only self-measured |
| [MitraSETI](https://github.com/samantaba/MitraSETI) | Dedrift plus ML | Rust/Python | MIT | 2026-02-28 | Own |
| [SETI@home](https://arxiv.org/abs/2506.14718) + [Nebula](https://arxiv.org/abs/2506.14737) | **Coherent** dechirp of voltages, 123,000 drift rates over ±100 Hz/s, resolutions 0.075 to 1221 Hz | Volunteer computers | not checked | project | Own; about 1.2e10 detections |
| UCLA pipeline ([Margot+ 2023](https://arxiv.org/abs/2308.02712)) | Tree with no incoherent sums | GPU | public code UNVERIFIED | n/a | Own |

Supporting tools:

| Tool | Use | Licence | Last commit |
|---|---|---|---|
| [rawspec](https://github.com/UCBerkeleySETI/rawspec) | Raw voltages to spectra (makes the input; does not search) | **none stated** | 2024-05-21 |
| [blimpy](https://github.com/UCBerkeleySETI/blimpy) 2.1.5 | Reads and writes `.fil` and `.h5` | BSD-3 | 2026-10-30 |
| [setigen](https://github.com/bbrzycki/setigen) 2.7.0 | Injection into spectra or raw voltages ([paper](https://arxiv.org/abs/2203.09668)) | MIT | 2026-04-26 |
| [blipss](https://github.com/UCBerkeleySETI/blipss) | Periodic signals by fast folding ([paper](https://arxiv.org/abs/2305.18527)) | MIT | 2026-12-22 |
| [seti-cookbook](https://github.com/Felbs/seti-cookbook) | Independent injection tests of turboSETI | MIT | 2026-11-07 |
| [Aetherscan](https://github.com/zachtheyek/Aetherscan) | VAE + random forest; needs ≥ 288 GB RAM | BSD-3 | e99c767, 2026-12-27 (author's time zone) |
| [jetsum](https://github.com/telegraphic/jetsum) | Fast dedrift kernel | **none stated** | 47dbd94, 2026-12-24 |

### Throughput

The only matched comparison I found is by the hyperseti authors, so treat it as an interested party's result:
[TN-14](https://github.com/UCBerkeleySETI/hyperseti/blob/master/docs/technotes/14_pipeline_comparison.md) and
[TN-23](https://github.com/UCBerkeleySETI/hyperseti/blob/master/docs/technotes/23_lband_v2_cross_pipeline_comparison.md)
(the notes say they were prepared with AI help). **One RTX A4500 20 GB.** One scan is 64 coarse channels × 1,048,576 fine
channels × 16 spectra, 4.29 GB, searched at ±4 Hz/s and S/N 10. The input is public (`lband_clean`, `lband_rfi`).

| Tool | Clean band, s/scan | RFI band, s/scan | Peak GPU memory, MB | S/N scale vs hyperseti | Hits with rescaled S/N > 12, clean / RFI |
|---|---|---|---|---|---|
| seticore | **10.56** | **10.40** | 328 | 0.230 | 163 / 15,444 |
| hyperseti | 17.74 | 36.17 | 652 / 3,334 | 1 | 789 / 73,443 |
| seticore2 | 19.92 | 19.86 | 458 | 0.989 | 671 / 28,080 |
| turboSETI (GPU) | 55.18 | 58.01 | 518 | 0.220 | 142 / 15,015 |
| bliss | 89.31 | 118.61 | 10,682 | 0.999 | 324 / 95,628 |

At ±10 Hz/s: hyperseti 19.1 s, seticore2 43.3 s, bliss runs out of memory. More hits is not better: the RFI column is mostly interference.

Other timings, each on different hardware and **not comparable with the table**:

| Tool | Input | Hardware | Time | Source |
|---|---|---|---|---|
| turboSETI-rs, CPU | 14.2 GiB HDF5, 318M channels × 16, ±1 Hz/s, S/N 25 | CPU of an RTX 4070 Ti PC | 69.2 s (turboSETI 1,291.5 s) | its README |
| turboSETI-rs, GPU | same | RTX 4070 Ti | 58.7 s (turboSETI 1,187.1 s) | its README |
| octodrift | 32 coarse channels, 2.15 GB, already in memory | RTX 4060 8 GB | 0.63 s (hyperseti 6.6, turboSETI 11.5, seticore 15.3) | its README |
| MitraSETI | Voyager file | "Apple Silicon workstation" | 0.06 s (turboSETI 2.53 s); reports 1 filtered candidate where turboSETI reports 3 hits | its README |
| naive numpy, no tree optimisation | 1 coarse channel, ±4 Hz/s | Apple M2 Max, 1 process | 3.6 s | Measured here |

Small Voyager timings mostly measure Python start-up (5 to 6 s of turboSETI's and hyperseti's 7 s in TN-14). Use a scan of 4 GB or more.

## 2. Known sensitivity defects

| Defect | Size | Source |
|---|---|---|
| **turboSETI noise too high.** Its central-90% std keeps the coarse-channel rolloff | S/N 10 is really about 33; std high by 3.25 (mode, 1,280 X-band channels) | [Choza+ 2024](https://arxiv.org/abs/2312.03943) |
| same | std high by **4.09** (2015 Voyager) and **4.17** (2020 Voyager) against a MAD estimate from the central half | Measured here |
| same, opposite sign on flat synthetic noise | std of a trimmed Gaussian is 0.7888σ, so S/N is **inflated** 1.27 times. Never calibrate on flat noise | Measured here |
| same, seen by injection | "S/N 10" is a true S/N near 40; 90% recovery of slow drifters needs about 65 to 70 | [seti-cookbook](https://github.com/Felbs/seti-cookbook) |
| **Drift smearing.** Above one channel per spectrum, S/N falls as 1/N (1/√N with desmearing) | Starts at 2.794 Hz / 18.254 s = 0.153 Hz/s for the standard Green Bank product | [Choza+ 2024](https://arxiv.org/abs/2312.03943), theory in [Margot+ 2021](https://arxiv.org/abs/2011.05265) |
| **Low end-to-end recovery** of a Breakthrough-Listen-like process | 570 of 10,000 injections (5.7%) over ±8.86 Hz/s, implying 12.7% at ±4 and 25.3% at ±2; the UCLA pipeline recovered 94.0% | [Margot+ 2023](https://arxiv.org/abs/2308.02712) |
| **Suppression window** of 2·ceil(max drift / step) channels each side | ±2.19 kHz at ±4 Hz/s. Raising the drift limit from 54 to 56 Hz/s cuts Voyager from 3 hits to 1 | [#296](https://github.com/UCBerkeleySETI/turbo_seti/issues/296), open |
| **Edge loss** | Last 17 channels of each coarse channel lost, plus sign-flipped echoes | [#323](https://github.com/UCBerkeleySETI/turbo_seti/issues/323), open |
| **Zero-drift handling** | Reported at the smallest non-zero drift, with up to a factor 2 loss for one-channel signals | [Choza+ 2024](https://arxiv.org/abs/2312.03943) |
| **Event table drops rows** when hit numbers repeat across files | versions 2.1.17 to 2.3.2 | [#319](https://github.com/UCBerkeleySETI/turbo_seti/issues/319), open |
| **seticore2 suppression window**, about 2.3 kHz | hid 61.5% of the 8,022 RFI-band hits that bliss and hyperseti found and it missed | TN-23 |
| **bliss** | Excess hits at the ends of the drift range; desmearing overcompensates for wide, fast signals; order of hits not repeatable; `.dat` spacing breaks turboSETI's event finder | its [STATUS.md](https://github.com/UCBerkeleySETI/bliss/blob/main/STATUS.md) and TESTING.md |
| **hyperseti spectral-kurtosis flagging** removed a real Mars spacecraft signal | n/a | [#73](https://github.com/UCBerkeleySETI/hyperseti/issues/73) |

**Read the 5.7% with care.** Most of that loss comes from the data product (51 spectra summed before the search), not from the
tree. No search of the same files can recover it. The way out is shorter sums or raw voltages.
[ATA-ASP](https://arxiv.org/abs/2611.17376) independently confirms the turboSETI S/N error and finds bliss near 1:1 at low drift.

Houston ([2023](https://www.sciencedirect.com/science/article/pii/S0094576523004083), 2025
[doi](https://doi.org/10.1016/j.actaastro.2025.08.024)) reports 2 to 4 dB recoverable, and 4 to 8 dB for fast-drifting signals.
Excerpt only: the publisher refused my request.

## 3. Hit definition and parity

### turboSETI 2.3.2, per coarse channel (from source)

Files: `find_doppler/find_doppler.py`, `helper_functions.py`, `data_handler.py`, `file_writers.py`.

1. Pad time with zeros to the next power of two, T. `step = 1e6·|foff| / ((T−1)·tsamp)` Hz/s (0.0102043 for Voyager).
2. Sum all spectra with no drift: `z`. Take the 5th, 50th and 95th percentiles. `median` is the 50th;
   `std` is the standard deviation of values between the 5th and 95th. This happens **before** the DC fix.
3. Replace the centre (DC) channel with the mean of its neighbours.
4. For each drift block from −n to n, with `n = floor(max_drift / (step·T))`, shift spectrum t by block·t and run the Taylor tree.
   Drift in steps is `block·(T−1) + tree index`. Keep `min_drift < |drift| ≤ max_drift`.
5. `S/N = (path sum − median) / std`. For each **start** channel keep the best S/N and its drift.
6. Keep channel i only if no channel in `[i−d, i+d)` has a larger S/N, with `d = 2·ceil(max_drift/step)` (784 at ±4 Hz/s).

Frequency is that of the **start** channel at the first spectrum. Defaults: max drift 10, S/N 25, min drift 1e-5.

**`.dat` output:** `#` header lines (file ID; source; MJD, RA, DEC; DELTAT, DELTAF(Hz), max_drift_rate, obs_length), then
tab-separated: `Top_Hit_#, Drift_Rate, SNR, Uncorrected_Frequency, Corrected_Frequency, Index, freq_start, freq_end, SEFD,
SEFD_freq, Coarse_Channel_Number, Full_number_of_hits`. Formats are `%06d`, `%10.6f` and `%14.6f` for frequency in MHz.
Both frequency columns hold the same value. `Full_number_of_hits` counts every (channel, drift) pair over threshold.

### How seticore differs (from source)

- Percentiles are exact ranks, not interpolated, so S/N is 1.0003 times turboSETI's on Voyager.
- It searches zero drift, removes duplicates, **then** applies `min_drift`. turboSETI drops zero drift first. A strong
  zero-drift signal can therefore hide a neighbour in seticore only ([#16](https://github.com/lacker/seticore/issues/16)).
- `.dat`: `Full_number_of_hits` is always 1, SEFD is 0, freq_start and freq_end repeat the frequency, RA/DEC are decimal.
- `.hits` is Cap'n Proto: `Hit{signal{frequency, index, driftSteps, driftRate, snr, coarseChannel, beam, numTimesteps, power,
  incoherentPower}, filterbank{…, data}}` ([hit.capnp](https://github.com/lacker/seticore/blob/master/hit.capnp)).
  `driftSteps` has the opposite sign to `driftRate` when `foff < 0`.

**Frequency convention:** turboSETI, seticore and hyperseti write the start of the track; seticore2 and bliss write its **midpoint** (TN-23).
Convert before matching, or fast-drift hits will look like misses.

### Known answer 1: Voyager 1, 2015

`Voyager1.single_coarse.fine_res`, ±4 Hz/s, S/N ≥ 10. Measured here; median 1.74983e11, std 1.8964e10.

| Index | Drift step | Drift, Hz/s | S/N, here | S/N, turboSETI README | S/N, [seticore #3](https://github.com/lacker/seticore/issues/3) | Frequency, MHz | Local S/N, 1 channel |
|---|---|---|---|---|---|---|---|
| 739933 | 39 | −0.397966 | 30.612337 | 30.612128 | 30.621248 | 8419.319368 | about 120 |
| 747929 | 37 | −0.377557 | 245.709641 | 245.707984 | 245.781174 | 8419.297028 | 1,005 |
| 756037 | 39 | −0.397966 | 31.220861 | 31.220652 | 31.229952 | 8419.274374 | about 120 |

Pairs over threshold: **858** at S/N 25 (equal to turboSETI's `Full_number_of_hits`), 31,225 at S/N 10.

**The published drift rates are stale.** turboSETI's README and tests show −0.392226 and −0.373093. Version 2.2.3 (2022-05-05,
"Bug fix in drift rate calculation") changed them, and turboSETI's own test does not compare drift. The corrected values
above also appear, with identical S/N, in turboSETI-rs `tests/integration.rs`.

### Known answer 2: Voyager 1 cadence, 2020

Same settings, measured here. All three OFF scans (0012, 0014, 0016) give **0** hits.

| Scan | Lower line: index, drift, S/N | Carrier: index, drift, S/N | Upper line: index, drift, S/N |
|---|---|---|---|
| 0011 ON | 651879, −0.367353, 22.329 | 659989, −0.357149, 192.895 | 667983, −0.367353, 22.572 |
| 0013 ON | 651964, −0.408170, 10.997 | 660074, −0.387762, 82.803 | 668184, −0.377557, 10.477 |
| 0015 ON | 652058, −0.418374, 18.530 | 660166, −0.438783, 145.126 | 668162, −0.418374, 19.029 |

**Events: 2**, starting at 651879 and 659989. I applied turboSETI's rule by hand to my table, and it matches the count and indices
in turboSETI's own regression test (`test/pipelines_util.py`, run there at ±2 Hz/s). The upper line fails because in scan 0013 the strongest nearby peak is
a different line, 117 channels from the predicted place.

**Fainter lines that must be there.** Voyager puts its telemetry on "a symmetrical square wave signal" of 22.5 kHz ([Ludwig and Taylor, "Voyager Telecommunications", DESCANSO
article 4, JPL 2002](https://descanso.jpl.nasa.gov/DPSummary/Descanso4--Voyager_new.pdf), section 2.2.4), and a square wave holds the odd harmonics of its frequency and no even ones. The first are the
two sidebands in the table. The others are too faint for turboSETI's S/N 10. Added up beside the carrier in the three ON scans, 600 Hz wide, with `tools/check/voyager_harmonics.py`:

| Times 22.5 kHz from the carrier | ±1 | ±2 | ±3 | ±4 | ±5 | ±6 | ±7 | ±8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S/N, below / above it | 313 / 309 | 0.9 / −0.6 | 31.5 / 28.8 | 0.9 / −0.5 | 11.8 / 11.2 | −1.0 / −0.3 | 3.9 / 8.1 | −2.1 / 0.6 |
| The same in the OFF scans | −1.0 / −0.5 | 3.8 / 1.7 | −1.0 / −0.6 | −1.4 / −0.4 | −0.4 / 0.6 | 0.5 / −0.1 | −0.5 / −0.5 | 1.7 / 0.3 |

So this is a known answer for a search that adds up scans. Ours lists the third harmonic above the carrier and the fifth below it, and loses the third below ([ADR 0007](../adr/0007-three-scans-added-up.md)).

turboSETI's event levels (from source, `find_event/find_event.py`):

| Level | Rule |
|---|---|
| 1 | S/N and drift cuts only |
| 2 | Also no OFF hit within ± max_drift × obs_length of the ON frequency |
| 3 | Also a hit in every ON scan, within ± \|drift\| × 2 × obs_length of the straight-line prediction |

**Two seticore event-finder problems (from source, not executed).** `find_events.cpp` allows only ±10 channels around the straight-line
prediction. The Voyager carrier's drift changes, putting it 14 channels off by the third ON scan, so the rule should reject this real
transmitter. Its ON/OFF count check also uses `high_index - wiggle` where `+` looks intended, which leaves the upper side unguarded.
**Our matcher must allow for changing drift.**

### Other reference outputs

- seticore [golden.txt](https://github.com/lacker/seticore/blob/master/data/golden.txt): real hits for the 3.2 GB HIP99317 file (`--max_drift=0.4 --snr=10 --min_drift=0`), including zero-drift cases.
- turboSETI `test/fb_dat_reference.txt`: synthetic setigen signals, 5% tolerance.
- TN-14 on scan 0011: carrier S/N 1067 (hyperseti), 1077 (bliss), 251 (seticore2), 193 (turboSETI, seticore), against an ideal near 1053.

## 4. Vetting and machine learning

### How blc1 was refuted

blc1 was a drifting signal near 982 MHz seen towards Proxima Centauri. It passed ON-OFF filtering
([Smith+ 2021](https://arxiv.org/abs/2111.08007)). [Sheikh+ 2021](https://arxiv.org/abs/2111.06350) showed it was interference: many
"lookalikes" with the same drift shape (36 of 111 matches, plus 27 mirrored) sat at other frequencies, some visible in OFF scans, at spacings matching common clock
oscillators (about 2 MHz among them). It was an intermodulation product whose on-off pattern happened to follow the cadence.
Re-observation did not see it again. What the signal and two of its lookalikes look like in the public files, scan by scan, and what our
program says about them, is in [06](06-blc1.md).

Their ten steps, mapped to our `Check`s:

| # | Step in the paper | Our check | Needs |
|---|---|---|---|
| 1 | Instrument was working | `instrument-health` | Other channels, DC spike and dropped-data flags |
| 2 | Not in OFF scans at a lower threshold | `off-source-power` | OFF scans; sum power along the track, do not only look for hits |
| 3 | No catalogued interference there | `known-interference` | Observatory lists |
| 4 | Drift unlike human technology | `terrestrial-drift` | Satellite and oscillator drift models |
| 5 | Drift fits target and Solar System motion | `barycentric-drift` | Ephemerides, target coordinates |
| 6 | Not in archival data | `archive-recurrence` | Other targets at the same frequency |
| 7 | No similar signals at other frequencies | `lookalikes` | The **whole** band of the same scan |
| 8 | Whether lookalikes share one cause | `clock-spacing` | Oscillator combs, matching drift and S/N patterns |
| 9 | If so, whether they are interference | (follows 7 and 8) | OFF scans |
| 10 | Re-observe, same and other instruments | `reobserved` | Usually `NotRun` for archive work |

Checks I would add: an **ON/OFF-swapped control** (run the search treating OFF as ON; whatever survives measures the false-alarm rate),
and **same frequency towards other targets the same night**. Known blind spots of ON-OFF filtering: it rejects a real signal that shares
its band with interference or leaks into the OFF beam, and passes interference that switches with the cadence.

### Machine learning and anomaly methods

| Work | Method | Result worth knowing |
|---|---|---|
| [Ma+ 2023](https://arxiv.org/abs/2301.12670) | β-VAE + random forest; 820 stars, > 480 h | 8 signals of interest, not seen again on re-observation. The UCLA pipeline finds 5 of them (3, 4, 5, 7, 8) without ML ([Margot+ 2023](https://arxiv.org/abs/2308.02712)) |
| [Jacobson-Bell+ 2025](https://arxiv.org/abs/2411.16556) | Clustering of interference (HDBSCAN) | False-positive hits −93.1%, events −99.3% |
| [Painter+ 2024](https://arxiv.org/abs/2412.05786) | Statistics, **no ML**; 6,630 cadences of 2,623 stars | Recovered earlier ML and non-ML signals of interest and more |
| [Pardo+ 2025](https://arxiv.org/abs/2505.03927) | Anomaly ranking over about 1e11 spectrograms | About 20,000 inspected; none survived basic scrutiny |
| [2610.22050](https://arxiv.org/abs/2610.22050) | Audit of a frozen CNN detector | Recall **fell** from 0.590 to 0.090 on brighter signals; 0.627 false-positive rate on one kind of interference; reads only the ON panels |
| [2612.05154](https://arxiv.org/abs/2612.05154) | FAST track score | 761,896 rows cut to 5,257 while keeping 2,815 of 3,000 injections |

Lesson: publish completeness and false-alarm rate per signal type and brightness, as the last two rows do.

## 5. Large radio searches, 2017 to 2026

Limits are as published. Those from turboSETI pipelines before 2024 are optimistic by about 3.3 ([Choza+ 2024](https://arxiv.org/abs/2312.03943)), and
more at high drift.

| Search | Sample | Band, GHz | Drift, Hz/s | Published limit |
|---|---|---|---|---|
| [Enriquez+ 2017](https://arxiv.org/abs/1709.03491) | 692 stars, GBT | 1.1–1.9 | ±2 | About 1e13 W; < about 0.1% of stars |
| [Price+ 2020](https://arxiv.org/abs/1906.07750) | 1,327 stars, GBT and Parkes | 1.10–3.45 | ±4 | 2e12 W (GBT), 9e12 W (Parkes) |
| [Sheikh+ 2020](https://arxiv.org/abs/2002.06162) | 20 stars in the Earth Transit Zone | 3.95–8 | ±20 | 1e-3 to 0.88 of Arecibo's radar |
| [Gajjar+ 2021](https://arxiv.org/abs/2104.14148) | Galactic Centre, GBT and Parkes | 1–8 | ±4 | ≥ 4e18 W among 60M stars |
| [Traas+ 2021](https://arxiv.org/abs/2101.11137) | 28 TESS targets | 1–11 | ±4 | < 12.72% above 4.9e14 W |
| [Tao+ 2022](https://arxiv.org/abs/2208.02421) | 33 systems, FAST | 1.05–1.45 | ±4 | 1.48e9 W |
| [Johnson+ 2023](https://arxiv.org/abs/2310.15704) | 1,631,198 targets, LOFAR | 0.110–0.190 | ±4 | 1e17 W |
| [Suresh+ 2023](https://arxiv.org/abs/2305.18527) | Galactic Centre, **periodic** | 4–8 | n/a | 2e18 W at 10% duty; 1 in 600,000 |
| [Margot+ 2023](https://arxiv.org/abs/2308.02712) | 11,680 stars | 1.15–1.73 | ±8.86 | < 6.6% within 100 pc above 1e13 W |
| [Choza+ 2024](https://arxiv.org/abs/2312.03943) | 97 galaxies | 1–11 | ±4 | Order 1e26 W |
| [Tusay+ 2024](https://arxiv.org/abs/2409.08313) | TRAPPIST-1, ATA, 28 h | 0.9–9.3 | see paper | 2.17–13.3 TW slow, **40.8–421 TW** at maximum drift |
| [COSMIC 2025](https://arxiv.org/abs/2501.17997) | 511 stars tested, VLA | 2–4 | ±50 | 1e11 to 1e16 W |
| [Luan+ 2025](https://arxiv.org/abs/2502.20419) | M dwarfs, FAST | 1.05–1.45 | ±4 | 6.19e8 W |
| [3I/ATLAS](https://arxiv.org/abs/2512.18142) | One interstellar object, ATA | 1–9 | ±4 | 10–110 W |
| [Margot 2026](https://arxiv.org/abs/2605.05408) | 70,000+ stars | 1.15–1.73 | ±9 | < 6.3e-5 above 5e16 W within 20,000 ly |
| [BLUSE 2026](https://arxiv.org/abs/2607.23651) | About 360,000 objects, MeerKAT | 0.544–3.5 (receivers) | ±10 | Survey and system paper |
| [Clusters 2026](https://arxiv.org/abs/2612.01554) | 18 galaxy clusters, MeerKAT | 0.544–1.712 | ±10, \|drift\| > 0.2 | < about 2 in 1e12 stars above 5e28 W |
| [ATA-ASP 2026](https://arxiv.org/abs/2611.17376) | Anti-solar point pilot, uses bliss | 1–2.4 | ±4 | See paper |

### How our limits are worked out

Radio reports give the EIRP for each S/N at which simulated tones were added, beside the share of them that came back, and nowhere else. So a
limit always has its completeness. Of simulated tones at S/N 8, what a tone needs in each scan by itself, 65 to 86% came back if they drift by
up to 0.04 Hz/s, and 2 to 5% above 0.16, nearly all because the three scans of the star are added up as well. Where completeness was not
measured there is no EIRP. The sum is that of
[Margot+ 2023](https://arxiv.org/abs/2308.02712), equation 6:

    EIRP = 4 pi d^2 * S/N * SEFD * sqrt(channel width / (2 polarisations * seconds)) / share of the S/N that the recording keeps

The S/N is that of an injection: what the tone would have in the longest scan of the target if it stayed in one channel. A tone that drifts scores lower. That
loss is in its completeness, so it does not belong in the sum as well. Published limits mostly leave it out (see "Efficiency" below).

| Number | Value | Source |
|---|---|---|
| Green Bank, L band hears | 1.10 to 1.90 GHz | [Price+ 2020](https://arxiv.org/abs/1906.07750), table 1. NRAO has less: a nominal range of 1.15 to 1.73, and a widest filter of 1.1 to 1.8 (the Guide, as below). The scans have power up to 1.89 |
| its filter | 1.20 to 1.34 GHz | the same, section 2.3; [GBT Proposer's Guide](https://web.archive.org/web/20190922105547id_/https://science.nrao.edu/facilities/gbt/proposing/GBTpg.pdf) of 15 June 2017, section 4, SHA-256 `accb2bf143f07c9ebb61a5dc21a8b87646d01f0cec879c91f8c9c1fda3ea3c0a` |
| S band hears | 1.80 to 2.70 GHz | [Lebofsky+ 2019](https://arxiv.org/abs/1906.07391), figure 12: below and above is outside the bandpass. Price+, table 1, have 1.80 to 2.80. NRAO's nominal range is 1.73 to 2.60, and its widest filter ends at 2.65 |
| its filter | 2.30 to 2.36 GHz | both, as above |
| their files hold | 1.023 to 1.927 and 1.80 to 2.80 GHz | those searched go from 1023.926 to 1926.270 and from 1818.457 to 2720.801 MHz. Lebofsky+, table 1, have 1025 to 1925 and 1820 to 2720. A band that fits both, or neither, is of an unknown receiver |
| SEFD in L and S | 10 and 12 Jy | [Green Bank Observatory](https://gbtdocs.readthedocs.io/en/latest/references/backends/vlbi.html). Price+ have 10 for both. The larger promises less |
| kept by 2 bits | 0.8825 | Lebofsky+, section 2.5.4: Green Bank, about MJD 57402 to 57502. The names of those files hold `_2bit_` |

Measured here, 2026-12-28: the median power of 20,000 channels in the first spectrum, in units of 1e9. It shows where the
filters are, and not how much S/N a signal loses there ([ADR 0005](../adr/0005-explaining-a-radio-tone.md)).

| L band, MHz (Ross 128) | 1030 | 1110 | 1190 | 1203 | 1230 | 1270 | 1310 | 1337 | 1350 | 1450 | 1650 | 1850 | 1890 | 1910 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| | 0.83 | 10 | 12 | 5.9 | 0.54 | 0.14 | 1.1 | 18 | 25 | 57 | 163 | 66 | 18 | 5.6 |

| S band, MHz (Barnard's star) | 1822 | 1850 | 1900 | 2100 | 2290 | 2303 | 2330 | 2350 | 2357 | 2370 | 2500 | 2640 | 2680 | 2695 | 2719 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| | 1.1 | 4.8 | 20 | 48 | 90 | 124 | 2.0 | 5.7 | 130 | 158 | 186 | 135 | 84 | 65 | 8.7 |

`the-search verify radio-limits` works out three published limits again. Not all numbers in these papers follow from what stands beside them:

- Price+ 2020 write that their channels are 2.79 Hz wide. Their 2.1e12 W takes 3 Hz, as in the other two papers; 2.79 makes 2.04e12.
- Their 9.1e12 W for Parkes takes 3 Hz and the 42.9 Jy of Enriquez+. Their own 34 Jy makes 7.2e12.
- The 28 GW at 10 light years of Enriquez+ 2017, section 5.1, is for one polarisation. Their table 3 is for two.

Tusay+ is a good model: it gives separate limits for slow and fast drift.

**Gaps these papers admit:**
- *Drift.* Physical arguments reach ±200 nHz, which is 200 Hz/s at 1 GHz ([Sheikh+ 2019](https://arxiv.org/abs/1910.01148)). Most searches stop at 4 to 10.
- *Efficiency.* Limits usually assume no drift loss; the cluster search says so openly. Gajjar+ 2021 Eq. 5 is a ready-made correction
  for the standard product: 1 up to 0.16 Hz/s, then 3 / (|drift| × 18). At 4 Hz/s that is 0.04, a limit 24 times worse.
- *Signal type.* Pulsed, wide, modulated and broadband signals are mostly unsearched.
- *Time.* A few minutes per target says little about transmitters that are rarely on.
- *Frequency.* Little below 1 GHz or above 11 GHz.
- *Brightness.* The cluster search discards S/N > 40 to reject interference, so it is blind to the strongest signals.

## 6. Optical and near-infrared laser searches

Two families: **spectra** (a laser line narrower than any stellar line, in archived high-resolution spectra) and **nanosecond pulses**
(special detectors, little public data). Only the first suits an archive project.

| Search | Data | Sensitivity or result |
|---|---|---|
| [Reines & Marcy 2002](https://arxiv.org/abs/astro-ph/0112479) | Keck HIRES, 577 stars | First of its kind |
| [Tellis & Marcy 2015](https://arxiv.org/abs/1504.03369) | HIRES, 2,796 stars, light 2–7″ from the star | 3640–7890 Å, R = 60,000 |
| [Tellis & Marcy 2017](https://arxiv.org/abs/1704.02535) | HIRES, 5,600 FGKM stars | 3 kW to 13 MW, thresholds set by **blind injection** |
| [Marcy 2021](https://arxiv.org/abs/2102.01910) | 107 spectra of Proxima, 2004–2019 | 20–120 kW. Found combs spaced 5800 GHz that did not come from the star |
| [Zuckerman+ 2023](https://arxiv.org/abs/2301.06971) | APF, 1,983 spectra of 388 stars | 84 kW at 78.5 ly; needs the line in repeat exposures |
| [Fields & Goodman 2025](https://arxiv.org/abs/2508.08628) | HARPS archive, 2,821 stars | 285 peaks → 8 → 3 left unexplained by the authors |
| [VERITAS 2023](https://arxiv.org/abs/2306.17680) | ns pulses: 30 h on 136 targets, 249 archival observations of 140 | None |
| NIROSETI (Maire+ 2019, AJ 158:203) | ns near-infrared pulses, 1,280 objects | Excerpt only |

Checks these add: cosmic rays (present in one exposure only), night-sky and calibration-lamp lines, detector ghosts, and **the same
spike in other stars that night in the telescope's frame**, which rejected four of the last eight HARPS peaks.
I found no published search for continuous near-infrared laser lines in spectra, after one search only, so treat that gap as a lead.

Public data: [ESO archive](https://archive.eso.org/wdb/wdb/adp/phase3_main/form) (HARPS), [Keck Observatory Archive](https://koa.ipac.caltech.edu/)
(HIRES), and APF spectra through the Breakthrough Listen API below, for example
[ucb-amq233.fits](https://bldata.berkeley.edu/apf/ucb-amq233.fits) (19,189,440 bytes).

## 7. Public test data

Checked on 2026-12-26 with HEAD requests: status 200, byte ranges accepted. SHA-256 values come from my own downloads.

### Small files, for CI and `the-search verify`

Voyager 1, 2015, base `http://blpd0.ssl.berkeley.edu/Voyager_data/` (HTTP only; the same path on `bldata` is 404):

| File | Bytes | SHA-256 |
|---|---|---|
| [Voyager1.single_coarse.fine_res.fil](http://blpd0.ssl.berkeley.edu/Voyager_data/Voyager1.single_coarse.fine_res.fil) | 67,109,246 | `49af50577e136d6e1184e1709fda54d1f48562290df34aa5ed5df34e96e2baf7` |
| [Voyager1.single_coarse.fine_res.h5](http://blpd0.ssl.berkeley.edu/Voyager_data/Voyager1.single_coarse.fine_res.h5) | 50,549,227 | `c9a9a54f4140e3754ffb2455fae4eeb2eb70c8207123116ee953e4fce15c36ac` |

Voyager 1, 2020, full six-scan ON-OFF cadence at 2.79 Hz. Base `https://bldata.berkeley.edu/voyager_2020/single_coarse_channel/`
(also `http://blpd14.ssl.berkeley.edu/voyager_2020/single_coarse_channel/`, where I downloaded them; sizes agree):

| File | Role | Bytes | SHA-256 |
|---|---|---|---|
| `single_coarse_guppi_59046_80036_DIAG_VOYAGER-1_0011.rawspec.0000.h5` | ON | 49,768,391 | `a4f9d9da015b4d45054ef91a1d95dc27138e495d887f595970c13828a76c9412` |
| `single_coarse_guppi_59046_80354_DIAG_VOYAGER-1_0012.rawspec.0000.h5` | OFF | 50,191,861 | `1856693bca2b180646cb44dbe4ddb9df9863445ac1d1ea1a36b64655e932861a` |
| `single_coarse_guppi_59046_80672_DIAG_VOYAGER-1_0013.rawspec.0000.h5` | ON | 50,676,185 | `43497e7bedcf9fcea5cccf58136065915a767e5528599b63efce4aadd43edaa7` |
| `single_coarse_guppi_59046_80989_DIAG_VOYAGER-1_0014.rawspec.0000.h5` | OFF | 51,913,001 | `ac48b0e9f74ad32781efddb19c05c49135a92aebdfdb15ba200268808fa6b0cd` |
| `single_coarse_guppi_59046_81310_DIAG_VOYAGER-1_0015.rawspec.0000.h5` | ON | 49,483,521 | `e8c009f829a117d875e179a49e36b19e540e50f4a803bee4d68638b0f98dd469` |
| `single_coarse_guppi_59046_81628_DIAG_VOYAGER-1_0016.rawspec.0000.h5` | OFF | 49,866,964 | `361039b1a7d036c93cc6b3532ea3b45914d7666916fb55463bedaca8f6a85031` |

Tell ON from OFF by the headers, which say `VOYAGER-1` or `VOYAGER-1 OFF`. The file names say VOYAGER-1 for all six.

Injection and calibration, base `https://bldata.berkeley.edu/seti_benchmarking/`:

| File | Bytes | SHA-256 |
|---|---|---|
| `multichirp_setigen/gbt-chirp80-0.0020V-6002.20-6003.80-m10.0-10.0-Hzsec-45.81sec-1024K-Nsti-16.rawspec.0000.h5`: **simulated**, 80 equal chirps, −10 to +10 Hz/s, ideal S/N 103.9 | 103,997,303 | `faf61c70a1e7eb6895cebd6635a59c3bf5988ffdf61e720e3fa7fbbdc3655391` |
| `pfb_files/gbt_pfb.f32`: coarse-channel shape for bandpass correction | 4,194,304 | `2d6033123ecc8ce6f852dd1601a0389ff47229335f1ed5d66bea6eb856cbf2f7` |

### Large files, for benchmarks

The [seti_benchmarking](https://bldata.berkeley.edu/seti_benchmarking/) area. No SHA-256: I did not download these.

| Set | Contents | Size |
|---|---|---|
| `lband_clean_single_node/` | Real ABACAD cadence, `blc44_guppi_59103_*`, about 1312–1500 MHz, `.fil` | 6 × 4.29 GB |
| `lband_rfi_single_node/` | Same six scans, `blc43_guppi_59103_*`, heavy interference, about 1501–1689 MHz | 6 × 4.29 GB |
| `setigen/` | **Injections into real data**; truth stored in the file under `/setigen/{drift_rate, signal_width, start_frequency, zscore}` | 3 × 3.25 GB and 2 × 25.8 GB |
| `sawtooth_test_files/` | Real scans with and without 201 injections, −5 to +5 Hz/s; truth in the file and `.npz` | about 3 GB each |
| `multichirp_setigen/` | **Simulated** chirps, longer version, ideal S/N 293.7 | 832 MB |
| `mlc1/`, `mlc4/` | Cadences of two Ma+ 2023 signals of interest (HIP13402, HIP54677) | 6 × about 15.4 GB each |
| [HIP99317](https://bldata.berkeley.edu/pipeline/AGBT21B_999_31/blc17_blp17/blc17_guppi_59544_62191_HIP99317_0059.rawspec.0000.h5) | Input for seticore's golden test | 3,230,416,399 bytes |

The clean L-band scans are named `blc44_guppi_59103_<sec>_DIAG_<target>_<scan>.rawspec.0000.fil`, with `<sec>_DIAG_<target>_<scan>` =
`03070_DIAG_TIC159107668_0014` (ON), `03394_DIAG_HIP95631_0015`, `03721_DIAG_TIC159107668_0016` (ON), `04071_DIAG_HIP94182_0017`,
`04430_DIAG_TIC159107668_0018` (ON), `04780_DIAG_HIP95802_0019`. ON files are 4,294,967,691 bytes, OFF files 4,294,967,683.

### Finding more: the Open Data API

[Portal](http://seti.berkeley.edu/opendata), [documentation](https://github.com/ggroode/bl-opendata/blob/master/README.md). Tested live:
base path `http://seti.berkeley.edu/opendata/api/` (404 on its own) with `list-targets`, `list-telescopes`, `list-file-types` and `query-files`.
`query-files` needs `target` (substring match), returns at most 500 rows with `url`, `size`, `md5sum` and `cadence_url`, and wants booleans as `True`, not `true`.
It covers GBT, Parkes and APF. It gives MD5, so record our own SHA-256 after the first download.

**Ask it one small question at a time, and never in bulk.** Its answers can take very long. Keep them, so that nobody has to ask twice.
On 2026-12-30 it stopped answering at 11:26 UTC, after some 270 questions from us. Whether that was the cause, we do not know ([note
20](20-volunteer-pilot.md#what-would-the-archives-notice)).

### Terms

I found **no stated data licence**. The portal shows only a copyright line and the obvious terms pages are 404. Cite
[Lebofsky+ 2019](https://arxiv.org/abs/1906.07391), fetch from the source, and do not put the files in our repo or releases.

## 8. File formats

### SIGPROC filterbank (`.fil`)

Little-endian. Reference reader: [blimpy sigproc.py](https://github.com/UCBerkeleySETI/blimpy/blob/master/blimpy/io/sigproc.py).

```
int32 length, then that many ASCII bytes  -> a keyword
HEADER_START, then (keyword, value) pairs in any order, then HEADER_END
samples follow at once: for each time, for each IF, for each channel
```

| Type | Keywords |
|---|---|
| int32 | telescope_id, machine_id, data_type, barycentric, pulsarcentric, nbits, nsamples, nchans, nifs, nbeams, ibeam |
| float64 | az_start, za_start, tstart (MJD), tsamp (s), fch1 (MHz, centre of the first channel), foff (MHz, negative = descending), refdm, period, src_raj (hhmmss.s), src_dej (ddmmss.s) |
| string (int32 length + bytes) | rawdatafile, source_name |

Voyager 2015: 382-byte header, nchans 1,048,576, nifs 1, nbits 32 (float32), 16 spectra, tsamp 18.253611008, foff −2.7939677238464355e-06,
fch1 8421.386717353016. Check: 382 + 16 × 1,048,576 × 4 = 67,109,246 bytes, the file size. Derive the number of spectra from the
file size, because `nsamples` is often missing. Treat every length as hostile: cap it before allocating.

### HDF5 filterbank (`.h5`, "FBH5")

- Root attributes `CLASS = "FILTERBANK"`, `VERSION = "1.0"`. Dataset `/data`, float32, shape (time, IF, channel).
- Header keywords are **attributes on `/data`**. Here `src_raj` is decimal hours and `src_dej` decimal degrees, unlike `.fil`.
- In the two files I opened at byte level: superblock version 0, `TREE`/`SNOD`/`HEAP` structures and no version-2 object headers,
  1,024 chunks of (1, 1, 16384), first chunk near byte 9,300.
- Five more files read by HTTP range on 2026-12-26 (HIP99317, the simulated chirps, and the first `.h5` in each of `setigen/`,
  `sawtooth_test_files/` and `mlc1/`) have the same superblock, one filter and one time step per chunk, with 65,536 or 1,048,576 channels per chunk.
  In the `mlc1/` file the last chunk of each row runs past the last channel. The chirp file has 4-byte integer attributes,
  fixed-length strings and an unlimited time axis, where the others have 8-byte integers, variable-length strings and a fixed one.
- Newer structures do turn up. What decides is the HDF5 library behind the writer, and the oldest format it is told to use. Checked on 2026-12-27
  by running each writer and dumping its file with `h5debug` and `h5dump` 2.3.0. Section numbers are those of the
  [format specification](https://support.hdfgroup.org/documentation/hdf5/latest/_f_m_t3.html), version 3.0:

  | Who writes it | Superblock (II.A) | Object headers (IV.A.1) | Links of the root group | Attributes of `/data` | Index of chunks |
  |---|---|---|---|---|---|
  | blimpy 2.1.4 and setigen 2.7.0 with h5py 3.16, which asks for the oldest format, as in the files above | 0 | 1 | symbol table | in the header | version 1 B-tree |
  | [rawspec](https://github.com/UCBerkeleySETI/rawspec)'s writer (a5cc3b0) with HDF5 2.3.0. [Since 2.0](https://github.com/HDFGroup/hdf5/blob/hdf5_2.0.0/release_docs/CHANGELOG.md) HDF5 writes the format of 1.8 by default | 2 | 2 | link messages (IV.A.2.g) | 21, in a fractal heap (IV.A.2.v, III.G) with a version 2 B-tree of names (III.A.2) | version 1 B-tree |
  | the public file with injected signals, `setigen/power_law_blc73_guppi_58832_16209_MESSIER031_0057.rawspec.0000.h5` | 0 | 1 | link messages | in the header | version 1 B-tree |
  | h5py 3.14 and 3.16 with `libver="latest"`, which none of these programs asks for | 3 | 2 | link messages | in a fractal heap if over 8 | fixed array (VII.C), or an extensible array (VII.D) if the time axis is unlimited |

  The file with injected signals has a group `/setigen`, which lists the injections, besides `/data` and `/mask`. Its name is marked as UTF-8. A
  symbol table cannot say that, so HDF5 turned the root group into one with link messages; `radio/testdata/make_hdf5.py` does the same.
  Our reader handles the structures in the first three rows and refuses files of the last by name, whatever their index of chunks. A GitHub code
  search for `libver` and `H5Pset_libver_bounds` on 2026-12-27, in UCBerkeleySETI and the accounts that hold setigen, seticore and BLADE, found no
  program that writes filterbanks in that format.
- One filter: id **32008** (bitshuffle), optional flag, parameters `(0, 3, 4, 0, 2)` = version 0.3, element size 4, default block size, 2 = LZ4.
- Ignore `/mask` and `DIMENSION_LABELS`. In the 2015 file the mask width does not match `/data` and the labels are in the wrong order.

**Chunk bytes.** Measured here: a hand-written decoder reproduced HDF5's output exactly for two chunks in each of two files.

```
uint64 big-endian   uncompressed size (65536)
uint32 big-endian   block size in bytes (8192)
repeat for each block:
    uint32 big-endian   compressed length n
    n bytes             one raw LZ4 block, expanding to 8192 bytes
```

Each expanded block holds 2,048 float32 values as 32 bit-planes of 256 bytes. Plane p holds bit p of every value, counting from the lowest bit
of the little-endian word; value i is bit (i mod 8) of byte (i div 8) in its plane. A chunk that is not a multiple of the block size ends
with a shorter block and possibly raw bytes ([bitshuffle](https://github.com/kiyo-masui/bitshuffle)); none of our test files exercise that, so return an error for it at first.

## 9. UNVERIFIED

- Breakthrough Listen data licence or terms of use.
- Houston 2023 and 2025 dB figures, and NIROSETI's numbers: excerpt only.
- Whether the UCLA pipeline's code is public.
- octodrift, turboSETI-rs and MitraSETI performance: the authors' own claims, not repeated here.
- The hyperseti comparison: read, not re-run. Its raw inputs are public, so we can repeat it given an NVIDIA GPU.
- seticore's behaviour on the Voyager cadence: predicted from its source, not executed.
- Cells marked "see paper" in section 5: I did not extract that value.
