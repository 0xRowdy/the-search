<img src="assets/icon.svg" width="64" height="64" alt="">

# The Search

An open system that searches public telescope data for signs of life, and tries hard to prove itself
wrong. Written in [Blood](https://blood-lang.org).

**Nothing here is a claim that life has been found.** The most a result can say is that a person should
look. So far none does, and on these data none of those listed could.

## What it has searched

Real data, searched in December 2026. The [full reports](https://github.com/0xRowdy/the-search/releases/tag/results-1)
list the detections with every check, and the address and SHA-256 of the files they come from. Of the radio tones that
were there wherever the telescope pointed, they list only the 100 loudest.

| Channel and what it looks for | Searched | Detections | Explained | Not fully checked | A person should look |
|---|---|---:|---:|---:|---:|
| Radio: narrow tones that drift | the star Ross 128 (GJ 447): six Green Bank scans of 2016, 1.0 to 1.9 GHz | 61,985 | 61,970 | 13 | 0 |
| Heat: starlight turned into heat | about 4.9 million stars within 300 parsecs: Gaia, 2MASS, WISE | 1,808 | 1,792 | 16 | 0 |
| Air: gases on other planets | published JWST spectra of 10 planets | 9 | 7 | 2 | 0 |
| Sky: stars that dim or vanish | Rubin alerts of 35 days, in one part of its deep fields: 267 stars | 18 | 18 | 0 | 0 |

Two more radio detections are no stronger than noise in a search this size.

**Corrected:** the radio report in that release says 61,972 and 11. It puts five tones down to satellites that were
overhead. The check took the noise too large and its level too low. With both [put
right](docs/research/07-satellites-overhead.md) the check explains three of the five, but only where bursts fill the
whole band and it takes its level too high. So whether satellites sent any of them is open. This table counts the
other two as not fully checked. The search also made tones of its own where it took bright lines out, and [no longer
does](docs/adr/0004-radio-noise-is-local.md). Since then all scans of a tone also have to [fit one
drift](docs/adr/0005-explaining-a-radio-tone.md). It now finds none of the five, and 1 of the 15 tones that were not
heard elsewhere (below). A new run will replace the report and the radio numbers here.

- **Explained** means that an ordinary cause fits, not that it is proven. Of heat's 1,792, 1,526 were set aside only
  because dust glows in that part of the sky, about half of it. In air it means that such a planet makes the gas
  without life.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The zeros** say how far the checks go, not that nothing is there. In heat, air and sky one check can never run on
  these data, and in radio the search for copies at other frequencies ran for none of the tones listed.

What chance and faults alone give, from searches where nothing real can be found:

- **Radio:** 61,961 of the tones were also there when the telescope pointed elsewhere. Of the other 24, 15 were not
  heard there, and for 9 the search could not tell. The same search with the two roles swapped leaves 26.
- **Heat:** where little dust glows, 30 stars were left before the last checks. Other infrared sources, put beside
  stars at random, give 11 to 31. That test misses some kinds of blend.
- **Air:** dips in place of bumps, 0 in 52 tests. 20 gases tried on 8 spectra turned upside down, 0 found. The nine
  detections are gases on two planets. The two not fully checked are water on WASP-39 b, known from the papers, and a
  bump there at methane's wavelengths that water can make too. On K2-18 b this search cannot tell methane, DMDS and
  DMS apart, and finds none of them.
- **Sky:** the 18 dips have a cause in the measurement. One fixed picture, measured at the same places, gives 21.

And what would have been missed, from signals added to the same data:

| Channel | Signal | Found again | 95% range |
|---|---|---:|---:|
| Radio | steady tone, S/N 20 in each scan, drifting 0.04 to 0.16 Hz/s | 93% | 71 to 99% |
| Radio | the same, drifting 0.16 to 4.1 Hz/s | 13% | 9 to 17% |
| Heat | swarm at 200 K that takes half of the star's light | 22% | 18 to 27% |
| Air | methane on K2-18 b, 120 ppm high | 25% | 17 to 34% |
| Sky | star that loses 40% of its light for 50 days | 18% | 12 to 27% |

Heat and sky count a signal as found only if no check explains it away. Radio and air do not ask the checks, so fewer
would really be left. Heat's row is its best case: swarms that take 3% of the light are nearly all missed.

## Why believe any of it

- **Known answers first.** `the-search verify` reproduces published results from real data: Voyager 1's radio
  signal, the ten stars of Project Hephaistos, CO2 on WASP-39 b, dippers seen by ZTF, pulsating stars in the first
  Roman catalogues. It finds two satellites where their public orbits put them: Iridium 39 by its bursts and a GPS satellite by
  [the lines of its code](docs/research/11-tones-from-gps.md). It explains blc1 as its discoverers did, when it looks [where
  they found its copies](docs/research/06-blc1.md). All of this runs on every change.
- **It tries to explain everything away.** Each channel ships the ordinary explanations it tests. A check that could
  not run is shown as not run, never as passed.
- **It searches where nothing can be**, to count its own false alarms.
- **It says what it misses.** Without a completeness number, finding nothing means nothing.
- **Channels are never multiplied** into one "chance of life" ([why](docs/adr/0003-channels-stay-separate.md)).

## Try it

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
