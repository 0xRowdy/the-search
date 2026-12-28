# 12. What others found in the same scans

The radio reports of the release [results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2) list tones in public scans of
four stars from the Green Bank Telescope. Others searched the same scans before us. This note says whose lists can be had, and compares them
with ours. Looked at on 2026-12-28. This is part of [issue 60](https://github.com/0xRowdy/the-search/issues/60).

**In short:**

- **Three papers and a data set of December 2026 have lists that cover our scans.** For Barnard's star in L band there is no full list of
  hits that we could read, only events and windows.
- **Our loud tones are theirs.** Of the 300 loudest tones we list for three stars, 243 have a hit within 30 Hz in the list of 2017, where
  chance gives 0.9. All 243 drift alike. 48 of the other 57 lie so near a hit that their search kept only that one.
- **Most of their tones that are there only when the telescope points at the star are explained.** All 12 of this kind in the list of 2017,
  and 7 of the 18 events of 2020, are lines of the GPS satellite PRN 19, which [note 11](11-tones-from-gps.md) found in the same scans.
  Where the roles are swapped, 7 more are lines of another one, PRN 6.
- **Of our 38 tones that we could not show to be heard elsewhere, the lists have seven at the same place when the telescope pointed
  elsewhere**, on the same day or another. Six were already set aside. The seventh is still open in our report: 1532.887377 MHz, Barnard's
  star. A line at that place is in all 18 scans of other days that have a list, wherever the telescope pointed.
- **Of the 18 events of 2020 in our scans, our reports list one.** Of tones that are also heard elsewhere they list only the 100 loudest, of
  47,000 to 60,000. We showed that this is the reason for two events. For ten it is a guess.
- **A known answer for a crowded band comes out of it**: 224 hits in one scan, which we repeated exactly, and 12 tones on the star only
  against 7 elsewhere only in six scans, of which we repeated the part that we had, 6 against 1. See
  [below](#known-answers-for-a-crowded-band).

Nobody claims a signal from another world in any of these lists, and nothing here suggests one.

## What exists

| Search | List | Licence | Our scans |
|---|---|---|---|
| [Enriquez et al. 2017](https://arxiv.org/abs/1709.03491): S/N 20, up to 2 Hz/s | Every hit, 10.8 GB: [`All_hits_turbo_seti.csv`](http://blpd0.ssl.berkeley.edu/lband2017/All_hits_turbo_seti.csv), from [this page](https://seti.berkeley.edu/lband2017/downloads.html). The paper's 11 events are of other stars | CC BY 4.0 | All 18 of Wolf 359 (GJ 406), Lalande 21185 (GJ 411) and Ross 128 (GJ 447). Barnard's star (GJ 699) was not among its 692 stars |
| [Price et al. 2020](https://arxiv.org/abs/1906.07750): S/N 10, up to 4 Hz/s | Events, that is, hits in all scans of the star and none elsewhere: [L band](https://seti.berkeley.edu/listen2019/lband2019_events.csv), [S band](https://seti.berkeley.edu/listen2019/sband2019_events.csv) | None given on the page | 18 events in our scans of L band. None in those of S band |
| The same | Hits: [doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403), `sband2019.tar.gz`, 2.67 GB | CC BY 4.0 | **Not read.** See below |
| [Ma et al. 2023](https://arxiv.org/abs/2301.12670), a trained model, up to 10 Hz/s | The windows of 11.6 kHz that it picked, a file per star: [GitHub](https://github.com/PetchMa/ML_GBT_SETI/tree/7b165930c03cfa4a0c6ab344aca2e0eb543dd783/GBT_pipeline). The paper's 8 signals are of other stars | None given | All 24 in L band |
| A search for flashes, December 2026: S/N 8, signals that last 1 to 16 spectra | 13.4 million signals of 721 scans: [doi:10.5281/zenodo.25506374](https://doi.org/10.5281/zenodo.25506374) | CC BY 4.0 | All but Barnard's star in L band and one scan elsewhere in S band |
| A second look at 1,457 dropped hits of Price et al., December 2026 | [doi:10.5281/zenodo.25565636](https://doi.org/10.5281/zenodo.25565636) | CC BY 4.0 | Five hits of Barnard's star from 2460.12 to 2462.77 MHz, S band. Three are closed as bursts, two open. Its authors: "An open signal is not a candidate" |

These do not have our scans:

- [Margot et al.](https://doi.org/10.5061/dryad.wm37pvn0b) (also [2016](https://doi.org/10.5068/D1309D),
  [2017](https://doi.org/10.5068/D1Z964), [2018 and 2019](https://doi.org/10.5068/D1937J)): every signal, CC0, but from observations of
  their own, of other stars, from 1.15 to 1.73 GHz.
- [Choza et al. 2024](https://arxiv.org/abs/2312.03943): galaxies. We found a table of the observations and no list of hits.
- [Wlodarczyk-Sroka et al. 2020](https://arxiv.org/abs/2006.09756): more stars in the beams of Price et al., no new hits.
- A search for pulses that repeat, [doi:10.5281/zenodo.24763396](https://doi.org/10.5281/zenodo.24763396), used the session of Barnard's
  star in S band, but looked for something else in coarser data.

**The file that we did not read is the best one.** `sband2019.tar.gz` is said to hold S band only. It starts with a folder named
`Lband_headquarters`, and the first file in it lists hits at 1921.9 MHz, in L band. If our scans are in it, it has hits down to S/N 10 and
up to 4 Hz/s, for Barnard's star too. To find out one has to read 2.67 GB from the start, more than this comparison was allowed to fetch.
VizieR's search did not answer, so we do not know whether it has more.

## What can be compared

- **Frequency.** All lists give it as the telescope recorded it, not corrected for the Earth's motion. Those of 2017 are 4 Hz below ours and
  those of 2020 for the same line. We add that.
- **Near means 30 Hz.** A channel is 2.8 Hz and a line of GPS about 40 Hz wide, so two programs may well choose places that far apart.
- **Chance** is measured by moving our tones by eight distances from 2.3 to 7.4 kHz, none near a whole kHz, because the lines of GPS are 1
  kHz apart. The windows of Ma et al. are wide, so there it is twelve distances from 23 to 101 kHz.
- **Drift.** The program that both searches used, turboSETI, then gave steep drifts a wrong label: a line that moves by 15b + j channels in
  a scan (j from 0 to 15) was listed as one that moves by 16b + j. That fits Voyager 1 too, where it listed 39 and 41 for 37 and 39 ([note
  01](01-technosignature-landscape.md)). So -0.3153 Hz/s in the list of 2017 and -0.3054 in the list of 2020 are the same slope, -0.315.
  Corrected for that, theirs and ours differ by at most two steps of 0.0105 Hz/s in all 243 pairs.
- **S/N cannot be compared** ([ADR 0004](../adr/0004-radio-noise-is-local.md)). Theirs is measured against the noise of a whole coarse
  channel of 2.9 MHz with all that is in it, ours against 3 kHz around the tone. For 224 tones in both lists ours is 4.2 times theirs
  (median; 9 in 10 lie between 1.9 and 28.5), with theirs added up over the three scans as ours is.

## Our tones in their lists

**The loud ones**, which we list because they are also heard elsewhere:

| | Wolf 359 | Lalande 21185 | Ross 128 |
|---|---:|---:|---:|
| Hits of 2017 in the three scans of the star | 5477, 5265, 5593 | 4343, 4759, 4733 | 6098, 6347, 6917 |
| Hits in the three elsewhere | 6851, 5628, 5418 | 3815, 4403, 5138 | 8914, 5472, 11337 |
| Our 100 loudest: with a hit within 30 Hz in the first scan (by chance) | 75 (0.6) | 82 (0.2) | 86 (0.1) |
| The rest: within 287 channels (814 Hz) of a hit | 20 | 17 | 11 |
| Left over | 5 | 1 | 3 |

Their search kept no weaker hit within 287 channels of a hit (`again` shows that). Of the nine left over, five lie below 1089.8 MHz, where
their list starts. Four we cannot explain: 1541.048077, 1539.903753 and 1533.490936 MHz for Wolf 359 and 1539.931697 MHz for Ross 128.

**The 38 that we could not show to be heard elsewhere:**

| List | Tones it could have | Has them in a scan of the star | By chance | Has them elsewhere | By chance |
|---|---:|---:|---:|---:|---:|
| 2017, S/N 20 | 16 | 0 | 0.0 | 1 | 0.0 |
| Flashes, S/N 8 | 30 | 12, of these 6 in two scans | 1.1 | 3 | 0.0 |
| Ma et al., windows | 37 | 13 | 6.8 | cannot say | |

- "Has them" means within 30 Hz of the track and with the same drift, to 0.03 Hz/s for the list of 2017. For the flashes it is 0.06 Hz/s, or
  one channel over the length of the signal if that is more.
- **That the list of 2017 has none is no surprise.** Ours have S/N 18 to 46 over three scans, and their numbers are some four times lower.
  13 more drift faster than their 2 Hz/s. Elsewhere it has one, 1173.949500 MHz of Wolf 359 in one scan (S/N 60.8), just within the 30 Hz.
  At 1694.587128 MHz, Ross 128, it has a hit on the track elsewhere (33.5) that drifts differently, as a crossing line does. For both our
  `off-source` check says `NotRun`, because another signal crosses the track.
- **Three tones of Ross 128 are heard elsewhere as well**, in the list of flashes: 1536.473999 MHz in one scan (S/N 15.9), 1533.552855 in
  two (22.1 and 34.8) and 1532.887266 in one (17.1). There they last 2 to 4 of the 16 spectra and drift as ours do. Our `off-source` check
  was `NotRun` for all three, because another signal crosses the track. Two were already `Rejected` and one `Noise`, so no verdict changes.
- **The two GPS lines of note 11** are among the six in two scans, 1569.912059 MHz with S/N 24.5 and 32.1 and 1569.675059 MHz with 20.2 and
  28.6. That list does not have them elsewhere either. A line too weak for one ON-OFF test is too weak for another like it.
- **The windows of Ma et al. say little.** 13 where chance gives 6.8 is some excess, but a window is 11.6 kHz wide and may have been picked
  for something else. Ten of the 13 are steep tones between 1618 and 1627 MHz. Iridium's satellites send from 1616 to 1626.5 MHz ([note
  07](07-satellites-overhead.md)).

**The same place on other days.** A sender near the telescope is there whatever star is looked at. So for each of our 38 that drifts by less
than 0.15 Hz/s we asked for hits of 2017 within 150 Hz in the scans of the other stars:

| Tone, MHz | Star, scans of | Other scans with a hit | S/N | Moved by eight distances |
|---|---|---:|---|---|
| **1532.887377** | Barnard's star, 2016 March 10 | **18 of 18**, 2016 May 24 and June 3 | 45 to 218 | 0 each time |
| 1532.887266 | Ross 128, 2016 May 24 | 5 of 12 | 45 to 207 | 0 each time |
| 1178.683495 | Wolf 359, 2016 May 24 | 6 of 12 | 46 to 183 | 0 each time |
| 1173.949500 | Wolf 359 | 6 of 12 | 39 to 162 | 0, once 1 |
| 1175.401496 | Wolf 359 | 7 of 12 | 21 to 154 | 0 to 3 |

The first is `Unvetted` in our report. Nine of the 18 scans point at three other stars and nine at places away from them. So a steady sender
near the telescope is the likely explanation. It is not proven: the scans are ten weeks apart, and the hits lie 36 to 108 Hz from our tone.
The other four were `Rejected` already.

## Their tones in our reports

**Events of 2020.** 18 are in scans that we searched: 12 of Lalande 21185, 5 of Barnard's star in L band, 1 of Ross 128, none of Wolf 359.
Two more, at 2184 MHz, are in scans that we did not search.

| Event, MHz | Star | In our reports | What it is |
|---|---|---|---|
| 1575.209057 | Lalande 21185 | 1575.209060, same drift, S/N 1041.9, `Explained`: heard elsewhere | PRN 19 |
| 1574.004056, 1574.956057, 1575.024058, 1575.563058, 1575.631057, 1575.816056 | Lalande 21185 | not listed | PRN 19: 56 to 58 Hz above a whole kHz from 1575.42 MHz, -0.315 Hz/s |
| 1555.600329 and four from 1675.926 to 1676.026 | Lalande 21185 | not listed | not settled. Bands of satellites, says table 6 of the paper. The list of 2017 has hits elsewhere 132 and 159 Hz from one of them |
| 1604.675549 | Ross 128 | not listed | heard elsewhere: the list of 2017 has a hit 3 Hz from the track, S/N 25.4 |
| 1535.101128, 1603.673976, 1626.128055, 1626.132484, 1626.137886 | Barnard's star | not listed | not settled |

**Why are they not listed?** We fetched one piece of the six scans of Lalande 21185, 1575.427 to 1578.400 MHz (309 MB of the 90 GB), and ran
the released program v0.1.1 on it. It followed 1,565 tones through the scans of the star, and heard **every one elsewhere too**. Of the 100
that it lists, 1575.563058 and 1575.631059 MHz are events of 2020. Elsewhere they reach S/N 44 and 147. So at least these are missing from
the full report only because it lists the 100 loudest. For the ten that are not in that piece, and are not lines of PRN 19 or heard
elsewhere in the list of 2017, that is likely and not shown.

**Which 100 are the loudest depends on more than loudness.** The events at 1575.631 and 1575.209 MHz are about equally loud in the list of
2020, S/N 315 and 324, and only one is in our full report. We measure the noise in blocks of 1024 channels. Between the lines of GPS it
matters where a block starts: worked out by hand, 1575.631 has S/N 668 in the first scan with the blocks of the cut, and 297 with those of
the whole file. Near 1575.42 MHz the measured noise changes by a factor of 1.5 with the start of the block (median), and by 1.2 two MHz
away. No verdict hangs on this here: all these tones are far above any threshold.

**The hits of 2017 that are there only when the telescope points at the star.** We took every hit that drifts and has S/N 25, as that paper
did for its events, and asked for hits along its track in the other two scans of the star (no further from it than it drifts in one scan, or
12 Hz) and for none within 600 Hz of the track in the three elsewhere, as the paper of 2020 did. Then the same with the roles swapped.

| | Star only | Elsewhere only |
|---|---:|---:|
| Wolf 359 | 0 | 1 (1307.376327 MHz) |
| Ross 128 | 0 | 0 |
| Lalande 21185 | **12** | **7** |

All 19 of Lalande 21185 lie between 1574.88 and 1576.06 MHz, and orbits of five days before (those of note 11) say what they are:

| | Above a whole kHz from 1575.42 MHz | Hz/s |
|---|---:|---:|
| the 12 | 55 to 58 | -0.315 to -0.326 |
| PRN 19, in the first scan of the star | 55 | -0.313 |
| the 7 | 149 to 154 | -0.420 to -0.441 |
| PRN 6, in the first scan elsewhere | 151 | -0.428 |

No other satellite that was up fits either group in both numbers. Note 11 found both in all six scans, by their codes. So what the two lists
show as "only on the star" and "only elsewhere" are satellites that are always there, and pass a bar of S/N 20 in some scans and not in
others. The table of 11 events in the paper of 2017 has none of the 12. We do not know why.

## Known answers for a crowded band

Issue 60 asks for a published list of tones from a crowded band, because Voyager's quiet one never tests a count above 0 elsewhere.

**1. The hits in one coarse channel.** Coarse channel 136 from the top of the band, 1524.90 to 1527.83 MHz, is part of a satellite band. It
lies in one piece of the file, 52 MB for each scan.

| Scan | Published hits | Repeated | S/N | Of these drift |
|---|---:|---:|---|---:|
| 57542_84369_GJ411_0003 | 224 | 224 | 20.19 to 1694.96 | 34 |
| 57542_84744_HIP52936_0004 | 193 | 193 | 20.08 to 1450.08 | 11 |

`again` shares no code with our program or theirs. It finds the same hits, none more and none fewer, at the same channel to one, with the
same drift, and S/N equal to 0.1%. It takes: the noise of the whole coarse channel, from the middle 90% of its values; labels up to 203
steps of 0.00985 Hz/s; one hit within 287 channels to each side; and the spike in the middle of the channel left in.

**2. Tones on the star only and elsewhere only.** 12 against 7, by the rule above, all in coarse channel 119 (1574.71 to 1577.64 MHz) of the
six scans of Lalande 21185. This is the count above 0 that issue 60 wants. The channel lies in two pieces of the file, 618 MB for the six
scans.

We repeated it for the upper piece, from 1575.427 MHz up, three quarters of the channel (`crowd`):

| | Published | Repeated |
|---|---:|---:|
| Hits in the six scans | 342, 362, 389, 426, 440, 475 | 342, 361, 387, 426, 440, 475 |
| On the star only | 6 | the same 6 |
| Elsewhere only | 1 | the same one, 1575.573153 MHz |

Drift and S/N are the same for all 2,431. Of the three that are missing one lies 14 channels from where the piece ends, and two have a
louder place exactly 287 channels away, at the edge of what counts as near. **One thing is borrowed:** the noise of a whole coarse channel
cannot be had from a part, so its middle and its spread, two numbers for each scan, are fitted to the S/N of the published hits. With both
pieces that would not be needed. The counts for the lower quarter, 6 and 6, are not repeated.

## What it means for the search

- **A list of all tones that were followed would settle what is left open here.** Our reports leave out some 214,000 of L band.
- **What the same telescope heard on other days explains tones.** The hits of 2017 cover 692 stars. For 1532.887 MHz they say at once what
  our six scans could not.
- **Satellites cause both columns of the ON-OFF count**, the one for the star and the control. Lines of one satellite come in groups, so
  they should not be counted one by one, as issue 60 says already.

## Again

    pip install numpy==2.5.5 pyarrow==27.0.0 h5py==3.16.0 hdf5plugin==7.1.0 sgp4==2.27
    python3 -I tools/check/published_hits.py lists FOLDER radio-*.json      # 40 MB, needs none of these packages
    python3 -I tools/check/published_hits.py flashes FOLDER radio-*.json    # 75 MB, some minutes: the server is slow
    python3 -I tools/check/published_hits.py orbits FOLDER
    python3 -I tools/check/published_hits.py again FOLDER                   # 105 MB
    python3 -I tools/check/published_hits.py crowd FOLDER                   # 320 MB

`radio-*.json` are the five radio reports of results-2. The script asks for the parts of the large files that have our scans, and checks
them:

| What | Bytes | SHA-256 |
|---|---|---|
| Hits of 2017, Wolf 359 and Ross 128 | 2479084378 to 2508071643 | `eac9609784c33bc69c6df2a1756d7084083cd64e3d83501ba4b22506df70ed56` |
| Hits of 2017, Lalande 21185 | 3641142898 to 3651174419 | `32f9b28809c55a123863df3990013e37c846d3b74cc6c5bc008756acca9e3056` |
| Events of 2020, L band | all | `86ffab24a0725d2f6b5f722973b8a419ac3eeaa3208ac1f18dd0e1f92ac9dcda` |
| Events of 2020, S band | all | `37e7f97b41dedfcdfb00c96805aee2ae148b51ccc64a534a9ba034c31e3950df` |
| Ma et al., `GJ406-93.csv` | all | `f04a06e85249e52115e42ef6d861ec5022a5c85953be51cb38d5a589f7d0e377` |
| Ma et al., `GJ411-142.csv` | all | `0b09fe500e0ce01ae544831407352bc092330d6e272fd0e4a058ead4df79506e` |
| Ma et al., `GJ447-94.csv` | all | `4c714a4b704a6ac0798d865998c7bb2495e06db83c4ba1438d5a85a7209316e4` |
| Ma et al., `GJ699-1625.csv` | all | `37b610cde6ca438f4898e4a3006a01e5af05597032013990c7d2897020101a8c` |
| Flashes, 23 files in the archive | | checked by the archive's own CRC-32 |
| Orbits of 2016 May 29 | all | `f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3` |

The run of our program on the piece of 309 MB, and the noise for other starts of a block, are not in the script. The data of Breakthrough
Listen are at the [Berkeley SETI Research Center](https://seti.berkeley.edu/opendata). The addresses of the scans are in the reports.
