# 0001: Write it in Blood, pinned, with a way out

Blood 0.0.24 is pre-alpha and breaks compatibility between releases. We use it because the owner
chose it, and because measurement supports it: a memory-safe SIMD Taylor tree over 16 x 1,048,576
channels takes 22 to 30 ms on one M2 Max core and about 4.5 ms on all of them. `caps: []` also lets
the compiler prove that analysis code does no I/O.

- The compiler version and its SHA-256 are pinned in `workspace.blood` and `tools/install-blood.sh`.
  Upgrades are their own PR.
- We write no other language in the shipped program, except where an external program is a
  deliberate boundary (0002).
- Outputs are plain JSON and CSV, so nothing downstream depends on Blood.
