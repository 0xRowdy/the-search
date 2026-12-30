# 0008: A small pilot in which volunteers run searches and look at what is left

**Status: proposed**, 2026-12-30. Nothing of it is built, and nobody has been asked to take part. The numbers and their sources are in
[note 20](../research/20-volunteer-pilot.md).

People want to lend us computers. **Today we do not need them to get through the searches we have.** One desktop computer would search all 1,238 sets of radio scans that we know of in about a week.
Downloading them takes it five to seven weeks, and one Roman job takes two minutes. What we lack is a permission from Breakthrough Listen, and people who look at what a search leaves over.
Volunteers' computers would help if we did all the deeper radio searches at once that we know of: one to two and a half years for our newest computer. And nobody can search recordings of the raw voltages alone. For those we have neither a program nor, in most cases, the data.

So the pilot is not there to gain computing. It answers two questions that have to be answered before anybody builds something bigger:

1. **Can we trust a report from a stranger's computer?**
2. **Can strangers judge what is left over, and how well?**

Whoever takes part is told this first, in these words.

## What we propose

### Part 1: run a search

- **The work:** the 16 detectors of Roman's programme 1018 that we have not searched, 200 exposures each. One job is one detector: 2 GB, about a quarter of an hour at the 2 MB/s that we
  got in many small pieces, and about two minutes of processor time. With 48 exposures it needs less than 1 GB of memory; 200 are still to be measured.
- **A job is one entry in a public list.** It names the version of the program, the detector, every exposure with the version of its file, and the lists of variable stars with their SHA-256. The program does exactly that, or stops and
  says what was different. It never goes on without a file.
- **Nobody hands out jobs.** The command puts the open jobs in an order that hangs on the volunteer's GitHub login, and takes the first. So two people seldom do the same one at the same time, and there is nothing to reserve.
- **Everybody begins with the same small job, whose answer is public:** detector 1 with 48 exposures, 590 MB. It tests the computer and the instructions, and says nothing about honesty.
- **Two people do each job. They hand in a fingerprint and not the report:** the SHA-256 of login, job and report, one line in a GitHub issue. A copied fingerprint is worthless under another login.
- **When both are in, we run the job ourselves** and see whether our report gives both fingerprints. Then we publish it, with the two logins if they like.

**Who searches first?** The volunteers do. We do not run the jobs beforehand. A pilot with all answers known would add no search of its own. This way each of the 16 searches is new when it is done, and still every single answer is
checked, because 16 jobs are only 32 GB and an afternoon for us. That also settles that two accounts can be one person.

**When that gets too much to repeat,** we mix: one job in ten is one that we have run already, chosen by chance. We say that there are such jobs and how many, and publish a sealed list of them beforehand (a SHA-256 with a secret
word), so that nobody has to believe us afterwards. Nobody can tell them from the others. Somebody who makes up every report has then a chance of 4% to get through 30 jobs.

### Part 2: look at what is left

- **The work:** first the 330 open dips of the two detectors that are searched. We have only glanced at 50 of them. Then 20 dips from each new detector, picked by chance. That is 650 pictures and about 20 hours for all volunteers together.
  All dips of all detectors would be 90 hours. So about 2,300 stay unseen, and the results have to say so.
- **Each picture shows** the star's light curve around the dip, with error bars, and in grey the same curve mirrored about the middle of the dip. That is the yardstick: "the same on both sides" means that the grey curve lies within the error bars.
- **One question, always the same:** what does it look like?
  - **A.** A smooth V or U, the same on both sides. So looks a pair of stars that eclipse each other.
  - **B.** The star gets brighter and fainter all the time. So looks a pulsating star, or a close pair.
  - **C.** Only a part of the dip is there, because the run begins or ends.
  - **D.** The points jump or scatter. That is probably a flaw in the data.
  - **E.** None of these.
- **About one picture in six has a known answer:** eclipses of pairs that OGLE lists, and SIMULATED dips of odd shapes. The page says so and says how many. After the answer it says whether the picture was one of them, and if it was made up.
- **Three people look at each picture**, and two more if they do not agree. If two say E, the owner looks at it.
- **Votes change nothing in a report.** They are no check, and no dip gets another status through them. The result is a table: how many dips look like what, how often the known answers were right, how often people agreed.
- **Where:** a public but unlisted project on Zooniverse. It is free, needs no review as long as it is not listed, and has the votes, the pictures with known answers and the feedback that we would have to build. It works in a browser.

### Limits that hold in any case

| | Limit | Why |
|---|---|---|
| New detectors opened | 4 a week, so 8 runs and 16 GB | one person can follow it |
| Pictures waiting | no new detector while more than 200 pictures wait for votes, or 20 with "E" wait for the owner | searches must not run ahead of the judging |
| One volunteer | one job at a time and one connection | the archive belongs to somebody else |
| People | 30 at most | the same |
| Time for the owner | 2 hours a week | if it takes more, the design is wrong |

### What a volunteer risks and gives away

- **It is a program from the internet that runs under your own account.** Our releases have SHA256SUMS and a signed statement by GitHub from which source and by which workflow they were built. `gh attestation verify` checks it. That shows that it is our program. It does not show that our program
  is free of mistakes. On a Mac the system warns, because it is not notarised.
- **It loads public files with `curl`** and writes only into its own folder. The instructions use `nice` and `BLOOD_THREADS=2`, and say how to set a limit for memory on Linux.
- **To stop:** Ctrl-C, and delete the folder. Nothing stays, and nothing starts by itself again.
- **Public for ever:** the login, the time and the fingerprint. The report holds no path, no name of the computer and no address. The archive sees the volunteer's IP address, as with any download.
- **We give no points and keep no ranking.** They bring people, and Folding@home found that a few of them then cheat.

### What we read, and how

- From an issue the script takes its author, as GitHub gives it, and one line of a fixed form. It ignores all else. It runs on our own computer, started by hand.
- **No workflow in the pilot.** If there is ever one: it may read issues and nothing more, has no secret, never puts text from an issue into a command, and runs nothing that a volunteer sent.
- We never open a file from a volunteer, except if two fingerprints differ and we have to find out why. Then it is data, with a limit of 20 MB.

## When it is a success, and when we stop

Fixed now, so that we cannot change them afterwards. The pilot lasts six weeks at most.

| Success, if all of these hold | |
|---|---|
| At least 10 people hand in a job that counts | else nobody wants this |
| All 16 detectors were run by two people | |
| At least 31 of the 32 fingerprints fit our own report, and we know why the last one did not | at Einstein@Home a little less than 1% fail a first check |
| Not once do two strangers agree with each other and not with us | |
| All 650 pictures have their votes, and at least 85% of the known answers are right | Space Warps had about 90%, Planet Hunters 85% for large planets |
| Three in four pictures need no more than three people | else the question is not clear enough |

| We stop | |
|---|---|
| at once | if an archive asks us to, if somebody's computer is harmed, or if a flaw in the program puts volunteers at risk |
| until it is understood | if a report differs and we do not know why after a week, or if more than one question in twenty to the archive is refused |
| for good | if fewer than 5 people have taken part after three weeks |

Either way we publish the numbers, also those that look bad for us. If no report was wrong, that still allows 9% of wrong ones (95%). It takes 300 reports to say 1%.

## What comes after

- **More jobs of this kind:** everything twice for a person's first five jobs, then one in ten by chance. After 300 reports without a wrong one, one in twenty.
- **Radio waits for a yes from Breakthrough Listen.** They state no licence. Then: jobs come in batches, so that all volunteers together stay below what the archive names, and below 10 MB/s if it names nothing. That is a quarter of what one of our computers got alone.
  It also means that **volunteers would not be faster than we are**, unless the archive wants to send more. And each set leaves about 2,000 tones that only three scans added up show. So first the program must explain more of them.
- **Where volunteers' processors would count:** first a radio search with everything in it that is on our list (wider drifts, more places in which completeness is measured, pulses, more bands and Parkes). That is 30 to 60 core-years: one to
  two and a half years for our newest computer, a few months for ten people. It takes a yes from the archive and a program that explains more by itself. Then raw voltages, about 40 core-years for one set of six scans: that takes a program,
  a known answer and data that we may use.
- **BOINC** makes sense from then on, not before. BOINC Central takes jobs from academic research institutions, so we would need a partner or a server of our own.

## What we did not choose

| | Why not |
|---|---|
| **Radio first** | no permission, 94 GB for each set, and leftovers that we cannot judge. In pieces it takes about 8 times the processor time, and some checks have to be made again |
| **All answers known beforehand** | the volunteers would search nothing that is new |
| **Two equal reports are proof enough** | one person can have two accounts |
| **Reports as pull requests or files** | whoever comes second can copy. 6 MB each stay in the history, and we would have to read files from strangers |
| **Running searches in GitHub Actions** | GitHub's terms forbid work that has nothing to do with the software itself |
| **Everything twice, always** | halves the gain and doubles what the archive has to send |
| **Pictures on GitHub** | we would have to build what Zooniverse has |
| **Rubin** | alerts change every night, so nobody can repeat a job on another day |
| **Air and heat** | 14 MB and half an hour, or 185 MB: done by ourselves in one evening |
| **No pilot, only contests and eyes** | a serious alternative. It drops part 1, which gains us nothing today except to learn whether strangers' reports can be trusted. If the owner's time is short, do part 2 alone |

## What only the owner can decide

| | Our suggestion |
|---|---|
| 1. Do we tell people openly that we do not need their processors today? | Yes, in the first paragraph. Else they find out |
| 2. Both parts, or only the pictures? | Both, the pictures first. They help most and need the least from the program |
| 3. Ask Breakthrough Listen? A [draft](../research/19-request-to-breakthrough-listen.md) for the contest exists; it does not ask about volunteers | Yes, now, and add two questions: may volunteers fetch the scans, and how much a day is all right |
| 4. Zooniverse for the pictures? It needs an account and shows a banner that they have not reviewed the project | Yes |
| 5. SIMULATED pictures that are named as such only after the answer? Our rule says that simulated is always labelled | Yes, if the page says before that there are some and how many, and none gets into a report |
| 6. A repository of its own for the job list and the issues? | Yes, `the-search-pilot`. The issues here stay readable, and it can be closed afterwards |
| 7. Name the volunteers? | By login, and only if they tick a box |
| 8. When and where do we announce it? | After step 8 below, in one place, to at most 30 people |

## Steps

Each can be one issue, and each with code in it one small pull request. Those marked * change the program. None changes `evidence/`.

1. \* `roman`: the report also holds the light curve of each dip, as it does for the steadiest stars today.
2. A script draws the pictures from a report, with the mirrored curve, and makes SIMULATED ones.
3. We judge 50 pictures ourselves, twice, a week apart. If we do not agree with ourselves in 85%, the question is wrong.
4. The Zooniverse project, tried by three people. Then the first 330 dips.
5. \* `roman --job FILE`: exactly the exposures and file versions that the file names, or an error.
6. \* `fingerprint`: the SHA-256 of login, job and report without `made`.
7. The release workflow runs one small job on Linux and on a Mac and compares the bytes, so that a new version cannot break this unnoticed.
8. The repository of the pilot: job list, instructions, form for the issue, and the script that reads them. A dry run with 200 exposures on three computers of ours: a Mac, Linux with Intel and with AMD.
9. The 16 detectors, four a week, and 20 dips from each.
10. The numbers, in a note.

For radio, whenever there is a yes:

11. \* A job stops if a list of satellite orbits cannot be fetched. Today the search goes on and writes another report.
12. \* A search of a stretch of the band, with the ranges and their SHA-256 in the job.
13. \* The checks that need the whole band run once more over all pieces of a star.
