# 0006: A check that only a new observation can settle

**Status: proposed**, 2026-12-28. Nothing of this is built. The counts behind it are in [note 18](../research/18-tests-that-no-signal-can-pass.md).

`FollowUp` means "a person should look". A detection gets it if every check ran and none explained it. But some checks cannot pass on any data
that exist. WISE cannot tell a star from a galaxy behind it, and one colour over a day cannot rule out a second star. They say `NotRun`, which is true. So in
four of five channels no signal can reach `FollowUp`, and in radio only one on 2.7% of the frequencies could. Our zeros then say
more about our checks than about the sky.

What must not change: nothing is overclaimed, and a check that did not run is never reported as survived.

## What we propose

**A fourth outcome, which has to give a number.** The words in the code are open to change:

```text
Outcome
  Survived
  Explained
  NotRun   { why }
  NeedsNew { observation, ordinary }     # new: no existing data can tell, and this observation would

ordinary, one of
  AtMost      { count, source }          # so many ordinary cases as strong as this one, in the whole search
  BeyondKnown { strongest, source }      # stronger than every known ordinary case, by three errors or more
```

**A detection is `FollowUp` only if all of these hold:**

1. no check is `Explained`, and none is `NotRun`;
2. noise does this less than once in 100 searches, as today;
3. the counts of all its `NeedsNew` checks together are below **one** ordinary case per search.

Otherwise it is `Unvetted`, as today. There is no new status.

**Rules for the count:**

- It is for the whole search, not for the place where the detection lies.
- It is an upper limit at 95%, not the best guess. None seen in one control still allows 3.0, so it takes at least three controls with none to get below one.
- It comes from a control of ours or from a paper, and names it.
- It counts cases at least as strong as this one. How strength is measured is written down before the search.
- Without a number the check stays `NotRun`. "We do not know how often" is no reason to pass.

**What is left open is always printed.** For example: "A person should look. No data we know of can tell this from a galaxy behind the star. In a search like
this at most 0.03 galaxies as bright are expected. A picture sharper than 0.5″ at 12 µm would tell." `NeedsNew` is never counted or worded as survived.

**A chance of noise may also be a count.** Heat, Rubin and the gas search give no `ln_p_local`, and that alone keeps them at `Unvetted`. They may give the
expected number of false alarms as strong as this one from a control, with the same rules. It has to be below 0.01 per search. For Bayes factors we propose the bound of
1 in B, but only where made-up spectra with the planet's own noise bear it out. This is a second decision, and can be taken apart from the first.

**Every report gives its ceiling.** Next to "found", completeness says how many of the signals we put in passed every check, and which checks held back the others. If it
is none, the report says "no signal could have reached the top in this search" beside its zero.

**Every channel gets a test with a perfect signal.** It asserts that the signal reaches the top, or else exactly which checks hold it back. Note 18 lists the signals.

## What this does to today's results

Nothing moves. Of the 378 open detections of results-3, so many would become `FollowUp`:

| Design | Radio, 21 | Heat, 15 | Air, 1 | Rubin, 11 | Roman, 330 | To `FollowUp` |
|---|---:|---:|---:|---:|---:|---:|
| **A.** `NeedsNew` without a number, never holds back | 0 | 0 | 0 | 0 | 221 | 221 |
| A, and a missing chance of noise does not hold back either | 0 | 5 | 0 | 0 | 221 | 226 |
| **B.** A status of its own between `Unvetted` and `FollowUp` | 0 | 0 or 5 | 0 | 0 | 221 | 0; the new status gets 221 or 226 |
| **C.** `NeedsNew` with a number (this proposal) | 0 | 0 | 0 | 0 | 0 | 0 |

C holds the 5 stars back because at least 35 galaxies as bright, of any colour, are expected behind stars in that search. It holds the 221 dips back because 74 other dips in the same data
are at known pairs of stars. It is not zero by construction: behind a perfect heat star of W4 2.5 we expect 0.03 galaxies.

**Who could reach the top after this:**

| Channel | After the types alone | What else it takes |
|---|---|---|
| Radio | as today | how often ordinary tones get as far in quiet bands, from the 2,089 searches of other stars by Price et al. 2020. The same number could answer `known-transmitters`, `lookalikes` and `false-alarms-nearby` |
| Heat | no | galaxies counted by brightness, the limit for dust, and a count for noise. We think all three can be had from what is public today |
| Air | no | spots with real lines, air of nitrogen in the model, a rule for CO |
| Rubin | no | a count for noise, one for eclipsing pairs, and a year of data |
| Roman | no | more than 28 hours of data |

## Why not the others

- **A.** It would ask a person to look at 221 dips that look like eclipses ([note 14](../research/14-roman-dips.md)). A list that long hides the one that matters.
- **B.** It says honestly that only a new observation can tell. But the top stays out of reach, which is the fault we set out to mend. And 221 dips would fill the new
  status.
- **Leave the checks out.** Then nobody reads that a galaxy could be behind the star. That breaks rule 2 of this project.
- **Only print the ceiling.** It is honest, cheap, and worth doing first. It mends nothing by itself.

## What we are unsure about

1. **Is one ordinary case per search the right limit?** It means that about one false lead per search is worth a person's time. Noise is held to 0.01. With 0.01 here the perfect heat star of
   note 18 would fail, and one of W4 1.6 would pass. No limit from 0.04 to 15 changes anything in the table or for that star. This is the owner's to decide.
2. **`BeyondKnown` is the weakest part.** That nobody has seen such dust does not mean there is none. We think it is good enough for "a person should look", because a star
   dustier than any known deserves a look for its own sake. Without it, no heat star can reach the top before somebody takes a spectrum.
3. **Per search or per release?** results-3 has 25 reports. Each could bring almost one false lead.
4. **The counts are rough.** The one for galaxies takes all colours, so it is too high. That errs on the safe side. The bright end is our extension of a table.
5. **Is a count from a control fair to Rubin's slow fades?** Shuffling nights destroys the slow drift of ordinary stars. We have no answer.

## If it is accepted

- **In this order**, one pull request each: the ceiling and the tests; the types in `evidence/`; heat; radio; air; Rubin and Roman.
- **Tests that demand today's ceiling have to change:** two in `heat/checks_tests.blood`, one in `roman/dips_tests.blood`, one in `air/gas_checks_tests.blood`.
- **`published follow-up` is no ordinary cause.** It keeps its power to explain a star that others have solved. Where nothing is known it becomes a line of advice, not an open check.
- **Detector offset, in the gas search,** can say `Survived`: every fit already lets each detector shift.
- **Old reports should stay readable,** because they hold no `NeedsNew`. We have not tried it.
- **The glossary and rule 2 in `CLAUDE.md`** get the new outcome.
