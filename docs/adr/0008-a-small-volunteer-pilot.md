# 0008: Volunteers look at pictures first, and run searches later

**Status: accepted.** The owner said on 2026-12-30: go with your recommendation. The first table says what that was. Everything else here is our plan, not the owner's words.
Nobody has been asked yet. Reasons, numbers and sources are in [note 20](../research/20-volunteer-pilot.md).

People want to lend us computers. **Today's search needs a permission, a line to the archive, and eyes. A deeper search needs computers as well.**

- **Today's search:** one desktop computer would search the 2,342 sets of radio scans in 13 days, but download them for 66 to 92.
- **Most of the work comes after a search.** A Roman job takes two minutes and leaves about 165 dips to look at.
- **A deeper search:** Today we measure in 8 places of the band what the search misses. In every place, searching takes as long as downloading. From there on lent computers help. All that is on our list
  would take one computer two to four years.

So the first pilot is about eyes.

## What the owner agreed to

| | Why we recommended it |
|---|---|
| The test with pictures | It helps most and needs the least from the program |
| It is on Zooniverse | Free. It needs an account, shows a banner that they have not reviewed us, and the pictures are public |
| The answers are published, without names | Nobody can test a check on a picture. So we publish the light curves of the judged pictures with them |
| People are asked one by one, and nothing is announced | The first round tests us |

**Our plan for the rest:** we ask 6 to 10 people. The numbers come before any announcement. Searches at home are a second step. A letter to Breakthrough Listen asks about results and credit, made-up signals in
real scans, and downloads by volunteers. The owner sends it. Only radio waits for the answer.

**To decide later:** a repository for jobs, naming volunteers, how much a day radio may load, BOINC.

## The first pilot: 120 pictures

**What it is for.** The program finds dips but cannot say what they look like. Whoever writes a check for that needs real, faint dips to test it on, and hardly any catalogue has them.
**So the judged pictures, 75 at most, become the last test for new checks, and anybody can write a check.**

**A picture** shows the light of one star over 21 hours, with error bars, and beside it the lowest part with its mirror image in grey. Under it stands: "Some pictures here are SIMULATED. This may be one."

**What we tell people first:** each dip most likely has an ordinary reason, A, B and C all occur, and the pilot tests us and the question, not them.

**One question: what does the light do?**

| | 15 test pictures for each |
|---|---|
| **A.** One dip with one bottom, the same on both sides | 8 real eclipses that OGLE lists, and 7 SIMULATED dips |
| **B.** It goes up and down all the time | SIMULATED: the light of real pulsating stars, made as weak and faint as the open dips |
| **C.** One dip of another shape: lopsided, or with two bottoms | SIMULATED dips |
| I cannot tell | |

- **45 test pictures, whose answer we know, and 75 open dips**, picked by chance from the 184 in the 21-hour run that are seen whole and are the only dip there. [What "whole" means](../research/20-volunteer-pilot.md#what-people-are-not-asked) holds for the real eclipses and the SIMULATED dips as well.
- **All SIMULATED dips have one recipe:** in the light of an ordinary star, as deep, long and faint as an open dip, and as noisy as its star. So only the shape tells A from C.
- **The choice is made by one seed. It stays private until the round is over**, as does the list of what each picture is. Before that we publish only the SHA-256 of both.
- **Not asked:** whether only a part of the dip is there. The program says that by itself, for 71 of the 330 open dips. And whether the points jump: no such star got into its list.
- **Six more pictures explain the choices**, and each says whether it is Real or SIMULATED. Nobody hears whether they were right until the round is over, and the names of the pictures give nothing away.
- **We do not publish the light curves of step 1 before the round is over.** Whoever has them can find out which pictures are SIMULATED. If a release of results comes first, it waits or leaves them out. But anybody can make them with our program, from public data. And the list of dips in results-5, public already, is enough to tell most real dips from the SIMULATED ones. We cannot prevent that, so it is a matter of trust, and we ask people not to.
- **Five people see each picture. It is settled if at least four choose the same of A, B and C.**
- **Our C's are clear ones.** So passing does not say that people see a weakly lopsided dip. It may be settled as A. [How lopsided ours are, and what it would take to measure this](../research/20-volunteer-pilot.md#what-the-first-judges-told-us).

**What happens to the votes**

1. We publish what was shown against what was said, choice by choice.
2. A settled open dip is a judged picture. Half are published for whoever writes a check, half are kept back to test it.
3. We look at each open dip that is settled as C or not settled.
4. **No vote changes a report or the status of a dip.** Only a check can, once it has passed its tests.

## When it has worked, and when we stop

Five votes for each picture take 600 looks if five people do everything. With more people it is about 710, because pictures come by chance and most get a sixth vote. That is six hours for all together: an hour each for six people, or ten people like those of Planet Hunters, with 68 pictures on average.

| It has worked if, four weeks after the start, | Why this number |
|---|---|
| every picture has five votes | |
| **for each of A, B and C** at least 10 of the 15 test pictures are settled, and rightly | People who are right 85 times in 100 pass in 9 of 10 cases, those who are right 75 times in 1 of 8. Always saying A gets nothing in B and C |
| at least 45 of the 75 open dips are settled | Else the question does not fit real dips |
| the owner needed at most two hours a week | |

**We stop** if fewer than half of the votes are in after two weeks. We publish the numbers in any case. If one choice fails, we change it and show new pictures. If all works, the other 109 dips follow.

## The second step: searches at home

**It tests** whether reports come out the same on computers that we have never seen, and whether our instructions are good. Not honesty.

**It starts when** the pictures have worked, the program can do a job, and at least ten people want it. Until then a spare computer can run `the-search verify`.

- **The work:** 16 detectors of Roman's programme 1018, 2 GB each, that we have not searched. Two people search each one, then we repeat it.
- **Each of the 32 jobs is an issue. The first comment reserves it.** After three days without a result it is free again. Nobody gets the same detector twice.
- **People hand in a fingerprint, one line of text, and no file.** [The note](../research/20-volunteer-pilot.md#the-fingerprint-byte-by-byte) says which bytes go into it.
- **A job file holds only names of exposures, versions and checksums.** The program refuses anything else, and stops if something is missing or different. Today it goes on without some lists.
- **No workflow, no secrets, no points.**

**After that** come deeper radio searches, if Breakthrough Listen says yes. There lent computers count.

## What we did not choose

| | Why not |
|---|---|
| Radio first | No permission, 97 GB for each set, and about 2,000 faint tones in it that nobody can judge yet |
| Searches at home first | Our own computers do these in an afternoon |
| Votes as a check | They say what a dip looks like, not what it is |

## Steps for the first pilot

Only the first two change the program, and what they add is in [note 14](../research/14-roman-dips.md#light-curves-in-the-report).

1. `roman`: the report also holds the light curves of all dips, of the pulsating stars that OGLE lists, and of some ordinary stars.
2. `roman`: a dip that the beginning or end of the observations cuts off is marked.
3. A script draws the pictures and makes the SIMULATED ones.
4. Two of us judge the 45 test pictures. If we are not right in 10 of 15 for each choice, the question is wrong.
5. The Zooniverse project, tried by two people who do not know the program. Then the pilot. [How to build it](../../tools/pilot/zooniverse/steps.md).
6. [A script](../../tools/pilot/count.py) counts the votes. The numbers, the published half of the judged pictures, and an issue that asks for checks.
