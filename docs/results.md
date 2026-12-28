# What the searches of December 2026 mean

The table is in the [README](../README.md#what-it-has-found). The [full
reports](https://github.com/0xRowdy/the-search/releases/tag/results-3) list the detections with every check, and the
address and SHA-256 of the files they come from. Of the radio tones that were there wherever the telescope pointed,
they list only the 100 that were loudest in the first scan of each search.

Four things to know before reading any number:

- **Explained** means that an ordinary cause fits, not that it is proven.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The zeros** under "A person should look" say how far the checks go, not that nothing is there. In heat, in air and
  for Roman's stars one check can never pass on these data, so nothing could have got there. Nor could a dip that
  Rubin saw: the program does not give the chance that one is noise. In radio hardly any tone could, however strong.
  One check looks for copies of a tone at other frequencies: it let none of the 538 tones listed pass. Another asks
  whether known transmitters use that frequency: outside a few protected bands it never lets one pass.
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
| explained by another check: 12 because they hardly drift, 2 by GPS, 1 by a satellite of the phone network Iridium | 15 |
| no stronger than noise in a search this size | 2 |
| not fully checked | 21 |

- For 17 of the 38 the search could not tell whether they were there beside the star. 21 were not heard there.
- Of the 21 that were not heard there, 17 lie where Iridium's satellites send. Two more hardly drift, so they hardly
  move against the ground. The last two, in the scans of Lalande 21185, had looked better than any other. They are
  [lines of a GPS satellite](research/11-tones-from-gps.md).
- **Two open tones are not the star's: one surely, the other most likely.** At 1532.887 MHz, in the scans of Barnard's
  star, a line is there on 175 of 176 days, whatever star was looked at. It is most likely a sender near the
  telescope, or one that stands still in the sky. The one at 1694.587 MHz, in the scans of Ross 128, we followed by
  hand through all three scans beside the star ([note 7](research/07-satellites-overhead.md)). We do not know who
  sends it. The table still counts both as not fully checked, as the program does.
- **Others searched the same scans.** [Note 12](research/12-what-others-found-in-the-same-scans.md) compares their
  lists with ours. Of 500 tones, the 100 loudest in the first scan of each search, 321 are in the list of Price et al.
  2020, where chance gives about 2. That paper also lists 18 tones in our scans as heard only when the telescope
  pointed at the star. All 18 have an ordinary explanation.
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
21185. For Barnard's star it is 19% from 1.1 to 1.9 GHz and 9% from 1.8 to 2.7 GHz. Its two reports are older than the
others and do not say so.

**How strong a transmitter would have to be.** At S/N 20 it would send about 10 billion watts at Wolf 359, 11 at
Lalande 21185 and 19 at Ross 128, if it sent that way in all directions. One that points a dish at us needs far less.
One whose tone drifts by 4 Hz/s needs about five times as much. The [note on radio
searches](research/01-technosignature-landscape.md#how-our-limits-are-worked-out) says how this is worked out.

**What would have been missed.** Steady tones added to the same scans, and how many the search followed again. Each
cell is the lowest and the highest of the five searches, in brackets the widest 95% range:

| S/N in the longest scan | drift up to 0.04 Hz/s | 0.04 to 0.16 Hz/s | 0.16 to 4.1 Hz/s |
|---:|---:|---:|---:|
| 8 | 0% (0 to 1) | 0% (0 to 1) | 0% (0 to 1) |
| 11 | 7 to 14% (4 to 21) | 3 to 6% (2 to 10) | 0% (0 to 1) |
| 15 | 82 to 90% (67 to 93) | 79 to 85% (67 to 92) | 2 to 3% (1 to 5) |
| 20 | 89 to 98% (67 to 99) | 92 to 98% (69 to 100) | 10 to 12% (7 to 17) |
| 30 | 90 to 97% (69 to 99) | 93 to 98% (69 to 99) | 34 to 37% (30 to 43) |
| 45 | 92 to 97% (69 to 99) | 92 to 98% (70 to 99) | 85 to 90% (72 to 95) |
| 70 | 89 to 98% (63 to 99) | 93 to 97% (74 to 99) | 96 to 99% (77 to 100) |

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
- **Most lie where dust glows.** 1,526 of the 1,793 explained stars were set aside only for that, and most other
  checks were not run on them. Such dust covers 48% of the sky.
- **The 15 that are left.** We looked at 14 of them by hand ([note 13](research/13-heat-stars-by-hand.md)). One is
  most likely noise at 22 µm. Two have a sure neighbour, but nothing shows that the heat is its. Eleven stay open, and
  noise would be enough for five of those. In three of the others the extra light at 12 µm is far too strong for
  noise. Dust around the star or a galaxy behind it would do.
- **The fifteenth is candidate A of Project Hephaistos.** A radio source lies there, so close that it may be the star
  itself. [Ren et al. 2026](https://arxiv.org/abs/2607.03619) think that a galaxy almost exactly behind the star gives
  the heat ([note 15](research/15-radio-beside-heat-stars.md)).
- **How many come up by chance?** Another source of heat close to a star in the picture, such as a far galaxy behind
  it, looks like heat from the star. In the rest of the sky 30 stars were left before the last checks. Other infrared
  sources, put beside stars at random, give 11 to 31. That test does not hold every kind of such a blend.
- **Noise adds some more.** We gave random stars nothing at 22 µm but their own light and made-up noise. In a search
  as large as ours that alone makes 0 to 12 stars look warm where little dust glows, and the checks leave 0 to 8 of
  them (95% ranges). Ours has 282 and 15 there. Where dust glows noise is stronger, and it is not counted.
- **What would have been missed:** of made-up swarms at 200 K that take half of the star's light, 23% were found (95%
  range 18 to 28%), and no check explained those away. The check that looks at the pictures was not run on them. That
  is the best case: swarms that take 3% of the light are nearly all missed.
- **So:** with 95% confidence fewer than 1 star in 38,000 has a swarm at 200 K that takes half of its light, if any
  star is as likely to have one as any other.

## Air: gases on other planets

When a planet passes in front of its star, some starlight goes through its air, and each gas takes out its own
colours. The search looks for those of 20 gases in the published James Webb spectra of 10 planets. **Explained** means
here that such a planet makes the gas without life.

- **Found:** ten detections, but only five gases on three planets: CO2, water and SO2 on WASP-39 b, and methane on
  TOI-270 d and on K2-18 b. Two methods look at the same spectra, so some gases count more than once. One detection is
  not fully checked: a bump on WASP-39 b at the wavelengths of methane, which water can make too.
- **K2-18 b:** the search finds methane there, as other searches do. It needed four more transits, published by [Hu et
  al.](https://arxiv.org/abs/2507.12622) Such a planet makes methane without life. The search does not say how much
  there is: its best guess is 31%, other airs that fit have 1 to 40%, and Hu et al. give 7 to 10%. One group reported
  hints of DMS and DMDS. Living things make them on Earth, but DMS also forms without life, and [others did not find
  them](research/02-biosignature-landscape.md). This search does not find them either, but it would miss a weak band
  of either nearly every time.
- **How many come up where nothing can be?** Dips in place of bumps, which the gas we look for cannot make: 0 in 55
  tests. The 20 gases in 7 spectra turned upside down: 0. With a planet's own noise and no gas added, some gas came up
  in 7 of 100 trials on TOI-270 d, in 1 of 100 on TRAPPIST-1 e, and in none on the eight others. The 7 come from a
  bump in one of two versions of the same spectrum, which is too weak to count as found.
- **What would have been missed:** a small amount of methane on K2-18 b, with a band 120 parts per million high, was
  found in 97% of trials (95% range 92 to 99%), and one of 60 in 11% (6 to 19%), in the air that fits the planet best.
  In four other airs that also fit it is 99 to 100% and 11 to 90%. The methane that was found is a different case:
  there is much more of it, and its band is about 85 high. DMS with a band of 60 was found in 4%. We did not run the
  checks on these, so fewer would really be left.
- **What it cannot say:** the model takes the rest of the air to be hydrogen and helium. So where it finds no gas, the
  air may still be mostly nitrogen. LHS 1140 b and TRAPPIST-1 e may have such air.

## Sky: stars that dim or vanish

The Rubin Observatory sends an alert when something in the sky changes. The search takes the stars for which it sent
one in the five fields that Rubin watches most closely, and looks for dips, slow fades and stars that vanish.

- **Searched:** 3,278 stars. In 35 days Rubin sent an alert for 26,228 objects that Gaia surely knows as stars and
  that were measured at least 20 times. 4,178 of these have ten nights in two bands, and for 3,278 enough of those
  measurements lie on the star itself. They are not typical stars, for a star that does not change gets no alert. A
  light curve covers up to about 315 days.
- **Found:** 18 dips, no slow fades and no star that vanished. Six of the dips are at stars that are known to vary,
  and one looks like a badly subtracted image. Eleven are not fully checked.
- **The eleven, looked at by hand** ([note 16](research/16-rubin-dips-by-hand.md)). Five are pairs of stars that
  eclipse each other, four of them surely. Four are faults of the measurement: three stars are too bright for the
  camera when the images are sharp, and one lay at the edge of a chip and on a dead part of another. That is the star
  that seemed to lose 99% of its light for 12 days. One dip is no larger than such stars usually scatter, and one
  stays open. The table still counts all eleven as not fully checked, as the program does.
- **One of the stars that are too bright for the camera** has also been 9 to 18% fainter since 2024, in the older
  survey ZTF. We do not know why ([issue 130](https://github.com/0xRowdy/the-search/issues/130)).
- **How many come up by chance?** With the nights in another order the same searches give 12 dips on average, and 7
  that no check explains. So a dip that is not fully checked is no news by itself. This is only a rough number:
  eclipses pass there too, and sharp nights that follow each other are taken apart. With the light curves upside down
  2 dips and 2 fades pass. Comparing the first exposure of each night with the others of that night gives 1 dip. That
  cannot show a night that is bad as a whole.
- **What would have been missed:** of made-up dips in which a star loses 40% of its light for 50 days, 33 to 38% were
  found (95% range 31 to 41), and no check explained those away. Of stars that vanish for good 60 days before the end
  it is 23% (21 to 25). An eclipse that is seen on a single night is lost, however clear it is.

**Roman's first catalogues.** The program also searches the light curves of about 100,000 stars on each of two of
Roman's 18 detectors, in 200 exposures, for stars that dim for hours. They are two runs of 7 and 21 hours, 12 days
apart.

- **Found:** 438 dips. For 108 an ordinary cause fits, and 330 are not fully checked. 79 are at a star that a
  catalogue of variable stars knows, and 74 of those are pairs of stars that eclipse each other. The others may be
  more of the same.
- **How many come up where nothing can be?** With the light curves upside down 2 dips pass, and with the exposures in
  random order none.
- **What would have been missed:** of made-up dips that last two hours and take 20% of the light, 83 and 78% were
  found in the long run (detectors 1 and 2), and 28 and 47% in the short one. Dips of eight hours are mostly lost, and
  those of days always. [Note 14](research/14-roman-dips.md) has the rest.

## Corrected

This replaces [results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2), where these were wrong:

- **Radio:** a check put six tones down to satellites too easily, where bursts fill the whole band. With that
  [repaired](https://github.com/0xRowdy/the-search/pull/95) one of them stays explained, and only just. Five are open
  again: four in the scans of Wolf 359 and one in those of Lalande 21185. What is left of them is broad, and most
  likely satellites' too.
- **Radio:** two tones in the scans of Lalande 21185 were open. They are lines of a GPS satellite, and the program now
  [finds that itself](https://github.com/0xRowdy/the-search/pull/82).
- **Radio:** the reports did not say that the receiver hears only a part of the band. Those of Barnard's star still do
  not. The part that it is not known to hear from 1.8 to 2.7 GHz is 9%, and not 7% as we wrote there: we now take the
  receiver to end at 2.70 GHz, and not at 2.80.
- **Heat:** a radio source counted as an explanation even when it could be the star itself. So candidate A is open
  again. Two other stars are explained now, by a deeper radio survey, LoTSS DR3. And the report did not say how many
  stars noise alone brings up.
- **Air:** the search did not find methane on K2-18 b, because we had overlooked published spectra. The size and mass
  that it took for that planet were out of date. Water on WASP-39 b was open for want of a rule. Such a planet has
  water without life, so it counts as explained now.
- **Sky:** 34 of the 36 dips were faults of the measurement: on faint nights the brightness was taken beside the star.
  [Now it is taken from the difference image](research/10-sky-channel.md). The other two are stars that really get
  fainter. One is a known pair of stars. The other was explained wrongly. The reports also said that 64% of the stars
  that vanish for good would be found. It was [18% and 14%](research/10-sky-channel.md#what-is-missed-on-rubin).

**Still weak:** in sky the program cannot see that a star was too bright for the camera ([issue
126](https://github.com/0xRowdy/the-search/issues/126)), that it lay at the edge or on a dead part of a chip
([128](https://github.com/0xRowdy/the-search/issues/128)), or that the place of measurement moved
([127](https://github.com/0xRowdy/the-search/issues/127)). Such dips stay open until somebody looks at them.

[Results-1](https://github.com/0xRowdy/the-search/releases/tag/results-1) had wrong radio numbers. The search [made
tones of its own](adr/0004-radio-noise-is-local.md) where it took bright lines out, and it [joined
bursts](adr/0005-explaining-a-radio-tone.md) that had nothing to do with each other into one tone.
