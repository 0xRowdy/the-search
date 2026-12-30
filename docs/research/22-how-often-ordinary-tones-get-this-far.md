# 22. How often ordinary tones are heard only at the star, in quiet bands

[ADR 0006](../adr/0006-a-check-that-needs-a-new-observation.md) lets a check that only a new observation could settle give a count instead: at most so many ordinary cases as
strong as this one in a release. For radio the count is to come from the archive of [Price et al. 2020](https://arxiv.org/abs/1906.07750), every hit of 2,089 searches of other stars
([doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403), CC BY 4.0).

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
