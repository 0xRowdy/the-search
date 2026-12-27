# 0005: How a radio tone is explained away

Nearly every tone a telescope records comes from people. Three five-minute scans of the star Ross 128 at 1.0
to 1.9 GHz hold about 459,000 signals above S/N 8 (Green Bank, 2016; the files are listed below). So the value
of the radio channel lies in its checks, and in what it says when a check could not run.

**One signal, not many lines.** A transmitter that carries data fills a block of channels with lines. Lines
are one signal if the areas they fill touch for at least half the scan. Lines that cross at a wide angle stay
apart, so that interference does not swallow a tone that drifts through it. Lines that cross at a narrow angle
do not: see the limits below.

**Elsewhere means on the same track.** For each scan that points away from the target we listen along the
track of the tone, more weakly than the search itself does. The scans are judged one by one, together by their
chances (Fisher's method), and added up along one path, because a copy too weak for one scan shows in three.
Quiet means quiet with everything on the track counted. If the track is loud only because another signal
crosses it, the check is `NotRun`: it could be a copy or not. A line that disappears without the samples it has on
the track is no other signal. It is a copy too short to show how it drifts.

**Not heard is not silent.** If dropped data or other signals take a quarter of the track, the check is
`NotRun`. A stretch of band that lost a quarter of its spectra counts as dropped. If it lost fewer, the others are
used, as if the lost ones had never been taken: they get the level of the noise, which adds nothing to any sum, and
the noise is measured on what is left. The report says how much was left out, because what was only there then was
missed. Data counts as lost where 8 or more samples side by side are equal.

**Copies elsewhere in the band.** Electronics put copies of a tone at other frequencies, and that is what
unmasked blc1 ([Sheikh et al. 2021](https://arxiv.org/abs/2111.06350)). We look for signals that move as the
tone does, by as many hertz, in proportion to their frequency, or mirrored, and that are also there when
pointing elsewhere. They may be right beside the tone, and broader than it. At least three scans must agree, and
more of them than if the signal stood still, because most interference does. In a crowded band something
always fits by chance, so we count how many fit at eight wrong offsets too. If the difference is not clear, or
the tone moves too little to tell, the check is `NotRun`.

**Bands clear almost nothing.** Only where all transmission is prohibited, as around the hydrogen line, does a
frequency count in a tone's favour. In a band used by satellites, aircraft or the ground the check is
`NotRun`, because we have no list of who was there. In the bands for deep space a tone is explained by a
spacecraft: the ON-OFF test cannot tell one from a star.

**Scans need not be alike.** The scans of Proxima Centauri with blc1 last 30 minutes and those of other places 5.
Two other places come in a row, and each band is a file of its own ([Sheikh et al.
2021](https://arxiv.org/abs/2111.06350)). So:

- Drifts are counted over the same time in every scan of a cadence. How well a scan knows a drift, or a place to
  look in next, follows from its own length.
- When scans are added up, each counts by the square root of its length, as if all their spectra were one scan.
- Which scans point at the target comes from the name of the source in the files, not from every other file.
- A tone is followed inside its band. Copies are looked for in every band given, and the report names the bands.

Consequences:

- `FollowUp` is hard to reach on purpose: three or more scans of the target, scans of other places, at least
  100 MHz of band with data in every scan, a protected frequency, and nothing else on the track in any scan.
- The drift of a tone may change only as fast as the turning Earth changes it. A transmitter on a fast orbit
  of its own would be missed, and the report says so.
- Injected tones leak into neighbouring channels and beat against the noise, as real ones do. In
  Voyager 1's cadence a slow one needs an S/N of about 15 in each of the three scans to be found nine times
  in ten. `tools/check/recovery.py` simulates the same thing wave by wave, as an independent check.
- A tone has to be there in **every** scan of the target. One that comes and goes is not followed, and the report
  only says how many signals were heard and how many were followed. blc1 is missing from two of that day's seven
  scans, so it is followed through the first four but not through the whole day.
- The search tries 392 steps of drift. That is 4 Hz/s in Green Bank's scans of 5 minutes but 0.7 Hz/s in Parkes'
  scans of 30. The report gives the number.

- In a band full of interference, copies cannot be told from chance. The count at wrong offsets is also too high there.
  That errs towards `NotRun`, but it hides copies ([issue 30](https://github.com/0xRowdy/the-search/issues/30)). Of
  87,033 tones followed in the 128 MHz around blc1 four are left, blc1 among them, and all four stay `Unvetted`. We
  chose the four scans because blc1 is in all of them. With cuts from the bands of its lookalikes, made where the paper has them, blc1 is explained
  ([06](../research/06-blc1.md)).

Limits, all measured on simulated tones by independent reviewers or by us. S/N is that of one scan, if all the power
fell in one channel. The report gives what the search measures, which is less: 16.5 on average for tones of S/N 25
that drift by 5 to 14 channels a scan.

- A tone of S/N 40 that crosses a line of S/N 60 in one scan is joined with it, and so lost, in all 45 cases if
  their drifts differ by 10 or 20 channels a scan and in 24 of 45 if by 40. With a line of S/N 1000 and 40
  channels it is lost in all 45; with 100 channels, in none.
- A copy in the scans of other places is missed in 14 of 120 cases if it has S/N 4 in each of three scans, and in
  55 of 120 if it has 3. In 3 of 120 cases with no copy, noise is taken for one. That holds for slow tones. One
  that moves 300 channels a scan is spread out: a copy of S/N 12 is missed in 26 of 110 cases, of S/N 8 in 46 of 60.
- Copies elsewhere in the band are only looked for among signals the search itself found in each scan. A tone of
  S/N 25 with a copy in all six scans still reaches `FollowUp` in 102 of 120 cases if the copy has S/N 10, in 4 of
  120 at 12, and in none of 240 at 13 and 15. With 3 of 16 spectra lost in every scan it does so in 7 of 60 at 13.
  The report gives the threshold.
- Broad and short copies are harder to see. `FollowUp` with a copy in all six scans: 20 of 50 for a bell-shaped one,
  100 channels wide, with S/N 12 in each line; 5 of 50 for a flat one, 88 wide, with S/N 9, and none with 30, but 5
  of 50 for a bell-shaped one 200 wide with 30; 8 of 125 for one of S/N 25 that lasts for 2 of 16 spectra.
- Lost data that leaves no 8 equal samples side by side is not noticed: a narrower hole, or a spectrum that lost part of
  its power. If 8 of 16 spectra in the scans of other places have half their power from 100 channels below the track
  on, a copy of S/N 12 is missed and the tone reaches `FollowUp` in 11 of 28 cases.
- A line in the scans of other places that runs 10 to 20 channels beside the track is not mentioned. If it has S/N
  40 and changes sides at random, 191 of 375 tones reach `FollowUp`.
- One damaged sample can hide tones up to 100,000 channels away, and the report does not say so, if it is so large
  that a transmitter could still have made it: up to 1e10 times the noise. Larger ones are left out.
- Noise is taken to be independent from channel to channel. In spectra made with a tapered transform it is not,
  and chances are then too small.

The three scans: `https://bldata.berkeley.edu/pipeline/AGBT16A_999_200/holding/` followed by
`spliced_blc0001020304050607_guppi_57532_` and

| File | SHA-256 |
|---|---|
| `03272_GJ447_0009.gpuspec.0000.h5` | `79117b302b2303ef245977fd38bb8e40518c238d5c601373016d83475883eb36` |
| `03953_GJ447_0011.gpuspec.0000.h5` | `98528b49f8757ccd848a2750d8c727c7aa222f540e84ce1e18d7925b1da9022d` |
| `04637_GJ447_0013.gpuspec.0000.h5` | `fd412d6c29de987893e94456287b332db82f1a19b6fa33152d86498b0b11f0e0` |
