<img src="assets/icon.svg" width="64" height="64" alt="">

# The Search

An open system that searches public telescope data for signs of life, and tries hard to prove itself
wrong. Written in [Blood](https://blood-lang.org).

**Nothing here is a claim that life has been found.** The most a result can say is that a person should
look, and so far none does.

## What it has searched

Real data, December 2026. The [full reports](https://github.com/0xRowdy/the-search/releases/tag/results-1)
list the detections with every check, and the address and SHA-256 of every file. Of the radio tones that were there
wherever the telescope pointed, they list only the 100 loudest.

| Channel and what it looks for | Searched | Detections | Explained | Not fully checked | A person should look |
|---|---|---:|---:|---:|---:|
| Radio: narrow tones that drift | the star Ross 128 (GJ 447): six Green Bank scans, 1.0 to 1.9 GHz | 61,985 | 61,972 | 11 | 0 |
| Heat: starlight turned into heat | about 4.9 million stars within 300 parsecs: Gaia, 2MASS, WISE | 1,808 | 1,792 | 16 | 0 |
| Air: gases on other planets | published JWST spectra of 10 planets | 9 | 7 | 2 | 0 |
| Sky: stars that dim or vanish | Rubin alerts of one night: 267 stars | 18 | 18 | 0 | 0 |

Two more radio detections are no stronger than noise in a search this size.

What is left has not passed, it could not be fully checked. The same searches, done where nothing real can be
found, say what to expect:

- **Radio:** 24 tones were heard only when the telescope pointed at the star. 26 were heard only when it pointed
  elsewhere.
- **Heat:** 30 stars were left before the last checks. Galaxies that happen to lie behind a star give 11 to 31.
- **Air:** the two left are water on WASP-39 b, known from the papers, and a bump there at methane's wavelengths that
  water can make too. On K2-18 b this search cannot tell methane, DMDS and DMS apart, and finds none of them.
- **Sky:** the 18 dips have a cause in the measurement. One fixed picture, measured at the same places, gives 21.

And what would have been missed, from signals added to the same data:

| Channel | Signal | Found again |
|---|---|---:|
| Radio | steady tone, S/N 20 in each scan, drifting up to 0.16 Hz/s | 93% |
| Radio | the same, drifting 0.16 to 4.1 Hz/s | 13% |
| Heat | swarm at 200 K that takes half of the star's light | 22% |
| Air | methane on K2-18 b, 120 ppm high | 25% |
| Sky | star that loses 40% of its light for 50 days | 18% |

## Why believe any of it

- **Known answers first.** `the-search verify` reproduces published results from real data: Voyager 1's radio
  signal, Iridium 39 passing overhead, the ten stars of Project Hephaistos, CO2 on WASP-39 b, dippers seen by ZTF,
  pulsating stars in the first Roman catalogues. It explains blc1 as its discoverers did, when it looks
  [where they found its copies](docs/research/06-blc1.md). All of this runs on every change.
- **It tries to explain everything away.** Each channel ships the ordinary explanations it tests. A check that could
  not run is shown as not run, never as passed.
- **It searches where nothing can be**, to count its own false alarms.
- **It says what it misses.** Without a completeness number, finding nothing means nothing.
- **Channels are never multiplied** into one "chance of life" ([why](docs/adr/0003-channels-stay-separate.md)).

## Try it

    git clone https://github.com/0xRowdy/the-search && cd the-search
    export PATH="$(tools/install-blood.sh):$PATH"
    blood pkg fetch && blood build cli.main -o bin/the-search
    bin/the-search verify                    # a few minutes, downloads the data it needs
    bin/the-search air                       # JWST spectra: half an hour
    bin/the-search sky                       # tonight's part of Rubin's deep fields
    bin/the-search heat 100                  # stars within 100 parsecs
    bin/the-search radio on1.h5 off1.h5 on2.h5 off2.h5 on3.h5 off3.h5
    bin/the-search targets                   # where to look first, and why

Save reports with `--json`, then turn them into one web page:

    bin/the-search air --json > air.json
    bin/the-search page air.json > page.html

`the-search roman 1018` joins the first public catalogues of the Roman Space Telescope into light curves of about
100,000 stars. It does not search them for anything yet.

The search of Rubin's alerts runs [every night](https://github.com/0xRowdy/the-search/actions/workflows/search.yml).

## Work on it

[AGENTS.md](AGENTS.md) is for people as well as agents. [docs/research](docs/research) says what exists already,
[docs/adr](docs/adr) why things are as they are, and [GLOSSARY.md](GLOSSARY.md) what the words mean.

## License

[Apache-2.0](LICENSE). Telescope data keeps the terms of the archive it came from. **Gaia data, and so the heat
report, may not be used commercially** ([CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/)).
