# 22. How often ordinary tones are heard only at the star, in quiet bands

[ADR 0006](../adr/0006-a-check-that-needs-a-new-observation.md) lets a check that only a new observation could settle give a count instead: at most so many ordinary cases as
strong as this one in a release. For radio the count is to come from the archive of [Price et al. 2020](https://arxiv.org/abs/1906.07750), every hit of 2,089 searches of other stars
([doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403), CC BY 4.0).

**In short:** a count can be given, but too few tones would pass to build it into the program ([what we do with it](#what-we-do-with-it)). How it comes out hangs on how rule 7 below is read, so both readings stand here. For a release of five searches, 95% upper limits:

| Rule 7 is asked | A MHz is quiet if so many scans elsewhere have a hit, at most | Quiet MHz in L and S band | The count is below 0.2 from S/N ¹ | It is then | Of 500 SIMULATED tones of S/N 70 that reach ² |
|---|---:|---:|---:|---:|---:|
| with rule 8 as written | 3% | 328 of 900, 609 of 1,001 | 15 ³ | 0.134 | 2 |
| with rule 8 as strict as we use it now | 10% | 454, 778 | 26.4 | 0.188 | 0 |

¹ On the scale of the list. S/N 15 there is about 64 of ours in each scan (51 to 139 in nine of ten places in the 3% MHz), if the tone hardly drifts. One that drifts by 1 Hz/s has to be twice as strong again. ² Put together from two programs. 22 of the 23 tones behind the 2 are from one search. ³ 14.3, but we do not go to
the edge.

- **Only loud and slow tones** get a count below the limit of ADR 0006, which is 0.2.
- **No tone of results-5 gets there** by either reading. The 13 open ones that each scan shows all lie in a crowded MHz. Of the open ones that only the sum shows, 5 lie in a quiet MHz at 3% and 23 at 10%, with S/N 13.0 of ours at most in all three scans together.
- **It holds only if searches are counted and not tones.** Ordinary tones come in groups: from S/N 15 on 95 tones in 10 searches in the 3% MHz. The ADR counts tones, and one by one the number is 2.1, far too high. To count searches would be a change of the ADR that the owner has to agree to.
- **It holds only for small releases**: up to 7 searches by the first reading and 5 by the second. From 14 searches on this list can never give less than 0.2.

Nothing here says that any tone comes from a star. No tone changes its status by this note, and the program is as it was.

The next section is word for word [the commit](https://github.com/0xRowdy/the-search/commit/712c33ecc6650807d68c9a247ad98fddc32243c7) that came before the list, though both reached GitHub in one push, so nobody outside can check the order. Everything after it was written with the
list at hand. What we changed then is [listed below](#what-we-changed-after-the-list-was-opened).

## The rule, written before the list was opened

This section was committed on 2026-12-30 while the file was still being downloaded. If the list shows that a rule does not fit, the change and both counts are given below, and this text stays.

**What was known when it was written.** The author had read the paper, notes [12](12-what-others-found-in-the-same-scans.md) and [18](18-tests-that-no-signal-can-pass.md) and the reports of results-5, so they knew
the 26 open tones at our stars and what this list has in our own 30 scans. Of the other scans they knew only what the paper says: 15,998 tones "only at the star" in L band and 5,102 in S band, and the crowded bands of its Table 6.

**1. Searches.** Six scans of 16 spectra in turn, star, elsewhere, star, elsewhere, star, elsewhere, with one receiver, L and S apart. A file that is there twice counts once. The five sets that we searched ourselves are left out.
First the paper's own counts have to come back by the paper's own rule: 37.14 and 10.12 million hits, 15,998 and 5,102 tones.

**2. Two halves.** Days with an even number (MJD) choose the bands. Days with an odd number give the count. So the bands are not chosen for the count that they happen to have.

**3. How crowded a band is.** The band is cut at every whole MHz. How crowded such a cell is, is the share of the scans *elsewhere*, on even days, that have at least one hit in it. Scans of the star do not come into it.
Hits within 3 channels of the middle of a coarse channel are the receiver's own and do not count. A cell that fewer than 100 such scans cover gets no count. Four limits are tried: 1, 3, 10 and 30%.

**4. A tone heard only at the star.** A hit in the first scan of the star, one on its track in the second and one in the third, and none on it in the three scans elsewhere.
- *On the track* is as loose as our own search is for a thin line, and one channel looser: within 3 + 2 t / 270 s + half of 8.25 × 10⁻¹⁵ f t² channels after t seconds (ADR 0004), with a drift within 4 steps of 0.0105 Hz/s. The drift comes from the first scan, and
  after the second from both.
- It has to move more than 2 channels from the first scan to the third. One that moves less is `Explained` by `fixed-to-the-ground`, whatever is counted here.
- This errs on the high side. The list starts at S/N 10, so tones that are faintly there elsewhere are counted, though our `off-source` would have heard many of them.

**5. As strong.** The strength of a tone is its S/N in the *weakest* of the three scans of the star, as the list gives it. Every tone that has S/N 10 there is in all three lists, unless a louder one hides it. With the strongest scan or the sum the list would miss
tones without saying so, and a list that misses cases gives no upper limit. What S/N of ours that is, is measured apart, in scans that are in both searches.

**6. The count.** All cells under one limit are counted together, so that one number, the S/N, puts the tones in order. Tones of one sender come in groups, so what is counted is *searches with at least one such tone*, which is what a person would be asked to look at.
Searches of one day are not independent either: if n searches on d days have one, the upper limit is the Poisson limit for d, times n / d. For none it is that for 0. A release has four searches in L band and one in S band, as results-5. L and S band get
an upper limit of 97.5% each, and their sum, 4 of 1,013 and 1 of 1,076 or as many searches as there are in the odd half, is the count at 95% or better. It has to be below **0.2**.

**7. Which limit of crowdedness.** On even days: the highest of the four at which the count is below 0.2 from S/N 10 on. If there is none, the highest at which it is below 0.2 from some S/N up to 100 on. If there is none either, radio needs a new observation. The number that holds is then that of the odd days.

**8. What it takes for granted, and how that is tested.** Ordinary tones do not care which star it is, but they may care when and how high the telescope looks. The searches are split at the middle day, and at the middle height of the star above the horizon. If the two halves differ by more than chance
does once in 100 times, the worse half gives the count.

## What came out

### The list is what the paper describes

| | Price et al., Table 4 | Here |
|---|---:|---:|
| Hits, L band and S band | 37.14 and 10.12 million | 37.21 and 10.12 million |
| Searches | 1,013 and 1,076 | 1,006 and 1,063 |
| Tones only at the star, by their rule | 15,998 and 5,102 | 15,817 and 5,198 |

- **The archive also holds the authors' own table of these tones**, with 15,994 and 5,105 of them. 15,793 and 5,092 are in the searches found here, and 15,299 (97%) and 4,983 (98%) of these come back.
- The paper forbids a hit elsewhere within 600 Hz. It has to be read as 600 Hz around *each of the three hits* at the star. The [review](https://github.com/0xRowdy/the-search/pull/247#issuecomment-8237197777) of this note found that, and has 15,925 and 5,201 with a program of
  its own. Around the first hit alone we find 33,308 in L band.

### How crowded the band is

By the rule as written, on even days:

| Scans elsewhere with a hit in this MHz, at most | L band, of 900 MHz | S band, of 1,001 MHz | Count from S/N 10 on | The same from S/N 15 on |
|---:|---:|---:|---:|---:|
| 1% | 213 | 471 | 0.104 | 0.038 |
| **3%** | **328** | **609** | **0.145** | 0.059 |
| 10% | 454 | 778 | 0.519 | 0.242 |
| 30% | 604 | 898 | 2.127 | 1.192 |

So rule 7 takes 3%. Only 23 of these 937 MHz lie where nobody may transmit. `ordinary_tones.py count` prints them all. Most lie between 1726 and 1920 and above 2350 MHz.

### The count

On odd days, for four searches in L band and one in S band, in the MHz in which at most 3% of the scans elsewhere have a hit. "S/N" is that in the weakest scan of the star, on the scale of the list. Only searches with the star in the lower half of all heights are counted.

| S/N from | L band: tones, searches with one, days of these, of 238 searches | S band, of 255 | Count for a release, at most | Rule 8 as written | As first counted | Tones counted one by one |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 45, 6, 5 | 58, 8, 7 | 0.300 | 0.191 | 0.263 | 2.23 |
| 12.3 | 36, 4, 3 | 35, 4, 4 | 0.237 | 0.126 | 0.191 | 2.12 |
| 15 | 20, 1, 1 | 27, 4, 4 | 0.134 | 0.080 | 0.156 | 2.14 |
| 20 | 13, 1, 1 | 7, 2, 2 | 0.122 | 0.060 | 0.135 | 1.32 |
| 50 | 1, 1, 1 | 1, 1, 1 | 0.115 | 0.057 | 0.108 | 0.12 |
| 100 | 0, 0, 0 | 0, 0, 0 | 0.076 | 0.038 | 0.067 | 0.08 |

The same where at most 10% have one:

| S/N from | L band: tones, searches with one, days of these, of 238 searches | S band, of 255 | Count for a release, at most |
|---:|---:|---:|---:|
| 15 | 31, 8, 7 | 224, 12, 10 | 0.364 |
| 20 | 18, 4, 4 | 62, 7, 6 | 0.232 |
| 26.4 | 10, 3, 3 | 7, 4, 4 | 0.188 |
| 30 | 7, 2, 2 | 7, 4, 4 | 0.162 |
| 50 | 1, 1, 1 | 4, 3, 3 | 0.128 |
| 70 | 0, 0, 0 | 0, 0, 0 | 0.076 |

For the 3%:

- **With the halves exchanged it is much the same.** The odd days choose 3% too, with 316 and 594 of the same MHz. The even days then count 0.122 from S/N 15 on.
  With the stricter rule 8 the exchanged halves do not agree: the odd days take 1%, with 232 and 512 MHz, where the even days take 10%. That is one more reason to trust the 10% less.
- **A second program gives the same**, written by the reviewer from the text of the rule alone: 0.191 as first counted, 0.126 as written, both from S/N 12.3 on, and 0.133 where we have 0.134 (0.127 in its first version, which took the height too late in the search).
  By the other reading it gives 0.186 from S/N 26.4 on, where we have 0.188. It finds four searches more: it allows 600 s between two scans, and we 500 s. With 600 s we find six more.
- **The authors' own table has as many.** In the quiet MHz, from S/N 15 on, it has such tones in 3 and 8 searches of all days, and we in 3 and 7. But only 2 and 3 are the same. From 12.3 on it is 4 and 10, ours 6 and 8, the same 2 and 4. Of the 8 that we lack there, 5 have a line that is
  heard elsewhere too, on its track or within 460 Hz of it. In 3 nothing is heard elsewhere, and the line wanders more than our straight, thin track allows.
- **With twice the room for the tone at the star** and no more elsewhere, the count from S/N 15 on is 0.172. So the 3% holds for such lines as well. From 12.3 on it would be 0.306.
  **The 10% does not hold for them.** From S/N 26.4 on the count is then 0.251 and not 0.188, and it is below 0.2 only from S/N 37.6 on.

**These tones hardly move.** All 95 from S/N 15 on, of all days, move by at most 11 channels, some 30 Hz, from the first scan of the star to the third, more than 20 minutes later. That is so for those that a straight, thin track finds: a wandering one at 2123.3575 MHz moves by 56.

**The count grows with the release.** From S/N 15 on one more search adds 0.023 in L band and 0.040 in S band. In this mix 7 searches give 0.187 and 8 give 0.214. By the other reading, from S/N 26.4 on, 5 searches give 0.188 and 6 give 0.226. Even with no such tone at all, a list of this size cannot give less than 0.2 for more than 13 searches, or 27 if all days were used.

### What we changed after the list was opened

1. **Scans of one search are at most 500 s apart.** The rule did not say how far, and without a limit scans of two sets were taken for one.
2. **Two slips against the rule as written, found by the review.** The first count had hits in the middle of a coarse channel, which are the receiver's own (rule 3), and tones that move by 2 channels and not by more (rule 4): the list gives whole hertz, so 2 channels look like 2.1.
   Mended, the count from S/N 12.3 on goes from 0.191 to **0.126**. That is the rule as written.
3. **Rule 8 is stricter now.** As written it takes the worse half only where the two differ by more than chance. But from S/N 12 on so few searches have a tone that the test could hardly notice a difference: with 11 of them it would miss a factor of 3 in 24 of 25 cases. A test without power must not decide. From S/N 10 on it is plain: 25 of the 27 searches with such a tone had the
   star in the lower half, below 56 degrees. By day the halves do not differ. So the lower half counts at every S/N, in both bands. From S/N 12.3 on that makes 0.237 of 0.126, and from S/N 15 on 0.134 of 0.080.
4. **So rule 7 can be read in two ways.** Asked with rule 8 as it was written, it takes 3%. Asked with the stricter one, no limit gives less than 0.2 from S/N 10 on: 1% gives 0.207 and 3% gives 0.233. Then its second half takes 10%, and there the count of the odd days is below 0.2 only from S/N 26.4 on. For the 3% speaks that
   the rule as it stood chose it, without the days that are counted. For the 10% speaks that a rule once changed should hold everywhere. Nothing should rest on that choice, so both numbers are given.
5. **For the 3% we say S/N 15.** The count is below 0.2 from 14.3 on, but we do not go to the edge of the limit.

## Their S/N and ours

Our 30 scans are in the list, so both can be measured in the same data (`two_scales.py`).

- **We can repeat theirs exactly.** 166 hits of the list in 30 scans come back, all with the same S/N to 0.1%.
- **Turning one into the other costs a lot.** Their noise is that of a whole coarse channel of 2.9 MHz, and in the quiet MHz it is 4.3 times ours (3.4 to 7.4 in nine of ten places). It is most at the edges of the coarse channels.
- **Drift makes it worse.** Their search adds up one channel in each spectrum, and ours widens a steep line. SIMULATED tones of one strength in the quiet MHz, middle values:

| Drift, Hz/s | 0 | 0.1 | 0.2 | 0.3 | 0.5 | 1 | 2 | 3.8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Our S/N over theirs | 4.2 | 4.3 | 4.5 | 5.2 | 6.6 | 8.9 | 10.5 | 11.7 |

So the better way is **not to convert at all**: the program would measure an open tone by *their* rule, and ask whether it would be in their list and with which S/N. Then nothing is left to convert, and a tone that the list would have missed gets no count.

**In the middle of a coarse channel the list is not complete.** Their search finds a hit in the very middle of 5 of 6 coarse channels of one of our scans in L band, and the list has none of them. So no tone gets a count within 3 channels of the middle.

## What the count takes for granted

- **Our nights are like theirs.** Same telescope, same receivers, scans of five minutes in sets of six. Their searches are from 2016 January to 2018 November, and all five of ours are from 2016. For another telescope, another receiver, longer scans or later years it says nothing.
- **The star does not matter, but its height does.** Ours stood at 50 to 58 degrees, about the middle, and Lalande 21185 at 87. We count them all as if they were in the lower half.
- **Nothing elsewhere means less there.** The list starts at S/N 10, so we also count tones that our `off-source` would hear elsewhere. That errs on the high side. So does a signal from a star, if there was one among these 2,064 searches: it is counted as ordinary.
- **A tone beside a louder one is not in the list.** So a tone of ours gets a count only if nothing within 575 channels is louder.

## What it would change

**Which checks could give this count:**

| Check | Could it? |
|---|---|
| `known-transmitters` | Yes, in the quiet MHz. It does not matter then who sends |
| `lookalikes` | Yes, if it could not run because the tone moves too little, the band is narrow or a copy would be too weak. If it did find copies that may be there by chance, the count leaves out what it knows. We did not test that case |
| `false-alarms-nearby` | **Not where our own control heard a tone**, as ADR 0006 has it, and the list agrees: a tone only elsewhere says that this night is a worse one. See below |

From S/N 15 on, a quiet tone only at the star is in this many bands of the FCC's table (`ordinary_tones.py alarms`):

| | L band | S band |
|---|---:|---:|
| Searches and bands with a tone only elsewhere too | 3 of 1,581 (0.19%) | 4 of 859 (0.47%) |
| Without | 3 of 10,443 (0.03%) | 3 of 12,947 (0.02%) |

**Which tones would get there** if 3% is quiet: steady ones that drift by less than about 0.16 Hz/s, in these 937 MHz, not in the middle of a coarse channel, with nothing louder beside them, and with an S/N of ours of about 100 or more in each scan. All others stay where they are.

**How few that is.** The report of results-5 ran its checks on 500 SIMULATED tones of S/N 70, and `known-transmitters` and `lookalikes` held all of them. In a search of the same places, with a changed copy of the program, 6,687 such tones came back. We put
each into the real scans again and measured it by their rule. That is two programs, and nobody has seen one tone go the whole way.

| In the weakest scan, by their rule | Tones that pass `off-source`, in a quiet MHz (3%) | Of 500 | Of these from Barnard's star in L band |
|---:|---:|---:|---:|
| S/N 10 | 839 | 63 | 153 |
| 12.3 | 167 | 12 | 136 |
| 15 | 23 | 2 | 22 |

By the other reading, with 10% and S/N 26.4, it is none of the 6,687.

Then we hid 1,500 more at random places in the whole band of the five searches, with the drifts that our completeness test uses. This many % of them would have S/N 15 by their rule in a quiet MHz (3%):

| Our S/N, if all power fell into one channel | 70 | 100 | 150 | 200 | 300 | 1000 |
|---|---:|---:|---:|---:|---:|---:|
| Up to 0.04 Hz/s | 1 | 25 | 34 | 36 | 39 | 40 |
| 0.04 to 0.16 Hz/s | 0 | 17 | 37 | 39 | 41 | 41 |
| 0.16 to 4 Hz/s | 0 | 0 | 2 | 3 | 5 | 22 |
| All, half of them fast | 0 | 11 | 18 | 20 | 22 | 31 |

This table does not ask whether our search finds them and whether they pass the other checks. At S/N 70, `false-alarms-nearby` was open for 89 of the 500, and all others together held at most 10, seven of them `off-source`.

## What we do with it

**We do not build it.** ADR 0006 wants the types for it only if the count comes out low enough to matter. It does not matter enough yet:

1. About 2 of 500 SIMULATED tones as we hide them would reach "a person should look" by the one reading, none by the other, and none of our open ones.
2. It holds only for releases of up to 7 searches, or 5 by the other reading, and we want to search many more. From 14 searches on this list can never give less than 0.2.
3. It would take three pull requests and some 900 lines, while a person can still look at every open tone of five searches by hand.
4. From which S/N on it holds depends on how rule 7 is read.

**What a person can do today** with one loud tone that every scan of the star shows and `off-source` clears. This is advice and not a check, and the tone stays `Unvetted`:

- Look whether its MHz is among those that `ordinary_tones.py count` prints, for 3% and for 10%, and whether our own control heard a tone in that band of the FCC's table. If it did, stop here.
- Measure it by their rule: `two_scales.py one MHZ DRIFT` with the three scans of the star. It says too if the list could not have such a tone.
- Look up the weakest S/N in the tables of the count, by both readings, and say it like this: "Among five such searches at most 0.134 are expected to have an ordinary tone as strong as this in a MHz as quiet. That does not say where this one comes from."
- See how many such tones the same search has. A crowd of them speaks for a bad night.

**What would change our mind:** a tone in a new release that would get there; a list of many more searches; or a limit that does not grow with the number of searches in a release.

**If somebody builds it then:**

- *Where to measure.* In a step like `with_echoes` (`radio/echo.blood`), which goes back to the files for each listed tone. `legacy_noise` and `Method.TurboSeti` are their noise and their search. The weakest of the three scans counts, and not "the longest scan, measured in our way", as ADR 0006 has it.
- *What a table in the program holds.* For each band the quiet MHz, and for each S/N the searches with a tone, their days and all searches, so that the count follows for any release: for each band the limit for the days, times searches for each day, times the searches of the release, divided by all searches.
- *The three checks* give the same count, because it is one kind of case. It is not added up.
- *One report is one lead.* All such tones of one search are shown to a person as one lead, with how many there are, and totals count leads. The worst search here would bring 32 at once, and a small count beside each would be false.
- *A larger release.* The program has to be told how many searches the whole release has. In this mix it closes again from 8 on at S/N 15, and from 14 searches on at any S/N.
- *Known answers.* A SIMULATED tone at 1800 MHz, which `known-transmitters` alone holds back today, gets to the top. One in a crowded MHz, in the middle of a coarse channel, at S/N 14 or in a release of 8 does not. No status of results-5 changes.

## What was not done

- **The program was not changed**, so nobody has seen a SIMULATED tone reach the top yet.
- **We did not look at the ordinary tones themselves**, only at the list. Their scans are not here.
- **The days are not quite independent.** A night can go on past midnight UT. With nights in place of days the count is the same to three digits.

## Again

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/ordinary_tones.py try
    python3 -I tools/check/ordinary_tones.py read sband2019.tar.gz FOLDER
    python3 -I tools/check/ordinary_tones.py paper FOLDER
    python3 -I tools/check/ordinary_tones.py tones FOLDER
    python3 -I tools/check/ordinary_tones.py count FOLDER
    python3 -I tools/check/ordinary_tones.py alarms FOLDER radio/bands.blood
    python3 -I tools/check/two_scales.py again FOLDER 12 SCAN.h5... > again.json
    python3 -I tools/check/two_scales.py hide FOLDER 300 1 SCAN1.h5 SCAN3.h5 SCAN5.h5 > hide.json
    python3 -I tools/check/two_scales.py table again.json hide.json
    python3 -I tools/check/two_scales.py one MHZ DRIFT SCAN1.h5 SCAN3.h5 SCAN5.h5

The list is `sband2019.tar.gz` of [doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403), by Danny C. Price, CC BY 4.0: 2,667,735,955 bytes, SHA-256 `6a7b1754356b922ee5927999483e7e1b953572fb1a137722382c18190f288486`. We changed the sign and the size of its
drifts, as [note 12](12-what-others-found-in-the-same-scans.md) tells. The addresses of the scans are in the reports of [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5). Seeds of `hide`: 1 and 2 for Barnard's star in L and S band, 3 for Ross 128, 4 for Wolf 359, 5 for Lalande 21185.
The 6,687 tones came from a changed copy of the program. That, and the scripts that measured them, compared the authors' table with ours, gave the tone at the star twice the room and looked into the middle of the coarse channels, are not in this repository.
