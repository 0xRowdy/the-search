<img src="assets/icon.svg" width="64" height="64" alt="">

# The Search

A program that searches public telescope data for signs of life, and tries hard to prove itself wrong. It looks for
narrow radio tones, for stars whose light comes back as heat, for gases in the air of other planets, and for stars
that dim or vanish. It is open, written in [Blood](https://blood-lang.org), and developed with the help of AI agents.

**Nothing here is a claim that life has been found.** The most a result can say is that a person should look. So far
none does. On the data searched so far hardly any could have, because some of the checks cannot run on them.

## Try it

The [latest release](https://github.com/0xRowdy/the-search/releases/latest) has the program for Linux on x64 and for
Macs with Apple silicon. It needs `curl`. Unpack it and go into its folder. A Mac blocks a copy that a browser
downloaded: allow it once with `xattr -d com.apple.quarantine the-search`.

Begin with a signal that somebody did send. These are six radio scans of 2020, three of them of the spacecraft Voyager
1, which was then 22 billion km away:

    curl --remote-name-all "https://bldata.berkeley.edu/voyager_2020/single_coarse_channel/single_coarse_guppi_59046_{80036_DIAG_VOYAGER-1_0011,80354_DIAG_VOYAGER-1_0012,80672_DIAG_VOYAGER-1_0013,80989_DIAG_VOYAGER-1_0014,81310_DIAG_VOYAGER-1_0015,81628_DIAG_VOYAGER-1_0016}.rawspec.0000.h5"
    ./the-search radio single_coarse_*.h5

That is 302 MB and less than a minute of work. The program finds the three tones that each scan of Voyager shows, and
weaker parts of its signal that show only when the three scans are added up. It says why each has an ordinary
explanation, and how many simulated tones it would have missed. Then:

| | | Takes |
|---|---|---|
| `./the-search targets` | which planets and stars to look at first, and why | no time |
| `./the-search about "Ross 128"` | one star: what each telescope has of it, James Webb, Roman and Rubin among them, and how to search that | a minute |
| `./the-search sky` | tonight's part of the fields that Rubin watches most closely, or with `--strip 5` another of the 16 parts | some minutes |
| `./the-search heat 100` | the stars within 100 parsecs (326 light-years) | about ten minutes |
| `./the-search air` | gases in the published James Webb spectra of 10 planets | half an hour on six cores |
| `./the-search radio on1.h5 off1.h5 on2.h5 off2.h5 on3.h5 off3.h5` | scans that you have downloaded, in the order in which they were made | depends on them |
| `./the-search roman 1018` | joins Roman's first public catalogues into the brightness over time of about 100,000 stars, and looks for stars that dim for hours ([note 14](docs/research/14-roman-dips.md)) | some minutes, 1.2 GB |
| `./the-search verify` | does the published results that it should reproduce, one after the other | about ten minutes, 640 MB |

A slow line makes them take longer, but about 1 Mbit/s is enough for all of them if nothing else uses it.

Add `--json` to save a report, and turn reports into one web page:

    ./the-search radio single_coarse_*.h5 --json > voyager.json
    ./the-search page voyager.json > page.html

`about` takes saved reports too: `./the-search about "Ross 128" radio.json` adds what they say of that star. It also
prints how far away the star is. With `--parsecs` and that number `radio` says how strong a transmitter there would
have to be, if it knows the receiver.

## What it has found

Real data, searched in December 2026. **[What these numbers mean, and what they do not](docs/results.md)** has the
details: what chance alone gives, what would have been missed, and what was wrong in earlier versions. The [full
reports](https://github.com/0xRowdy/the-search/releases/tag/results-6) list every check.

| What it looks for | Searched | Found | Explained | Not fully checked | A person should look |
|---|---|---:|---:|---:|---:|
| Radio: tones a few hertz wide whose frequency drifts | the star Ross 128 (GJ 447), 1.0 to 1.9 GHz\* | 61,884 | 61,880 | 4 | 0 |
| | Barnard's star (GJ 699), 1.1 to 1.9 GHz\* | 47,034 | 47,029 | 5 | 0 |
| | Barnard's star, 1.8 to 2.7 GHz\* | 14,613 | 14,613 | 0 | 0 |
| | Wolf 359 (GJ 406), 1.0 to 1.9 GHz\* | 54,330 | 54,327 | 3 | 0 |
| | Lalande 21185 (GJ 411), 1.0 to 1.9 GHz\* | 54,496 | 54,495 | 1 | 0 |
| Heat: starlight that comes back as heat | about 4.9 million stars within 300 parsecs (980 light-years), 326,455 of them seen well enough, in the surveys Gaia, 2MASS and WISE | 1,808 | 1,793 | 15 | 0 |
| Air: gases on other planets | published James Webb spectra of 10 planets | 10 | 9 | 1 | 0 |
| Sky: stars that dim or vanish | 3,276 stars for which Rubin sent an alert, in 35 days | 16 | 8 | 8 | 0 |
| | 203,334 stars in Roman's first catalogues, 200 exposures in two runs, 28 hours in all | 438 | 108 | 330 | 0 |

\* The receiver is not known to hear all of it: 9 to 27% of each of these bands may say nothing about the star. In 2 to
43% of each, and in far more for the fainter tones below, the search cannot tell a tone from [interference that comes and
goes with the telescope](docs/results.md#where-the-search-cannot-tell-a-tone-from-interference). Tones there are listed
all the same.

The radio search also adds the three scans of the star up, and so hears tones that are too faint for one scan. **Many
of those are false alarms**, so they are not in the table above. As a test the program swaps the roles, and looks for
tones that seem to be heard only when the telescope points beside the star. Those cannot come from the star. "Seem",
because in both columns are tones of which nobody can tell whether they are on the other side too:

| Tones that only three scans added up show | Seem to be only at the star | Roles swapped |
|---|---:|---:|
| Ross 128 | 2,198 | 3,774 |
| Barnard's star, 1.1 to 1.9 GHz | 908 | 817 |
| Barnard's star, 1.8 to 2.7 GHz | 536 | 253 |
| Wolf 359 | 3,063 | 2,614 |
| Lalande 21185 | 3,605 | 2,365 |

None of them can get to "a person should look" before the star is observed again. We looked at the 500 that the reports
list. [Nearly all are interference](docs/results.md#tones-that-only-three-scans-added-up-show), and of six faint lines we
do not know who sends them. With the roles swapped, where the star cannot be the sender, two to four such lines come up.
So that there are six is no sign of a sender at the star.

The ten detections in air are five gases on three planets and one doubtful bump. Some gases count more than once.

- **Explained** means that an ordinary cause fits, not that it is proven.
- **Not fully checked** means that a check could not run. It does not mean that anything passed.
- **The two tones that looked best**, in the scans of Lalande 21185, turned out to be [lines of a GPS
  satellite](docs/research/11-tones-from-gps.md) when we checked them by hand. The program now finds that by itself.
- **None of the 13 open radio tones looks like a signal from its star.** 12 are no steady tones: they come and go
  within each scan, as the bursts of Iridium's satellites do, and lie where those send ([note
  7](docs/research/07-satellites-overhead.md#are-the-open-tones-steady)). The last one is also there when the
  telescope points beside the star.
- **We looked at 14 of the 15 open heat stars by hand.** One is most likely noise, and two have a neighbour that may
  or may not give the heat. Eleven stay open ([note 13](docs/research/13-heat-stars-by-hand.md)). For the last one we
  only read what others found ([note 15](docs/research/15-radio-beside-heat-stars.md)): probably a galaxy behind it.
  Simulated noise alone leaves 0 to 8 such stars in one search.
- **We looked at the 8 open Rubin dips by hand.** Five are pairs of stars that eclipse each other, and one is most
  likely a star that is too bright for the camera. One is no larger than such stars usually scatter, and one stays
  open ([note 16](docs/research/16-rubin-dips-by-hand.md)). Roman's open dips were not looked at one by one.
- **A zero is not "nothing is there".** The program would have missed most weak signals, and many strong ones. Of the
  simulated signals that it did find, none got to "a person should look", not even radio tones where nobody may send
  ([how far a signal could have got](docs/results.md#how-far-could-a-signal-have-got)).

## Why believe any of it

- **Known answers first.** `the-search verify` reproduces published results from real data: Voyager 1's tones, the ten
  stars that [Project Hephaistos](docs/research/05-reproducing-hephaistos.md) picked out for their heat, CO2 on the
  planet WASP-39 b, stars that the survey ZTF saw dim, pulsating stars in the first Roman catalogues, and stars that
  dim there when an eclipse is due. It finds [blc1](docs/research/06-blc1.md), a signal from the direction of Proxima
  Centauri that made headlines in 2020. It explains it as its discoverers did, but only when it is told at which other
  frequencies to look for copies of it. All of this runs on every change to the program.
- **It tries to explain everything away.** Each kind of search brings the ordinary explanations it tests. A check that
  could not run is shown as not run, never as passed.
- **It searches where nothing can be**, to count its own false alarms.
- **It says what it misses**, by adding simulated signals to the data and counting how many come back.
- **It never adds the searches up** into one "chance of life" ([why](docs/adr/0003-channels-stay-separate.md)).

## What you can do

This is for anyone who is curious about space and at home with a command line. You need no degree and no university.

- **Ten minutes: tell us if your computer agrees.** Run `./the-search verify 2>&1 | tee verify.txt`. It downloads
  640 MB and does published results again. Then [send us what it
  said](https://github.com/0xRowdy/the-search/issues/new?template=verify.yml). We have tried only a few kinds of
  computer, so a run without a `FAIL` helps too.
- **Check something that is not fully checked.** Every detection in a report says what would show that it has an
  ordinary cause. [How we check one by hand](.claude/skills/verify-detection/SKILL.md) works for people too. Tell us
  what you find in an [issue](https://github.com/0xRowdy/the-search/issues), above all if it is dull.
- **Show that we are wrong.** Many mistakes were found by somebody who did not believe a number.
- **Change the program.** Some issues are [good to begin
  with](https://github.com/0xRowdy/the-search/labels/good%20first%20issue). [CONTRIBUTING.md](CONTRIBUTING.md) is
  short. [docs/research](docs/research) says what exists already, [docs/adr](docs/adr) why things are as they are, and
  [GLOSSARY.md](GLOSSARY.md) what the words mean. To build it, on a Mac with Apple silicon or on Linux:

      git clone https://github.com/0xRowdy/the-search && cd the-search
      export PATH="$(tools/install-blood.sh):$PATH"
      blood pkg fetch && blood build cli.main -o bin/the-search

**You have a computer to spare?** We cannot use it yet. We want to hand out searches to anyone who would like to help,
but first the program has to get better at judging what it finds. To hear when that changes, watch the releases of this
repository.

The search of Rubin's alerts is set to run by itself [every
night](https://github.com/0xRowdy/the-search/actions/workflows/search.yml).

## License

[Apache-2.0](LICENSE). Telescope data keeps the terms of the archive it came from. **Gaia data, and so the heat and
sky reports and any page made from them, may not be used commercially** ([CC BY-NC 3.0
IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/)), apart from the values of the radio survey LoTSS DR3 in
them, which are under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Euclid's data in
[note 17](docs/research/17-stars-that-dim-for-minutes.md#the-data) and
[note 28](docs/research/28-euclid-beside-two-heat-stars.md#the-data) may not be used commercially either. The satellite
orbits that come with the program are the US Space Command's, from [Space-Track.org](https://www.space-track.org), through
CelesTrak and the Internet Archive. Whoever passes them on has to [name the
source](docs/research/07-satellites-overhead.md#may-we-pass-the-lists-on).
