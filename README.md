<img src="assets/icon.svg" width="64" height="64" alt="">

# The Search

An open system that searches public telescope data for signs of life, and tries hard to prove itself
wrong. Written in [Blood](https://blood-lang.org).

**Nothing here is a claim that life has been found.** The most a result can say is that a person should
look. So far none does, and on these data none of those listed could.

## What it has searched

Real data, searched in December 2026. The [full reports](https://github.com/0xRowdy/the-search/releases/tag/results-2)
list the detections with every check, and the address and SHA-256 of the files they come from. Of the radio tones that
were there wherever the telescope pointed, they list only the 100 loudest of each search.

| Channel and what it looks for | Searched | Detections | Explained | Not fully checked | A person should look |
|---|---|---:|---:|---:|---:|
| Radio: narrow tones that drift | the star Ross 128 (GJ 447), 1.0 to 1.9 GHz | 59,977 | 59,971 | 4 | 0 |
| | Barnard's star (GJ 699), 1.1 to 1.9 GHz | 46,722 | 46,715 | 7 | 0 |
| | Barnard's star, 1.8 to 2.7 GHz | 14,644 | 14,643 | 1 | 0 |
| | Wolf 359 (GJ 406), 1.0 to 1.9 GHz | 53,549 | 53,549\* | 0 | 0 |
| | Lalande 21185 (GJ 411), 1.0 to 1.9 GHz | 54,537 | 54,531\* | 6 | 0 |
| Heat: starlight turned into heat | about 4.9 million stars within 300 parsecs: Gaia, 2MASS, WISE | 1,808 | 1,792 | 16 | 0 |
| Air: gases on other planets | published JWST spectra of 10 planets | 9 | 7 | 2 | 0 |
| Sky: stars that dim or vanish | Rubin alerts of 35 days, in 2 of 16 strips of its deep fields: 514 stars | 36 | 35 | 1 | 0 |

\* Five of these for Wolf 359 and one for Lalande 21185 rest on a check that explains too easily. Take them as open (see
"Corrected" below).

Each row of radio is six scans of 2016 from Green Bank, three of the star and three beside it. Two more radio detections
are no stronger than noise in a search this size. For Barnard's star the check for satellites did not run, for want of
old orbits, and six of its seven open tones in the first row lie where Iridium's satellites send. So the rows do not
compare the stars.

**The receiver does not hear all of that band.** Green Bank's L-band receiver has a filter that blocks 1.20 to 1.34 GHz,
and is used from 1.10 to 1.90 GHz. In S band it blocks 2.30 to 2.36 GHz ([Price et al.
2020](https://arxiv.org/abs/1906.07750), section 2.3). In the scans of Ross 128 the power at 1.27 GHz is 400 times lower
than at 1.45 GHz. So about 27% of the band says nothing about Ross 128, Wolf 359 and Lalande 21185, and for Barnard's
star it is 19% in the first row and 7% in the second. The reports do not say so yet ([issue
85](https://github.com/0xRowdy/the-search/issues/85)).

- **Explained** means that an ordinary cause fits, not that it is proven. Of heat's 1,792, 1,526 were set aside only
  because dust glows in that part of the sky, about half of it. In air it means that such a planet makes the gas without
  life.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The zeros** say how far the checks go, not that nothing is there. In heat, air and sky one check can never run on
  these data. In radio hardly any tone could have passed, however strong: the search for copies at other frequencies let
  none of the 538 tones listed pass, and outside a few protected bands the check for known transmitters never lets one
  pass.

What chance and faults alone give, from searches where nothing real can be found:

- **Radio:** 229,391 of the tones were also there when the telescope pointed elsewhere. Of the other 38, 21 were not
  heard there, and for 17 the search could not tell. The same searches with the two roles swapped leave 65, to be
  compared with the 38. From search to search the two numbers differ more than chance alone would make them ([issue
  60](https://github.com/0xRowdy/the-search/issues/60)), so they only say that such tones are common. Of the 21, 17 lie
  where Iridium's satellites send, and 11 with the roles swapped. Two more do not move against the ground. The last
  two, from Lalande 21185, looked better than any other. By hand they turned out to be [lines of a GPS
  satellite](docs/research/11-tones-from-gps.md). The table still counts them as not fully checked, as the program does.
- **Heat:** where little dust glows, 30 stars were left before the last checks. Other infrared sources, put beside stars
  at random, give 11 to 31. That test misses some kinds of blend.
- **Air:** dips in place of bumps, 0 in 52 tests. 20 gases tried on 8 spectra turned upside down, 0 found. The nine
  detections are gases on two planets. The two not fully checked are water on WASP-39 b, known from the papers, and a
  bump there at methane's wavelengths that water can make too. On K2-18 b this search cannot tell methane, DMDS and DMS
  apart, and finds none of them.
- **Sky:** 35 of the 36 dips have a cause in the measurement. For the last one too little was measured on those nights
  to tell. One fixed picture, measured at the same places, gives 39 dips.

And what would have been missed, from signals added to the same data:

| Channel | Signal | Found again | 95% range |
|---|---|---:|---:|
| Radio | steady tone, S/N 20 in each scan, drifting 0.04 to 0.16 Hz/s | 92 to 98% | 69 to 100% |
| Radio | the same, drifting 0.16 to 4.1 Hz/s | 10 to 13% | 7 to 17% |
| Radio | the same at S/N 45 | 85 to 90% | 72 to 93% |
| Heat | swarm at 200 K that takes half of the star's light | 22% | 18 to 27% |
| Air | methane on K2-18 b, 120 ppm high | 25% | 17 to 34% |
| Sky | star that loses 40% of its light for 50 days | 18 and 23% | 12 to 32% |

- **Radio's** S/N is what a tone would have if it stayed in one channel. One that drifts by 4 Hz/s crosses 26 of them in
  one spectrum, and that lowers its S/N about five times. So most of what is lost there was lost when the files were
  made, with one spectrum every 18 seconds, and not by the search. Radio and sky were measured in each search: these are
  the lowest and the highest. A tone counts by its strength against the noise in the file. So these numbers hold only
  where the receiver hears.
- **Heat's** row is its best case: swarms that take 3% of the light are nearly all missed. With 95% confidence, fewer
  than 1 star in 35,000 has a swarm like the one in the table, if any star is as likely to have one as any other.
- **Air's** row holds for the air that fits K2-18 b best. In four others, drawn by how well they fit, it is 44 to 84%.
- Heat and sky count a signal as found only if no check explains it away. Radio and air do not ask the checks, so fewer
  would really be left.

**Corrected.** This replaces the first reports,
[results-1](https://github.com/0xRowdy/the-search/releases/tag/results-1), in which the radio numbers were wrong. The
search [made tones of its own](docs/adr/0004-radio-noise-is-local.md) where it took bright lines out. It [joined
bursts](docs/adr/0005-explaining-a-radio-tone.md) that had nothing to do with each other into one tone. And it put five
tones down to [satellites](docs/research/07-satellites-overhead.md) by a check that took the noise too large. The new
report lists none of those five. The check still explains too easily where bursts fill the whole band ([issue
76](https://github.com/0xRowdy/the-search/issues/76)). Six tones in the table count as explained by that check alone,
five of Wolf 359 and one of Lalande 21185. Take them as open.

## Why believe any of it

- **Known answers first.** `the-search verify` reproduces published results from real data: Voyager 1's radio
  signal, the ten stars of Project Hephaistos, CO2 on WASP-39 b, dippers seen by ZTF, pulsating stars in the first
  Roman catalogues. It finds a satellite, Iridium 39, where its public orbit puts it. It explains blc1 as its
  discoverers did, when it looks [where they found its copies](docs/research/06-blc1.md). All of this runs on every
  change.
- **It tries to explain everything away.** Each channel ships the ordinary explanations it tests. A check that could
  not run is shown as not run, never as passed.
- **It searches where nothing can be**, to count its own false alarms.
- **It says what it misses.** Without a completeness number, finding nothing means nothing.
- **Channels are never multiplied** into one "chance of life" ([why](docs/adr/0003-channels-stay-separate.md)).

## Try it

The [latest release](https://github.com/0xRowdy/the-search/releases/latest) has the program for Linux on x64 and for Macs
with Apple silicon. Unpack it and run `./the-search` in its folder. It needs `curl`. Or build it:

    git clone https://github.com/0xRowdy/the-search && cd the-search
    export PATH="$(tools/install-blood.sh):$PATH"
    blood pkg fetch && blood build cli.main -o bin/the-search
    bin/the-search verify                    # a few minutes, downloads about 500 MB
    bin/the-search air                       # JWST spectra: half an hour on six cores
    bin/the-search sky                       # tonight's part of Rubin's deep fields
    bin/the-search heat 100                  # stars within 100 parsecs
    bin/the-search targets                   # where to look first, and why
    bin/the-search about "Ross 128"          # one star: what is public, searched and found
    bin/the-search radio on1.h5 off1.h5 on2.h5 off2.h5 on3.h5 off3.h5

`radio` needs scans that you have downloaded, in the order in which they were made. The six of
[Voyager 1](https://bldata.berkeley.edu/voyager_2020/single_coarse_channel/) whose names end in `.0000.h5` are small.

Save reports with `--json`, then turn them into one web page:

    bin/the-search air --json > air.json
    bin/the-search page air.json > page.html

`about` puts on one page what each telescope has of one star, James Webb, Roman and Rubin among them: what is
public and what is not, how to search it, what was found and what would have been missed. It says "none" only if an
archive answered in full, and "not known", with the reason, if not. Give it saved reports to add them:
`bin/the-search about "Ross 128" radio.json`. [How each archive is asked](docs/research/08-asking-about-one-star.md).

`the-search roman 1018` joins the first public catalogues of the Roman Space Telescope into light curves of about
100,000 stars. It does not search them for anything yet.

The search of Rubin's alerts is set to run [every night](https://github.com/0xRowdy/the-search/actions/workflows/search.yml).

## Work on it

[AGENTS.md](AGENTS.md) is for people as well as agents. [docs/research](docs/research) says what exists already,
[docs/adr](docs/adr) why things are as they are, and [GLOSSARY.md](GLOSSARY.md) what the words mean.

## License

[Apache-2.0](LICENSE). Telescope data keeps the terms of the archive it came from. **Gaia data, and so the heat
and sky reports and any page made from them, may not be used commercially**
([CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/)).
