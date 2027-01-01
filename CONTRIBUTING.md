# Contributing

Read [AGENTS.md](AGENTS.md). It is short and applies to people as well as agents.

1. Open an issue for anything larger than a small fix.
2. Branch, change one thing, run `tools/gate.sh`, open a PR.
3. The PR says what changed, why, and what you verified.
4. For a PR from a fork, a maintainer reads the change before the checks run on GitHub. It is merged
   when the checks are green and a maintainer has approved it.

A new channel needs four things: a known answer from published data, its checks, an injection test
with a completeness number, and a paragraph on what a null result means.
