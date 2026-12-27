---
name: add-channel
description: Add a new search channel to The Search, such as a new telescope, wavelength or kind of signal. Use when asked to search a new kind of data.
---

# Add a channel

1. Read `evidence/evidence.blood`, one existing channel, and the matching file in `docs/research/`.
2. Find the known answer first: a published detection in public data, with numbers. If there is none,
   stop and say so. A channel that cannot be checked is not added.
3. Create `<name>/package.blood` with `caps: []` and add it to `workspace.blood`. The channel takes
   bytes or values and returns an `evidence.Report`.
4. Write the known-answer test, watch it fail, then write the search.
5. List every mundane explanation you can think of. Implement each as a `Check`, or have it return
   `NotRun` with the reason it cannot be tested.
6. Give every detection a `refute`: the observation that would show it has an ordinary cause.
7. Set `ln_p_local` only from a real false-alarm probability, and `trials` over the whole search. If
   you cannot compute one, use `None`. Read statuses with `Report.status`, never `Detection.status`.
8. Add a `Control`: the same search where nothing real can be found.
9. Add injection and recovery. Fill `Report.recovered` with one `Rate` per signal strength.
10. Wire it into `cli`, `the-search verify` and the README table. Print and save its report with `show` in `cli/text.blood`. Run `tools/gate.sh`.
