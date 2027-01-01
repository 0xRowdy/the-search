# Radio baselines: how fast existing tools run, and what they recover

Measured on 2026-12-27 and 2026-12-28 on one machine. The existing tools and the scoring rules came first. The Search was then scored and timed by the same rules, as
[released in version 0.2.0](https://github.com/0xRowdy/the-search/releases/tag/v0.2.0). Scripts and raw results: [`bench/radio/`](../../bench/radio).
Background on the tools: [research note 01](../research/01-technosignature-landscape.md).

"Hit" is one output row of a tool. In our [glossary](../../GLOSSARY.md) it is a **Detection**. Nothing here was vetted, and no hit in this note is
a claim about its origin.

Labels: **real** = telescope data. **Real + injected** = telescope data with simulated signals added by the data's authors.
**Simulated** = no telescope data. **UNCERTAIN** = could not be settled here.

## Headline

Scan 0014 (real), 4.29 GB, ±4 Hz/s, S/N 10, `.h5` input already in the page cache, median of 5 runs. The crowded scan (real) has the same shape and far more interference ([below](#a-crowded-scan)).
Completeness is on the crowded scan with signals added by the data's authors (real + injected), over the 512 injections in its 14 quiet coarse channels.

| Tool | Median, s | Range, s | Load from others, cores | Median on the crowded scan, s | CPU cores used | Peak RSS, MiB | Peak GPU memory, MiB | Completeness at S/N 10 (95%) | Completeness, matched (95%) | Matched threshold / false alarms |
|---|---|---|---|---|---|---|---|---|---|---|
| seticore | 3.06 | 3.02 to 3.07 | 0.23 | 3.08 | 1.0 | 435 | 906 | 0.027 (0.016 to 0.045) | 0.117 (0.092 to 0.148) | 4.30 / 12 |
| seticore2 | 4.28 | 4.26 to 4.36 | 0.07 | 4.42 | 1.0 | 457 | 908 | 0.557 (0.513 to 0.599) | 0.820 (0.785 to 0.851) | 6.21 / 14 |
| hyperseti | 3.69 | 3.60 to 3.69 | 0.1 | 8.00 | 1.7 | 1077 | 988 | 0.654 (0.612 to 0.694) | 0.885 (0.854 to 0.910) | 6.43 / 13 |
| turboseti-rs-gpu | 3.25 | 3.23 to 3.27 | 0.0 | 8.11 | 2.2 | 727 | 4762 | 0.156 (0.127 to 0.190) | 0.312 (0.274 to 0.354) | 6.53 / 14 |
| turboseti-rs-cpu | 13.56 | 13.49 to 13.57 | 0.0 | 17.81 | 11.7 | 1382 | n/a | 0.156 (0.127 to 0.190) | 0.312 (0.274 to 0.354) | 6.53 / 14 |
| turboseti-rs-compat-gpu | 5.12 | 5.11 to 5.14 | 0.02 | not measured | 1.9 | 1290 | 4730 | 0.027 (0.016 to 0.045) | 0.117 (0.092 to 0.148) | 4.30 / 12 |
| turboseti-rs-compat-cpu | 13.84 | 13.82 to 13.85 | 0.31 | not measured | 10.1 | 1316 | n/a | 0.027 (0.016 to 0.045) | 0.117 (0.092 to 0.148) | 4.30 / 12 |
| turboseti-gpu | 16.74 | 16.66 to 16.84 | 0.1 | 18.98 | 1.2 | 1976 | 874 | 0.027 (0.016 to 0.045) | 0.117 (0.092 to 0.148) | 4.30 / 12 |
| turboseti-cpu | 86.88 | 86.76 to 88.13 | 0.18 | not measured | 1.1 | 1980 | n/a | 0.027 (0.016 to 0.045) | 0.117 (0.092 to 0.148) | 4.30 / 12 |
| bliss | 26.77 | 26.75 to 26.86 | 0.19 | 32.93 | 1.0 | 5486 | 11140 | 0.088 (0.066 to 0.116) | 0.088 (0.066 to 0.116) | 4 / 0, lowest run, limit not reached |
| bliss-nofilter | 26.88 | 26.82 to 26.91 | 0.41 | not measured | 1.0 | 5486 | 11148 | 0.518 (0.474 to 0.561) | 0.027 (0.016 to 0.045) | 80 / 0, lowest run under the limit |
| the-search | 13.85 | 13.70 to 14.03 | 0.15 | 106.20 | 14.2 | 5013 | n/a | 0.664 (0.622 to 0.704) | 0.854 (0.820 to 0.881) | 6.95 / 14 |
| the-search-noinj | 5.93 | 5.92 to 5.95 | 0.08 | 49.48 | 12.4 | 4377 | n/a | 0.664 (0.622 to 0.704) | 0.854 (0.820 to 0.881) | 6.95 / 14 |

- "Matched" means each tool's threshold was set to the lowest value that gives at most 14 false alarms in 14 quiet coarse channels
  ([definition](#false-alarms)). The two bliss rows are not at that value: see [bliss](#bliss-and-the-matched-threshold).
- **The matched column depends on 2 of the 14 quiet channels, 27 and 34.** All false alarms that set the thresholds of turboSETI, seticore and turboSETI-rs lie in 0.12 MHz of channel 34, where the noise level is higher.
  Without these two channels turboSETI recovers 0.535, seticore 0.538, turboSETI-rs 0.533 and bliss-nofilter 0.636. [The next table](#how-much-the-matched-column-depends-on-the-rule) shows this for every tool. Do not quote the matched column without it.
- the-search is version 0.2.0 at S/N 10. As released its threshold is 8: then it takes 14.77 s on scan 0014 and 148.06 s on the crowded scan, and recovers 400/512. It uses no GPU. the-search-noinj leaves out its own
  injection test, which no other tool here has, and lists the same signals (compared on the crowded scan at S/N 10: 101,194, all fields equal).
- **Where the other tools are better than The Search** has [its own section](#where-the-other-tools-are-better-than-the-search).
- Completeness was measured on the GPU versions of turboSETI and turboSETI-rs and is repeated in their CPU rows: at S/N 10 on the injected file the CPU
  and GPU hit lists were identical. The CPU versions were not run at the matched thresholds.
- An S/N of 10 is not the same quantity in each tool. turboSETI, seticore and turboSETI-rs `--compat-turboseti` report 0.24 of the single-channel
  local S/N, so their 10 is about 42 on this file.
- 168 of the 512 injections have a best achievable local S/N below 10 after Doppler smearing, so 344/512 (0.672) is the most that a tool with
  a calibrated S/N and a threshold of 10 would recover if noise did not move signals across the threshold.

### How much the matched column depends on the rule

**Made after the scores were known**, in answer to a [review](https://github.com/0xRowdy/the-search/pull/14#issuecomment-8161744329). The rule set beforehand is the first column, and the headline and all other tables use it. The other columns are
no better rules. They show what other reasonable ones would have given. "Without channel 34" and "without channels 27 and 34" allow one false alarm for each quiet channel that is left.

| Tool | rule set beforehand, 14 allowed | up to 20 false alarms | up to 28 false alarms | without channel 34, 13 allowed | without channels 27 and 34, 12 allowed | without the outer 5% of each channel, 14 allowed |
|---|---|---|---|---|---|---|
| seticore | 62/512 = 0.121 | 63/512 = 0.123 | 66/512 = 0.129 | 102/476 = 0.214 | 236/439 = 0.538 | 62/462 = 0.134 |
| seticore2 | 420/512 = 0.820 | 428/512 = 0.836 | 436/512 = 0.852 | 406/476 = 0.853 | 375/439 = 0.854 | 377/462 = 0.816 |
| hyperseti | 452/512 = 0.883 | 456/512 = 0.891 | 456/512 = 0.891 | 425/476 = 0.893 | 394/439 = 0.897 | 409/462 = 0.885 |
| turboseti-rs-gpu | 161/512 = 0.314 | 167/512 = 0.326 | 172/512 = 0.336 | 179/476 = 0.376 | 234/439 = 0.533 | 160/462 = 0.346 |
| turboseti-rs-compat-gpu | 62/512 = 0.121 | 63/512 = 0.123 | 68/512 = 0.133 | 103/476 = 0.216 | 235/439 = 0.535 | 62/462 = 0.134 |
| turboseti-gpu | 62/512 = 0.121 | 63/512 = 0.123 | 68/512 = 0.133 | 103/476 = 0.216 | 235/439 = 0.535 | 62/462 = 0.134 |
| bliss | 45/512 = 0.088 (limit not reached) | 45/512 = 0.088 (limit not reached) | 45/512 = 0.088 (limit not reached) | 42/476 = 0.088 (limit not reached) | 41/439 = 0.093 (limit not reached) | 45/462 = 0.097 (limit not reached) |
| bliss-nofilter | 43/512 = 0.084 | 74/512 = 0.145 | 104/512 = 0.203 | 261/476 = 0.548 | 279/439 = 0.636 | 43/462 = 0.093 |
| the-search | 437/512 = 0.854 | 449/512 = 0.877 | 457/512 = 0.893 | 425/476 = 0.893 | 393/439 = 0.895 | 405/462 = 0.877 |

Each cell comes from one run at a low threshold, cut afterwards at the lowest S/N that keeps to the limit. That is why the first column differs by 1 or 2 injections from the headline, which has fresh runs. For bliss-nofilter this
does not work well: a cut at 39.10 leaves 14 false alarms, but a fresh run at 41 gave 227. Its headline value is a run at 80 for that reason, and its cells here are rough.

- In every column The Search and hyperseti recover the most and lie within 0.03 of each other. seticore2 is third.
- How far the other tools are behind depends on the rule. From the first rule to the one without channels 27 and 34, turboSETI goes from 0.121 to 0.535, seticore from 0.121 to 0.538, turboSETI-rs from 0.314 to 0.533 and bliss-nofilter from 0.084 to 0.636.

The Search and hyperseti, compared on the same injections:

| Rule | The Search | hyperseti | Only The Search | Only hyperseti | p, sign test | Thresholds, both above |
|---|---|---|---|---|---|---|
| rule set beforehand | 437/512 | 452/512 | 1 | 16 | 0.00027 | 6.90 and 6.42 |
| up to 20 false alarms | 449/512 | 456/512 | 1 | 8 | 0.039 | 6.60 and 6.32 |
| up to 28 false alarms | 457/512 | 456/512 | 3 | 2 | 1 | 6.20 and 6.18 |
| without channel 34 | 425/476 | 425/476 | 2 | 2 | 1 | 6.20 and 6.23 |
| without channels 27 and 34 | 393/439 | 394/439 | 1 | 2 | 1 | 6.20 and 6.23 |
| without the outer 5% of each channel | 405/462 | 409/462 | 0 | 4 | 0.12 | 6.50 and 6.41 |

## Where the other tools are better than The Search

1. **They are faster.** On scan 0014 at S/N 10, seticore, turboSETI-rs, hyperseti and seticore2 need 3.06 to 4.28 s on the GPU. The Search needs 13.85 s on 14 of 16 hardware threads, 3.2 to 4.5 times as long. Without its own injection test it is
   5.93 s, still 1.4 to 1.9 times as long. turboSETI-rs on the CPU takes about as long as The Search: 13.56 s, and 13.12 s when repeated under the
   kernel that The Search ran under. Of the tools here, turboSETI (16.74 s on the GPU, 86.88 s on the CPU) and bliss (26.77 s) are slower.
2. **They slow down much less where there is much interference.** On the crowded scan seticore needs 3.08 s and seticore2 4.42 s, within 4% of scan 0014, and no other tool timed on both needs more than 2.5 times as long. The Search needs 106.20 s, 7.7 times its time on scan 0014 and 34 times that of seticore. As released,
   with its lower threshold, it needs 148.06 s. It used 5 of 16 threads there on average. Of its 101,194 signals 54% lie in 5 of the 64 coarse channels, which it searches as one piece of work each, so the last few probably keep the rest waiting. That was not tested. turboSETI-rs on the CPU needs 17.81 s.
3. **hyperseti recovered more under the rule set beforehand. Under some other rules the two are level.** At matched thresholds it recovered 453 of 512 and The Search 437; 17 injections were recovered by hyperseti only and 1 by The Search
   only (p = 0.00014, below). That p takes the two thresholds as given, and they hang on 14 false alarms, 8 of which lie in channel 34 for each of the two tools. Without channel 34 both recover 425 of 476. hyperseti stays ahead for every limit from 0 to 27 false alarms, and
   from 28 to 40, where the count ended, The Search is ahead by 1 to 4. All 17 are in the list of The Search at a threshold of 6.0, with S/N 6.2 to 6.9: it sees them, and the threshold that its false alarms force on it cuts them. This test does not show which of the two recovers more weak signals.
4. **All but bliss-nofilter give fewer false alarms at the same nominal threshold.** At S/N 10 The Search gave 5 in the quiet channels, hyperseti and seticore2 1, turboSETI, seticore, turboSETI-rs and bliss 0. Four of the 5 are an error of The Search 0.2.0: it reports a
   step in the noise level at 1609.863 MHz as drifting tones ([below](#what-the-false-alarms-are)). hyperseti and seticore2 report nothing there. [#145](https://github.com/0xRowdy/the-search/pull/145) has repaired that since, and the numbers on this page have not been measured again ([#142](https://github.com/0xRowdy/the-search/issues/142)). What S/N 10 means differs between them, which is why the
   matched thresholds exist.
5. **All but bliss need less main memory.** The Search used 5,013 MiB on scan 0014 and 33,212 MiB for six scans at once. seticore used 435 MiB, plus 906 MiB on the GPU.
6. **They let the user choose.** Threshold and drift range are options in every other tool. In The Search they are constants.

**What The Search does better in these tests.** It recovered more injections than seticore2, turboSETI, seticore, turboSETI-rs and bliss under every rule in the table above, without a GPU. Against seticore2, the closest, that is 17 injections of 512 under the rule set
beforehand and 18 to 28 under the others. Against the rest the size of the lead depends on the rule: 0.854 to 0.121 for turboSETI under the first one, 0.895 to 0.535 without channels 27 and 34. Of the 80 simulated chirps up to 10 Hz/s only The Search and seticore2 recovered all
([below](#second-check-simulated-chirps)).

**The same 512 injections, tool against tool**, at the matched thresholds of the rule set beforehand. The p values take those thresholds as given, so they say nothing about how much another rule would change:

| Other tool | Both | Only The Search | Only the other | Neither | p, sign test |
|---|---|---|---|---|---|
| hyperseti | 436 | 1 | 17 | 58 | 0.00014 |
| seticore2 | 420 | 17 | 0 | 75 | 1.5e-05 |
| turboseti-rs-gpu | 160 | 277 | 0 | 75 | 8.2e-84 |
| turboseti-rs-compat-gpu | 60 | 377 | 0 | 75 | 6.5e-114 |
| turboseti-gpu | 60 | 377 | 0 | 75 | 6.5e-114 |
| seticore | 60 | 377 | 0 | 75 | 6.5e-114 |
| bliss | 45 | 392 | 0 | 75 | 2e-118 |
| bliss-nofilter | 14 | 423 | 0 | 75 | 9.2e-128 |

## Machine

| | |
|---|---|
| CPU | AMD Ryzen 7 9800X3D, 8 cores, 16 threads, governor `performance` |
| Memory | 64 GB (60 GiB visible) |
| GPU | NVIDIA GeForce RTX 5090, 32,607 MiB, driver 620.85.02, power limit 600 W |
| Disk | Samsung 9100 PRO 2 TB. Not measured: inputs were cached |
| OS | Linux 7.3.10-5 on 2026-12-27, 7.3.11-1 on 2026-12-28, glibc 2.44 |

The machine is shared: it runs a desktop session on the same GPU, and other work of its owner was running on and off that day. Before each run the timer required that all other
processes together used under 0.3 CPU cores and the GPU was at or below 3%, 5 samples in a row. During each run it measured the CPU time used by everything else. A run during which others used more than 0.5
cores was discarded and repeated; the decision does not look at the wall time. Discarded runs stay in [`timing.csv`](../../bench/radio/results/timing.csv) as `disturbed`. A first series without this rule was
stopped and replaced ([`timing-first-attempt.csv`](../../bench/radio/results/timing-first-attempt.csv), not used), because turboseti-rs-cpu took 14.8 s and then 24.8 s with the same CPU time (151 s and 150 s).
turboseti-cpu was timed in two sittings, 1 run and then 4, because the machine became busy in between. "Load from others" beside each number is the most CPU cores that everything else used during any accepted run, and "Repeated" counts the discarded ones.

### Two kernels

The other tools were timed on scan 0014 under the first kernel. The Search and all runs on the crowded scan were timed after a system update, under the second. Three of the earlier measurements were
repeated under the second. The rule was set before the repeat: it agrees if the new median is within 5% of the old one.

| Tool | Median before, s | Median after, s | Range after, s | Runs after | Load from others, cores | Change |
|---|---|---|---|---|---|---|
| seticore | 3.06 | 3.02 | 3.01 to 3.03 | 5 | 0.23 | -1.3% |
| hyperseti | 3.69 | 3.57 | 3.57 to 3.62 | 6 | 0.32 | -3.3% |
| turboseti-rs-cpu | 13.56 | 13.12 | 13.08 to 13.21 | 5 | 0.0 | -3.2% |

All three agree, so the others were not repeated. All three are also faster than before, by 1.3 to 3.3%. A difference of a few percent between The Search and another tool on scan 0014 means nothing.

## Tools

| Name here | Version | Runs on | Settings besides ±4 Hz/s and the threshold |
|---|---|---|---|
| turboseti-cpu, -gpu | turboSETI 2.3.2 (PyPI), blimpy 2.1.4, numba 0.68.1, NumPy 1.26.4, CuPy 13.6.0, Python 3.11 | host | defaults; `-g y` for GPU |
| seticore | 1.0.6, commit `2e67818` | container | defaults |
| seticore2 | commit `4d6b7fc` | container | defaults (hit screening off) |
| turboseti-rs-cpu, -gpu | turboSETI-rs 0.1.0, commit `8350b45`, Rust 1.95.0, features `gpu hdf5` | host, CUDA 13.5 NVRTC | defaults (median and MAD noise) |
| turboseti-rs-compat-cpu, -gpu | same | same | `--compat-turboseti` |
| hyperseti | 2.0.0, commit `2967099`, its own `uv.lock`, extra `cuda13` | host, CUDA 13.5 libraries | preset `standard` |
| bliss | commit `2b98afe`, C++ `bliss_find_hits` | container | `--nchan-per-coarse 1048576 --number-coarse 64` |
| bliss-nofilter | same | same | adds `--nofilter-sigmaclip` |
| the-search | 0.2.0, the released Linux program, commit `cf994cc`, Blood 0.0.24 | host, CPU only | see [The Search](#the-search-020) |

Container: `nvidia/cuda:12.9.1-devel-ubuntu22.04` (digest in the [Dockerfile](../../bench/radio/install/Dockerfile)), gcc 11.4.0, HDF5 1.10.7. Full package lists:
`bench/radio/results/versions-*.txt`.

**Threads.** No thread count was set. turboSETI, seticore, seticore2, bliss and hyperseti used their defaults, turboSETI-rs used its rayon default of one
thread per hardware thread (16), and The Search the default pool of its runtime. The "CPU cores used" column is CPU time divided by wall time.

**Changes made to build or run:**
- bliss: `CMAKE_CUDA_ARCHITECTURES` changed from `all` to `120`. With `all`, CUDA 12.9.1 stops with a preprocessor error in thrust.
- seticore and seticore2: meson's `werror` turned off in advance; whether it is needed was not tested. No source change.
- hyperseti: the `cuda12` extra failed on this host (`libcufft.so.11` missing), so `cuda13` was used.
- turboSETI: CuPy 13.6.0 does not find NVIDIA's pip-installed libraries, so `LD_LIBRARY_PATH` points at them.

**Not run:** the seticore2 CPU branch `sc2b`, bliss on CPU, turboSETI with `-p` greater than 1, hyperseti's `jetsum` kernel. No tool failed to build.

## Inputs

All from `https://bldata.berkeley.edu/seti_benchmarking/`. Breakthrough Listen states no data licence that we could find, so the files are linked and not copied ([research note 01, "Terms"](../research/01-technosignature-landscape.md#terms)). SHA-256 computed after download; the multichirp value equals the one in research note 01.

| File | Kind | Bytes | SHA-256 |
|---|---|---|---|
| `blc44_guppi_59103_03070_DIAG_TIC159107668_0014.rawspec.0000.fil` | real | 4,294,967,691 | `1791bb3403798e0e2a1defb1e9d1c342f6ed1ba9333e1575f620ca9b7c17f004` |
| `gbt-chirp80-0.0020V-6002.20-6003.80-m10.0-10.0-Hzsec-45.81sec-1024K-Nsti-16.rawspec.0000.h5` | simulated | 103,997,303 | `faf61c70a1e7eb6895cebd6635a59c3bf5988ffdf61e720e3fa7fbbdc3655391` |
| `power_law_blc73_guppi_58832_16209_MESSIER031_0057.rawspec.0000.h5` | real + injected | 3,247,069,772 | `437266b816016de3e9f4e11cfc377c958b7ca307b797b05aa9b618e71eac3418` |
| `blc73_guppi_58832_16209_MESSIER031_0057.gpuspec.0000.h5` | real | 3,241,705,170 | `30566676dd5007ebc626419edeb124e0a1d3826c3ca2898c3117132000598686` |
| `blc44_guppi_59103_03394_DIAG_HIP95631_0015.rawspec.0000.fil` | real | 4,294,967,683 | `c060dea29481755023453afb000d183de763287f93287dbf6e9709af562db0f2` |
| `blc44_guppi_59103_03721_DIAG_TIC159107668_0016.rawspec.0000.fil` | real | 4,294,967,691 | `67296797178822028f19131d80d7c2997c2dcf85d0fd127ecff9876ecf3c9dca` |
| `blc44_guppi_59103_04071_DIAG_HIP94182_0017.rawspec.0000.fil` | real | 4,294,967,683 | `34738e904116dba1c77c2bb623a34e5aa53b8a148817072faf1106c2b8c4fe7e` |
| `blc44_guppi_59103_04430_DIAG_TIC159107668_0018.rawspec.0000.fil` | real | 4,294,967,691 | `9ef59ff2774de640a78db50d84471d1b8de90c92fb4b907907314dc1d15ef074` |
| `blc44_guppi_59103_04780_DIAG_HIP95802_0019.rawspec.0000.fil` | real | 4,294,967,683 | `d696cb2d055817416df852c24a0a148ce8d61d1e88f4238ff324997b23b29d99` |

`blc73 … gpuspec.0000.h5` is an addition to the original plan: it is the scan the injected file was made from, and serves as the control.
In the two coarse channels compared, 99.96% of samples are identical and the injected file is never lower.

seticore 1.0.6 cannot search `.fil` files (`FilReader::loadCoarseChannel` exits with a TODO), so scan 0014 was converted once with blimpy to
bitshuffle + LZ4 `.h5` (3,226,732,698 bytes, chunks of 1 × 1 × 65,536). `fil2h5.py` checks that all samples are identical. Conversion time is not in any row.

## Speed

Wall clock of the whole process, launched from a shell wrapper. One warm-up run comes first and is left out of the median (turboseti-cpu: none), so compiled GPU kernels were
cached on disk. Peak GPU memory comes from one extra run sampled every 50 ms, minus the memory in use before it; it includes the CUDA context, and
peaks shorter than 50 ms can be missed. Peak RSS counts memory-mapped file pages for `.fil` input.

| Tool | Input | S/N | Median, s | Range, s | Runs | Load from others, cores | Repeated | CPU cores used | Peak RSS, MiB | Peak GPU memory, MiB |
|---|---|---|---|---|---|---|---|---|---|---|
| seticore | 0014 `.h5` | 10 | 3.06 | 3.02 to 3.07 | 5 | 0.23 | 0 | 1.0 | 435 | 906 |
| seticore2 | 0014 `.h5` | 10 | 4.28 | 4.26 to 4.36 | 5 | 0.07 | 0 | 1.0 | 457 | 908 |
| hyperseti | 0014 `.fil` | 10 | 3.62 | 3.58 to 3.64 | 5 | 0.29 | 0 | 1.5 | 4991 | 990 |
| hyperseti | 0014 `.h5` | 10 | 3.69 | 3.60 to 3.69 | 5 | 0.1 | 3 | 1.7 | 1077 | 988 |
| turboseti-rs-gpu | 0014 `.fil` | 10 | 2.14 | 2.09 to 2.16 | 5 | 0.16 | 0 | 5.0 | 4815 | 4700 |
| turboseti-rs-gpu | 0014 `.h5` | 10 | 3.25 | 3.23 to 3.27 | 5 | 0.0 | 0 | 2.2 | 727 | 4762 |
| turboseti-rs-cpu | 0014 `.fil` | 10 | 11.67 | 11.64 to 11.72 | 5 | 0.38 | 0 | 14.2 | 6224 | n/a |
| turboseti-rs-cpu | 0014 `.h5` | 10 | 13.56 | 13.49 to 13.57 | 5 | 0.0 | 1 | 11.7 | 1382 | n/a |
| turboseti-rs-compat-gpu | 0014 `.fil` | 10 | 3.02 | 3.01 to 3.05 | 5 | 0.38 | 1 | 5.5 | 6079 | 4762 |
| turboseti-rs-compat-gpu | 0014 `.h5` | 10 | 5.12 | 5.11 to 5.14 | 5 | 0.02 | 0 | 1.9 | 1290 | 4730 |
| turboseti-rs-compat-cpu | 0014 `.fil` | 10 | 10.85 | 10.82 to 10.89 | 5 | 0.38 | 1 | 13.9 | 6160 | n/a |
| turboseti-rs-compat-cpu | 0014 `.h5` | 10 | 13.84 | 13.82 to 13.85 | 5 | 0.31 | 0 | 10.1 | 1316 | n/a |
| turboseti-gpu | 0014 `.h5` | 10 | 16.74 | 16.66 to 16.84 | 5 | 0.1 | 0 | 1.2 | 1976 | 874 |
| turboseti-cpu | 0014 `.h5` | 10 | 86.88 | 86.76 to 88.13 | 5 | 0.18 | 6 | 1.1 | 1980 | n/a |
| bliss | 0014 `.h5` | 10 | 26.77 | 26.75 to 26.86 | 5 | 0.19 | 2 | 1.0 | 5486 | 11140 |
| bliss-nofilter | 0014 `.h5` | 10 | 26.88 | 26.82 to 26.91 | 5 | 0.41 | 1 | 1.0 | 5486 | 11148 |
| the-search | 0014 `.fil` | 10 | 14.23 | 14.11 to 14.48 | 5 | 0.14 | 0 | 13.7 | 6080 | n/a |
| the-search | 0014 `.h5` | 10 | 13.85 | 13.70 to 14.03 | 5 | 0.15 | 0 | 14.2 | 5013 | n/a |
| the-search | 0014 `.h5` | 8.0 | 14.77 | 14.66 to 14.82 | 5 | 0.1 | 0 | 14.2 | 5270 | n/a |
| the-search-noinj | 0014 `.h5` | 10 | 5.93 | 5.92 to 5.95 | 5 | 0.08 | 0 | 12.4 | 4377 | n/a |
| the-search-hash | a file of zeros | n/a | 1.35 | 1.35 to 1.35 | 5 | 0.12 | 0 | 1.0 | 32 | n/a |
| the-search-cadence | six scans, `.fil` | 8.0 | 50.18 | 50.05 to 50.37 | 3 | 0.12 | 0 | 15.3 | 33212 | n/a |

The Search was given no warm-up run either: it is a compiled program and keeps nothing between runs. `the-search-cadence` was run 3 times.

### A crowded scan

`blc73 … gpuspec.0000.h5` (real), the control scan of the completeness test: 1501 to 1689 MHz, where satellites send. The Search counts 101,194 signals in it at S/N 10, against 159 in scan 0014. The Search was run 3 times, the others 5 times.
The `--compat-turboseti` rows, turboseti-cpu and bliss-nofilter were not timed on it.

| Tool | Input | S/N | Median, s | Range, s | Runs | Load from others, cores | Repeated | CPU cores used | Peak RSS, MiB | Peak GPU memory, MiB |
|---|---|---|---|---|---|---|---|---|---|---|
| seticore | crowded `.h5` | 10 | 3.08 | 3.07 to 3.09 | 5 | 0.23 | 0 | 1.0 | 433 | 906 |
| seticore2 | crowded `.h5` | 10 | 4.42 | 4.41 to 4.44 | 5 | 0.43 | 0 | 1.0 | 452 | 907 |
| hyperseti | crowded `.h5` | 10 | 8.00 | 7.94 to 8.03 | 5 | 0.05 | 0 | 1.3 | 1141 | 2312 |
| turboseti-rs-gpu | crowded `.h5` | 10 | 8.11 | 8.10 to 8.19 | 5 | 0.0 | 0 | 1.5 | 3795 | 4761 |
| turboseti-rs-cpu | crowded `.h5` | 10 | 17.81 | 17.79 to 17.86 | 5 | 0.0 | 0 | 9.1 | 4388 | n/a |
| turboseti-gpu | crowded `.h5` | 10 | 18.98 | 18.55 to 19.52 | 5 | 0.03 | 0 | 1.3 | 1841 | 904 |
| bliss | crowded `.h5` | 10 | 32.93 | 32.85 to 33.01 | 5 | 0.05 | 0 | 1.0 | 5459 | 11152 |
| the-search | crowded `.h5` | 10 | 106.20 | 106.08 to 106.27 | 3 | 0.08 | 0 | 5.0 | 4767 | n/a |
| the-search | crowded `.h5` | 8.0 | 148.06 | 147.87 to 148.18 | 3 | 0.04 | 0 | 4.5 | 4875 | n/a |
| the-search-noinj | crowded `.h5` | 10 | 49.48 | 48.02 to 49.48 | 3 | 0.05 | 0 | 5.7 | 4762 | n/a |

### Start-up, reading and search

Separate instrumented runs, median of the number shown, under the same idle and disturbance rules as the timed runs. *Start-up* is process start to the first read of the data. *Reading* is time inside HDF5 calls: copying from the page cache
and decompressing. How it was obtained: an `LD_PRELOAD` shim around `H5Dread` (seticore, seticore2, bliss), a wrapper around h5py reads (turboSETI, hyperseti), the tool's own
profile lines (turboSETI-rs GPU), or its reported search time minus its reported compute blocks (turboSETI-rs CPU). The turboSETI-rs totals are its own
"analyse complète" time, which excludes process start-up. *Rest* is the remainder: search, transfers to the GPU and output.

| Tool | Runs | Start-up, s | Reading, s | Rest, s | Total, s | Load from others, cores |
|---|---|---|---|---|---|---|
| seticore | 3 | 0.18 | 1.18 | 1.62 | 2.98 | 0.22 |
| seticore2 | 3 | 0.19 | 0.85 | 3.18 | 4.22 | 0.05 |
| hyperseti | 3 | 0.88 | 0.97 | 1.56 | 3.40 | 0.04 |
| turboseti-rs-gpu | 3 | not measured | 1.60 | 1.61 | 3.22 | 0 |
| turboseti-rs-cpu | 3 | not measured | 3.39 | 10.16 | 13.55 | 0.07 |
| turboseti-rs-compat-gpu | 3 | not measured | 1.57 | 3.48 | 5.06 | 0 |
| turboseti-rs-compat-cpu | 3 | not measured | 5.62 | 8.17 | 13.78 | 0.02 |
| turboseti-gpu | 3 | 1.01 | 14.69 | 1.59 | 17.29 | 0.03 |
| bliss | 3 | 0.10 | 1.66 | 24.99 | 26.74 | 0.05 |
| bliss-nofilter | 3 | 0.10 | 1.66 | 25.01 | 26.76 | 0.25 |

The Search was not instrumented like this; [its section](#the-search-020) splits its time another way. turboseti-cpu is missing: its one instrumented run was disturbed (others used 5.5 cores), and `phases.py` leaves out a tool without an accepted run. turboSETI and hyperseti read ahead on other threads while they search. Reading and searching then overlap, and *Rest* is a lower bound on the search time.

## Completeness

### Data

`power_law_blc73_…_0057.rawspec.0000.h5` (real + injected): 16 spectra of 18.25 s, 64 coarse channels, 1501 to 1689 MHz, 2,343 injected signals with |drift| up to 2 Hz/s and widths of
1 to 3 channels. The truth is in the file under `/setigen`.

**Three different "true S/N" values**, all in [`truth.csv`](../../bench/radio/results/truth.csv):

| Name | Meaning | Source |
|---|---|---|
| `zscore` | S/N in one channel **before** Doppler smearing | stored in the file |
| `snr_1ch` | S/N left in the best single channel along the true track | measured here from injected minus control |
| `snr_box` | the same for the best boxcar of 1 to 64 channels | measured here from injected minus control |

The file's authors did apply smearing: at 1.5 to 2 Hz/s the median `snr_1ch` is 0.19 × `zscore` and the median `snr_box` is 0.58 × `zscore` (quiet channels). Noise is 1.4826 × MAD of control sums along the
same drift within 1,000 channels.

### Matching

A hit recovers an injection if it is within 20 channels (56 Hz) of it at mid-scan and within 0.2 Hz/s in drift, and the same hit (3 Hz, 1e-4 Hz/s, 1% in S/N) is not in the
control scan. Injections are at least 70 kHz apart.

Frequency conventions, checked by fitting (reported − true start frequency) against true drift:

| Tool | Fitted slope, s | Convention |
|---|---|---|
| seticore | 9.0 ± 0.4 | middle of the first spectrum |
| seticore2 | 145.4 ± 0.0 | middle of the scan |
| hyperseti | 8.9 ± 0.1 | middle of the first spectrum |
| turboseti-rs-gpu | 8.8 ± 0.2 | middle of the first spectrum |
| turboseti-rs-compat-gpu | 9.0 ± 0.3 | middle of the first spectrum |
| turboseti-gpu | 9.0 ± 0.3 | middle of the first spectrum |
| bliss | 145.9 ± 0.3 | middle of the scan |
| bliss-nofilter | 146.4 ± 0.1 | middle of the scan |
| the-search | 0.0 ± 0.1 | start of the scan |

Taking the start of the scan predicts 0 s, the middle of the first spectrum 9.1 s, and the middle of the scan 146.0 s. The matcher treats The Search like the 9.1 s tools, which misplaces it by at most 18 Hz.
Halving both tolerances changed the recovered count by at most 3 of 2,343 and doubling them by at most 8. Hits from the control scan alone matched at most 12 of the 2,343 injections for The Search and at most 3 for every other tool, which is the chance rate. In the quiet channels, at S/N 10 and at the
matched thresholds, none matched for any tool.

### False alarms

The band holds satellite and other interference, so most hits are real transmissions and the hit count is not a false-alarm count. Two steps separate them:

1. **Control scan.** Every tool also ran on the same observation without injections. Nothing found there can be an injection.
2. **Quiet coarse channels.** A coarse channel is quiet if, in the control scan, no fine channel exceeds 8σ in the 16-spectrum sum or 10σ in any single spectrum, with σ and baseline
   taken from blocks of 1,024 channels (`truth.py`, no search tool involved; the outer 5% on each side and 33 channels around DC are ignored for this decision). 14 of 64 pass:
   5, 7, 8, 12, 14, 15, 17, 18, 25, 26, 27, 34, 62, 63. That is 41.0 MHz for 292 s.

**A false alarm is a hit in the control scan inside a quiet coarse channel.** It can be noise, an artefact of the tool, or interference too weak, too fast-drifting or too wide for the
criterion.

**Matched threshold:** the lowest at which a tool gives at most 14 false alarms, one per quiet coarse channel. This rule was fixed before any completeness was read. It was found from one run
at a low threshold and confirmed by a rerun at the value shown. For The Search it is 6.95. Its report rounds S/N to 0.1, so that value lies between two steps of its list. A run at 7.0 gave 13.

| Tool | Matched threshold | False alarms there | False alarms at S/N 10 | Reported S/N ÷ `snr_1ch` |
|---|---|---|---|---|
| seticore | 4.30 | 12 | 0 | 0.240 |
| seticore2 | 6.21 | 14 | 1 | 1.014 |
| hyperseti | 6.43 | 13 | 1 | 1.054 |
| turboseti-rs-gpu | 6.53 | 14 | 0 | 0.655 |
| turboseti-rs-compat-gpu | 4.30 | 12 | 0 | 0.241 |
| turboseti-gpu | 4.30 | 12 | 0 | 0.241 |
| bliss | 4 (lowest run, limit not reached) | 0 | 0 | 0.992 |
| bliss-nofilter | 80 (lowest run under the limit) | 0 | 1229 | 0.965 |
| the-search | 6.95 | 14 | 5 | 1.035 |

#### What the false alarms are

- **A broad rise of the noise level in channel 34.** All 12 false alarms of turboSETI and of seticore and all 14 of turboSETI-rs at their matched thresholds lie between 1588.918 and 1589.032 MHz, at drifts from -4.0 to +3.3 Hz/s. The noise level is highest there, 1.46 times the median of
  the channel. turboSETI takes one noise figure for a whole coarse channel ([ADR 0004](../adr/0004-radio-noise-is-local.md)), so its S/N rises with the level. The quiet test cannot see this, because it compares each channel with its own block of 1,024.
- **Channel 27** has its rise next to the wideband signal in channel 28: 1.13 times its median. Together with channel 34 it holds all false alarms of bliss-nofilter at S/N 10 and 41.
- **A step of the noise level, reported by The Search 0.2.0 as tones.** Four of its five false alarms at S/N 10 have S/N 24.5, 22.5, 10.4 and 25.8 and lie within 250 fine channels of the border between coarse channels 26 and 27, at 1609.863 MHz. The noise level jumps by 26% there, 10 times the noise
  of a fine channel. At 6.95 two are left there, and three more lie at the border of 4 and 5, where the step is 6%. This was an error of the program. Since [#145](https://github.com/0xRowdy/the-search/pull/145) it measures the noise around each channel, and reports nothing at either border ([ADR 0004](../adr/0004-radio-noise-is-local.md)).
- **A line at 1610.000 MHz without drift**, S/N 15.1 to 16.2, 49,000 channels from the edge of channel 26. The Search, hyperseti and seticore2 all report it. It is the fifth false alarm of The Search at S/N 10.
- **Perhaps one weak transmitter.** 6 of the 14 of The Search, 6 of the 13 of hyperseti and 8 of the 14 of seticore2 lie between 1587.075 and 1587.315 MHz in channel 34, all with a drift of -0.25 to -0.35 Hz/s. UNCERTAIN: what sends there was not looked up.

#### bliss and the matched threshold

- **bliss** gave 0 false alarms at 10, 6, 5 and 4. Lower values were not run, so its limit was not reached. The tables use the run at 4. Completeness was 45/512 at 10 and at 4.
- **bliss-nofilter** gave more than 14 false alarms at every threshold run up to 41 and 0 at 80. The tables use the run at 80. The lowest passing value lies somewhere between 41 and 80, so its
  matched completeness is between 14/512 and 44/512 if recovery falls steadily with the threshold.

| Threshold of the run | False alarms, 14 quiet channels | Recovered, quiet |
|---|---|---|
| 8.0 | 1584 | 309/512 = 0.604 (0.560 to 0.645) |
| 10 | 1229 | 265/512 = 0.518 (0.474 to 0.561) |
| 41 | 227 | 44/512 = 0.086 (0.065 to 0.113) |
| 80 | 0 | 14/512 = 0.027 (0.016 to 0.045) |
| 160 | 2 | 5/512 = 0.010 (0.004 to 0.023) |

At S/N 10 and at 41 all of bliss-nofilter's false alarms are in channels 27 and 34, which are next to channels holding wideband signals. At 8.0 those two hold 1,571 and the other 12 hold 13.

### Results, quiet coarse channels

Recovered / total. Brackets are 95% Wilson intervals.

| Tool | S/N threshold | Rule | Recovered = completeness (95%) | False alarms, quiet | Hits, injected / control scan |
|---|---|---|---|---|---|
| seticore | 10 | S/N 10 | 14/512 = 0.027 (0.016 to 0.045) | 0 | 3270 / 3201 |
| seticore | 4.30 | matched | 60/512 = 0.117 (0.092 to 0.148) | 12 | 5604 / 5385 |
| seticore2 | 10 | S/N 10 | 285/512 = 0.557 (0.513 to 0.599) | 1 | 6766 / 5865 |
| seticore2 | 6.21 | matched | 420/512 = 0.820 (0.785 to 0.851) | 14 | 10604 / 9283 |
| hyperseti | 10 | S/N 10 | 335/512 = 0.654 (0.612 to 0.694) | 1 | 21672 / 20234 |
| hyperseti | 6.43 | matched | 453/512 = 0.885 (0.854 to 0.910) | 13 | 48617 / 47233 |
| turboseti-rs-gpu | 10 | S/N 10 | 80/512 = 0.156 (0.127 to 0.190) | 0 | 5189 / 4939 |
| turboseti-rs-gpu | 6.53 | matched | 160/512 = 0.312 (0.274 to 0.354) | 14 | 6641 / 6159 |
| turboseti-rs-compat-gpu | 10 | S/N 10 | 14/512 = 0.027 (0.016 to 0.045) | 0 | 3133 / 3065 |
| turboseti-rs-compat-gpu | 4.30 | matched | 60/512 = 0.117 (0.092 to 0.148) | 12 | 5412 / 5194 |
| turboseti-gpu | 10 | S/N 10 | 14/512 = 0.027 (0.016 to 0.045) | 0 | 3136 / 3068 |
| turboseti-gpu | 4.30 | matched | 60/512 = 0.117 (0.092 to 0.148) | 12 | 5413 / 5195 |
| bliss | 10 | S/N 10 | 45/512 = 0.088 (0.066 to 0.116) | 0 | 18452 / 18266 |
| bliss | 4 | lowest run, limit not reached | 45/512 = 0.088 (0.066 to 0.116) | 0 | 13409 / 13240 |
| bliss-nofilter | 80 | lowest run under the limit | 14/512 = 0.027 (0.016 to 0.045) | 0 | 9590 / 9537 |
| bliss-nofilter | 10 | S/N 10 | 265/512 = 0.518 (0.474 to 0.561) | 1229 | 55354 / 54315 |
| the-search | 10 | S/N 10 | 340/512 = 0.664 (0.622 to 0.704) | 5 | 102492 / 101194 |
| the-search | 8.0 | as shipped | 400/512 = 0.781 (0.743 to 0.815) | 5 | 122079 / 120563 |
| the-search | 6.95 | matched | 437/512 = 0.854 (0.820 to 0.881) | 14 | 136941 / 135261 |

CPU and GPU runs of turboSETI gave the same hit list on the injected file at S/N 10, as did CPU and GPU runs of turboSETI-rs, so only GPU rows are shown.

**By `zscore`, S/N 10**

| Tool | S/N threshold | 10 to 12.5 | 12.5 to 15 | 15 to 20 | 20 to 30 | 30 to 50 | 50 to 100 | 100 to 1000 |
|---|---|---|---|---|---|---|---|---|
| seticore | 10 | 0/122 | 0/80 | 0/104 | 0/85 | 1/62 | 5/40 | 8/19 |
| seticore2 | 10 | 27/122 | 31/80 | 51/104 | 59/85 | 58/62 | 40/40 | 19/19 |
| hyperseti | 10 | 42/122 | 41/80 | 66/104 | 65/85 | 62/62 | 40/40 | 19/19 |
| turboseti-rs-gpu | 10 | 0/122 | 0/80 | 5/104 | 12/85 | 20/62 | 26/40 | 17/19 |
| turboseti-rs-compat-gpu | 10 | 0/122 | 0/80 | 0/104 | 0/85 | 1/62 | 5/40 | 8/19 |
| turboseti-gpu | 10 | 0/122 | 0/80 | 0/104 | 0/85 | 1/62 | 5/40 | 8/19 |
| bliss | 10 | 0/122 | 0/80 | 0/104 | 2/85 | 8/62 | 18/40 | 17/19 |
| bliss-nofilter | 10 | 36/122 | 22/80 | 52/104 | 55/85 | 48/62 | 34/40 | 18/19 |
| the-search | 10 | 45/122 | 42/80 | 64/104 | 68/85 | 62/62 | 40/40 | 19/19 |

**By `zscore`, matched thresholds**

| Tool | S/N threshold | 10 to 12.5 | 12.5 to 15 | 15 to 20 | 20 to 30 | 30 to 50 | 50 to 100 | 100 to 1000 |
|---|---|---|---|---|---|---|---|---|
| seticore | 4.30 | 0/122 | 0/80 | 3/104 | 6/85 | 13/62 | 21/40 | 17/19 |
| seticore2 | 6.21 | 79/122 | 56/80 | 88/104 | 76/85 | 62/62 | 40/40 | 19/19 |
| hyperseti | 6.43 | 91/122 | 67/80 | 90/104 | 84/85 | 62/62 | 40/40 | 19/19 |
| turboseti-rs-gpu | 6.53 | 9/122 | 9/80 | 26/104 | 29/85 | 37/62 | 33/40 | 17/19 |
| turboseti-rs-compat-gpu | 4.30 | 0/122 | 0/80 | 3/104 | 6/85 | 13/62 | 21/40 | 17/19 |
| turboseti-gpu | 4.30 | 0/122 | 0/80 | 3/104 | 6/85 | 13/62 | 21/40 | 17/19 |
| bliss | 4 | 0/122 | 0/80 | 0/104 | 2/85 | 8/62 | 18/40 | 17/19 |
| bliss-nofilter | 80 | 0/122 | 0/80 | 0/104 | 0/85 | 0/62 | 2/40 | 12/19 |
| the-search | 6.95 | 86/122 | 58/80 | 89/104 | 83/85 | 62/62 | 40/40 | 19/19 |

**By |drift| in Hz/s, S/N 10** (one channel per spectrum is 0.153 Hz/s)

| Tool | S/N threshold | 0 to 0.153 | 0.153 to 0.5 | 0.5 to 1.0 | 1.0 to 1.5 | 1.5 to 2.0 |
|---|---|---|---|---|---|---|
| seticore | 10 | 4/42 | 5/96 | 2/129 | 0/116 | 3/129 |
| seticore2 | 10 | 37/42 | 68/96 | 80/129 | 51/116 | 49/129 |
| hyperseti | 10 | 37/42 | 67/96 | 90/129 | 67/116 | 74/129 |
| turboseti-rs-gpu | 10 | 15/42 | 22/96 | 16/129 | 14/116 | 13/129 |
| turboseti-rs-compat-gpu | 10 | 4/42 | 5/96 | 2/129 | 0/116 | 3/129 |
| turboseti-gpu | 10 | 4/42 | 5/96 | 2/129 | 0/116 | 3/129 |
| bliss | 10 | 7/42 | 15/96 | 9/129 | 6/116 | 8/129 |
| bliss-nofilter | 10 | 29/42 | 55/96 | 62/129 | 56/116 | 63/129 |
| the-search | 10 | 35/42 | 72/96 | 91/129 | 69/116 | 73/129 |

**By |drift| in Hz/s, matched thresholds**

| Tool | S/N threshold | 0 to 0.153 | 0.153 to 0.5 | 0.5 to 1.0 | 1.0 to 1.5 | 1.5 to 2.0 |
|---|---|---|---|---|---|---|
| seticore | 4.30 | 10/42 | 19/96 | 14/129 | 7/116 | 10/129 |
| seticore2 | 6.21 | 42/42 | 91/96 | 113/129 | 83/116 | 91/129 |
| hyperseti | 6.43 | 42/42 | 92/96 | 116/129 | 98/116 | 105/129 |
| turboseti-rs-gpu | 6.53 | 31/42 | 44/96 | 35/129 | 29/116 | 21/129 |
| turboseti-rs-compat-gpu | 4.30 | 10/42 | 19/96 | 14/129 | 7/116 | 10/129 |
| turboseti-gpu | 4.30 | 10/42 | 19/96 | 14/129 | 7/116 | 10/129 |
| bliss | 4 | 7/42 | 15/96 | 9/129 | 6/116 | 8/129 |
| bliss-nofilter | 80 | 0/42 | 3/96 | 2/129 | 3/116 | 6/129 |
| the-search | 6.95 | 42/42 | 91/96 | 113/129 | 91/116 | 100/129 |

**By `snr_box`, the S/N that is left to find, S/N 10**

| Tool | S/N threshold | 0 to 5 | 5 to 7 | 7 to 10 | 10 to 15 | 15 to 25 | 25 to 50 | 50 to 1000 |
|---|---|---|---|---|---|---|---|---|
| seticore | 10 | 0/41 | 0/43 | 0/84 | 0/132 | 0/112 | 0/65 | 14/35 |
| seticore2 | 10 | 0/41 | 0/43 | 3/84 | 70/132 | 112/112 | 65/65 | 35/35 |
| hyperseti | 10 | 0/41 | 0/43 | 13/84 | 110/132 | 112/112 | 65/65 | 35/35 |
| turboseti-rs-gpu | 10 | 0/41 | 0/43 | 0/84 | 0/132 | 13/112 | 33/65 | 34/35 |
| turboseti-rs-compat-gpu | 10 | 0/41 | 0/43 | 0/84 | 0/132 | 0/112 | 0/65 | 14/35 |
| turboseti-gpu | 10 | 0/41 | 0/43 | 0/84 | 0/132 | 0/112 | 0/65 | 14/35 |
| bliss | 10 | 0/41 | 0/43 | 0/84 | 0/132 | 2/112 | 10/65 | 33/35 |
| bliss-nofilter | 10 | 0/41 | 0/43 | 19/84 | 72/132 | 90/112 | 49/65 | 35/35 |
| the-search | 10 | 0/41 | 0/43 | 17/84 | 111/132 | 112/112 | 65/65 | 35/35 |

**By `snr_box`, matched thresholds**

| Tool | S/N threshold | 0 to 5 | 5 to 7 | 7 to 10 | 10 to 15 | 15 to 25 | 25 to 50 | 50 to 1000 |
|---|---|---|---|---|---|---|---|---|
| seticore | 4.30 | 0/41 | 0/43 | 0/84 | 0/132 | 6/112 | 20/65 | 34/35 |
| seticore2 | 6.21 | 0/41 | 13/43 | 63/84 | 132/132 | 112/112 | 65/65 | 35/35 |
| hyperseti | 6.43 | 2/41 | 26/43 | 81/84 | 132/132 | 112/112 | 65/65 | 35/35 |
| turboseti-rs-gpu | 6.53 | 0/41 | 0/43 | 2/84 | 12/132 | 63/112 | 48/65 | 35/35 |
| turboseti-rs-compat-gpu | 4.30 | 0/41 | 0/43 | 0/84 | 0/132 | 6/112 | 20/65 | 34/35 |
| turboseti-gpu | 4.30 | 0/41 | 0/43 | 0/84 | 0/132 | 6/112 | 20/65 | 34/35 |
| bliss | 4 | 0/41 | 0/43 | 0/84 | 0/132 | 2/112 | 10/65 | 33/35 |
| bliss-nofilter | 80 | 0/41 | 0/43 | 0/84 | 0/132 | 0/112 | 0/65 | 14/35 |
| the-search | 6.95 | 0/41 | 21/43 | 72/84 | 132/132 | 112/112 | 65/65 | 35/35 |

Of the 212 quiet-channel injections with `snr_box` of 15 or more, bliss-nofilter at S/N 10 missed 38, and 33 of those are in the outer 12.5% of a coarse channel on either side.
hyperseti and seticore2 missed none.

### Results, whole band

All 2,343 injections, including those on top of interference. The last column is hits in the injected and control scans; the difference between tools there is mostly interference.

| Tool | S/N threshold | Rule | Recovered = completeness (95%) | False alarms, quiet | Hits, injected / control scan |
|---|---|---|---|---|---|
| seticore | 10 | S/N 10 | 71/2343 = 0.030 (0.024 to 0.038) | 0 | 3270 / 3201 |
| seticore | 4.30 | matched | 238/2343 = 0.102 (0.090 to 0.115) | 12 | 5604 / 5385 |
| seticore2 | 10 | S/N 10 | 942/2343 = 0.402 (0.382 to 0.422) | 1 | 6766 / 5865 |
| seticore2 | 6.21 | matched | 1449/2343 = 0.618 (0.599 to 0.638) | 14 | 10604 / 9283 |
| hyperseti | 10 | S/N 10 | 1335/2343 = 0.570 (0.550 to 0.590) | 1 | 21672 / 20234 |
| hyperseti | 6.43 | matched | 1823/2343 = 0.778 (0.761 to 0.794) | 13 | 48617 / 47233 |
| turboseti-rs-gpu | 10 | S/N 10 | 263/2343 = 0.112 (0.100 to 0.126) | 0 | 5189 / 4939 |
| turboseti-rs-gpu | 6.53 | matched | 509/2343 = 0.217 (0.201 to 0.234) | 14 | 6641 / 6159 |
| turboseti-rs-compat-gpu | 10 | S/N 10 | 72/2343 = 0.031 (0.025 to 0.038) | 0 | 3133 / 3065 |
| turboseti-rs-compat-gpu | 4.30 | matched | 240/2343 = 0.102 (0.091 to 0.115) | 12 | 5412 / 5194 |
| turboseti-gpu | 10 | S/N 10 | 72/2343 = 0.031 (0.025 to 0.038) | 0 | 3136 / 3068 |
| turboseti-gpu | 4.30 | matched | 240/2343 = 0.102 (0.091 to 0.115) | 12 | 5413 / 5195 |
| bliss | 10 | S/N 10 | 188/2343 = 0.080 (0.070 to 0.092) | 0 | 18452 / 18266 |
| bliss | 4 | lowest run, limit not reached | 180/2343 = 0.077 (0.067 to 0.088) | 0 | 13409 / 13240 |
| bliss-nofilter | 80 | lowest run under the limit | 63/2343 = 0.027 (0.021 to 0.034) | 0 | 9590 / 9537 |
| bliss-nofilter | 10 | S/N 10 | 967/2343 = 0.413 (0.393 to 0.433) | 1229 | 55354 / 54315 |
| the-search | 10 | S/N 10 | 1366/2343 = 0.583 (0.563 to 0.603) | 5 | 102492 / 101194 |
| the-search | 8.0 | as shipped | 1622/2343 = 0.692 (0.673 to 0.711) | 5 | 122079 / 120563 |
| the-search | 6.95 | matched | 1777/2343 = 0.758 (0.741 to 0.775) | 14 | 136941 / 135261 |

The same breakdowns for the whole band are in [`completeness.csv`](../../bench/radio/results/completeness.csv).

### Agreement between turboSETI and its rewrites

Injected file, S/N 10: turboSETI-rs `--compat-turboseti` gave 3,133 of turboSETI's 3,136 hits and no others, with S/N equal to 4e-7. seticore gave 3,270 hits, 1,707 of them at zero drift, which
turboSETI drops; 1,543 of turboSETI's 3,136 matched within 4 Hz and 0.001 Hz/s, with a median S/N ratio of 1.0003. UNCERTAIN: why the other 1,593 did not match. The rule in research note 01 (seticore removes duplicates before
dropping zero drift) would produce this, but it was not tested.

### Second check: simulated chirps

`gbt-chirp80-…-45.81sec-….h5` (**simulated**): 80 signals of equal strength, −10 to +10 Hz/s, ideal S/N 103.9, 8 spectra of 5.7 s. Searched at ±10 Hz/s, S/N 10. Its README on the
server speaks of branches "sc2" and "sc3" and gives K. M. Houston's 2025 paper as the baseline of "sc2", and Houston is the author of seticore2. So the file seems to come from the work on seticore2, which should be kept in mind beside its 80 of 80. Truth is not in the file. It was taken from
the README (80 equal steps) and the start-of-scan convention was inferred from the tools' own hits, so this table is weaker evidence than the one above. The Search has no option for the drift range and searched ±27.3 Hz/s here, because its limit is a number of steps. Of its 89 signals 80 match a chirp.

| Tool | Hits | Recovered of 80 | of 8 at up to 1 Hz/s | of 40 above 5 Hz/s | Median S/N, up to 1 Hz/s | Median S/N, above 5 Hz/s |
|---|---|---|---|---|---|---|
| seticore | 30 | 26 | 7 | 0 | 35.0 | n/a |
| seticore2 | 81 | 80 | 8 | 40 | 77.8 | 24.2 |
| hyperseti | 84 | 79 | 8 | 39 | 76.2 | 31.0 |
| turboseti-rs-cpu | 43 | 39 | 7 | 1 | 47.1 | 10.2 |
| turboseti-rs-compat-cpu | 30 | 26 | 7 | 0 | 35.0 | n/a |
| turboseti-cpu | 30 | 26 | 7 | 0 | 35.0 | n/a |
| bliss | 67 | 62 | 8 | 22 | 76.3 | 34.5 |
| bliss-nofilter | 82 | 75 | 8 | 35 | 76.3 | 32.6 |
| the-search | 89 | 80 | 8 | 40 | 79.3 | 30.1 |

## The Search, 0.2.0

**What was run.** The released Linux program: `the-search radio FILE --json`. The package has SHA-256 `9f1ae72f71512f649d2490f25d9d78d3ef25a797508eb3b94535cbf0dd03393a`, and `gh attestation verify` says that it was built
from the tag `v0.2.0`, commit `cf994cc`. On this machine it reproduced the known answers `verify radio`, `verify radio-limits` and `verify satellites`. It opens the injected file as published.

**Thresholds.** The command has no option for it: `min_snr` is a constant, 8.0 as released. For S/N 10 and the matched threshold the tag was built again with only that constant changed
([`install/the-search.sh`](../../bench/radio/install/the-search.sh)). A build with nothing changed gave the same report as the released program, byte for byte, on the injected scan. The drift limit is built in too: 392 steps of
0.0102 Hz/s, which is 4.0 Hz/s.

**What its time includes that no other tool here does.** It reads the whole input for its SHA-256, and it measures its own completeness, which repeats the search with simulated tones in about 8 of the 64 windows.
`the-search-noinj` leaves the second out. `the-search-hash` is start-up and hashing alone, on a file of zeros of the same length, which is refused afterwards. On scan 0014 at S/N 10:

| Part | Seconds |
|---|---|
| start-up and SHA-256 | 1.35 |
| reading, searching, checking and writing the report | 4.58 |
| its own injection test | 7.92 |
| all | 13.85 |

The parts are differences of medians. The first was measured alone, and in the full run it may take a little more or less.

**What was scored.** With one scan the report lists every signal: the number of detections in the JSON equals the count in its `searched` text in all eight runs that were scored. The limit of 100 applies only to
tones also heard in a scan that points elsewhere, so it does not affect the single-scan rows. The JSON rounds to 1 Hz, 0.001 Hz/s and 0.1 in S/N. A detection is a *signal*: lines whose areas touch for half the scan
count once, with the place and drift of the brightest.

**Its own completeness figures are not comparable with these.** Its report defines strength as the S/N of a tone whose whole power falls in one channel. The file's `zscore` is per channel, for signals 1 to 3 channels wide, and the
injected drifts stop at 2 Hz/s, not 4.

**What was not scored.** The checks that compare scans (`off-source`, `seen-every-time`, `lookalikes`) need a cadence, and the injected file has none. Nothing here measures them. `the-search-cadence` is the time for all six scans of
scan 0014's cadence with these checks. turboSETI, turboSETI-rs and hyperseti have ON-OFF comparisons of their own, as separate steps on their hit lists. They were not run, so that row has nothing beside it.

**Compared with the version scored before.** An earlier build (`0655ef2`, before the first release) recovered 340 at S/N 10 and 400 at 8, the same counts as 0.2.0. At 6.95 it gave 15 false alarms, and 0.2.0 gives 14. Most of what changed since is in the checks and in searches of several scans, which this test does not reach. Its time had not been measured.

## What this comparison cannot tell us

- **One observation.** All completeness numbers come from one 5-minute scan at 1501 to 1689 MHz with one receiver. Other bands have other bandpass shapes and interference.
- **Only up to 2 Hz/s.** The injections stop there while the search ran to ±4 Hz/s. Nothing here measures recovery between 2 and 4 Hz/s on real data.
- **Only one kind of signal.** Constant drift, constant brightness, 1 to 3 channels wide. Pulsed, wide, curved or intermittent signals were not tested.
- **False alarms are counted in 41 MHz of one scan.** 14 events carry a Poisson uncertainty of about 27%, and the quiet-channel rule cannot see weak or fast-drifting interference. The matched thresholds are for
  this scan and should not be reused elsewhere.
- **The quiet channels were chosen by our own statistic, and it cannot see broad structure.** A tool whose noise figure covers a whole coarse channel is charged with false alarms where the level rises, as happened to turboSETI, seticore, turboSETI-rs and bliss-nofilter in channels 27 and 34. The
  Search measures noise in blocks of 1,024 channels, as the quiet test does, so the test suits it. [The table](#how-much-the-matched-column-depends-on-the-rule) shows how much hangs on this.
- **Defaults, not best settings.** Each tool ran as shipped apart from drift range and threshold. Its authors might configure it differently.
- **Speed on one input shape, one GPU and cached files.** Disk speed, longer scans, other GPUs and many files per process were not measured. One process start is charged to every scan; a survey that keeps the
  process alive would pay it once.
- **Container and host runs are mixed.** seticore, seticore2 and bliss ran inside a container and the timer ran inside it too, so container start-up is not counted. Any other effect of the container was not measured.
- **Two scans were timed.** They have the same shape (16 × 67,108,864 samples) but not the same interference, and the time of some tools depends on it. How long another scan takes cannot be read off these two.
- **No ON-OFF test.** The six scans of a cadence were searched together by The Search only, for its time. What its checks explain or leave was not compared with anything here. The hit counts of single scans say nothing about what would be left after such a test.
- **The Search is judged by its own project.** The rules were fixed before any version of it was scored, but the people and agents overlap. An earlier version was scored on the same injected file while this one was being written, and the reader was
  extended so that it can open that file. Only the commit about the reader names the file ([#15](https://github.com/0xRowdy/the-search/pull/15)), but nobody outside checked that the search was not tuned on it.
- **Not independent.** The same agent chose the rules, wrote the matcher and ran the tools. The review should start with `truth.py` and `report.py`.

## Repeat it

On a Linux host with an NVIDIA GPU, Docker, `uv`, `curl` and CUDA 13 libraries in `/opt/cuda`. Everything is written under `$BENCH` (default `~/dev/bench-seti`). No root is needed.

```sh
rsync -a bench/radio/ HOST:dev/bench-seti/scripts/ && ssh HOST && cd ~/dev/bench-seti && . scripts/env.sh
scripts/download.sh data scripts/data-files.txt out/hashes.csv
for r in UCBerkeleySETI/turbo_seti lacker/seticore khouston22/seticore2 UCBerkeleySETI/hyperseti UCBerkeleySETI/bliss MaxIKweeger/turboSETI-rs; do
  git clone --recursive https://github.com/$r src/${r#*/}; done
scripts/install/image.sh; scripts/install/turboseti.sh; scripts/install/hyperseti.sh; scripts/install/turboseti-rs.sh
scripts/install/seticore.sh seticore; scripts/install/seticore.sh seticore2; scripts/install/bliss.sh
in_container bash -c 'gcc -O2 -shared -fPIC $(pkg-config --cflags hdf5) -o scripts/h5read_shim.so scripts/h5read_shim.c -ldl'

PY=envs/turboseti/bin/python
S=blc44_guppi_59103_03070_DIAG_TIC159107668_0014.rawspec.0000; mkdir -p derived; $PY -I scripts/fil2h5.py data/$S.fil derived/$S.h5

scripts/install/the-search.sh v0.2.0 9f1ae72f71512f649d2490f25d9d78d3ef25a797508eb3b94535cbf0dd03393a 10 6.0 6.95 7.0

# speed
WAIT=60 scripts/timing.sh out/timing.csv        # 5 runs of each. With RUNS=3 and labels: only these, 3 runs of each
$PY scripts/timing_summary.py out/timing.csv
scripts/phases.sh logs/phases seticore seticore2 hyperseti turboseti-gpu bliss bliss-nofilter turboseti-rs-gpu turboseti-rs-cpu turboseti-rs-compat-gpu turboseti-rs-compat-cpu turboseti-cpu;  $PY scripts/phases.py logs/phases

# completeness
I=data/power_law_blc73_guppi_58832_16209_MESSIER031_0057.rawspec.0000.h5  C=data/blc73_guppi_58832_16209_MESSIER031_0057.gpuspec.0000.h5
mkdir -p out/completeness; $PY -I scripts/truth.py $I $C out/completeness/truth.csv out/completeness/quiet.csv
scripts/completeness_runs.sh snr10 seticore=10 seticore2=10 turboseti-gpu=10 turboseti-rs-gpu=10 turboseti-rs-compat-gpu=10 hyperseti=10 bliss=10 bliss-nofilter=10 the-search=10
scripts/completeness_runs.sh shipped the-search=8.0
scripts/completeness_runs.sh low seticore=1.5 seticore2=6 turboseti-gpu=1.5 turboseti-rs-gpu=6 turboseti-rs-compat-gpu=1.5 hyperseti=6 bliss-nofilter=6 the-search=6.0
$PY scripts/report.py thresholds out/completeness low
scripts/completeness_runs.sh matched seticore=4.30 seticore2=6.21 turboseti-gpu=4.30 turboseti-rs-gpu=6.53 turboseti-rs-compat-gpu=4.30 hyperseti=6.43 bliss-nofilter=41 the-search=6.95
scripts/completeness_runs.sh matched7 the-search=7.0; scripts/completeness_runs.sh lower seticore2=5 turboseti-rs-gpu=3.5
scripts/completeness_runs.sh low4 bliss=4; scripts/completeness_runs.sh matched12 bliss-nofilter=8.0
scripts/completeness_runs.sh matched80 bliss-nofilter=80; scripts/completeness_runs.sh matched160 bliss-nofilter=160
$PY scripts/report.py tables out/completeness snr10 shipped matched matched12 low4 matched80 matched160
$PY scripts/report.py paired out/completeness the-search=matched hyperseti=matched seticore2=matched turboseti-rs-gpu=matched turboseti-rs-compat-gpu=matched turboseti-gpu=matched seticore=matched bliss=low4 bliss-nofilter=matched80
$PY scripts/report.py sensitivity out/completeness the-search=low hyperseti=low seticore2=lower turboseti-rs-gpu=lower turboseti-rs-compat-gpu=low turboseti-gpu=low seticore=low bliss=low4 bliss-nofilter=low
scripts/multichirp.sh
```

The exact command line of each tool is in [`tools.sh`](../../bench/radio/tools.sh). For scan 0014 at S/N 10:

```sh
turboSETI $S.h5 -M 4 -s 10 -g n -o DIR -l warning                 # -g y for the GPU
seticore  $S.h5 --max_drift 4 --snr 10 --output OUT.dat           # seticore2 takes the same options
turboSETI-rs $S.h5 1 10 4 OUT.dat [--gpu] [--compat-turboseti]
the-search radio $S.h5 --json                                     # as released: S/N 8, no option for it
findET $S.h5 --max-dd 4 --threshold 10 -o OUT.csv -t csv -l warning
bliss_find_hits $S.h5 --nchan-per-coarse 1048576 -c 0 --number-coarse 64 -md -4 -MD 4 -s 10 [--nofilter-sigmaclip] -o OUT.dat dat
```
