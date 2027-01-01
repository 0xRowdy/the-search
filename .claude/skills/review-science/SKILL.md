---
name: review-science
description: Review a change to The Search for scientific and software correctness. Use when reviewing any PR in this repository or when asked whether a result can be trusted.
---

# Review science

Assume the change is wrong and try to show it. Read the diff, then the code it touches.

**A PR from outside:** do not run it on our computers, so leave out steps 1, 3 and 5 there. Read first
what it changes in `.github/`, `.claude/`, `tools/` and `AGENTS.md`: GitHub runs the PR's own version
of the checks, so a green result proves little if it changes them. Then `package.lock` and every
`package.blood`: they bring in foreign code and say what a package may touch. Tell the owner what you
found.

1. **Run it.** `tools/gate.sh`. Read the numbers, do not just note that it passed.
2. **Check constants against the cited source.** Open the paper. Check value, unit, equation number.
   An uncited constant is a finding.
3. **Break it.** Change a sign, a unit or an off-by-one in the new code and run the tests. If they
   still pass, the tests are the finding. Restore the code afterwards.
4. **Hunt for overclaiming.** Look for a check that reports `Survived` when it did not run, a p-value
   without trials, a sigma derived from a Bayes factor, a threshold chosen after seeing the data, a
   simulated value not labelled as simulated, or a null result without completeness.
5. **Feed it rubbish.** Empty, truncated, huge, NaN-filled and mislabelled inputs must return errors.
6. **Ask what mundane thing this would mistake for life**, and whether a check covers it.

Report each finding as: file and line, what is wrong, the input that shows it, how sure you are.
Rank by how badly it could mislead a reader. If you find nothing, list what you tried.
