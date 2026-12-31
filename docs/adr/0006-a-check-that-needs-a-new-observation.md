# 0006: A check that only a new observation can settle

**Status: accepted**, 2026-12-30, by the owner: one expected ordinary case per release, of all kinds together, 0.2 for each of five kinds, and
[a chance of noise may be a count](#a-second-decision-a-chance-of-noise-may-also-be-a-count). [What is unsure](#what-is-unsure) stays open. The new types are not built.

**What the owner accepted is [the text as proposed](https://github.com/0xRowdy/the-search/blob/c725293/docs/adr/0006-a-check-that-needs-a-new-observation.md)** on 2026-12-28 and changed after a
[review](https://github.com/0xRowdy/the-search/pull/150#issuecomment-8172956113). What we added since is marked *ours*, but for the numbers of
[results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5): we counted again on the day it was accepted, and [what is different](#what-is-different-since-it-was-proposed)
does not change the decision. The counts behind it are in [note 18](../research/18-tests-that-no-signal-can-pass.md).

`FollowUp` means "a person should look". A detection gets it if every check ran and none explained it. But some checks cannot pass on any data
that exist. WISE cannot tell a star from a galaxy behind it, and one dip in a day cannot rule out a second star. They say `NotRun`, which is true. So in
heat, in air and for Roman no signal can pass every check. For Rubin one can, but the program gives it no chance of noise. In radio one can on 2.7% of the frequencies
(*ours:* if our own control finds no tone there). That is what the rule allows. In five whole bands none of 4,578 simulated tones that were found there passed ([results](../results.md#how-far-could-a-signal-have-got)).

What must not change: nothing is overclaimed, and a check that did not run is never reported as survived.

## What we decided

**A check that did not run may say how many ordinary cases to expect.** There is no new outcome and no new status:

```text
NotRun { why, ordinary }                       # `ordinary` is new, and may be missing

Ordinary { kind, strength, at_most, source }   # so many cases of this kind, as strong as this one, in the whole release
```

**A detection is `FollowUp` only if all of these hold.** Otherwise it is `Unvetted`, as today.

1. No check is `Explained`, and every check that is `NotRun` gives a count.
2. Noise does this less than once in 100 searches, as today.
3. Each count is below the limit for its kind.

**Rules for a count:**

- **No number, no pass.** The check stays `NotRun` and holds the detection back. "Stronger than any we know of" is not a number.
- **It is an upper limit at 95%**, not the best guess. None seen in one control still allows 3.0.
- **A list that misses cases gives no upper limit.** It can hold a detection back, but not let it go.
- **It comes from a control of ours or from a paper**, and names it.
- **It is for everything of its kind that a release holds:** all 16 strips of Rubin, all stars of the heat search, all scans. A run that searches a part gives the
  count for the whole. So cutting a search into pieces changes nothing.
- **"As strong" is one number, written down here before the search** (next section).

**What is left open is always printed**, with its count: "not run: a galaxy behind the star cannot be told from this. In a release like this at most 0.03
as bright are expected." It is never counted or worded as survived.

## What "as strong as this one" means

| Ordinary case | Strength | Counted among |
|---|---|---|
| radio: a tone of ours | S/N in the longest scan, measured in our way ([ADR 0004](0004-radio-noise-is-local.md)) | tones heard only on the target, in bands as crowded |
| heat: a galaxy behind the star | brightness at 22 µm of what is too much | galaxies of any colour |
| heat: dust around the star | the share of the star's light that comes back as heat | stars of the same kind |
| Rubin and Roman: a pair of stars | depth of the dip | stars like those searched |
| air: a gas made without life | none yet, for nobody has a rate | |

**Why one number and not two.** With a limit of one, one ordinary case should get through. That holds if cases are put in order by one number. It fails if a case has to be as
strong in both of two numbers to count: then many different cases each have few that match them in both. Measured:

| | Expected to get through at a limit of 1 |
|---|---:|
| galaxies, by brightness alone | 1 |
| galaxies, by brightness and colour (as red, or up to 0.5 magnitudes less) | 2.3 |
| galaxies, by brightness and colour (as red) | 5.0 |

**What this does to one open star.** Gaia DR3 1161002781927857024 is held back by two checks that need a new observation, galaxies and dust:

- **By brightness alone** 30 to 35 galaxies are expected, or 16 to 18 in the 52% of the sky with little dust. Galaxies hold it back, and so does dust.
- **By brightness and colour** it is 0.5 to 0.7 in that 52%, because the star is unusually red. Under a limit of one, dust alone would hold it back. But about 2 galaxies are expected
  there whose own count is as low as this star's. So 0.5 does not mean that one such galaxy in two releases gets through.

So brightness alone counts. Colour may be used once that second number, 2, is what a check gives.

## The limit

**One expected ordinary case per release, of all kinds together.** The five kinds above share it equally, 0.2 each, whether or not they have a
count yet. So a kind without a count leaves nothing over for the others. The limit means that about one false lead per release is worth a person's time. **The owner chose this number.**

| Limit per release | For each of five kinds | Listed open detections of results-5 that move | A perfect heat star's galaxies (0.03) | Dips of Roman, if OGLE's list of pairs were complete |
|---:|---:|---:|---|---|
| 0.1 | 0.02 | 0 of 762 | hold it back: a star bright enough is too bright for WISE | 0 of 221 |
| **1** | **0.2** | 0 of 762 | let it go if W4 is brighter than 3.8 | 0 of 221 |
| 3 | 0.6 | 0 of 762 | let it go if W4 is brighter than 4.6 | 0 of 221 |

- **Nothing moves at any limit, because no open detection has all its numbers.** For dust, pairs of stars and tones there is none yet.
- **Roman's dips would be the first.** Three known pairs dim as deeply as the deepest open dips, which allows up to 7.8. So with a complete list 3 dips would move once the limit for pairs is
  above 7.8, and 5 of 221 at 15. By depth and length together it would be 2 above 6.3, and 18 at 15. OGLE misses faint pairs, so its list lets none go.

Compared with the other designs, for the 762 open detections that results-5 lists. The table in the [README](../../README.md) has 367 of them. The other 395 are radio tones that only three scans added up
show.

| Design | Radio, 408 | Heat, 15 | Air, 1 | Rubin, 8 | Roman, 330 | To `FollowUp` |
|---|---:|---:|---:|---:|---:|---:|
| **A.** "Needs a new observation" never holds back | 0 | 0 | 0 | 0 | 221 | 221 |
| A, and a missing chance of noise does not hold back either | 0 | 5 | 0 | 0 | 221 | 226 |
| **B.** A status of its own between `Unvetted` and `FollowUp` | 0 | 0 or 5 | 0 | 0 | 221 | 0; the new status gets 221 or 226 |
| **C.** A count, or it holds back (chosen) | 0 | 0 | 0 | 0 | 0 | 0 |

- **A** would ask a person to look at 221 dips that look like eclipses ([note 14](../research/14-roman-dips.md)). A list that long hides the one that matters.
- **B** is honest, but its new status would hold 221 dips and mean little.
- **Leaving the checks out** would hide that a galaxy could be behind the star. That breaks rule 2 of this project.

## Who could reach the top then

**The rule alone brings no channel within reach. Each needs a number, and only for radio do we know where to get it.**

| Channel | What it takes |
|---|---|
| Radio | How often ordinary tones get as far in quiet bands. Price et al. 2020 list every hit of 2,089 searches of other stars. For five searches a release, at most about 70 such tones may be among them. The same count could answer `known-transmitters`, `lookalikes` and `false-alarms-nearby` (*ours:* [the last only where our own control finds no tone](#what-is-different-since-it-was-proposed)). *Ours:* [this is counted now](../research/22-how-often-ordinary-tones-get-this-far.md), and too few tones would pass to [build it](#what-follows) |
| Heat | **Out of reach, and likely to stay so.** Galaxies can be counted. Dust cannot be counted down to 0.2: see below |
| Air | Out of reach. Nobody has a rate for gases made without life |
| Rubin | Not this rule but a chance of noise (below), and a year of nights. A star that dims often and at no regular time passes the check for pairs as it is |
| Roman | More than 28 hours of data |

**Dust.** Theissen & West 2017 found 14 small stars that send out more than 16% of their light again as heat, the strongest 46%. That makes 24 to 3,400 such stars in our search, depending on
[how many stars they are taken to stand for](../research/18-tests-that-no-signal-can-pass.md#how-often-the-ordinary-cause-comes-up). They saw none above 50%, which still allows 5 or more. For a count
below 0.2 somebody would have to look at 74 million stars and see none. So a count will not clear this check. A spectrum of the star would, and until then no heat star reaches the top.

## A second decision: a chance of noise may also be a count

Heat, Rubin and the gas search give no `ln_p_local`, and that alone keeps them at `Unvetted`. They may give the expected number of false alarms as strong as this one from a control, with the same
rules. It has to be below 0.01 per search, as for noise today.

- **Rubin needs only this.** The reviewer found a SIMULATED star that passes all 16 checks, and nothing else holds it back.
- **A Bayes factor is no such count.** For models with free parameters, as ours for the air, "Bayes factors and e-values diverge"
  ([Vovk & Wang](https://arxiv.org/abs/1912.06116), appendix A.1), so 1 in B is no safe bound. It takes made-up spectra with the planet's own noise.

## What is unsure

1. **Whether equal shares are fair.** A new channel makes every share smaller.
2. **A release is our own unit.** Two releases of the same data give two limits. Each new one should count only what is new in it. *Ours:* by now results-3, 4 and 5 are of the same data.
3. **How crowded a band is** has to be decided from others' data, before ours are looked at.
4. **Is a control with shuffled nights fair to Rubin's slow fades?** Shuffling destroys the slow drift of ordinary stars. We have no answer. *Ours, later the same day:* it is not. For
   dips it is fair to scatter, and blind to what lasts ([note 23](../research/23-chance-of-noise-for-rubin.md)).
5. *Ours:* **Is a case in radio a search or a tone?** This text counts tones. Ordinary tones come in groups, so counted by search they are far fewer, but then a person would have to be shown all such tones of one search as one lead. The owner has not decided it, and
   nothing hangs on it while the types are not built.

## What is different since it was proposed

Counted on 2026-12-30, after the owner had accepted it, with the reports of results-5 (`tools/check/ordinary_cases.py`). The proposal had the numbers of results-3.

- **Still no open detection has all its numbers**, so none moves at any limit. Heat, air and Roman are as they were. Rubin has 8 open dips and not 11: two were
  failed exposures, and one star is too bright for the camera.
- **Radio lists more.** 13 open tones show in each scan (21 before). Another 395 show only when three scans are added up. For those `seen-every-time` says `NotRun`, because the
  sum cannot show that it is one tone and not three bursts ([ADR 0007](0007-three-scans-added-up.md)). They have to be observed again first, and stay `Unvetted` at best. *Ours:* so that check gets no count.
- **`false-alarms-nearby` is stricter** ([#222](https://github.com/0xRowdy/the-search/pull/222), [#234](https://github.com/0xRowdy/the-search/pull/234)). It says `NotRun` where our own
  control has seen a tone, or one that nobody can judge, and where a tone is too weak for false alarms to be counted. *Ours, and stricter than the proposal:* where our own control has seen such a tone, a
  count from somebody else's searches does not clear this check. That control shows that the interference is in this band in these very scans, and an average over other scans says nothing against it.
  In results-5 this holds for 404 of the 408 open tones. Each of the other 4 has another open check that such a count does not answer: `seen-every-time` for 3, `off-source` for 1.
- **Every report says how far a signal could have got** ([#153](https://github.com/0xRowdy/the-search/pull/153)), and each channel has a test with a perfect signal that names what holds it back.
  The proposal asked for that first.

## What follows

This is the order of the proposal. Each is a pull request of its own.

- **Radio first:** the count from Price et al., and the types in `evidence/` only if it comes out low enough to matter.
  *Ours:* it is counted ([note 22](../research/22-how-often-ordinary-tones-get-this-far.md)), and **the types are not built.** The count gets below 0.2, but only for loud tones that hardly drift, in half to two thirds of the band, in small releases, and
  if a case is a search and not a tone. That would bring at most about 2 of 500 SIMULATED tones to the top and none of our open ones. The note says what would change our mind.
- **Then Rubin's chance of noise.** *Ours:* only if there is a fair control. A kind of change without one gets no number, and the report says why. There is none for
  dips, fades or stars that vanish ([note 23](../research/23-chance-of-noise-for-rubin.md)), so for now Rubin gives no chance.
- **`published follow-up` is no ordinary cause.** It keeps its power to explain a star that others have solved. Where nothing is known it becomes a line of advice, not an open check.
- **Detector offset, in the gas search,** can say `Survived`: every fit already lets each detector shift.
- **Old reports stay readable** if the count may be missing. The glossary and rule 2 in `AGENTS.md` get the count.
- *Ours:* **before a change of statuses is merged,** the recorded answers of results-5 go through it, and every detection whose status changes is listed with the reason.
