# What the searches of December 2026 mean

The table is in the [README](../README.md#what-it-has-found). The [full
reports](https://github.com/0xRowdy/the-search/releases/tag/results-6) list the detections with every check, and the
address and SHA-256 of the files they come from. These results replace [earlier ones](#what-changed).

Four things to know before reading any number:

- **Explained** means that an ordinary cause fits, not that it is proven.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The zeros** under "A person should look" do not mean that nothing is there. They may only say how far our checks let
  anything go. [We measured that](#how-far-could-a-signal-have-got).
- **S/N** is how many times stronger a signal is than the noise. The [glossary](../GLOSSARY.md) has the other words.

## How far could a signal have got?

We put simulated signals into the data and sent those that the search found through its checks. Now every report says
how many of them got to "a person should look":

| Search | Simulated signals checked | Got there | What held back every one of them |
|---|---:|---:|---|
| Radio, tones spread over the band | 500 | 0 | others may send at the same frequency. And `lookalikes`: for nearly all, so many signals in the searched band drift alike that this check cannot tell whether some are copies of the tone |
| Radio, tones hidden where nobody may send | 4,578 | 0 | `lookalikes`, for nearly all because of the same crowd elsewhere in the searched band |
| Heat | 139 | 0 | a galaxy behind the star, dust around it, and no number for how often noise does this |
| Air | 4,083 | 0 | spots on the star, which can look like a gas |
| Rubin's stars | 15,749 | 0 | a pair of stars that eclipse each other, the end of an outburst, and no number for how often noise does this |
| Roman's stars | 3,543 | 0 | a star that pulsates, or a pair of stars that eclipse each other |

- **In radio the first zero was certain before we began.** The program never lets a tone pass where others may send, and
  all these 500 are there. In these scans only 1400 to 1427 and 2690 to 2700 MHz are kept free of senders.
- **The second zero is new, and it says how strict our own checks are.** We hid 7,516 more simulated tones in just these
  two bands, weak and strong ones. The search found 4,578 of them, and none passed. Of the 822 loudest (S/N 70) 819 were
  held back by one check only, `lookalikes`. The reason is nearly always the crowd: in the whole searched band so many
  signals drift alike that the check cannot tell whether some are copies of the tone. For Barnard's star we know how
  often, from a diagnostic copy of the program: of all 1,934 tones found there it was 95.3%. Another 4.0% move too little
  to be compared, and 0.7% were wrongly explained as a copy.
- **A real signal there would most likely have been held back too, and listed as not fully checked.** It could even have
  been explained away: that happened to at least 6 of the 822, wrongly. None of the 13 open tones
  [below](#tones-that-each-scan-of-the-star-shows) lies there. One of the [fainter
  ones](#tones-that-only-three-scans-added-up-show) does, but it is one of many lines that are in all six scans. We tried
  a fairer rule for `lookalikes`, and it failed ([note 24](research/24-copies-by-strength.md)).
- **"Nobody may send" does not mean that nothing of ours is there.** In the scans that others searched, lines near
  1410.0, 1420.0 and 1426.62 MHz are in 78 to 87% of all scans, wherever the telescope pointed ([note
  25](research/25-ordinary-tones-where-nobody-may-send.md)).
- **In heat and air it is the best case.** For heat the check that looks at the pictures was not run, because a
  simulated swarm is in none. For 2,485 of the 4,083 in air the checks that need another fit were not run, and count
  as passed.

**In plain words: a zero here means that our checks cannot say "look at this" yet. It does not mean that we would have
seen something if it were there.** [Note 18](research/18-tests-that-no-signal-can-pass.md) goes through the checks one
by one, and [ADR 0006](adr/0006-a-check-that-needs-a-new-observation.md) says what we do about it.

## Radio: narrow tones that drift

A tone is a radio signal at one frequency, only a few hertz wide. We know of nothing in nature that makes one
([Enriquez et al. 2017](https://arxiv.org/abs/1709.03491)), but transmitters do. If the transmitter is on a planet
that turns, the frequency changes a little every second: it drifts. Each search is six scans of 2016 from the Green
Bank Telescope, in turn three of the star and three beside it. A scan takes five minutes, cut into 16 slices of 18
seconds. A tone that is also there beside the star does not come from it.

### Tones that each scan of the star shows

The program followed 232,357 tones through the three scans of a star. 232,331 of them were also there beside it. That
leaves 26. How many are left where nothing from the star can be? To count that, the program **swaps the roles**: it
looks for tones that are there each time the telescope points beside the star, and not at the star.

| Is the tone heard in the three other scans too? | Tones at the star | Roles swapped |
|---|---:|---:|
| No, nothing above the noise | 20 | 50 |
| Nobody can tell | 6 | 31 |
| **Together** | **26** of 232,357 | **81** of 282,163 |

- **So a tone can seem to be only at the star without coming from it**, and by itself that is no sign of anything. More
  than that the two columns do not say ([issue 60](https://github.com/0xRowdy/the-search/issues/60)).
- **Nobody can tell** means that in one of the other scans data are missing there, or another signal crosses the tone.
- **Another check explains 13 of the 26:** seven do not drift, so the sender most likely stands on the ground, as the
  telescope does. Three fit satellites. Three are echoes that the telescope's recorder makes of a louder signal.
- **The other 13 are open, which means not fully checked. 12 of them lie where Iridium's satellites send**, from
  1617.8 to 1626.5 MHz. **We looked at each of them, and none is a steady tone.** In every scan two of the 16 slices
  hold at least 80% of the power, and in all scans but one next to nothing is left in the others. That fits the short
  bursts of these satellites. But a sender that is on for some seconds in each scan would look the same ([note
  7](research/07-satellites-overhead.md#are-the-open-tones-steady)).
- **The last open tone does not come from the star.** It is at 1694.587 MHz, in the scans of Ross 128, and by hand we
  found it in all three scans beside the star too ([note
  7](research/07-satellites-overhead.md#the-tone-at-1694587-mhz)). We do not know who sends it.
- **Do not compare the stars by their open tones.** For Barnard's star we have no list of where Iridium's satellites
  were within 20 days of the scans, so no satellite can explain its tones there.
- **Others searched the same scans.** 308 of our 500 loudest tones are in the list of Price et al. 2020, where chance
  gives about 2. The 18 tones that they heard only at these stars all have an ordinary explanation ([note
  12](research/12-what-others-found-in-the-same-scans.md), written about results-3).

### Where the search cannot tell a tone from interference

The program counts the swapped tones by what the frequencies are used for: satellite phones have one stretch, aircraft
another ([the list](../radio/bands.blood)). If a single one comes up in a stretch, a tone at the star in that stretch
may be of the same kind. So no tone there can pass the check `false-alarms-nearby`, however loud it is. The same holds
for a swapped tone of which nobody can tell whether it was at the star too. This is how much of what we searched is
like that:

| Search | No tone can pass this check in | None of the fainter tones [below](#tones-that-only-three-scans-added-up-show) in |
|---|---:|---:|
| Ross 128 | 1.8% of the band | 72.8% of the band |
| Barnard's star, 1.1 to 1.9 GHz | 7.7% | 90.3% |
| Barnard's star, 1.8 to 2.7 GHz | 14.6% | 63.7% |
| Wolf 359 | 21.4% | 67.3% |
| Lalande 21185 | 42.6% | 72.8% |

**These parts were searched like the rest, and tones there are listed by the same rules. But this search cannot tell
them from interference that comes and goes with the telescope.**

**That does not make the rest quiet.** Where no swapped tone came up, as many as three may still be expected. And a
tone has more checks to pass. Where others may send, which is nearly everywhere, none passes them all. Where nobody may
send, none of our simulated ones did ([see above](#how-far-could-a-signal-have-got)).

### Tones that only three scans added up show

A tone can be too weak to be sure of in any one scan. If it is there in all three scans of the star, it still shows
when they are added up along its path ([ADR 0007](adr/0007-three-scans-added-up.md)). **Many of the tones found that
way are false alarms**, as the swapped roles show again:

| Search | Seem to be only at the star | of these nobody can tell | Roles swapped | of these nobody can tell | Listed | of these not fully checked |
|---|---:|---:|---:|---:|---:|---:|
| Ross 128 | 2,198 | 1,044 | 3,774 | 1,294 | 100 | 94 |
| Barnard's star, 1.1 to 1.9 GHz | 908 | 184 | 817 | 162 | 100 | 79 |
| Barnard's star, 1.8 to 2.7 GHz | 536 | 67 | 253 | 24 | 100 | 55 |
| Wolf 359 | 3,063 | 1,325 | 2,614 | 817 | 100 | 89 |
| Lalande 21185 | 3,605 | 766 | 2,365 | 1,504 | 100 | 78 |

- **"Seem", because of many nobody can tell whether they are on the other side too:** 3,386 of the 10,310 at the star,
  and 3,801 of the 9,823 with the roles swapped. Of the 500 listed ones it is 218. For 62 more of those nothing was
  heard on the other side, but a sender that was off during one scan there could have been missed.
- **They are not in the numbers above, nor in the README's first table.** The reports list at most 100 for each
  search, first those from bands with few false alarms.
- **None of them can get to "a person should look".** The scans themselves cannot show that such a tone is one steady
  tone. The star would have to be observed again.
- **We looked at all 500 listed ones in the raw scans, and nearly all are interference**: short bursts, crowds of
  satellites' and phones' signals, stripes and combs of lines that are there beside the star too. The program explains
  93 of them, 12 are no stronger than noise, and 395 are not fully checked.
- **What nobody has looked at:** the other 9,810. 1,030 of the 10,310 lie where the receiver is not known to hear. They
  come last in the lists, so none of them is among the 500. And 4,832 more are not in the table at all, because in each
  scan of the star they cross signals that are also there beside it. For 3,027 of those we cannot say whether anything
  of their own is there.
- **One open tone lies where nobody may send:** 1424.790929 MHz (Lalande 21185). By hand we found what it is: one of
  many lines 1 kHz apart that wander together, and they are in all six scans ([note
  21](research/21-six-faint-lines.md#a-line-where-nobody-may-send)). In the file it is not fully checked.
- **Six are faint, lone lines that we found only in the scans of the star, and we do not know who sends them:**
  1151.983011 MHz (Ross 128), 1385.110114, 1439.952967 and 1913.988527 MHz (Barnard's star), and 1124.999813 and
  1499.984493 MHz (Lalande 21185).
- **Such lines also come up where the star cannot be the sender. So that there are six is no sign of a sender at the
  star.** In the same lists with the roles swapped we found two, and two more that are less sure. Chance alone easily
  makes a difference like that. With four beside the star, it would have taken 13 at the star to call it more than
  chance. [Note 21](research/21-six-faint-lines.md) says how we compared them, and what that cannot show.

### What the radio search can hear

**The receiver does not hear all of the band.** The one for 1.10 to 1.90 GHz has a filter that blocks 1.20 to 1.34
GHz, and the one above it has a filter that blocks 2.30 to 2.36 GHz ([Price et al.
2020](https://arxiv.org/abs/1906.07750), section 2.3). In the scans of Ross 128 the power at 1.27 GHz is 400 times
lower than at 1.45 GHz. The receiver is not known to hear 27% of the band searched for Ross 128, Wolf 359 and Lalande
21185. For Barnard's star it is 19% from 1.1 to 1.9 GHz and 9% from 1.8 to 2.7 GHz.

**How strong a transmitter would have to be.** At S/N 20 it would send about 10 billion watts at Wolf 359, 11 at Lalande
21185, 19 at Ross 128 and 6 to 7 at Barnard's star, if it sent that way in all directions. One that points a dish at us
needs far less. One whose tone drifts by 4 Hz/s needs about five times as much. The [note on radio
searches](research/01-technosignature-landscape.md#how-our-limits-are-worked-out) says how this is worked out.

**What would have been missed.** Steady simulated tones added to the same scans, and how many the search found again:
followed from scan to scan, or in the sum and listed. Each cell is the lowest and the highest of the five searches, in
brackets the widest 95% range. The reports have each search by itself, and two more strengths.

| S/N in the longest scan | drift up to 0.04 Hz/s | 0.04 to 0.16 Hz/s | 0.16 to 4.1 Hz/s |
|---:|---:|---:|---:|
| 5 | 2 to 4% (0 to 6) | 1 to 3% (0 to 6) | 0% (0 to 1) |
| 8 | 65 to 86% (32 to 92) | 60 to 84% (30 to 89) | 2 to 5% (1 to 8) |
| 11 | 73 to 94% (36 to 98) | 73 to 98% (35 to 99) | 8 to 12% (4 to 19) |
| 15 | 90 to 95% (69 to 98) | 91 to 98% (70 to 99) | 21 to 27% (13 to 34) |
| 20 | 92 to 95% (74 to 99) | 94 to 98% (78 to 99) | 39 to 49% (26 to 59) |
| 30 | 91 to 95% (68 to 99) | 93 to 97% (77 to 99) | 79 to 93% (51 to 95) |
| 70 | 91 to 96% (75 to 99) | 92 to 98% (75 to 100) | 96 to 100% (87 to 100) |

- S/N here is what a tone would have if it stayed in one channel. One that drifts by 4 Hz/s crosses 26 channels within
  a slice, and that lowers its S/N about five times. So most of what is lost in the last column was lost when the
  files were made, and not by the search.
- A tone counts by its strength against the noise in the file. So these numbers hold only where the receiver hears.
- For Barnard's star from 1.8 to 2.7 GHz the last two columns are 0.04 to 0.15 and 0.15 to 4.0 Hz/s.
- **Broad signals are lost.** The search takes what fills more than about 1.4 kHz for noise, so a signal that wide
  with sharp edges is not found, however strong it is ([ADR 0004](adr/0004-radio-noise-is-local.md)).
- A weak tone within about 0.6 kHz of a step in the noise is missed too.
- **The table is for single tones.** Of 612 simulated pairs of equal strength, close together, both were followed in 569
  ([pull request 178](https://github.com/0xRowdy/the-search/pull/178)). Where one is much weaker it may be lost.
- **The sum misses** tones that are off in one of the scans, tones that jump, and signals wider than about 1.1 kHz. A
  faint tone from a planet that swings round its star fast is mostly lost, as from TRAPPIST-1 e at its worst ([issue
  165](https://github.com/0xRowdy/the-search/issues/165)).

### Where these numbers come from

- **The five `radio-*.json` files** of [results-6](https://github.com/0xRowdy/the-search/releases/tag/results-6) have
  the tones at the star. Of the tones that are also there beside the star each file lists the 100 loudest. It lists all
  that are not, or of which nobody can tell, and up to 100 that only three scans added up show.
- **They also have the other numbers of this page:** under `controls` how many tones come up with the roles swapped, and
  of how many nobody can tell. Under `searched` in how much of the band no tone can pass. Under `ceilings` how far the
  simulated tones got, those hidden where nobody may send for each strength by itself.
- **The same five searches with the roles of the scans swapped** show what those tones are. They are a control and no
  result about any star, so they are in a file of their own, with a script that counts the 50 and 31:
  [radio-control-roles-swapped.zip](https://github.com/0xRowdy/the-search/releases/download/results-6/radio-control-roles-swapped.zip),
  SHA-256 `5336fb788ce136063f9ffbd10c8cd66486f00c37ce58fa1346f3a513a2caab26`.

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

- **Searched:** 3,276 stars, from the same answers of the same night as [results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3). In 35 days Rubin sent
  an alert for 26,228 objects that Gaia surely knows as stars and that were measured at least 20 times. 4,178 of these
  have ten nights in two bands, and for 3,276 enough of those measurements can be used. They are not typical stars,
  for a star that does not change gets no alert. A light curve covers up to about 315 days.
- **Found:** 16 dips, no slow fades and no star that vanished. Six of the dips are at stars that are known to vary,
  one looks like a badly subtracted image, and one star is too bright for the camera when the images are sharp. Eight
  are not fully checked.
- **The eight, looked at by hand** ([note 16](research/16-rubin-dips-by-hand.md), all but its numbers 2, 5 and 9).
  Five are pairs of stars that eclipse each other, four of them surely. One is most likely another star that is too
  bright for the camera. One dip is no larger than such stars usually scatter, and one stays open. The table still
  counts all eight as not fully checked, as the program does.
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

## What changed

This replaces [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5) of 2026-12-30. The data are the
same, and so are all detections and the status of each. What is new is what the reports say about the search itself:

- **How far a radio tone gets where nobody may send** ([pull request
  260](https://github.com/0xRowdy/the-search/pull/260)). The reports of results-5 did not say it.
- **More of the band is closed to the check `false-alarms-nearby` than the files of results-5 show.** Since [pull
  request 234](https://github.com/0xRowdy/the-search/pull/234) a tone beside the star that nobody can judge closes its
  part of the band as well. So 106 of the 1,026 listed tones no longer have `Survived` for this check. All of them lie
  in parts that are closed now, and two would have lost it anyway, because the check also asks for more since [pull
  request 222](https://github.com/0xRowdy/the-search/pull/222). Of the 100 simulated tones that are spread over the band
  it holds back more too: 36 for Lalande 21185, in results-5 it was 23, and 23 for Wolf 359, where it was 15. One of
  these 21 more comes from pull request 222, the others lie in closed parts. This changes no status.
- **Tones that nobody can judge are counted apart**, and so are open tones among the bursts of Iridium's satellites: 12
  of the 13 open tones that each scan shows, and 32 of the 395 open ones that only three scans added up show.
- **Heat:** that we know of no study of a star is advice now, and no longer a check that is open.
- **Air:** five gases now pass the check `Detector offset`, because the fit that found them allows for such an offset.
  Another check explains each of the five.
- **Rubin:** the reports say why they give no number for how often noise makes a star seem to dim ([note
  23](research/23-chance-of-noise-for-rubin.md)).
- **Some words changed too.** `false-alarms-nearby` says from which S/N on it counts nearly all false alarms. That is
  about 11 at best, and before it named about 8. 44 radio tones have a new sentence on the bursts of Iridium's
  satellites, and four reasons in air are worded more exactly.

Radio, heat, air and Rubin were searched again with version 0.7.0, in the same scans and the same answers of the
archives. Roman's two files are those of results-5, made with version 0.3.0.

**Still weak:** in sky the program cannot always tell that a star was too bright for the camera ([issue
126](https://github.com/0xRowdy/the-search/issues/126)), nor that the place of measurement moved
([127](https://github.com/0xRowdy/the-search/issues/127)). Such dips stay open until somebody looks at them. In long
light curves a star that is gone may still be missed, because Rubin's nights stray further than the noise we reckon with
([160](https://github.com/0xRowdy/the-search/issues/160)).

The notes of [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5),
[results-4](https://github.com/0xRowdy/the-search/releases/tag/results-4) and
[results-3](https://github.com/0xRowdy/the-search/releases/tag/results-3) say what each of them changed, and what was
wrong before it.
