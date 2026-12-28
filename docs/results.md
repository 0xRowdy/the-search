# What the searches of December 2026 mean

The table is in the [README](../README.md#what-it-has-found). The [full
reports](https://github.com/0xRowdy/the-search/releases/tag/results-2) list the detections with every check, and the
address and SHA-256 of the files they come from. Of the radio tones that were there wherever the telescope pointed,
they list only the 100 loudest of each search.

Four things to know before reading any number:

- **Explained** means that an ordinary cause fits, not that it is proven.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The zeros** under "A person should look" say how far the checks go, not that nothing is there. In heat and air one
  check can never run on these data, so nothing could have got there. In sky nothing could either: the program gives no
  chance that a dip is noise, and in these reports it did not read how blurred the images were. In radio hardly any tone
  could, however strong. One check looks for copies of a tone at other frequencies: it let none of the 538 tones listed
  pass. Another asks whether known transmitters use that frequency: outside a few protected bands it never lets one
  pass.
- **S/N** is how many times stronger a signal is than the noise. The [glossary](../GLOSSARY.md) has the other words.

## Radio: narrow tones that drift

A tone is a radio signal at one frequency, only a few hertz wide. We know of nothing in nature that makes one
([Enriquez et al. 2017](https://arxiv.org/abs/1709.03491)), but transmitters do. If the transmitter is on a planet
that turns, the frequency changes a little every second: it drifts. Each search is six scans of 2016 from the Green
Bank Telescope, five minutes each, in turn three of the star and three beside it. A tone that is also there beside the
star does not come from it.

**What was left.** 229,429 tones were followed through the scans of the star, and 229,391 of them were also there
beside it. Of the other 38:

| | Tones |
|---|---:|
| explained by another check: 12 because they do not drift, 6 by a satellite | 18 |
| no stronger than noise in a search this size | 2 |
| not fully checked | 18 |

- For 17 of the 38 the search could not tell whether they were there beside the star. 21 were not heard there.
- Of the 21, 17 lie where the satellites of Iridium, a phone network, send. Two more do not drift, so they do not move
  against the ground. The last two, from Lalande 21185, looked better than any other. By hand they turned out to be
  [lines of a GPS satellite](research/11-tones-from-gps.md). The table still counts them as not fully checked, as the
  program did then. It now explains both by itself.
- **How many come up where nothing can be?** The same searches with the scans of the star and those beside it swapped
  leave 65 tones, to be compared with the 38. From search to search the two numbers differ more than chance alone
  would make them ([issue 60](https://github.com/0xRowdy/the-search/issues/60)), so they only say that such tones are
  common.
- For Barnard's star the check for satellites did not run, because we have no list of where they were on that day. Six
  of its seven open tones from 1.1 to 1.9 GHz lie where Iridium's satellites send. So the rows of the table cannot be
  used to compare the stars.

**The receiver does not hear all of the band.** Green Bank's L-band receiver has a filter that blocks 1.20 to 1.34
GHz, and is used from 1.10 to 1.90 GHz. In S band it blocks 2.30 to 2.36 GHz ([Price et al.
2020](https://arxiv.org/abs/1906.07750), section 2.3). In the scans of Ross 128 the power at 1.27 GHz is 400 times
lower than at 1.45 GHz. The receiver is not known to hear 27% of the band searched for Ross 128, Wolf 359 and Lalande
21185. For Barnard's star it is 19% from 1.1 to 1.9 GHz and 9% from 1.8 to 2.7 GHz. These reports do not say so. Newer
ones do, and with `--parsecs` also [how strong a transmitter has to
be](research/01-technosignature-landscape.md#how-our-limits-are-worked-out).

**What would have been missed.** Steady tones added to the same scans, and how many the search followed again. Each
cell is the lowest and the highest of the five searches, in brackets the widest 95% range:

| S/N in the longest scan | drift up to 0.04 Hz/s | 0.04 to 0.16 Hz/s | 0.16 to 4.1 Hz/s |
|---:|---:|---:|---:|
| 8 | 0% (0 to 1) | 0% (0 to 1) | 0% (0 to 1) |
| 11 | 7 to 10% (4 to 17) | 3 to 6% (2 to 12) | 0% (0 to 1) |
| 15 | 83 to 90% (65 to 93) | 79 to 84% (64 to 89) | 2 to 3% (1 to 5) |
| 20 | 89 to 98% (67 to 99) | 92 to 98% (69 to 100) | 10 to 13% (7 to 17) |
| 30 | 91 to 97% (68 to 99) | 93 to 98% (69 to 99) | 34 to 37% (29 to 44) |
| 45 | 92 to 97% (69 to 99) | 92 to 98% (70 to 99) | 85 to 90% (72 to 93) |
| 70 | 89 to 98% (63 to 99) | 93 to 97% (67 to 99) | 95 to 99% (77 to 100) |

- S/N here is what a tone would have if it stayed in one channel of the file. One that drifts by 4 Hz/s crosses 26 of
  them in one spectrum, and that lowers its S/N about five times. So most of what is lost in the last column was lost
  when the files were made, with one spectrum every 18 seconds, and not by the search.
- A tone counts by its strength against the noise in the file. So these numbers hold only where the receiver hears.
- For Barnard's star from 1.8 to 2.7 GHz the last two columns are 0.04 to 0.15 and 0.15 to 4.0 Hz/s.
- We did not run the checks on these tones. Hardly any would have passed them all.

## Heat: starlight that comes back as heat

Somebody who used much of a star's light would have to give it off again as heat. The search looks for stars that are
a little too faint in visible light and much too bright in the infrared, as a swarm of collectors around them would
make them. That is the idea of [Project Hephaistos](research/05-reproducing-hephaistos.md).

- **Searched:** about 4.9 million stars within 300 parsecs (980 light-years), with Gaia, 2MASS and WISE. Only 326,455
  of them are seen clearly at the two longest wavelengths, 12 and 22 µm, and only those can be found.
- **Most lie where dust glows.** 1,526 of the 1,792 explained stars were set aside only for that, and most other
  checks were not run on them. Such dust covers 48% of the sky.
- **How many come up by chance?** Another source of heat close to a star in the picture, such as a far galaxy behind
  it, looks like heat from the star. In the rest of the sky 30 stars were left before the last checks. Other infrared
  sources, put beside stars at random, give 11 to 31. That test does not hold every kind of such a blend.
- **What would have been missed:** of made-up swarms at 200 K that take half of the star's light, 22% were found (95%
  range 18 to 27%), and no check explained those away. The check that looks at the pictures was not run on them. That
  is the best case: swarms that take 3% of the light are nearly all missed.
- **So:** with 95% confidence fewer than 1 star in 35,000 has a swarm at 200 K that takes half of its light, if any
  star is as likely to have one as any other.

## Air: gases on other planets

When a planet passes in front of its star, some starlight goes through its air, and each gas takes out its own
colours. The search looks for those of 20 gases in the published James Webb spectra of 10 planets. **Explained** means
here that such a planet makes the gas without life.

- **Found:** nine detections of gases, on two planets. Two are not fully checked: water on WASP-39 b, which is known
  from the papers, and a bump there at the wavelengths of methane that water can make too.
- **K2-18 b:** other searches found methane there, and this one does not. That says something about this search, not
  about the planet: it lacks two public spectra. In a first trial with them, with 6 gases and not 20, the program's
  fit finds methane too ([issue 91](https://github.com/0xRowdy/the-search/issues/91)). One group also reported hints
  of DMS and DMDS. Living things make them on Earth, but DMS also forms without life, and [others did not find
  them](research/02-biosignature-landscape.md). On the spectra it has, this search cannot tell the three gases apart.
- **How many come up where nothing can be?** Dips in place of bumps, which the gas we look for cannot make: 0 in 52
  tests. The 20 gases in 8 spectra turned upside down: 0.
- **What would have been missed:** methane on K2-18 b whose bump is 120 parts per million high was found in 25% of
  trials (95% range 18 to 34%), in the air that fits the planet best. In four other airs that also fit it is 44 to
  84%. We did not run the checks on these, so fewer would really be left.

## Sky: stars that dim or vanish

The Rubin Observatory sends an alert when something in the sky changes. The search takes the stars for which it sent
one in the five fields that Rubin watches most closely, and looks for dips, slow fades and stars that vanish.

- **Searched:** 514 stars, in the alerts of 35 days. They are not typical stars, for a star that does not change gets
  no alert. The program cuts the fields in 16 parts and takes another one each night. These are two of the 16, with
  stars in three of the five fields.
- **Found:** 36 dips. 34 have a cause in the measurement. One of those is the dip that the table lists as not fully
  checked: the star was measured beside its place, as we saw when we looked at it again.
- **Two are stars that really get fainter**, though the reports explain them by the measurement too. One is a known pair
  of stars that pass in front of each other. The other, LSST 313893021760356431, gets fainter every 0.96977 days, as
  such a pair does. We found it in [none of the catalogues that we
  asked](research/10-sky-channel.md#what-two-strips-hold). The table still counts both as explained, as the program
  does.
- **How many come up where nothing can be?** In one fixed picture, measured at the same places, nothing can change. It
  gives 39 dips.
- **What would have been missed:** of made-up dips in which a star loses 40% of its light for 50 days, 18% were found
  in one part and 23% in the other (95% range 12 to 32%), and no check explained those away.

## Corrected

This replaces the first reports, [results-1](https://github.com/0xRowdy/the-search/releases/tag/results-1), in which
the radio numbers were wrong:

- The search [made tones of its own](adr/0004-radio-noise-is-local.md) where it took bright lines out.
- It [joined bursts](adr/0005-explaining-a-radio-tone.md) that had nothing to do with each other into one tone.
- It put five tones down to [satellites](research/07-satellites-overhead.md) by a check that took the noise too large.
  The new report lists none of those five.

**Still wrong:**

- That check explains too easily where bursts fill the whole band ([issue
  76](https://github.com/0xRowdy/the-search/issues/76)). Six tones in the table count as explained by it alone, five of
  Wolf 359 and one of Lalande 21185. Take them as open.
- The two sky reports say that 64% of the stars that vanish for good would be found. They count made-up ones that a real
  search would have skipped, because too few nights are left. Without those [it is 18% and
  14%](research/10-sky-channel.md#what-is-missed-on-rubin).
