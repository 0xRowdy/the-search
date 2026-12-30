# 0008: Volunteers look at pictures first, and run searches later

**Status: proposed**, 2026-12-30. Nothing of it is built, and nobody has been asked. Reasons, numbers and sources are in
[note 20](../research/20-volunteer-pilot.md).

People want to lend us computers. **Today's search needs a permission, a line to the archive, and eyes. A deeper search needs computers as well.**

- **Today's search:** one desktop computer would search the 2,342 sets of radio scans in 13 days, but download them for 66 to 92.
- **What it leaves over is the larger part.** A Roman job takes two minutes and leaves about 165 dips to look at.
- **A deeper search:** if we measure in every place of the band what the search misses, and not in 8, one computer searches as long as it downloads. From there on lent computers help. All that is on our list
  would take one computer two to four years.

So the first pilot is about eyes, and we tell people so.

## What the owner decides now

| | Our suggestion |
|---|---|
| 1. Pictures first and alone, and searches at home as a second step? | Yes. It helps most and needs the least from the program |
| 2. Zooniverse for the pictures? Free, and all is there. It needs an account, shows a banner that they have not reviewed us, and the pictures are public | Yes |
| 3. May the judged pictures be published, without names, as known answers for new checks? | Yes. That is what the judging is for |
| 4. Whom do we ask? | 6 to 10 people, one by one. No announcement before the numbers are in |
| 5. The letter to Breakthrough Listen, which the owner has | Send it. The pictures do not wait for it. Radio does |

**To decide later:** a repository for jobs, naming volunteers, how much a day radio may load, BOINC.

## The first pilot: 120 pictures

**What it is for.** The program finds dips but cannot say what they look like. To teach it that, one needs dips with a known answer. Catalogues have them for bright stars, but hardly for faint ones, where most of our open dips are.
**So the judged pictures become the test for new checks, and anybody can write one.** A check that works saves more evenings than it cost.

**A picture** shows the light of one star over 21 hours, with error bars, and beside it the dip with its mirror image in grey. Under each stands: "Some pictures here are SIMULATED. This may be one."

**One question: what does the light do?**

| | Known answers, 15 for each |
|---|---|
| **A.** One dip, the same on both sides: the mirror image lies within the error bars | real eclipses of faint pairs of stars that OGLE lists |
| **B.** It goes up and down all the time | real pulsating stars that OGLE lists. Eight are made fainter, so they are SIMULATED |
| **C.** The points jump | SIMULATED: a real dip with its points in random order |
| **D.** One dip, but another shape | SIMULATED: a lopsided or double dip in the light of a real, quiet star |
| I cannot tell | |

- **60 pictures have a known answer, and 60 are open dips**, picked by chance from the 256 that lie whole within the long run.
- **"Only a part of the dip is there" is not asked.** The program can say that by itself, for 68 of the 330 open dips.
- **It can perhaps tell B and C too**, by one number. People judge both once, so that we can test this on faint stars.
- **Eight more pictures explain the choices.** Nobody hears whether they were right until the round is over.
- **Five people see each picture. It is settled if at least four say the same.**

**What happens to the votes**

1. We publish what was shown against what was said, choice by choice.
2. Settled pictures become known answers. Half are published for whoever writes a check, half are kept back to test it.
3. We look at each open dip that is settled as D or not settled.
4. **No vote changes a report or the status of a dip.** Only a check can, once it has passed its tests.

## When it has worked, and when we stop

600 looks take about five hours for all together: five people who do everything in an hour each, or nine like those of Planet Hunters, who looked at 68 pictures on average.

| It has worked if, four weeks after the start, | Why this number |
|---|---|
| every picture has five votes | |
| **for each of A, B, C and D** at least 10 of the 15 known pictures are settled, and rightly | People who are right 85 times in 100 pass in 9 of 10 cases, those who are right 75 times in 1 of 15. Always saying A gets nothing in B, C and D |
| at least 36 of the 60 open dips are settled | Else the question does not fit real dips |
| the owner needed at most two hours a week | |

**We stop** if fewer than half of the votes are in after two weeks. We publish the numbers in any case. If one choice fails, we change it and show new pictures. If all works, the other open dips follow,
except those that the program can sort by then.

## The second step: searches at home

**It tests** whether reports come out the same on computers that we have never seen, and whether our instructions are good. It does not test honesty.

**It starts when** the pictures have worked, the program can do a job, and at least ten people want it. Until then a spare computer can run `the-search verify`.

- **The work:** the 16 detectors of Roman's programme 1018 that we have not searched, 2 GB each. Two people search each one, then we repeat it.
- **Each of the 32 runs is an issue. The first comment reserves it.** After three days without a result it is free again. Nobody takes both runs of one detector.
- **People hand in a fingerprint, one line of text, and no file.** [The note](../research/20-volunteer-pilot.md#the-fingerprint-byte-by-byte) says which bytes go into it.
- **A job file holds only names of exposures, versions and checksums.** The program refuses anything else in it, and stops if something is missing or different. Today it goes on without some lists.
- **No workflow, no secrets, no points.** A script on our own computer reads the issues.

**After that** come deeper radio searches, if Breakthrough Listen says yes. There lent computers count.

## What we did not choose

| | Why not |
|---|---|
| Radio first | No permission, 97 GB for each set, and about 2,000 faint tones in each that nobody can judge yet |
| Searches at home first | Our own computers do these in an afternoon |
| Votes as a check | They say what a dip looks like, not what it is |

## Steps for the first pilot

Only the first two change the program.

1. `roman`: the report also holds the light curve of each dip, and of some quiet stars as faint as these.
2. `roman`: a dip that touches the beginning or end of a run is marked as cut off.
3. A script draws the pictures and makes the SIMULATED ones.
4. Two of us judge the 60 known pictures. If we are not right in 10 of 15 for each choice, the question is wrong.
5. The Zooniverse project, tried by two people who do not know the program. Then the pilot.
6. The numbers, the published half of the known answers, and an issue that asks for checks.
