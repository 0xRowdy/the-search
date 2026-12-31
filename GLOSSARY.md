# Glossary

**Channel**: one independent way of looking for life, with its own data, statistic and checks.
_Avoid_: pipeline, module.

**Detection**: something above a channel's threshold, before anyone has tried to explain it away.
_Avoid_: signal, discovery.

**Check**: a named attempt to explain a detection by something other than life. Its outcome is
`Survived`, `Explained` or `NotRun`.

**Ordinary case**: something that is not life and that a check cannot tell from a detection, such as a galaxy behind a star. The question
is then how many as strong as the detection are to be expected (docs/research/18).

**Refute**: the observation that would show a detection has an ordinary cause. Every detection names
one.

**Report**: what one channel did with one dataset: its detections, its controls, its completeness and
its sources.

**Status**: what the evidence supports, computed from the checks: `Rejected`, `Noise`, `Unvetted` or
`FollowUp`. `FollowUp` is the top of the ladder. _Avoid_: confirmed, candidate for life.

**Target**: one thing in the sky to look at, such as a star or a planet. Six scans of one star are one
target. A high place in `the-search targets` says that a target can be studied well, never that anything
was found there. _Avoid_: candidate, habitable planet.

**Trials**: how many independent places a search looked, over all its targets. It turns a local
false-alarm probability into a search-wide one, so it is never smaller than the number of targets.

**Control**: the same search done where nothing real can be found, such as looking for what appears only
when the telescope points *away* from the star. Whatever passes is a false alarm. Where nobody can tell whether something passes, the
report counts it apart.

**Cadence**: radio scans, some that point at the target and some away from it. A signal from the target is there
each time the telescope points at it (**ON**) and never when it does not (**OFF**).

**Band**: the stretch of frequencies that one file holds. A scan may be recorded in several bands at once.

**Track**: a radio signal followed from one ON scan to the next. A track is not a detection until its checks
have been written down.

**Added tone**: a tone that is loud enough only when the three scans of the target are added up along its path. In one scan it may be too faint to be seen, so it is not
a **track** (docs/adr/0007). _Avoid_: stacked, co-added.

**Path**: where a tone would be in each spectrum of all scans, if it had a certain start, drift and **bend**.

**Bend**: how much a drift changes while we look. The turning Earth bends every tone from the sky, and so does the motion of the planet that it comes from.

**Layer**: the scans with 2, 4 or more channels averaged to one, up to 128. Wide and steep lines are looked for in them.

**Copy**: a tone at another frequency that moves as a track does. One that is also there in the OFF scans
explains the track as interference. The papers on blc1 call it a lookalike.

**Other drift**: a control for copies. The track is made to move less or more than the tone does. If the band follows such a
track as well, a copy says nothing.

**Burst**: what a transmitter sends in one go, a few thousandths of a second long and many channels wide. A straight line
through several of them can look like a **track**.

**Level**: the mean power of the noise, from which everything else is counted. It is the **response** at a place times the
**gain** of a spectrum. Where **bursts** fill the band, the quietest channels of a spectrum hold bursts too. So the spectra of
all scans are compared, and if too few of them agree, the level cannot be told.

**Gain**: how much a receiver amplifies everything. It drifts within minutes, and by the same all over a band. We measure it in
each spectrum where hardly anybody sends.

**Response**: how much a receiver makes of the noise at one place in the band. It is the same in all scans.

**Coarse channel**: one of the pieces, 187.5 / 64 MHz wide, that Green Bank's recorder first cuts the band into. A file for tones holds about a million fine channels
of each. _Avoid_: band, window.

**Echo**: what lies just beyond a **border**, the edge between two coarse channels, heard once more exactly one coarse channel away, because the recorder's filter is not sharp there. What
it is an echo of is its **source** (docs/adr/0005). Not a **copy**, which has to move as the tone does and may be anywhere.

**Wrong time**: a control for satellites. They are moved to where they were some minutes before or after a scan. What fits as
well then says nothing.

**Turned code**: a control for GPS satellites. Each line of a satellite's code gets the strength of the line some places
further. If the lines in a scan fit that as well, they do not show that the satellite is there.

**S/N**: how far a signal stands above the noise, in standard deviations of that noise. Tools measure the
noise differently, so S/N values from two tools are not comparable (docs/adr/0004).

**Log score**: how far a star's dips stand out from its usual flicker, from Tzanidakis et al. 2025 (arXiv:2508.03964, Eq. 2). It grows with
how deep and how long they are and with how many nights show them. It is not the chance that they are real.

**Failed exposure**: one in which the telescope lost a star's light, such as at the edge of a chip. The sky search takes a measurement for
one if over half of the light is gone and minutes away it is not. A short eclipse can look the same, so not every measurement that is left
out has failed.

**Known answer**: a published result from real data that a channel must reproduce.
_Avoid_: smoke test, demo.

**Judged picture**: the light curve of a real, open dip for which at least four of five people chose the same shape. It says what the light does, not what the star is.
So it is no **known answer** and no **check**, and it changes no **status** (docs/adr/0008).

**Test picture**: a picture that people judge among the others and whose answer we know, because a catalogue has it or because it is SIMULATED.

**Injection**: a synthetic signal added to real data to see whether the channel finds it.

**Completeness**: the fraction of injections recovered, with its interval.

**Ceiling**: how far up the ladder the injections of one search got. Those that were found go through the checks as a real detection
would. The ceiling is how many of them passed every check, and which checks held back the others. If none passed and nothing else is
at the top, the checks may be the reason. It says nothing about places without an injection. In radio some tones are hidden on purpose
where nobody may send, because only there a tone can pass every check. They are a kind of their own, with the share of all that were
hidden, and never count in the completeness. The ceiling stands beside a report, not in it.

**Perfect signal**: the best injection a channel can be given: loud, seen every time, with nothing ordinary about it. A test in each channel
names the checks that hold it back today.

**Scene**: six SIMULATED scans of one stretch of frequencies, made from a secret to test a search. It holds **hidden signals** and **decoys**.

**Hidden signal**: an injection whose place only the scorer knows. It is there in the ON scans and never in the OFF scans.

**Decoy**: an injection of the same strengths and shapes that is there in an OFF scan too. A search that lists it raises a false alarm.

**Limit**: what a null result rules out, such as the weakest transmitter that would have been seen.

**EIRP**: the power of a transmitter that sends equally in all directions and is as loud here as the one in question. One that aims
at us needs less. It is what limits from radio searches are given in.

**Light curve**: the brightness of one star or other point of light over time, one point for each exposure
that saw it.

**Run**: exposures of one field that follow each other without a wait of more than six hours. The search of Roman's light
curves compares a star with itself only within a run, and leaves out a run with too few measurements for a dip to stand out from
chance.

**Missing point**: an exposure in which a light curve has no measurement. The star was _seen, not measured_ (its row has
no usable fit), or something was _measured off its place_, which is nearly always the star itself, or it was _not
covered_, or it was _not listed_, or the exposure cannot tell (_not known_). Not listed also says whether the star's pixel was
given to a _neighbour's_ row or to none. None of these says that the star is gone. _Avoid_: vanished.

**Neighbour**: a source whose light curve has a point in some exposure in which the star has one too. A row that is never
seen beside the star can be the star itself, measured off its place.

**Segmentation map**: the file that says which row of a catalogue each pixel of an exposure belongs to, if any.

**Habitable zone**: the range of starlight in which a rocky planet with the right air could have liquid water
on its surface. The _narrow_ limits come from climate models, the _wide_ ones from what Venus and Mars were once
like.

**Source**: the URL and SHA-256 of the exact bytes a number came from.

**Reduction**: one team's way of turning a telescope's raw data into a spectrum. Two reductions of the same
transits share their noise. A second transit does not.

**Technosignature**: evidence of technology. **Biosignature**: evidence of biology.

**ln B**: the natural log of a Bayes factor: how many times better one model explains the data than another, averaged
over everything each allows. If both were equally likely before, the worse one keeps a chance of 1 in 1 + B. It is not a
chance of life, and it is never turned into sigma.

**Look**: one version of each of a planet's transits, fitted together. Every version of every transit is in some look.
Several looks are several answers to one question, not several chances. So the mean of their Bayes factors decides
whether a gas counts as found, and more looks are not more trials.
