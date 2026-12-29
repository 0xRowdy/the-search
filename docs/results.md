# What the searches of December 2026 mean

The table is in the [README](../README.md#what-it-has-found). The [full
reports](https://github.com/0xRowdy/the-search/releases/tag/results-4) list the detections with every check, and the
address and SHA-256 of the files they come from. Of the radio tones that were there wherever the telescope pointed,
they list only the 100 loudest of each search. These results replace those of the day before, which had
[mistakes](#corrected).

Four things to know before reading any number:

- **Explained** means that an ordinary cause fits, not that it is proven.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The zeros** under "A person should look" do not mean that nothing is there. They may only say how far our checks let
  anything go. [We measured that](#how-far-could-a-signal-have-got).
- **S/N** is how many times stronger a signal is than the noise. The [glossary](../GLOSSARY.md) has the other words.

## How far could a signal have got?

We put simulated signals into the data and sent those that the search found through the same checks. Now every report
says how many of them got to "a person should look":

| Search | Simulated signals checked | Got there | What held back every one of them |
|---|---:|---:|---|
| Radio | 500 | 0 | others may use the same frequency, and copies of a tone cannot be ruled out in a band this full |
| Heat | 139 | 0 | a galaxy behind the star, dust around it, whether others have studied the star, and no number for how often noise does this |
| Air | 4,083 | 0 | spots on the star, which can look like a gas |
| Rubin's stars | 15,749 | 0 | a pair of stars that eclipse each other, the end of an outburst, and no number for how often noise does this |
| Roman's stars | 3,543 | 0 | a star that pulsates, or a pair of stars that eclipse each other |

**In plain words: a zero here means that our checks cannot say "look at this" yet. It does not mean that we would have
seen something if it were there.** The best that a simulated signal reached was "not fully checked". [Note
18](research/18-tests-that-no-signal-can-pass.md) goes through the checks one by one, and [a
proposal](adr/0006-a-check-that-needs-a-new-observation.md) says how to mend it.

## Radio: narrow tones that drift

A tone is a radio signal at one frequency, only a few hertz wide. We know of nothing in nature that makes one
([Enriquez et al. 2017](https://arxiv.org/abs/1709.03491)), but transmitters do. If the transmitter is on a planet
that turns, the frequency changes a little every second: it drifts. Each search is six scans of 2016 from the Green
Bank Telescope, five minutes each, in turn three of the star and three beside it. A tone that is also there beside the
star does not come from it.

**What was left.** 228,670 tones were followed through the scans of the star, and 228,646 of them were also there beside
it. Of the other 24:

| | Tones |
|---|---:|
| explained by another check: 6 do not drift, 3 fit satellites | 9 |
| not fully checked | 15 |

- For 5 of the 24 the search could not tell whether they were there beside the star. 19 were not heard there.
- **14 of the 15 open tones lie where Iridium's satellites send**, from 1616 to 1626.5 MHz. **We looked at each of
  them, and none is a steady tone.** In every scan two of its 16 spectra hold at least 80% of the power, and in the
  others next to nothing is left. A simulated steady tone of the same strength is clear in the others too. So these
  are short bursts, most likely the satellites', that happen to lie on one line. Who sent them we cannot show ([note
  7](research/07-satellites-overhead.md#are-the-open-tones-steady)).
- **Which of them are open is partly luck.** Of the 17 that were open there in results-3 only 3 still are, because the noise is
  measured in another way now ([issue 159](https://github.com/0xRowdy/the-search/issues/159)).
- **The last open tone does not come from the star.** It is at 1694.587 MHz, in the scans of Ross 128, and we followed
  it by hand through all three scans beside the star ([note 7](research/07-satellites-overhead.md)). We do not know
  who sends it. The table still counts it as not fully checked, as the program does.
- **Others searched the same scans.** [Note 12](research/12-what-others-found-in-the-same-scans.md) compares their
  lists with ours. Of 500 tones, the 100 loudest of each search, 312 are in the list of Price et
  al. 2020, where chance gives about 2. That paper also lists 18 tones in our scans as heard only when the telescope
  pointed at the star. All 18 have an ordinary explanation.
- **How many come up where nothing can be?** The same searches with the scans of the star and those beside it swapped
  leave 78 tones, more than the 24. At least 18 of the 78 are lines of one signal among the navigation satellites,
  near 1207 MHz ([#145](https://github.com/0xRowdy/the-search/pull/145)). From search to search the two numbers differ
  more than chance alone would make them ([issue 60](https://github.com/0xRowdy/the-search/issues/60)), so they only
  say that such tones are common.
- For Barnard's star the check for satellites did not run, because we have no list of where they were on that day. So
  the rows of the table in the README cannot be used to compare the stars.

**The receiver does not hear all of the band.** Green Bank's L-band receiver has a filter that blocks 1.20 to 1.34
GHz, and is used from 1.10 to 1.90 GHz. In S band it blocks 2.30 to 2.36 GHz ([Price et al.
2020](https://arxiv.org/abs/1906.07750), section 2.3). In the scans of Ross 128 the power at 1.27 GHz is 400 times
lower than at 1.45 GHz. The receiver is not known to hear 27% of the band searched for Ross 128, Wolf 359 and Lalande
21185. For Barnard's star it is 19% from 1.1 to 1.9 GHz and 9% from 1.8 to 2.7 GHz.

**How strong a transmitter would have to be.** At S/N 20 it would send about 10 billion watts at Wolf 359, 11 at Lalande
21185, 19 at Ross 128 and 6 to 7 at Barnard's star, if it sent that way in all directions. One that points a dish at us
needs far less. One whose tone drifts by 4 Hz/s needs about five times as much. The [note on radio
searches](research/01-technosignature-landscape.md#how-our-limits-are-worked-out) says how this is worked out.

**What would have been missed.** Steady tones added to the same scans, and how many the search followed again. Each
cell is the lowest and the highest of the five searches, in brackets the widest 95% range:

| S/N in the longest scan | drift up to 0.04 Hz/s | 0.04 to 0.16 Hz/s | 0.16 to 4.1 Hz/s |
|---:|---:|---:|---:|
| 8 | 0% (0 to 1) | 0% (0 to 1) | 0% (0 to 1) |
| 11 | 8 to 11% (5 to 18) | 2 to 7% (1 to 10) | 0% (0 to 1) |
| 15 | 81 to 87% (69 to 92) | 79 to 86% (68 to 91) | 2 to 3% (1 to 6) |
| 20 | 89 to 95% (75 to 99) | 92 to 98% (79 to 99) | 11 to 12% (7 to 17) |
| 30 | 90 to 95% (68 to 99) | 93 to 97% (77 to 99) | 35 to 38% (30 to 44) |
| 45 | 91 to 95% (72 to 99) | 94 to 97% (79 to 99) | 86 to 91% (75 to 95) |
| 70 | 92 to 96% (77 to 99) | 92 to 98% (76 to 100) | 96 to 100% (86 to 100) |

- S/N here is what a tone would have if it stayed in one channel of the file. One that drifts by 4 Hz/s crosses 26 of
  them in one spectrum, and that lowers its S/N about five times. So most of what is lost in the last column was lost
  when the files were made, with one spectrum every 18 seconds, and not by the search.
- A tone counts by its strength against the noise in the file. So these numbers hold only where the receiver hears.
- For Barnard's star from 1.8 to 2.7 GHz the last two columns are 0.04 to 0.15 and 0.15 to 4.0 Hz/s.
- **Broad signals are lost.** The search takes what fills more than about 1.4 kHz for noise, so a signal that wide
  with sharp edges is not found, however strong it is ([ADR 0004](adr/0004-radio-noise-is-local.md)). Version 0.2.0
  found some of them. One that is 3 kHz wide, at 1545.066 MHz, was among the loudest for three stars in results-3 and
  is no longer in the lists. It was there beside the stars too.
- A weak tone within about 0.6 kHz of a step in the noise is missed too.
- **Of two equally strong tones close together** the search drops one: at S/N 100 if they are within about 20 Hz, at
  S/N 3,000 within about 100 Hz. Of 160 simulated pairs with S/N 100 to 3,000 it lost 123 altogether ([issue
  172](https://github.com/0xRowdy/the-search/issues/172)). The table above is for single tones.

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
- **Noise adds some more.** We gave random stars nothing at 22 µm but their own light and simulated noise. In a search
  as large as ours that alone makes 0 to 12 stars look warm where little dust glows, and the checks leave 0 to 8 of
  them (95% ranges). Ours has 282 and 15 there. Where dust glows noise is stronger, and it is not counted.
- **What would have been missed:** of simulated swarms at 200 K that take half of the star's light, 23% were found (95%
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
  there is much more of it, and its band is about 80 high. DMS with a band of 60 was found in 4%. We did not run the
  checks on these, so fewer would really be left.
- **What it cannot say:** the model takes the rest of the air to be hydrogen and helium. So where it finds no gas, the
  air may still be mostly nitrogen. LHS 1140 b and TRAPPIST-1 e may have such air.

## Sky: stars that dim or vanish

The Rubin Observatory sends an alert when something in the sky changes. The search takes the stars for which it sent
one in the five fields that Rubin watches most closely, and looks for dips, slow fades and stars that vanish.

- **Searched:** 3,276 stars, from the same answers of the same night as [results-3](#corrected). In 35 days Rubin sent
  an alert for 26,228 objects that Gaia surely knows as stars and that were measured at least 20 times. 4,178 of these
  have ten nights in two bands, and for 3,276 enough of those measurements can be used. They are not typical stars,
  for a star that does not change gets no alert. A light curve covers up to about 315 days.
- **Found:** 16 dips, no slow fades and no star that vanished. Six of the dips are at stars that are known to vary,
  one looks like a badly subtracted image, and one star is too bright for the camera when the images are sharp. Eight
  are not fully checked.
- **The eight, looked at by hand** ([note 16](research/16-rubin-dips-by-hand.md)). Five are pairs of stars that
  eclipse each other, four of them surely. One is most likely another star that is too bright for the camera. One dip
  is no larger than such stars usually scatter, and one stays open. The table still counts all eight as not fully
  checked, as the program does.
- **Six stars are worth a closer look by hand, beside the table.** The program leaves out a measurement if another one
  minutes away contradicts it. In six stars that happened three times in a row or more. A short eclipse looks like
  that, so the reports name them. No check has looked at them. Three we [looked at by
  hand](research/17-stars-that-dim-for-minutes.md): each is most likely a white dwarf that goes behind a red dwarf, an
  ordinary pair of stars. Of the others one is a known eclipsing pair, and two may be too bright for the camera.
- **One of the stars that are too bright for the camera** has also been 9 to 18% fainter since 2024, in the older
  survey ZTF. We do not know why ([issue 130](https://github.com/0xRowdy/the-search/issues/130)).
- **How many come up by chance?** With the nights in another order the same searches give 11 dips on average, and 6
  that no check explains. So a dip that is not fully checked is no news by itself. This is only a rough number:
  eclipses pass there too, and sharp nights that follow each other are taken apart. With the light curves upside down
  2 dips and 2 fades pass. Comparing the first exposure of each night with the others of that night gives 2 dips. That
  cannot show a night that is bad as a whole.
- **What would have been missed:** of simulated dips in which a star loses 40% of its light for 50 days, 34 to 39% were
  found (95% range 31 to 42), and no check explained those away. Of stars that vanish for good 60 days before the end
  it is 24% (22 to 26). An eclipse that is seen on a single night is lost, however clear it is.

**Roman's first catalogues.** The program also searches the light curves of about 100,000 stars on each of two of
Roman's 18 detectors, in 200 exposures, for stars that dim for hours. They are two runs of 7 and 21 hours, 12 days
apart.

- **Found:** 438 dips. For 108 an ordinary cause fits, and 330 are not fully checked. 79 are at a star that a
  catalogue of variable stars knows, and 74 of those are pairs of stars that eclipse each other. The others may be
  more of the same.
- **How many come up where nothing can be?** With the light curves upside down 2 dips pass, and with the exposures in
  random order none.
- **What would have been missed:** of simulated dips that last two hours and take 20% of the light, 83 and 78% were
  found in the long run (detectors 1 and 2), and 28 and 47% in the short one. Dips of eight hours are mostly lost, and
  those of days always. [Note 14](research/14-roman-dips.md) has the rest.

## Corrected

This replaces [results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3) of 2026-12-28. The data are the
same. These were wrong there:

- **Radio: the noise was measured in blocks.** How strong a tone looked hung on where a block of 1,024 channels
  happened to begin. With the blocks moved by half, one tone in twenty came or went. Now the noise is measured [around
  each channel](adr/0004-radio-noise-is-local.md). The tones followed went from 229,429 to 228,670, those not shown to
  be beside the star from 38 to 24, and the open ones from 21 to 15. Only 4 are open in both.
- **Radio: a step in the noise could pass for a drifting tone** ([issue
  142](https://github.com/0xRowdy/the-search/issues/142)). We found that in a scan of another object. We did not count
  how many tones of results-3 were made that way.
- **Radio: the 100 loudest tones were not the loudest.** They were picked by the first scan alone, but the report
  gives the S/N of all scans together ([issue 109](https://github.com/0xRowdy/the-search/issues/109)). Between 11 and
  18 of the 100 loudest were missing from the lists of three stars.
- **Radio:** the two reports for Barnard's star did not say that the receiver hears only a part of the band. Now they
  do, and how strong a transmitter there would have to be.
- **Sky: failed exposures passed for dips.** Two of the 18 dips hung on exposures at the edge of a chip or on a dead
  part of one. They are gone ([issue 128](https://github.com/0xRowdy/the-search/issues/128)), and with them the star
  that seemed to lose 99% of its light for 12 days. The dip of one star that is too bright for the camera is now
  explained by the program itself ([issue 126](https://github.com/0xRowdy/the-search/issues/126)).
- **Sky: a star that is gone for long could be missed.** The longer it was gone, the likelier ordinary noise passed
  for light ([issue 151](https://github.com/0xRowdy/the-search/issues/151)). The light curves are short today, so it
  cost little: of 1,600 simulated stars gone for 60 days 384 are found and not 381.
- **All reports:** a zero did not say whether anything could have got to the top. Now [each report says
  it](#how-far-could-a-signal-have-got).

Heat, air and Roman gave the same as before, in every value. New are only the count of simulated signals that got to the
top, and in heat the words of one check.

**Still weak:** in sky the program cannot always tell that a star was too bright for the camera ([issue
126](https://github.com/0xRowdy/the-search/issues/126)), nor that the place of measurement moved
([127](https://github.com/0xRowdy/the-search/issues/127)). Such dips stay open until somebody looks at them. In long
light curves a star that is gone may still be missed, because Rubin's nights stray further than the noise we reckon with
([160](https://github.com/0xRowdy/the-search/issues/160)).

[Results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2) had dips in Rubin's data that were faults of
the measurement, 34 of 36, and radio tones that a check put down to satellites too easily. [The notes of
results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3) list the rest.
[Results-1](https://github.com/0xRowdy/the-search/releases/tag/results-1) had wrong radio numbers. The search [made
tones of its own](adr/0004-radio-noise-is-local.md) where it took bright lines out, and it [joined
bursts](adr/0005-explaining-a-radio-tone.md) that had nothing to do with each other into one tone.
