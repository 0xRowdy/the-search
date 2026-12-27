# Glossary

**Channel**: one independent way of looking for life, with its own data, statistic and checks.
_Avoid_: pipeline, module.

**Detection**: something above a channel's threshold, before anyone has tried to explain it away.
_Avoid_: signal, discovery.

**Check**: a named attempt to explain a detection by something other than life. Its outcome is
`Survived`, `Explained` or `NotRun`.

**Refute**: the observation that would show a detection has an ordinary cause. Every detection names
one.

**Report**: what one channel did with one dataset: its detections, its completeness and its sources.

**Status**: what the evidence supports, computed from the checks: `Rejected`, `Noise`, `Unvetted` or
`FollowUp`. `FollowUp` is the top of the ladder. _Avoid_: confirmed, candidate for life.

**Trials**: how many independent places a search looked. It turns a local false-alarm probability
into a search-wide one.

**Known answer**: a published result from real data that a channel must reproduce.
_Avoid_: smoke test, demo.

**Injection**: a synthetic signal added to real data to see whether the channel finds it.

**Completeness**: the fraction of injections recovered, with its interval.

**Limit**: what a null result rules out, such as the weakest transmitter that would have been seen.

**Source**: the URL and SHA-256 of the exact bytes a number came from.

**Technosignature**: evidence of technology. **Biosignature**: evidence of biology.
