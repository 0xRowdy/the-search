# LoTSS DR3, recorded

`g.csv` is part of the third data release of the LOFAR Two-metre Sky Survey, by the LOFAR Surveys Key Science Project:
[Shimwell et al. 2026](https://arxiv.org/abs/2602.15949), served by [ASTRON](https://vo.astron.nl/).

**It is under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), and not under this program's Apache-2.0.**
Whoever passes it on has to give the same credit and keep the same licence.

It is the whole answer, with only its line ends changed, to this question of 2026-12-28 at `https://vo.astron.nl/tap/sync`: what is within 5
arcminutes of candidate G of Hephaistos II?

    select top 1000 ra,dec,e_ra,e_dec,peak_flux,e_peak_flux,isl_rms from lotss_dr3.main_sources
    where 1=contains(point('ICRS',ra,dec),circle('ICRS',353.885160,-0.073612,0.083333))
