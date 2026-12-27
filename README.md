<img src="assets/icon.svg" width="64" height="64" alt="">

# The Search

An open system that searches public telescope data for signs of life, and tries hard to prove itself
wrong. Written in [Blood](https://blood-lang.org).

> Early development. Nothing here is a claim that life has been found.

| Channel | Looks for | Known answer | State |
|---|---|---|---|
| Radio | narrow, drifting radio tones | Voyager 1; Iridium 39 passing overhead; blc1, looked for [where the paper has it](docs/research/06-blc1.md) | `the-search radio FILE...` |
| Heat | stars with too much infrared light | Project Hephaistos | `the-search heat` |
| Sky | stars that dim or vanish in odd ways | ZTF dippers | `the-search sky` searches live Rubin alerts, and runs every night |
| Air | gases in the air of other planets | CO2 on WASP-39 b | `the-search air` fits models of the air, says which gases they need and what else would fit |

`the-search targets` says where to look first: known planets and nearby stars, grouped by which telescope
could study them. It ranks how well we could look, not how likely life is.

`the-search about "Ross 128"` puts on one page what anyone can look at for one star today, telescope by
telescope, with James Webb, Roman and Rubin among them: what is public and what is not, the command that
searches it, what was found, and what would have been missed. It says "none" only if an archive answered in
full, and "not known", with the reason, if not. Reports saved with `--json` can be added:
`the-search about "Ross 128" radio.json`. What each archive answers is in
[docs/research/08](docs/research/08-asking-about-one-star.md).

Save a report with `--json`, then turn one or more of them into a web page:

    the-search radio on1.h5 off1.h5 on2.h5 off2.h5 on3.h5 off3.h5 --json > radio.json
    the-search page radio.json > page.html

`the-search roman 1018` joins the first public catalogues of the Roman Space Telescope into light curves of
about 100,000 stars.

See [AGENTS.md](AGENTS.md) to work on it and [docs/research](docs/research) for what exists already.

## License

[Apache-2.0](LICENSE). Telescope data keeps the terms of the archive it came from.
