---
name: verify-detection
description: Independently check one detection reported by The Search. Use when a detection has status FollowUp or Unvetted, or someone asks whether a result is real.
---

# Verify a detection

The prior is overwhelming: it is mundane. Your job is to find out how.

1. Re-fetch each `Source` and compare its SHA-256. Re-run the channel and confirm the same numbers.
2. Reproduce it with a different program (turboSETI or seticore for radio, astroquery and a separate
   fit for infrared, petitRADTRANS or TauREx for spectra). If only our code sees it, suspect our code.
3. Finish every `NotRun` check by hand and record how. `false-alarms-nearby` cannot be finished from the same
   scans: it takes new ones.
4. Look up the position in SIMBAD, VizieR and the original images. Search the literature.
5. Ask how many places were searched, and whether the threshold was fixed beforehand.
6. Write down the most likely mundane explanation even if you cannot prove it.

End with: Explained by X / Not explained, needs observation Y. Never write that it is life.
