# 20. Lending computers: what we would gain, and what a small pilot can test

People ask whether they can lend us a computer. This note collects what is needed to decide that. [ADR 0008](../adr/0008-a-small-volunteer-pilot.md) proposes
what to do. Measured on 2026-12-30 with the released version 0.4.1. It changes nothing in the program.

Each number is marked: **[m]** measured by us, **[s]** from the source beside it, **[e]** our estimate, which can be wrong by a factor of a few.

**In short:**

- **Today we have enough computers.** The archive's index lists 1,238 complete sets of six scans in L and S band. Searching all of them as we do now takes one desktop
  computer about a week **[e, from m]**. Downloading them takes that same computer five to seven weeks.
- **What is scarce is something else:** the archive's line, a permission from Breakthrough Listen that nobody has asked for, and above all people who look at what is left over.
  One Roman job takes about two minutes of processor time and leaves about 165 dips that nobody has looked at.
- **It stays that way for each deeper search we could think of, taken by itself.** All deeper radio searches at once would keep a new desktop computer busy for one to two and a half years **[e]**.
  There ten volunteers would help. The one search that nobody can do alone is in recordings of the raw voltages: tens of core-years for one star **[e]**. Most of those recordings were deleted.
- **A report is the same on every computer we tried**, byte for byte: a Mac, Linux with Intel and with AMD, 1, 2 and 4 threads, radio and Roman. So two strangers' reports can be compared by
  one line of 64 characters.
- **So a first pilot should test two things:** can we trust a report from a stranger, and can strangers judge the leftovers well? It should not promise more computing.

## Do we need more computers?

Not for the searches we have.

| | Radio, one set of six scans | Roman, one detector |
|---|---:|---:|
| Download | 77 to 94 GB **[m]** | 2.0 GB for 200 exposures **[m]** |
| Processor time | 0.7 hours on a new computer (Ryzen 7 9800X3D), 2 hours on an old one (i7-7700K) **[m]** | about 2 minutes **[e]**; 28 s for 48 exposures **[m]** |
| Memory | 2.9 to 4.3 GB **[m]** | 0.5 to 0.8 GB for 48 exposures **[m]** |
| Listed in the archive | 1,238 sets, about 120 TB **[m, at least]** | 18 detectors of one programme **[m]** |
| Done | 5 | 2 |
| All the rest, on one computer of ours | 7 days of searching, 35 to 49 days of download **[e]** | half an hour of searching, about four hours of download **[e]** |

The 1,238 sets are in the [index of Green Bank files](https://seti.berkeley.edu/opendata), as far as we could read it: 568 in L band and 670 in S band. The index gives at most
10,000 rows at a time and our last page was full, so there are more. The times are those of the release [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5): 469 and 510 s
with 5 threads, and 2,359 to 2,529 s with 3.

**Is 29 MB/s the archive's limit?** No. On the evening of 2026-12-27 one of our computers got 170 GB at 28.6 MB/s with four connections, and another one 185 GB at 40.0 MB/s, also with
four **[m]**. A single connection gave 3 to 13 MB/s **[m]**. We do not know whether the archive or our own line stopped it at 40. We did not try to find out, because that would mean
loading somebody else's server to see when it gives in.

## When do computers become scarce?

"Today" is the search of 0.4.1 in all 1,238 sets: 0.3 core-years on the old computer **[e, from m]**. A "core-year" is one core of that computer for a year. Our newest computer has eight cores, each three times as fast **[m]**.

| Search | Processor time against today | Core-years for what is listed | What is scarce there |
|---|---|---:|---|
| Today's radio search | 1 | 0.3 **[e]** | download, permission, judging |
| Seven bends in place of three ([#165](https://github.com/0xRowdy/the-search/issues/165)) | 1.00 on a crowded stretch, 1.02 on a quiet one **[m]** | 0.3 **[e]** | the same |
| Drifts up to 16.4 Hz/s in place of 4.1 ([#87](https://github.com/0xRowdy/the-search/issues/87)) | 3.0 on a quiet stretch, 5.6 on a crowded one **[m]** | 0.9 to 1.6 **[e]** | the same. A tone that drifts so fast is also fainter in these files |
| Completeness measured in every place, not in 8 | 8 **[m]** on four quiet stretches | 2.3 **[e]** | the same |
| Pulses ([#166](https://github.com/0xRowdy/the-search/issues/166)) | below 2 **[e]**: it looks again at lines that are added up already | below 0.6 **[e]** | judging: 23 false alarms in a real channel and not 19 |
| C and X band, complete sets, 62 TB | 0.5 of today, by size **[e]** | 0.15 **[e]** | permission, and the program: the Earth bends a tone more there |
| Parkes, 966 sets, 77 TB ([Price et al. 2020](https://arxiv.org/abs/1906.07750)) **[s]** | 0.6, by size **[e]** | 0.2 **[e]** | permission, download |
| All of the above at once | 100 to 200 **[e]** | 30 to 60 **[e]** | **processor**, judging, permission, download |
| Files with fine time steps (`0001`), 6.7 TB | another kind of search, which we do not have | not estimated | somebody who writes it |
| **Raw voltages** | **50 times the data and about 100,000 times the time [e]** | **about 40 for one set of six scans with drifts up to 4 Hz/s, about 900 up to 100 Hz/s [e]** | **processor**, and the data: most are deleted |
| Rubin, all variable stars of ten years, about 50 million ([one paper's number](https://arxiv.org/abs/2511.22634)) **[s]** | we search 3,276 stars now | not estimated. A strip of 200 stars takes minutes, most of it waiting | permission from the services that send light curves, and judging: 8 open dips in 3,276 stars would be about 120,000 |
| Roman, survey of the galactic bulge | 54 TB, if a catalogue there is as large as those of today **[e]** | 0.1 **[e]** | judging. The survey has not begun as far as we know |

Where the last rows come from:

- **Raw voltages, the size.** The three products that Breakthrough Listen makes "take up roughly 2% the disk space of the original" ([Lebofsky et al. 2019](https://arxiv.org/abs/1906.07391)) **[s]**. That is about 5 TB
  for one set of six scans, and counting 8-bit samples of 902 MHz gives 6.3 TB **[e]**. "In most cases the raw voltage data files were deleted once those products were generated"
  ([the project's own history](https://arxiv.org/abs/2610.07482)) **[s]**.
- **Raw voltages, the time.** SETI@home searched such data. One of its jobs held 107 s of a band 9.766 kHz wide, and a computer without a graphics card needed 7,746 s of processor time in the middle case. It tried
  drifts up to 100 Hz/s ([Korpela et al. 2025](https://arxiv.org/abs/2506.14718), table 4) **[s]**. Our six scans in L band are 3.7 million such pieces **[e]**. A newer computer and a simpler search would be faster, but not by a factor of a
  thousand. That is the kind of search for which SETI@home asked for volunteers.
- **Roman's bulge survey** plans about 8,390 exposures of each field in each of six seasons ([STScI](https://roman-docs.stsci.edu/roman-community-defined-surveys/galactic-bulge-time-domain-survey)) **[s]**. We took six fields, 18 detectors, and
  10 MB and 0.6 s for each exposure and detector, as we have now **[e]**.

**So for each search by itself the answer is "download" or "judging".** Two cases are different:

- **Everything deeper in radio at once.** That is one to two and a half years for our newest computer with eight cores, and 75 days of download at 40 MB/s **[e]**. Here volunteers would shorten the wait, if the archive agrees. But most of it is
  one choice, to measure completeness in every place. In 8 places, as now, it is two to four months, not much longer than the download. And each step makes more tones that somebody has to judge.
- **Raw recordings.** For those one needs a program that we do not have and data that hardly anybody kept.

Seven bends cost next to nothing. The factor of 1.57 in [#165](https://github.com/0xRowdy/the-search/issues/165) is for the sum alone, and the sum is a small part of a search.

## What does a volunteer have that we do not?

| | Now | Later |
|---|---|---|
| Processor | not needed | for all deeper radio searches at once, and for raw voltages |
| A line to the archive | not needed for Roman. For radio more lines help only if the archive wants to send more than the 40 MB/s that one of our computers got alone. If we keep below that out of courtesy, a hundred volunteers are not faster than we are | perhaps, if Breakthrough Listen says so |
| Disk | not needed: a file can be deleted once it is searched | no |
| A second run on a computer that is not ours | **useful**: it shows that a result does not hang on our computers | rarely, see [below](#how-rarely-is-a-second-run-needed) |
| **Eyes** | **needed most.** Of 330 open Roman dips we glanced at 50, and the 16 detectors nobody searched would add about 2,600 **[e]** | more with each search |
| **Ideas for a better search** | **needed**: the contests. A check that explains more dips saves more work than any number of computers | yes |

## Which work first?

| | Radio | Roman | Heat | Air | Rubin (sky) |
|---|---|---|---|---|---|
| Download for one job | 77 to 94 GB; about 310 MB for 3 MHz | 2.0 GB | 93 to 185 MB | 14 MB | 35 MB for a strip |
| Time | 0.7 to 2 processor hours | 2 minutes | minutes | half an hour on six cores | 4 minutes, most of it waiting |
| Left to do | 1,233 sets | 16 detectors; 330 dips to look at | nothing within 300 parsecs | planets that need work by hand first ([#92](https://github.com/0xRowdy/the-search/issues/92)) | a strip each night, and a workflow does it |
| Same bytes on another day? | yes | yes, if the job names the version of each file | mostly | yes | **no**, alerts change every night |
| Open for one job | 0 to 5 tones, and about 2,000 more that only three scans added up show | about 165 dips with 200 exposures, 95 with 100 | 15 stars in all | 1 in all | 0 to 1 dips |
| Licence | **none stated, and nobody has asked** | public domain: [MAST](https://archive.stsci.edu/publishing/data-use) says "licensed under CC0" for NASA's data | Gaia: CC BY-NC | mostly CC BY | asks not to be overloaded |

**Roman comes first.** The data are free, small and lie on Amazon's servers. The files have versions, so everybody can get the same bytes. 16 of 18 detectors have not been searched by us, and we know of no results of others. (There are other public programs for Roman's stars. We did not look at what they found.) It has a weak side, which
volunteers must be told: with one filter over 28 hours no dip can be shown to be more than a pair of stars that eclipse each other ([note 14](14-roman-dips.md)). It is good work to practise on. It is unlikely to turn up anything unusual.

43 more programmes of Roman have public catalogues, 12,830 exposures with programme 1018 **[m]**. We counted them and did not look at which of them watch one field for hours. Our list of variable stars covers only the Large Magellanic Cloud.

**Which radio scans has nobody searched with a program like ours?** The stars in L and S band were searched, scan by scan, down to S/N 10 ([Price et al. 2020](https://arxiv.org/abs/1906.07750)), and the scans of 2,623 stars again in four bands with another
method ([2024](https://arxiv.org/abs/2412.05786)). We found nobody who adds the three scans of a star up. So all but our five sets are open for that.

## Is a report the same everywhere?

Yes, in every case we tried. Same day, same files, whole report with `--json`, compared by SHA-256 **[m]**:

| Search | Mac (M2 Max) | Linux (i7-7700K) | Bytes | SHA-256 begins |
|---|---|---|---:|---|
| Voyager 1, six scans | 1 and 2 threads | 1 and 4 threads, and 1 thread on an AMD Ryzen 7 9800X3D | 36,641 | `7038ce48` |
| Wolf 359, 1620 to 1623 MHz, crowded with Iridium's satellites | 1 thread | 1 and 4 threads | 435,560 | `69235bd9` |
| Wolf 359, 1575 to 1578 MHz, crowded with GPS | 1 thread | 1 and 4 threads | 599,833 | `4c5288a4` |
| Roman, programme 1018, detector 1, 48 exposures | 1 thread | 1 and 4 threads | 394,511 | `464a5416` |

The reason is that Blood brings its own sines, exponentials and logarithms, and that the program adds numbers up in an order that does not hang on the number of threads. On the Mac we did not try four threads. The AMD
processor had only the Voyager scans, and we have no other Mac. A pilot will try more.

A report differs all the same in these cases, and a job must rule them out:

- **The date and the version** (`made`). They are left out of the comparison, and the job names the version.
- **A list that could not be fetched.** The radio search uses old lists of satellite orbits from web.archive.org. If one is missing, it says so and goes on. We blocked the network on purpose: the search of the piece with Iridium's satellites found the same
  105 tones, but gave other reasons in its checks, and the report was 20% shorter. A job has to stop there.
- **Files that change.** STScI replaces catalogues when it works on them again, and the list of exposures grows. A question to Amazon can name the version of a file, without an account; we tried it. A job has to name every exposure and its version.
- **Rubin**, because of the nightly alerts.

`sources` in each report holds the SHA-256 of every piece of data. So if two reports differ, one can see whether the data did or the computer.

## Can a radio job be a piece of the band?

Yes, but it costs more time than one would think, and it moves the judging to somebody else.

- **Pieces can be fetched.** The archive answers a request for 16 ranges at once. We fetched one stretch of 3 MHz of one scan, 51 MB in 15.6 s, and got the bytes that are in the whole file **[m]**. The addresses of the ranges should be in the job: to find them
  takes 101 reads all over the file.
- **Tones are the same.** All 8 tones that the search of the whole band lists from 1620 to 1623 MHz are in the report of the piece, with the same frequency, drift and S/N **[m]**. Two pieces that overlap, of 12 and of 24 MHz, have the same 6 tones where both
  have data. At the edges tones are lost or change in the last 0.2 MHz, so a job needs one coarse channel
  more on each side ([ADR 0004](../adr/0004-radio-noise-is-local.md)).
- **Checks are not the same.** `lookalikes`, `false-alarms-nearby`, `known-transmitters` and `echo-in-the-recorder` came out differently in the piece **[m]**, because they compare with the rest of the band. They have to be made again for the whole star.
- **Pieces list more.** A report lists at most 100 tones that only three scans added up show. The piece with Iridium's satellites lists 98 for its 3 MHz, where the whole search has room for 8 **[m]**.
- **Pieces take longer.** The program hides simulated tones to measure what it misses. For a whole band it does that in 8 places, for a piece everywhere. Four quiet pieces took 191 s of processor time each, and a piece of the whole search 23 s on
  the same computer **[m]**.

## What would the archives notice?

One job for each volunteer each day, each job done once:

| Volunteers | Roman: GB a day | Roman: requests a second | Radio, one set a week each: MB/s all day |
|---:|---:|---:|---:|
| 10 | 20 | 0.2 | 1.6 |
| 30 | 61 | 0.6 | 4.7 |
| 100 | 202 | 1.9 | 15.5 |

A Roman job asks for 1,634 pieces **[m]**. Amazon says that its storage answers at least 11,000 such requests a second for one folder ([AWS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html)) **[s]**. The whole of
Roman, 16 detectors done twice, is 65 GB. Nobody will notice.

Radio is another matter. A hundred volunteers with one set a week would take 15.5 MB/s all day from a university's server, and 31 if each set is searched twice. That is most of what one of our computers got when it was alone. It needs a yes.

## Handing in without a server

| Way | Limits | What speaks for or against it |
|---|---|---|
| **Issue with a form** | 65,536 characters in the text (from an error message, GitHub's documentation does not say); files up to 25 MB beside it ([docs](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files)) | Everybody can do it in a browser. The text of an issue is easy to read safely if we ask for one line |
| Pull request | files up to 100 MB ([docs](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)) | Runs a workflow with a token that can only read, and new people wait for an approval. But a report of 6 MB stays in the history for ever |
| Gist | the API sends the first 1 MB of a file; more than 10 MB only with git ([docs](https://docs.github.com/en/rest/gists/gists)) | The owner can delete or change it later |
| File of a release | 2 GiB each | Only we can put it there |

**The first report must not be public before the second is in.** Whoever sees it can copy it. A fingerprint solves this: the SHA-256 of the volunteer's login, the job and the report. The login makes two people's fingerprints differ even if their reports are the same, so nobody can copy one.
Who has the report can check both. A stranger hands in 64 characters and no file.

**A workflow is not needed at first.** GitHub's rules are strict for good reasons: workflows that start with an issue run with the rights of the repository, and text from an issue that gets into a script is run
([docs](https://docs.github.com/en/actions/reference/security/secure-use)). Its terms also forbid using them for work that has nothing to do with building and testing the software
([terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#actions)), so they are no place to run searches. For tens of people a script that one of us starts by hand is enough.

**What agreement proves.** Two equal reports show that nothing went wrong by accident. They do not show honesty: one person can have two accounts, although [GitHub's terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) allow a person only one free account, and one more for a machine. Only an answer
that we know and they do not shows that. For Roman we can have all of them: running all 16 detectors ourselves takes 32 GB and an afternoon.

## How others do it

| Project | How they check | What we take from it |
|---|---|---|
| **SETI@home** | two computers, a third if they differ. Frequencies may differ by 0.1 Hz and power by 1%, because "different processor types and numerical libraries typically differ". Later computers with a good record were let off, with checks now and then: from half of all computing to "a few percent" ([2025](https://arxiv.org/abs/2506.14718)) | equal bytes make this simpler for us. Fewer second runs once there is a record |
| the same, afterwards | 12 billion detections, 20 million groups of them, and people "were able to examine only ∼ 1000" ([2025](https://arxiv.org/abs/2506.14737)) | **plan the judging first** |
| **Einstein@Home** | three results at first, two since then, from two owners. No comparison byte for byte: "results from two different hosts might both be correct, but not binary identical". A little less than 1% fail already before that, when each file is checked by itself ([2013](https://arxiv.org/abs/1303.0028), section 4.15) | expect about one bad report in a hundred |
| **BOINC** | says that equal bytes can be had with chosen compilers and libraries, and describes "adaptive replication" ([2019](https://arxiv.org/abs/1903.01699)) | the rule for second runs |
| **GIMPS** | everything was computed twice, the second time about 8 years later. 1.5% of runs without a reported error were wrong. Since 2020 a proof comes with the result, over 100 times faster to check ([their page](https://www.mersenne.org/various/math.php)) | a cheap check is better than a second run. We know of none for our searches |
| **Folding@home** | signed programs. Points bring people, but "some very small fraction of the volunteers will attempt to cheat to boost their statistics" ([2009](https://doi.org/10.1109/IPDPS.2009.5160922)) | no points and no ranking |
| **BOINC Central** | runs jobs for scientists "from academic research institutions" ([their page](https://boinc.berkeley.edu/central/about.php)) | later it is not simply open to us. We would need a partner or a server of our own |

We looked for projects that do all this on GitHub alone and found only small ones. None says in public how it checks results.

## Eyes: how others measure judging

- **[Space Warps](https://arxiv.org/abs/1504.06148)** (gravitational lenses, on Zooniverse) mixed simulated lenses and pictures known to be empty into the stream: two of five at the beginning, one in ten later. Volunteers were told how often, and heard at once whether they were
  right. From these answers a program worked out how much each person's vote counts. Volunteers found about 90% of the simulated lenses. 37,000 people looked at 430,000 pictures.
- **[Planet Hunters](https://arxiv.org/abs/1205.6769)** hid simulated planets in real light curves. Each curve was seen by 5 people or more, normally 10. They found at least 85% of the planets larger than four times the Earth, and far fewer small ones.
- **Votes for each picture:** 5 for simple and 20 for other sources in [Radio Galaxy Zoo](https://arxiv.org/abs/2412.14502), 40 to 80 in [Galaxy Zoo: CANDELS](https://arxiv.org/abs/1610.03070). We will have fewer people, so fewer votes, and must say so.

**[Zooniverse](https://help.zooniverse.org/getting-started/lab-policies/) can be used by anybody, free.** A "public" project that is not on its list needs no review, shows a banner that says so, and may hold 10,000 pictures for each user. It has
[training pictures with feedback](https://help.zooniverse.org/next-steps/feedback/), and stops showing a picture after a number of votes.

What we have for it: OGLE lists pairs of stars that eclipse each other in the same field, with the time of each eclipse. 47 of our dips on detector 1 are at such a time with 100 exposures ([note 14](14-roman-dips.md#known-answer)). They are real
pictures with a known answer. Dips of an odd shape have to be SIMULATED.

What we do not have: **the report does not hold the light curve of a dip**, only words and numbers. So there are no pictures yet.

**How much work is it?** 330 open dips, three votes each, and a fifth more with a known answer are about 1,200 looks. At 30 s for each **[e]** that is 10 hours for all volunteers together. For all dips of the 16 other detectors it would be 80 hours more. The searches themselves take half an hour.

## How rarely is a second run needed?

- **What a pilot can show.** If none of `n` reports is wrong, at most about 3/`n` are (95%). After the 32 runs of the pilot that is 9%, after 100 it is 3%, after 300 it is 1%.
- **What spot checks do.** Whoever sends made-up reports is caught by the first one that is checked. If one job in ten is done again by chance, that takes at most 28 jobs in 95 of 100 cases, and then all their other jobs are done again. If one in four is checked, it takes 11.
- **So:** everything twice for each person's first five jobs, then one in ten by chance, without telling which. That is 10% more download and not 100%. After 300 reports without a wrong one, one in twenty is enough.

## What we could not find out

- Whether Breakthrough Listen agrees to any of this, and how much its server can take.
- How many people would come, how long they stay, and how long a look at a dip takes. The 30 s are a guess.
- Time and memory of a Roman job with 200 exposures on a small computer. We measured 48, to keep the download small.
- Whether STScI keeps old versions of its files, and for how long.
- Whether other Roman programmes watch one field long enough.
- Whether crowded scans and Roman give the same report on an AMD processor too. That computer was busy, so it only had the small job.

## How to get these numbers again

The same report on two computers, from the released program. The six scans are those that `verify` fetches:

    BLOOD_THREADS=1 ./the-search radio SCAN1 SCAN2 SCAN3 SCAN4 SCAN5 SCAN6 --json | shasum -a 256
    BLOOD_THREADS=1 ./the-search roman 1018 --detector 1 --exposures 48 --json | shasum -a 256       # 590 MB

`made` holds the date, so run both on the same day or leave it out. `tools/check/cut_scan.py` cuts a stretch out of a scan without changing a stored byte. The pieces above are the stored chunks 102 (Iridium), 117 (GPS) and 163 to 166 (quiet) of the six scans of
Wolf 359 of 2016-05-24. The two variants of the program differ from version 0.4.1 in one number each: `max_steps` in `cli/main.blood` (1568 for 392) and `BENDS` in `radio/together.blood` (7 for 3). They were timed with one thread on the Mac, on the six scans of Voyager 1 (65 s with the released program) and on the piece with Iridium's satellites
(163 s). The wide one hides only a quarter as many simulated tones in a stretch, because each needs more room.
