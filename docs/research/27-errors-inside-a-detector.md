# 27. A slope or a jump inside one detector can pass for a gas

The gas search lets each detector sit higher or lower by any amount. It does not allow for an error that changes within a detector, such as a slope or a jump
([issue 254](https://github.com/0xRowdy/the-search/issues/254)). This note measures how large such errors are in the published spectra, and how often they would make a gas. Then comes the plan for a
check. Done on 2026-12-31 by an AI agent, with program 0.7.0.

**In short:**

- **Between transits, the slopes and jumps of NIRSpec's gratings are about as large as noise makes them.** If each detector has an error of its own, its 1 sigma is most likely 16 ppm, and below 39 ppm at 95%. Nothing like the 200 ppm of the issue is seen.
- **That is 14 cases.** They cannot rule out a rare large error, in up to 19% of detectors.
- **50 ppm is enough to matter.** SIMULATED errors of that size (1 sigma) in every detector make a false gas in up to 4% of the searches of one planet. The search promises 1%, for all planets together.
- **Jumps are the gap.** The false gases of a slope of -400 ppm are explained by `Star` already. A gas made by a jump passes nearly every check that ran.
- **MIRI is worse, and PRISM cannot be measured.** Five reductions of one MIRI transit differ by slopes of 150 ppm (1 sigma). The only planets of which we have two or more PRISM transits orbit TRAPPIST-1, and that star puts slopes into its spectra by itself.

## How the errors were measured

**A slope** is the change from one end of a detector to the other, linear in wavelength. **A jump** is a step at one place, with at least three points on each side. The place is where the step fits best. Both are fitted beside a free offset.

1. Two spectra of the same planet are cut at the seam between the detectors and merged to points of 1%, as the search does. Then both go on one grid, and one is taken from the other.
2. Slope and jump of the difference are fitted by least squares with the full covariance. 4,000 SIMULATED draws of noise go through the same code. That gives the jump that noise alone makes, because the best of many places is never zero.
3. The size of the errors comes from all differences of a row together: which 1 sigma, in every detector of every spectrum, gives sums of squares like these? "Best guess" is where half of the SIMULATED sums are larger, "below" is where 95% are.

The error bars are the published ones. With the scatter of the difference itself in their place the best guesses change by at most 12 ppm, except for MIRI, where the table has both.

Pairs of transits test the instrument, the planet and the star together, so they give an upper limit for the instrument. An error that is the same in each transit does not show. The spectra of planets on which no gas was found, against a flat line, would show it.

## How large they are

1 sigma in each detector of each spectrum, ppm:

| Compared | Spectra | Slope: best guess, below (95%) | Jump: best guess, below (95%) |
|---|---:|---:|---:|
| Different transits with NIRSpec's gratings: K2-18 b (3 and 2), L 98-59 c (2). Pipeline Eureka! | 14 | 16, 39 | 16, 33 |
| the same transits, pipelines exoTEDRF and ExoTiC-JEDI | 14 | 13, 39 | 2, 28 |
| Different instruments: PRISM and G395H on WASP-39 b, NIRISS and G235H on K2-18 b and LHS 1140 b | 12 | 52, 115 | 45, 90 |
| **The first and the third row together** | 26 | **25, 46** | **23, 39** |
| L 98-59 c and LHS 1140 b against a flat line | 9 | 11, 31 | 22, 42 |
| The same transit in another reduction, without MIRI, by its own scatter | 40 | 13, 22 | 7, 15 |
| Five reductions of one MIRI transit of K2-18 b | 5 | 151, 367 | 86, 237 (by its own scatter 115, 275) |
| TRAPPIST-1 d and e, different transits with PRISM | 6 | 241, no limit | 188, no limit |
| TRAPPIST-1 b to f against a flat line | 9 | 190, 309 | 155, 271 |

- **Noise alone explains the first two rows** (p 0.16 to 0.49). For all pairs together it is less likely: p 0.03 for slopes and 0.01 for jumps. With the scatter of the differences themselves it is 0.10 and 0.15.
- **The largest differences with NIRSpec's gratings** are a slope of 89 ± 37 ppm (K2-18 b, second detector, transits 2 and 3) and a jump of 101 ppm (first detector, transits 1 and 2). Each comes from one pipeline. The other gives a slope of -4 ± 45 and a jump of 43.
- **One pair stands out:** on LHS 1140 b, NIRISS and the second detector of G235H differ by a slope of -193 ± 55 ppm, over the ten points from 2.28 to 2.62 µm that both have. Noise does as well in 1 of 1,000 cases, or 2 of 100 with the scatter of the difference. We do not know which of the two is wrong.
- **Two reductions of one PRISM transit of WASP-39 b** differ by a slope of -105 ± 40 ppm.
- **Reductions of one transit share their noise.** With the published error bars their differences are smaller than noise allows (p 0.88 and 1.00), so that row uses their own scatter.

### A mistake that was mended

The method was written down before any difference was computed. After the first run it was changed once, because of a fault and not because of a result. The cells of the grid were as wide as the *middle* bin of the
wider spectrum. PRISM has much wider bins below 1.9 µm, and each of them filled several cells, which were then dropped without a word. So WASP-39 b was only compared from 1.88 µm on. Now each cell is at least as wide as the widest bin that it
touches, and it counts if over half of it is covered. The rows above are from after the change.

### Does the method find what is there?

SIMULATED errors in 12 spectra like those of the first row, 12 times for each size:

| Put in, 1 sigma | Best guess, middle of 12 (range) | Limit above the truth |
|---|---:|---:|
| nothing | 10 (0 to 15) | 12 of 12 |
| slopes of 50 ppm | 49 (31 to 97) | 12 |
| slopes of 150 ppm | 138 (48 to 228) | 10 |
| jumps of 50 ppm | 50 (4 to 68) | 11 |
| jumps of 150 ppm | 140 (88 to 255) | 11 |

The spectra are read as published: 18 of 18 give the chi-squared of [note 2](02-exoplanet-air-channel.md), section 4.4. Slope and jump agree with plain least squares.

## The table of the issue, once more

The issue has one draw of noise for each error. Here it is with 200, SIMULATED: a flat line at the points and error bars of TOI-270 d with G395H (Felix et al. 2025), and one error. A gas counts as found from ln B 10.9.

| Error | In the issue | Strongest single gas: middle (90% of the draws) | Found | Found with the points of Holmberg et al. 2024 |
|---|---|---:|---:|---:|
| none | | 0.2 (0.1 to 1.6) | 0% | 0% |
| jump of +50 ppm at 3.3 µm | H2CO 2.1 | 5.3 (1.5 to 9.9) | 2% | 0% |
| +200 ppm at 3.3 µm | H2CO 13.9 | 16.4 (11.6 to 21.8) | 97% H2CO | 16% |
| -200 ppm at 3.3 µm | NH3 12.1 | 11.6 (6.8 to 17.5) | 58% NH3 | 6% |
| +200 ppm at 4.4 µm | CO 14.7 | 17.4 (11.6 to 23.7) | 99% CO | 30% |
| -200 ppm at 4.4 µm | SO2 1.5 | 1.8 (0.9 to 3.8) | 0% | 0% |
| slope of +100 ppm, first detector | 2.1 | 5.9 (1.7 to 10.3) | 2% | 0% |
| +200 ppm | 6.1 | 12.3 (6.8 to 17.4) | 66% H2CO | 10% |
| +400 ppm | 7.5 | 13.3 (9.2 to 18.4) | 82% H2CO | 3% |
| -200 ppm | NH3 10.9 | 6.0 (3.3 to 11.5) | 7% | 2% |
| -400 ppm | NH3 20.7 | 8.7 (5.0 to 14.0) | 26% NH3, H2O | 0% |

One gas alone is not all: the search joins gases. With ten draws each it finds a gas in 10 of 10 for the slope of -400 ppm, up to ln B 21.0.

**Three corrections:**

1. **Rising slopes do make false gases.** The issue says "not found", from one draw. +200 ppm makes H2CO in two of three draws.
2. **`Binning` does not explain the H2CO** of the jump of +200 ppm. It did in the one draw of the issue, and in none of the 4 finds here.
3. **`Star` already explains the slope of -400 ppm,** in all 6 finds of 4 draws. A star with spots makes slopes too.

The finds from jumps of 200 ppm went through all checks as well: 6 of NH3, 4 of H2CO, 4 of CO. All pass `Flat line`, `One odd point` and `Cloud or haze`. `Binning` explains one NH3, and `Another gas` leaves one CO open. The other 12 pass every check that ran.

## How often errors of the measured size make a gas

SIMULATED: a flat line at the published points of five planets, noise as large as the error bars, and an error in *every* detector, with a normal size. 40 errors with 20 draws of noise each. Share with a single gas from ln B 10.9:

| Planet, detectors | Slopes of 25, 50, 100 ppm (1 sigma) | Jumps of 25, 50, 100 ppm |
|---|---:|---:|
| K2-18 b, 6 | not run, 3.2, 12.6% | not run, 3.9, 12.0% |
| L 98-59 c, 4 | 0, 2.8, 16.2% | 0, 1.0, 15.2% |
| TOI-270 d, 3 | not run, 1.1, 6.4% | not run, 3.4, 9.1% |
| LHS 1140 b, 5 | 0, 0.5, 1.2% | not run, 2.5, 3.1% |
| WASP-39 b, 4 | 0, 0.0, 1.6% | not run, 0.1, 5.2% |

- **These are few errors.** At 50 ppm the false gases of a cell come from 0 to 12 of its 40 errors, so a number can be off by a factor of two.
- **K2-18 b is too high.** Its spectra are means of two and three transits, in which errors that differ from transit to transit would shrink.
- **The search itself** finds a gas in 4 of 80 such spectra of L 98-59 c at 50 ppm, in the same ones as the count of single gases.

## What this does not say

- **Not how large the errors of an instrument are.** The star and the planet change between transits too, and an error that is the same in each transit cancels.
- **Not that large errors do not exist.** 14 detectors without one still allow one in 19% of detectors (0.81 to the power of 14 is 0.05).
- **Little about MIRI:** that row is one transit of one planet in five reductions.
- **Nothing about any gas that was reported.**

## The plan for the check

**A plan, written on 2026-12-31, after the measurements above and before any check was written or run. The sizes and the bars were fixed by the agent that coordinates this work together with the one that wrote this note.** What stands above and in this section is not changed afterwards.

**The check.** Each found gas is fitted again, with the gas and without it, while each detector may have an error inside. Once that is a slope, once a jump at any one place with at least three points on each side. All places count alike. The size of the error has a normal
distribution around zero, and the fit averages over it as it does over the offset. A gas is gone if its ln B falls below 4.6, as in the other checks. Each fit is done with two sizes:

| Instrument | Measured size (1 sigma) | Wide size | From |
|---|---:|---:|---|
| NIRSpec's gratings, NIRISS | 50 ppm | 200 ppm | the limit of all pairs, 46 ppm, rounded up; the errors of the issue |
| MIRI | 150 ppm | 370 ppm | best guess and limit from five reductions of one transit |
| PRISM | none | 200 ppm | there is no pair of transits without the star's own changes |

| The check says | When |
|---|---|
| `Explained` | the gas is gone with a slope or a jump of the measured size |
| `NotRun`, with the reason | it is gone only with the wide size. An error that large was not seen, but too few spectra were compared to rule it out |
| `Survived` | it stays with both |

One size would not do. With 50 ppm alone the false gases of the issue could pass. With 200 ppm alone real gases would be explained by an error that nobody has seen.

**PRISM beside other instruments.** With the measured size PRISM gets no slope and no jump, and the other detectors get theirs. So a gas on PRISM alone is never `Explained`. A detector with fewer than six points gets no jump.

**The bars:**

1. **False finds from errors of the measured kind:** random slopes and jumps of 50 and 100 ppm (1 sigma) in every detector, on the five planets above. At least 90% do not get `Survived`, at each size. At 50 ppm at least half are `Explained`.
2. **False finds of the issue's table:** jumps of 200 ppm, slopes of 200 and 400 ppm. At least 90% do not get `Survived`. How many are `Explained` is reported, without a bar.
3. **Cost, `Explained`:** at most 10% of the added gases that the search finds, and at most 25% for any gas, height and planet with at least 20 of 100 found.
4. **Cost, `NotRun`:** reported for each planet and gas. If more than half of all added gases end there, the check says little, and the two agents talk before it is built in.
5. **CO2 on WASP-39 b** keeps ln B above 4.6 with the wide size, or the report says why not. What the check says of the other published gases is reported, whatever it is.
6. If 1, 2, 3 or 5 fails, there is no check, and this stays a note. No other size is tried on real gases.

**How they are counted, in this order:**

- **False finds.** At least 50 stand behind each number of bars 1 and 2. The errors are new ones, not those of the table above, and each has a draw of noise of its own. The search itself runs on each spectrum in which a single gas reaches ln B 6 in a quick count, and each gas that it finds
  is a false find. Slopes and jumps are reported apart too.
- **Added gases.** Those of the report: CO2, CH4, DMS and DMDS, 60, 120 and 240 ppm high, on ten planets, 100 draws of noise each, in the air that fits best.
- **The real gases,** once.

## How to get these numbers again

The scripts are in [`tools/check/detector_errors/`](../../tools/check/detector_errors). They need numpy and share no code with the program. `DATA` is the folder `data` in which `the-search air` keeps what it fetched. `HU.zip` holds the single transits of K2-18 b by
[Hu et al. 2025](https://arxiv.org/abs/2507.12622): <https://osf.io/download/j6p7r/>, 275,602 bytes, SHA-256 `4ee5cb6ad42015bd8fb10f64e54329d250137ab1fa129c89a14830946adc8f18`. It names no licence, so it is not in this repository.

```
python3 -I tools/check/detector_errors/errors.py DATA HU.zip     # how large they are: every pair, then the table
python3 -I tools/check/detector_errors/check.py DATA HU.zip      # are the spectra read as published?
python3 -I tools/check/detector_errors/selftest.py DATA 7        # does the method find what is there?
```

The false gases come from the search's own code. `drive.patch` adds a command to a copy of the program. It changes nothing else.

```
git apply tools/check/detector_errors/drive.patch
blood build cli.main -o drive
./drive "TOI-270 d" "G395H, Felix 2025" 200 2 quick none jump:0:3.3:-200 slope:0:-400 > lines      # each gas alone
python3 -I tools/check/detector_errors/table.py lines
./drive "TOI-270 d" "G395H, Felix 2025" 10 1 find slope:0:-400                                     # the search itself
./drive "TOI-270 d" "G395H, Felix 2025" 4 5 judge jump:0:3.3:-200                                  # and every check
python3 -I tools/check/detector_errors/faults.py DATA FAULTS 40                                    # random errors
./drive "L 98-59 c" "Visit 1, ExoTiC-JEDI, Scarsdale 2024+Visit 2, ExoTiC-JEDI, Scarsdale 2024" 20 3 quick @FAULTS/L-98-59-c_jump_50 > random_L-98-59-c_jump_50.txt
python3 -I tools/check/detector_errors/rates.py .
```

An error is `jump:DETECTOR:WAVELENGTH:PPM` or `slope:DETECTOR:PPM`, and several are joined by commas. The detectors of all spectra count from 0. The spectra of the other planets are in `faults.py`.

---

**Everything below was written after the plan.** Nothing above this line was changed after [its first commit](https://github.com/0xRowdy/the-search/commit/81f42cb98d965cf6e302cef6d93068e2786e74dc), which was on GitHub before the first of these counts began. Counted on 2026-12-31.

**In short: all bars hold, and the check is in the program.**

- **No false find from an error of 50 ppm survives,** 0 of 55. From errors of 100 ppm it is 1 of 58, and from the issue's table 0 of 157.
- **It costs little.** Of 2,485 added gases that the search finds, 6 are `Explained` and 19 become `NotRun`.
- **All five gases in the report of December survive it.** CO2 on WASP-39 b keeps ln B 112 with the wide size.
- **CH4 on K2-18 b keeps much less:** 7.9 of 29.7. It stands, but with such errors nobody would have found it.
- **PRISM stays a gap.** A gas on PRISM alone is never `Explained`, because nobody could measure how large its errors are.

## Bars 1 and 2: false finds

SIMULATED errors on a flat line, each with noise of its own. The search runs, and the check looks at each gas that it finds:

| Error in every detector | Spectra | False finds | `Explained` | `NotRun` | `Survived` | Do not survive (bar: 90%) |
|---|---:|---:|---:|---:|---:|---:|
| 50 ppm (1 sigma) | 2,500 | 55 | 51 (93%, bar: 50%) | 4 | 0 | 100%, at least 95% |
| of these, slopes | 1,250 | 11 | 10 | 1 | 0 | 100%, at least 80% |
| of these, jumps | 1,250 | 44 | 41 | 3 | 0 | 100%, at least 94% |
| 100 ppm | 500 | 58 | 46 (79%) | 11 | 1 | 98%, at least 93% |
| of these, slopes | 250 | 27 | 24 | 3 | 0 | 100%, at least 91% |
| of these, jumps | 250 | 31 | 22 | 8 | 1 | 97%, at least 87% |
| **The issue's table** | 400 | 157 | 119 (76%) | 38 | 0 | 100%, at least 98% |
| of these, points of Felix et al. | 200 | 136 | 104 | 32 | 0 | 100%, at least 98% |
| of these, points of Holmberg et al. | 200 | 21 | 15 | 6 | 0 | 100%, at least 89% |

"At least" is the lower end of a 90% interval (Wilson).

- **Both bars hold.** Slopes of 50 ppm alone rest on 11 finds, so that row says little by itself.
- **The two false gases that the issue asks about:** the NH3 of the jump of -200 ppm is `Explained` in 17 of 17 finds. The slope of -400 ppm makes NH3 and H2O: 20 are `Explained` and 11 `NotRun`.
- **The slope of +400 ppm** makes H2CO that is never `Explained`, only `NotRun`, 21 of 21. That slope is eight times the measured size.
- **One false find survives:** C2H4 on TOI-270 d, ln B 29.6 in the search, and 18.1, 6.5, 15.4 and 5.0 with the four errors allowed for. It comes from three jumps at once, of 61, 41 and 75 ppm. The check allows for a jump in each detector, but a jump far from 0 costs something in each.
- **On WASP-39 b no false find is `Explained`,** and all 12 are `NotRun`. PRISM is most of what we have there, and it has no measured size.

**How it was counted.** The plan says at least 50 finds. So no new round of 50 spectra for each planet and kind began once the rounds before it had 50. That rule was set while the count ran, and it looks only at the number of finds and not at what the check says of them. The quick count that chooses the spectra
for the search takes 2,000 guesses for each gas in the first parts and 500 later. For one part (L 98-59 c, jumps) both choose the same 9 spectra, with the same 5 finds.

## Bars 3 and 4: added gases

SIMULATED: each gas is added to the air that fits the planet best, with 100 draws of the planet's own noise. The check then looks at each one that the search finds:

| Planet | Found | `Explained` (bar: 10% of all) | `NotRun` | `Survived` |
|---|---:|---:|---:|---:|
| K2-18 b | 115 | 4 (3.5%) | 8 (7.0%) | 103 |
| LHS 1140 b | 503 | 2 (0.4%) | 6 (1.2%) | 495 |
| WASP-39 b | 183 | 0 | 3 (1.6%) | 180 |
| TOI-270 d | 481 | 0 | 2 (0.4%) | 479 |
| L 98-59 c | 879 | 0 | 0 | 879 |
| TRAPPIST-1 b, c, d, e, f | 14, 5, 0, 286, 19 | 0 | 0 | 324 |
| **All ten** | **2,485** | **6 (0.2%)** | **19 (0.8%)** | **2,460 (99%)** |

| Gas | Found | `Explained` | `NotRun` |
|---|---:|---:|---:|
| CO2 | 423 | 0 | 0 |
| CH4 | 836 | 6 | 15 |
| DMS | 614 | 0 | 1 |
| DMDS | 612 | 0 | 3 |

- **Both bars hold.** The worst single cases are CH4 at 120 ppm on LHS 1140 b, 2 of 66, and on K2-18 b, 3 of 97: 3% each, where the bar allows 25%.
- **Why it probably costs so little:** a slope or one step does not look like several bands at once, and in most of these spectra two detectors or two transits have to agree. A gas that shows one band at the end of one detector would fare worse. In a test with 12 points a band there is a step, and it is explained every time.
- **A gas just under the line of a find** is not in this count. The check only looks at what was found.

**Is the short-cut good enough?** As in the report, the spectrum without noise is fitted once, and its guesses are scored again for each noise. Full fits of 40 such spectra on four planets, 200 values of ln B, differ from it by 0.2 in the middle, by 0.5 or less in nine of ten and by 1.1 at most. And without the check it
finds as many as results-6 does in each of the 111 cases.

## Bar 5: the real gases, once

Every gas that the search finds in the published spectra, in the look that shows it best. ln B in the search, and with each error allowed for:

| Gas | Search | Slope, measured size | Jump, measured | Slope, wide | Jump, wide | The check |
|---|---:|---:|---:|---:|---:|---|
| CO2 on WASP-39 b | 120.1 | 122.7 | 122.0 | 119.3 | **112.4** | `Survived` |
| H2O on WASP-39 b | 88.3 | 85.1 | 83.4 | 71.2 | 70.8 | `Survived` |
| SO2 on WASP-39 b | 15.0 | 18.2 | 19.3 | 16.7 | 12.6 | `Survived` |
| CH4 on K2-18 b | 29.7 | 10.3 | 9.7 | 7.9 | 8.4 | `Survived` |
| CH4 on TOI-270 d | 23.9 | 23.8 | 21.9 | 23.3 | 21.8 | `Survived` |

- **The bar holds.** It asks for 4.6 for CO2 on WASP-39 b with the wide size.
- **CH4 on K2-18 b** is above 4.6 in all four fits and below the line of a find, 10.9, in all four. So a slope or a jump of 50 ppm in every detector could do much of what CH4 does there, and not all. The check says that in its text. Why so much on this planet and so little on TOI-270 d, we did not
  look into.
- **`Survived` does not mean that a gas is there.** It means that this one explanation does not do. PRISM gets no error at the measured size, and on WASP-39 b much rests on PRISM. The columns with the wide size have one for PRISM too.
- **Nothing else changes for these gases.** The ln B of the search are those of results-6. `Star` stays open for all five.

One sentence of the check was changed after this run: it now says when an ln B is too little to count as found, as the other checks do. No outcome depends on it.

## What was built

The check is `Detector slope or jump` in `air/within.blood` and `air/gas_checks.blood`. It stands behind `Detector offset` in the list of each gas that the search finds. The search for single bands does not have it.

- Each find gets eight more fits: a slope and a jump, two sizes, with and without the gas. On PRISM alone it is four.
- The report says for each gas that was added how many of those found the check would explain or leave open, if there are any.
- The instrument of each spectrum is part of the list of spectra now. If it is not known, the check is `NotRun`.

## How to get these numbers again

`drive.patch` has the commands. `faults.py` draws the errors, here with seed 255 and 400 for each planet, kind and size:

```
python3 -I tools/check/detector_errors/faults.py DATA FAULTS 400 255
split -l 50 -d -a 1 FAULTS/L-98-59-c_jump_50 PART_                                                 # 50 spectra in each file
./drive "L 98-59 c" "Visit 1, ExoTiC-JEDI, Scarsdale 2024+Visit 2, ExoTiC-JEDI, Scarsdale 2024" 500 100 errors @PART_0 > ERRORS/L-98-59-c_jump_50_0
python3 -I tools/check/detector_errors/outcomes.py errors ERRORS                                   # bars 1 and 2
./drive "L 98-59 c" "Visit 1, ExoTiC-JEDI, Scarsdale 2024+Visit 2, ExoTiC-JEDI, Scarsdale 2024" 100 0 added none > ADDED/L-98-59-c
./drive "K2-18 b" "G395H, three transits, Hu 2025+G235H, two transits, Hu 2025+NIRISS, Madhusudhan 2023+MIRI, JExoRES, Madhusudhan 2025" 100 0 added CH4 > ADDED/K2-18-b
python3 -I tools/check/detector_errors/outcomes.py added ADDED                                     # bars 3 and 4
./drive "L 98-59 c" "Visit 1, ExoTiC-JEDI, Scarsdale 2024+Visit 2, ExoTiC-JEDI, Scarsdale 2024" 100 2 compare none DMS 60   # the short-cut beside full fits
./drive "WASP-39 b" x 0 0 real none                                                                # bar 5
python3 -I tools/check/detector_errors/expected.py                                                 # the numbers in the tests, without the program
```

The number before the mode is the seed of the noise, 100 and the number of the part. The word after `added` and `compare` names the gases that were found on the planet: CO2+H2O+SO2 on WASP-39 b, CH4 on K2-18 b and TOI-270 d. A file for the issue's table has its eight errors in turn, `jump:0:3.3:200`, `jump:0:3.3:-200`,
`jump:1:4.4:200`, `jump:1:4.4:-200`, `slope:0:200`, `slope:0:400`, `slope:0:-200` and `slope:0:-400`, and is called `issue-felix_0` or `issue-holmberg_0`.
