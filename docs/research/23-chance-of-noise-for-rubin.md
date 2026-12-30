# 23. No control tells how often noise alone makes a Rubin star seem to dim

A change of a Rubin star can only get the top status, `FollowUp`, if noise does as well less than once in 100 searches. The
program gives no such chance. [ADR 0006](../adr/0006-a-check-that-needs-a-new-observation.md#a-second-decision-a-chance-of-noise-may-also-be-a-count)
allows a count from a control instead, if the control is fair. This note looks for one. Done on 2026-12-30 by an AI
agent, with the brokers' answers behind [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5): 3,276 stars in 16 strips.

**In short:**

- **No kind of change has a fair control. So Rubin keeps no chance of noise, and no status changes.**
- **Fades: shuffled nights are far from fair.** SIMULATED stars that drift slowly fade 3 to 64 times as often.
- **Stars that vanish: nothing can come up** in any control, so none can fail.
- **Dips: shuffled nights are fair to scatter, and blind to what lasts.** They give a count below 0.01 for a dip with nine or more faint measurements, and a third of the
  SIMULATED dips that the search finds have as many. But the nights of some stars are alike, as if the stars drifted. If all drifted strongly, such dips would come up 0.06 times in one
  search when the drift is forgotten after 30 days, and 0.32 times after 100. The order of the nights allows that for about 1 star in 20, and for 1 in 8 of those with the most nights. That would
  make about 0.04, and not 0.002. So nobody can say that it is below 0.01. A star that varies and is in no list, or a fault that lasts for days, is not in the count either. By the rules of the ADR a list that misses cases can hold a dip back, but not let it go.
- **It costs nothing today.** No light curve is a year long yet, so the check for a supernova holds every change back anyway.
- **The 8 open dips of results-5 are nothing special.** With shuffled nights 0.6 to 5.5 dips as strong come up in one search.

## What a count has to show

A search is one round through all 16 strips. "Less than once in 100 searches", at 95%, takes at least 300 searches without a false alarm as strong,
because none seen still allows 3.0.

"As strong" has to be one number. We tried two, and no third, because a strength that is picked for what it lets through is picked kindly:

- **The published score of the search** ([Tzanidakis et al. 2025](https://arxiv.org/abs/2508.03964), Eq. 2) is no use. A count below 0.01 takes a score of 10^8. Of 7,646 SIMULATED dips that
  no check explains one gets there. The false dips that do are a bell fitted to three bad nights that came out 40,000 to 56,000 days wide.
- **The number of faint measurements,** one a night in each of the two bands, tells false dips from SIMULATED ones. It is below in the tables. A night that is faint in both bands counts
  twice, so nine can be five nights.

## Do ordinary stars remember?

Shuffled nights take each night for independent. To test that we took the mean deviation of each night, without the nights of the star's dips, and added up the products of all
pairs of nights that are close in time. Then the same for 999 other orders of the same nights. If nights are independent, 5% of the stars are above 95% of their other orders.

| Pairs of nights up to | above 95% of the orders | above 99% | above 99.8% | The same with the nights shuffled first |
|---|---:|---:|---:|---:|
| 3.5 days apart | 13.8% | 5.9% | 3.1% | 4.6%, 1.0%, 0.2% |
| 10.5 days | 15.3% | 7.4% | 3.7% | 4.8%, 1.0%, 0.3% |
| 30.5 days | 15.1% | 6.5% | 3.2% | 4.9%, 1.0%, 0.2% |

**They do, three times as often as chance allows.** These stars are not picked at random: Rubin sent an alert for each, because it changed. We do not know
whether it is the stars or something in the measurement. It is nothing that a whole exposure shares:
[the review of this note](https://github.com/0xRowdy/the-search/pull/253#issuecomment-8237273016) took the middle deviation of the other stars in the same exposure from each
measurement, and 15.4% of the stars stay above 95%, up to 10.5 days.

**Leaving such stars out is no way.** Half of the stars have 28 nights or fewer, too few to tell. Of stars with a SIMULATED drift that makes up half of their
scatter and is forgotten after 3, 10 or 30 days, 56, 39 and 34% stay below the 95% in all three rows.

## Dips

False dips that no check explains, in one search of the 16 strips, by the number of faint measurements:

| Control | Rounds | 3 or more | 5 or more | 7 or more | 8 or more | 9 or more | 10 or more |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nights shuffled | 2,000 | 5.96 | 0.60 | 0.037 | 0.0075 | 0.0020 | 0 |
| Blocks of 10 days shuffled, with the order kept inside | 2,000 | 7.09 | 0.53 | 0.038 | 0.0140 | 0.0035 | 0 |
| Blocks of 30 days | 2,000 | 7.10 | 0.47 | 0.023 | 0 | 0 | 0 |
| SIMULATED drift, half of the scatter, forgotten after 10 days | 400 | 5.77 | 0.36 | 0.008 | 0 | 0 | 0 |
| the same, 30 days | 400 | 6.23 | 0.40 | 0.015 | 0 | 0 | 0 |
| 100 days | 400 | 5.96 | 0.41 | 0.018 | 0.0050 | 0 | 0 |
| 300 days | 400 | 5.57 | 0.49 | 0.020 | 0.0075 | 0 | 0 |
| SIMULATED drift, 90% of the scatter, 30 days | 400 | 17.7 | 2.16 | 0.295 | 0.1300 | 0.0550 | 0.0225 |
| the same, 100 days | 400 | 22.3 | 4.96 | 1.138 | 0.5775 | 0.3150 | 0.1725 |
| 300 days | 400 | 13.2 | 3.25 | 0.845 | 0.4800 | 0.2375 | 0.1275 |
| Nights shuffled, upside down | 200 | 0.89 | 0.005 | 0.005 | 0 | 0 | 0 |
| The real order, upside down | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| *The real order: what the search found* | 1 | 8 | 0 | 0 | 0 | 0 | 0 |
| *SIMULATED dips, 3 to 50 days wide, 40 or 80% deep: share of 7,646* | | 100% | 78% | 53% | 43% | 33% | 20% |

- **A weak memory hardly matters.** With shuffled nights 4 dips in 2,000 rounds have nine faint measurements, at most 0.0046 in one search. Three of the 4 come from one star, LSST
  313893021760356431, so this says little about other stars. With blocks of 10 days it is 7, at most 0.0066. These blocks keep the order of the nights but not the days between them, and so
  only a part of the memory: 9 to 12% of the stars are above 95%, not 14 to 15%. If a drift makes up half of the scatter, none comes up in 400 rounds, which allows 0.0075. (The drift is
  the CAR(1) process of [Kelly et al. 2009](https://arxiv.org/abs/0903.5315), Eq. 1, which [MacLeod et al. 2010](https://arxiv.org/abs/1004.0276) call a "damped random walk".)
- **A strong one does.** With a drift that makes up 90% of the scatter it is 22 in 400 rounds if it is forgotten after 30 days, 126 after 100 and 95 after 300. That is 0.06, 0.32 and 0.24 in
  one search, and not 0.002. Before any check it is 0.13, 0.77 and 0.56, and not 0.04.
- **The order of the nights does not rule it out.** If all stars drifted like that for 100 days, 51 to 63% of them would be above 99.8% of their orders. We see 3 to 4%. So about 5% of the stars can drift
  like that, at most 7%. Of the 458 stars with more than 40 nights 12% can, at most 16%, and nine in ten of these dips are theirs. Together that makes 0.04 dips with nine faint measurements in one
  search. If each star counts by how many such dips it makes, it is 0.05 to 0.07, at most 0.10
  ([the second review of this note](https://github.com/0xRowdy/the-search/pull/253#issuecomment-8237964133)). With 300 days it is 0.03 to 0.05, and with 30 days about 0.01. We do not say that these stars drift. A weaker memory of more stars looks the same, and makes fewer dips.
- **Upside down is no control for dips.** Bumps come up seven times less often than dips, even with the nights in no order. Single nights are too faint more often than too bright: 1,387
  against 852 by three deviations or more, and 829 against 261 by five or more. So upside down gives too few false dips, however many stars there are.
- **What lasts longer than 10 days cannot be tested like this.** To be fair to a dip a block has to be longer than the dip, and then it holds the same dip in each round. Few blocks
  also have few orders: with 30 days no round has a dip with eight faint measurements.
- **And we know that it is there.** Before any check, the real order has 4 dips with five or more faint measurements, and one of them has eight. With shuffled nights it is 1.5 and 0.10. Three of the four are
  variable stars that are listed as such, and the fourth is too bright for the camera. If a star like these is in no list, no check knows it, and no shuffled night counts it.
- **For those there is one round, the real one.** One round without such a dip still allows 3.0, and not 0.01.

## Fades

With shuffled nights a fade comes up in 0.07 searches, and one that no check explains in 0.004, at most 0.0072. That looks like less than 0.01. But the same stars with a
SIMULATED drift fade much more often. Before any check:

| | Rounds | Fades in one search |
|---|---:|---:|
| Nights shuffled | 2,000 | 0.07 |
| A drift of 10 days, half of the scatter | 400 | 0.25 |
| 30 days | 400 | 0.39 |
| 100 days | 400 | 0.62 |
| 300 days | 400 | 0.88 |
| A drift of 30 days, 90% of the scatter | 400 | 1.49 |
| 100 days | 400 | 3.16 |
| 300 days | 400 | 4.80 |

The order of the nights allows the strong drifts for about 1 star in 20 (above). Then a fade that no check explains comes up 0.03 to 0.13 times in one search, and not 0.004. Upside down 2 stars seem to fade in
the one search there is. Both are explained, and that still allows 3.0 that are not.

## Stars that vanish

Nothing can come up, however the nights are ordered. None of the 3,276 stars has two nights without light in both bands
([note 10](10-sky-channel.md#a-star-that-is-gone-for-longer)). A control that cannot fail says nothing
([issue 160](https://github.com/0xRowdy/the-search/issues/160)).

## What shuffled nights can say

They count too few false dips. So they can show that a dip is nothing special, and not that it is. For the open dips of results-5, by score:

| Star (LSST) | Score, as a power of 10 | Faint measurements | As strong with shuffled nights, in one search |
|---|---:|---:|---:|
| 170032912155541564 | 5.17 | 3 | 0.58 |
| 313875416844075106 | 5.13 | 3 | 0.66 |
| 313875416100110385 | 4.78 | 3 | 1.6 |
| 313888627065094216 | 4.77 | 3 | 1.6 |
| 313831458469838911 | 4.65 | 4 | 2.1 |
| 170028485864587376 | 4.50 | 3 | 2.6 |
| 313893021760356431 | 4.25 | 3 | 3.3 |
| 313893022817321009 | 3.30 | 3 | 5.5 |

That does not say what made any one of them. A count that is too low and still far above 0.01 could hold them back. We do not use it for that, because `Unvetted` holds them back as well.

## What it would take

- **More stars in their real order.** 300 searches of 3,276 stars are about a million light curves like these. A strength has to be chosen before they are looked at. Nine faint
  measurements is the one that this note suggests to test.
- **ZTF's stars could be those.** The ones that sent an alert, in their real order and thinned to Rubin's nights, could give a million light curves. That would count what stars do, and not
  Rubin's own faults. Nobody has tried it here.
- **Or a check for stars that vary and are in no list.** Then what lasts would be explained and would not have to be counted as noise.

## What this does not say

- The 0.0046, 0.0066 and 0.0072 above are no chances of noise. They leave out what lasts.
- A SIMULATED drift changes how bright a star is, and not what the checks know about its pictures. So which of those dips and fades a check would explain is rough. That is why
  the counts before any check are given too.
- The SIMULATED dips lie on nights with data and are the same in all bands. Their shares are of the 7,646 that the search finds and no check explains. Of all 16,380 that we put in, 16% have
  nine faint measurements. So the shares compare strengths, and are not what the search misses.

## How to get these numbers again

`the-search sky --strip N` for N from 1 to 16 keeps the brokers' answers in `data/rubin-…`. Results-5 used the alerts up to MJD 61402. Then, for each WAY,

    blood run --release chance_dips.main -- data/rubin-61402 WAY 1 200 > runs/WAY_1.txt
    python3 -I tools/check/chance_dips.py runs

`tools/check/chance_dips/main.blood` lists the ways. We used `order` and `up-order` (round 1), `shuffled`, `blocks-10` and `blocks-30` (1 to 2000), `drift-0.5-T` for T of 10, 30, 100 and
300 and `drift-0.9-T` for T of 30, 100 and 300 (1 to 400), `up-shuffled` (1 to 200), `sides` (1), `dip-D-W` for 0.4-3, 0.4-10, 0.4-50, 0.8-10 and 0.8-50 (1), `memory-order` (1), `memory-shuffled` (1 to 4), and `memory-blocks-10`, `memory-drift-0.5-T`
for T of 3, 10 and 30 and `memory-drift-0.9-T` for T of 30, 100 and 300 (1). We also ran `blocks-100` (1 to 2000), `drift-0.2-10` and `drift-0.5-3` (1 to 100) and `memory-drift-0.2-10` (1).
They change nothing. With `order` it finds the 16 dips of results-5, 8 of them open. 200 rounds take about two minutes on one core.
