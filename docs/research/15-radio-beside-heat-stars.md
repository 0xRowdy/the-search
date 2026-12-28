# 15. When a radio source may explain the heat of a star

Until `results-2` the check "radio source" explained a star's heat by anything that NVSS, VLASS or RACS lists within 10″
of it. That had two faults ([issue 104](https://github.com/0xRowdy/the-search/issues/104)). The source may be the star
itself: red dwarfs can be radio sources, and heat and radio light from one place is the last thing this program should
throw away. And the heat may lie somewhere else than the source. The surveys are also shallow. LoTSS DR3
([Shimwell et al. 2026](https://arxiv.org/abs/2602.15949)) sees galaxies about ten times fainter over 46% of the sky, if
their radio light falls with frequency as it usually does.

## The rule

A radio source explains the heat only if all of this holds.

1. **It is close.** Within 5″ in LoTSS DR3 and at least 5 times its error, or within 10″ in NVSS, VLASS or RACS.
2. **It is not at the star.** It lies more than 3 errors of its place from where the star was when the survey looked. If
   it is closer, the check is `NotRun` and says so, for a person.
3. **The heat can come from there.** The light at 12 µm is centred where a source at that place would put it. The star
   keeps the light it has by itself, and the rest sits at the source. The misfit is a chi-square of 2 numbers, with the
   errors of both places in it, and may be 9 at most.

A source that meets 1 and 2 but not 3 is named in the report and explains nothing. If two surveys list the same source,
the sharper place counts. Where LoTSS did not look, the check is `NotRun` and names the surveys that did.

**What the errors of the places hold.** The error of the fit that the catalogue gives, and what the survey adds to every
place: 0.24″ for LoTSS (section 4.2), 0.8″ for RACS ([Hale et al. 2021](https://arxiv.org/abs/2109.00956), section
5.2.4), 0.5″ for VLASS and 1″ south of -20° ([Gordon et al. 2021](https://arxiv.org/abs/2102.11753), section 3.3). NVSS
has it in its errors already. A star that moves fast may have been elsewhere in the year the survey saw it, and that
counts too.

## The limit for the misfit, fixed before the 16 open stars were judged

The limit is 9, which is 3 errors, the same that the search asks of every other shift. It was written down in commit
`c12a23c` of the pull request, after the two measurements below and before the rule was run on the 16.

**It is not fully blind.** [Note 13](13-heat-stars-by-hand.md) had already printed the misfit at 12 µm for the four radio
sources near the 16: 12.5, 2.7, 2.8 and 0.2. Any limit from 3 to 12 gives the same answer for them. And the 5″ and the 5
errors come from issue 104, which chose the 5″ with the 16 in view.

### Does the predicted place fit where something else gives the heat?

152 stars of results-2 that LoTSS may cover have heat that something other than dust explains. For 144 of them WISE shows
it beside the star. The 16 are not among them. LoTSS has 33 sources within 10″ of the 152 where chance gives 2.9. Two of
these 33 miss by 36 and 328. For the other 31 the misfit scatters as it should:

| Misfit | Of 31 | A chi-square of 2 numbers gives |
|---|---:|---:|
| middle one | 1.1 | 1.4 |
| above 4.6 | 4 | 3.1 |
| above 6 | 4 | 1.5 |
| above 9 | 1 | 0.3 |

### How many ordinary stars does it take?

3,033 of the random stars within 300 pc lie north of -4.6°, and LoTSS covers about 2,579. Of these 7 have a source of S/N
5 within 5″, and chance gives 7.5 (0.29%). So at this depth stars themselves add no radio sources that we can count. Then
we put real sources at random beside stars whose heat is their own:

| Limit for the misfit | Ordinary stars explained wrongly | True sources lost |
|---:|---:|---:|
| 4.6 | 0.07% | 10% |
| 6 | 0.09% | 5% |
| **9** | **0.12%** | **1.1%** |
| 11.8 | 0.15% | 0.3% |
| none | 0.26% | 0 |

For another 0.04% the source is too close to the star to tell. Issue 104 had 0.44% within 5″, without points 2 and 3.

[`tools/check/radio_rule.py`](../../tools/check/radio_rule.py) repeats both. It shares no code with the program.

## What it does to the stars of results-2

The full search was run again on the recorded answers. **15 stars are left instead of 16.** No other check changed.

| | Before | Now |
|---|---|---|
| `326460090507878656` | open | explained: LoTSS source 2.2″ away, at 10 times its error and 5.7 errors of its place from the star. Misfit 2.8 |
| `1473407875425581312` | open | explained: LoTSS source 2.9″ away, at 31 times its error and 11 errors of its place from the star. Misfit 0.2 |
| `3496509309189181184`, candidate A | explained by a RACS source 3.6″ away | **open**: its place is good to 1.4″ and 1.8″, so that is only 2.0 errors from the star |

- **The first two are not proven.** The rule was made with them in view. By the rate above, 0.02 of the 16 would be
  explained by chance.
- Candidate A was explained by nothing but that source. [Ren et al. 2026](https://arxiv.org/abs/2607.03619) call it
  suggestive and not conclusive, and so does the search now. VLASS lists nothing there. A sharper radio picture would
  settle whether the source is the star.
- 22 stars have a radio source that the report names, and 15 of them are explained by one. For 5 the source is too close
  to the star to tell, among them candidate B, and for 2 the heat is not there. All but the three above are explained by
  other checks as well.
- For candidate D the LoTSS source 2.4″ away just passes, with a misfit of 8.8. Webb saw a galaxy 2″ from that source
  ([Hephaistos IV](https://arxiv.org/abs/2607.09460)), so it may not be the one that gives the heat. The search has D's
  heat explained by that paper anyway.
- Of 300 random stars with a made-up swarm, 68 come through the cuts and the checks. It was 67: a VLASS source 8.5″ from
  one of them used to explain it, and the swarm's heat would not be there.

The answers of ASTRON for this run came from one question about all 252 places, and not from 252. For 7 places both ways
gave the same rows.

## What it does not tell

- **Silence proves little.** Of the 144 stars whose heat WISE shows beside them, LoTSS has a source of S/N 5 within 5″ for
  8, and the rule explains 6. So it finds about 1 blend in 25. The report says how bright a source would have to be, by the
  noise around the star. For `3842760462966350080`, where Herschel sees a galaxy, that is 1.3 mJy.
- **Where there is little extra light at 12 µm, point 3 is weak.** The light then stays at the star wherever the source is,
  and the misfit is small. In the worst case any source of point 1 passes, which is the last row of the table.
- **Where LoTSS looked is worked out from its list.** A place counts if the survey has a source within 5′. Issue 104
  suggested 10′, but of 59 random stars that lie at the survey's edge, with every source on one side, 27 have none within
  5′. Inside the survey 17 have none, and for those the check says that it could not run.
- **The rate for NVSS, VLASS and RACS was not measured on its own.** The search asked them about 78 of the 300 random stars
  (the others lie in dust, or their swarm does not pass the cuts). They explained 1 before, and none now. The rate can only have
  gone down, because the rule asks for more than before.
- **VLASS's list has entries of doubtful quality**, which its authors flag. The search does not read the flag.

LoTSS DR3 is by the LOFAR Surveys Key Science Project, served by [ASTRON](https://vo.astron.nl/) under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
