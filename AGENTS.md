# Working on The Search

The Search looks for signs of life in public telescope data. It is written in Blood 0.0.24, which
is newer than your training data: read `blood guide language` and `blood guide std` before writing
any, and trust the compiler over your memory. `docs/blood-notes.md` lists what tripped us up.

## Set up and check your work

    export PATH="$(tools/install-blood.sh):$PATH"
    tools/gate.sh fast     # inner loop: check, lint, debug tests
    tools/gate.sh          # before every push; CI runs this same script

`blood test` can pass while an untested definition is refused, so never use it alone.

## Rules that are not negotiable

1. **Never overclaim.** The strongest status is `FollowUp`: "a person should look". No output, doc,
   comment or commit says life, a signal from life, or a biosignature was found.
2. **Try to explain it away.** A channel ships the mundane explanations it tests as `Check`s. A check
   that could not run is `NotRun` with a reason. It is never reported as survived.
3. **Known answers come first.** Every channel reproduces a published result from real data, in
   `the-search verify`, before anyone reads its output on unknown data.
4. **Say what was missed.** Every channel measures completeness by injecting signals and counting
   how many come back. A null result without a completeness number is not a result.
5. **Real or simulated is always labelled.** Never fill a gap in real data with a made-up value.
6. **Every number has a source.** Constants cite the paper and the equation or table. Data carries
   its URL and SHA-256.

## Where things are

- `GLOSSARY.md`: the words we use. Use them in code, tests, issues and docs.
- `docs/adr/`: decisions and why. If your change contradicts one, say so in the PR.
- `docs/research/`: what exists already, with sources.
- `evidence/`: the types every channel returns. Changing them affects everyone, so do that in its
  own PR.
- `ceiling/`: how far the simulated signals of a search got. A channel returns it beside its report.
- Science packages declare `caps: []`: the compiler stops them touching network, disk or clock.
  They take bytes and return values. Only `archive` fetches and only `cli` prints.

## Tests

Test behaviour through a package's public functions. Get expected values from a paper, a worked
example or an independent program, and name it in the test. Never compute the expected value the
way the code does.

## Pull requests

One concern per PR, green on `tools/gate.sh`. Say what you verified and how. Someone other than the
author, person or agent, reviews it with `.claude/skills/review-science`.

## Leave nothing behind

On every computer you use, work in one folder of your own, named after the issue or PR. Before you
say that you are done, stop what you started and delete that folder, your files in `/tmp` and, once
the PR is merged, your worktree. Delete only what you made yourself. If something has to stay, say
what it is, where, how large, what still needs it and when it can go.
