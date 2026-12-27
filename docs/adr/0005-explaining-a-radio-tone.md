# 0005: How a radio tone is explained away

Nearly every tone a telescope records comes from people. The first full scan we searched, five minutes at
1.0 to 1.9 GHz, held 102,178 of them. So the value of the radio channel lies in its checks, and in what it
says when a check could not run.

**One signal, not many lines.** A transmitter that carries data fills a block of channels with lines. Lines
are one signal if the areas they fill touch for at least half the scan. Lines that only cross stay apart, so
that interference does not swallow a tone that drifts through it.

**Elsewhere means on the same track.** For each scan that points away from the target we listen along the
track of the tone, more weakly than the search itself does. The scans are judged one by one and together
(Fisher's method), because a copy too weak for one scan shows in three. Samples that belong to other
signals are left out. If they or dropped data cover the track, the check is `NotRun`: not heard is not the
same as silent.

**Copies elsewhere in the band.** Electronics put copies of a tone at other frequencies, and that is what
unmasked blc1 ([Sheikh et al. 2021](https://arxiv.org/abs/2111.06350)). We look for signals that move as the
tone does, by as many hertz, in proportion to their frequency, or mirrored, and that are also there when
pointing elsewhere. In a crowded band something always fits by chance, so we count how many fit at eight
wrong offsets too. If the difference is not clear, the check is `NotRun`.

**Bands clear almost nothing.** Only where all transmission is prohibited, as around the hydrogen line, does a
frequency count in a tone's favour. In a band used by satellites, aircraft or the ground the check is
`NotRun`, because we have no list of who was there. In the bands for deep space a tone is explained by a
spacecraft: the ON-OFF test cannot tell one from a star.

Consequences:

- `FollowUp` is hard to reach on purpose: three or more scans of the target, scans of other places, at least
  100 MHz of band, and a protected frequency.
- The drift of a tone may change only as fast as the turning Earth changes it. A transmitter on a fast orbit
  of its own would be missed, and the report says so.
- Injected tones leak into neighbouring channels and beat against the noise, as real ones do. In
  Voyager 1's cadence a slow one needs an S/N of about 15 in each of the three scans to be found nine times
  in ten. `tools/check/recovery.py` simulates the same thing wave by wave, as an independent check.
