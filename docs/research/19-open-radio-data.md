# Radio data with an open licence

For [note 19](19-scoring-a-search-for-hidden-signals.md): could a contest use real scans that everybody may copy? We found none that fit.

From the interface of [Zenodo](https://zenodo.org), searched on 2026-12-28. All are CC BY 4.0. We read the records and did not download the data.

| What | Size | Use |
|---|---|---|
| Allen Telescope Array, Voyager 1, 2020-11-14: [4521217](https://zenodo.org/records/4521217), [4522166](https://zenodo.org/records/4522166), [4524683](https://zenodo.org/records/4524683), [4527040](https://zenodo.org/records/4527040) | 27 to 29 GB each | voltages, four scans of 30 minutes, 0.96 MHz wide. A real, weak, drifting signal from space |
| Allen Telescope Array, James Webb telescope: [5813770](https://zenodo.org/records/5813770), [5812277](https://zenodo.org/records/5812277) | 43 and 46 GB | voltages, over 4 hours |
| Allen Telescope Array, Lucy: [5577180](https://zenodo.org/records/5577180), [5579165](https://zenodo.org/records/5579165), [5582218](https://zenodo.org/records/5582218), [5585389](https://zenodo.org/records/5585389) | 47 to 48 GB each | voltages |
| Allen Telescope Array, Tianwen-1: [4568100](https://zenodo.org/records/4568100) | 19 GB | voltages |
| Interference near the Allen Telescope Array: [8242048](https://zenodo.org/records/8242048) | 3.4 GB | real transmitters, but with a small antenna and not through the telescope |
| Hits of the search of 1327 stars: [7600403](https://zenodo.org/records/7600403) | 4.3 GB | lists of tones, no scans |

Voltages can be turned into channels of any width. But all of these point at spacecraft, and none has scans that change between a target and places beside it. We found no such scans of the Green Bank, Parkes, FAST or MeerKAT telescopes with an open licence.
[setigen](https://github.com/bbrzycki/setigen) (MIT licence) makes signals and noise and puts them into scans. We wrote our own few lines because hidden signals and decoys have to come from one function, and because setigen's
S/N and ours are different things.
