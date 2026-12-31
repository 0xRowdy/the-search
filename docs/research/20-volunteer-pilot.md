# 20. Lending computers: where they help, and what a small pilot can test

People ask whether they can lend us a computer. This note collects what is needed to decide that. [ADR 0008](../adr/0008-a-small-volunteer-pilot.md) decides
what to do. Measured on 2026-12-30 with the released version 0.4.1. It changes nothing in the program.

Each number is marked: **[m]** measured by us, **[s]** from the source beside it, **[e]** our estimate, which can be wrong by a factor of a few.

**In short: today's search needs a permission, a line to the archive, and eyes. A deeper search needs computers as well.**

- **Today's search.** The archive lists about 2,340 complete sets of six scans in L and S band that hold the whole band in one file, 227 TB. One desktop computer searches them all in 13 days. To download them takes it 66 to 92 days
  **[e, from m]**. And nobody has asked Breakthrough Listen whether volunteers may do that.
- **What is left over is the larger part of the work.** One Roman job takes about two minutes of processor time and leaves about 165 dips that nobody has looked at.
- **A deeper search.** Today the program measures in 8 places of the band what it misses. In every place it takes 8 times as long: 68 days on all eight cores of our newest computer, as long as the download. **From there on lent
  computers help.** With all that is on our list it is two to four years for that computer **[e]**.
- **A report is the same on every computer we tried**, byte for byte. So reports from two strangers can be compared by one line of 64 characters.
- **Judged pictures are a test for new checks.** The program cannot say what a dip looks like, and for faint dips no catalogue can either. Pictures on which four of five people agree can test a check that anybody may write. They say what the light does, not what the star is.

## Do we need more computers for today's search?

No.

| | Radio, one set of six scans | Roman, one detector |
|---|---:|---:|
| Download | 97 GB on average **[m]** | 2.0 GB for 200 exposures **[m]** |
| Processor time | 0.7 hours on a new computer (Ryzen 7 9800X3D), 2 hours on an old one (i7-7700K) **[m]** | about 2 minutes **[e]**; 28 s for 48 exposures **[m]** |
| Memory | 2.9 to 4.3 GB **[m]** | 0.5 to 0.8 GB for 48 exposures **[m]** |
| Listed in the archive | 2,342 sets, 227 TB **[m]** | 18 detectors of one programme **[m]** |
| Done | 5 | 2 |
| All the rest, on one computer of ours | 13 days of searching, 66 to 92 days of download **[e]** | half an hour of searching, about four hours of download **[e]** |

The times are those of the release [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5): 469 and 510 s with 5 threads, and 2,359 to 2,529 s with 3. One set is downloaded in 40 minutes at 40 MB/s and searched in 8.

**Is 40 MB/s the archive's limit?** We do not know. On the evening of 2026-12-27 one of our computers got 170 GB at 28.6 MB/s with four connections, and another one 185 GB at 40.0 MB/s, also with
four **[m]**. A single connection gave 3 to 13 MB/s **[m]**. We did not try for more, because that would mean loading somebody else's server to see when it gives in.

### What is counted, and what is not

We read the archive's index in slices of time, because one answer holds 10,000 rows at most, and they are not in order ([how, and why nobody should simply repeat it](#how-to-get-these-numbers-again)). A **complete set** is one star, somewhere else, the same star, somewhere else, the same star, somewhere else, with less than half an hour
between two scans. Files that are listed twice count once. "Star" is whatever the observers pointed at three times: a few are galaxies or test sources. All from the fine files (`0000`) of Green Bank **[m]**:

| Band | Whole band in one file | In pieces, one file for each computer of the recorder |
|---|---:|---:|
| L | 1,045 sets, 95 TB | 148 observations, 13 TB |
| S | 1,297 sets, 132 TB | 121 observations, 7 TB |
| C | 64 sets, 39 TB | 169 observations, 39 TB |
| X | 41 sets, 15 TB | 141 observations, 34 TB |

- **"Today's search" means the two numbers in the first column for L and S band.** We have not tried our program on pieces.
- Price et al. ([2020](https://arxiv.org/abs/1906.07750), table 3) used 1,013 sets in L and 1,076 in S band **[s]**. The index holds observations made after that paper too.
- How one counts matters a little. The [reviewer of this note](https://github.com/0xRowdy/the-search/pull/218#issuecomment-8218954510) wrote a script of their own and found 2,348 sets in L and S band by time, and 2,244 by scan numbers. Our script looks at each day by itself. With the sets that run over midnight it would be 2,375 **[m]**.
- **What is not in these numbers.** The 78,133 HDF5 files of Green Bank are 436 TB **[m]**. The whole index lists about 2.4 PB, some of it the same data in two formats, and 228 TB of that are fine files of the Parkes telescope at 1.3 to 1.4 GHz. The reviewer counted
  that, we did not. The project's own history names 31 PB in use ([2026](https://arxiv.org/abs/2610.07482)) **[s]**.

## When do computers become scarce?

"Today" is the search of 0.4.1 in the 2,342 sets: 0.54 core-years on the old computer **[e, from m]**. A "core-year" is one core of that computer for a year. Our newest computer has eight cores, each three times as fast **[m]**. So it does
24 core-years in a year.

| Search | Processor time against today | Core-years for what is listed | What is scarce there |
|---|---|---:|---|
| Today's radio search | 1 | 0.5 **[e]** | permission, download, judging |
| Seven bends in place of three ([#165](https://github.com/0xRowdy/the-search/issues/165)) | 1.00 on a crowded stretch, 1.02 on a quiet one **[m]** | 0.6 **[e]** | the same |
| Drifts up to 16.4 Hz/s in place of 4.1 ([#87](https://github.com/0xRowdy/the-search/issues/87)) | 3.0 on a quiet stretch, 5.6 on a crowded one **[m]** | 1.6 to 3.0 **[e]** | the same. A tone that drifts so fast is also fainter in these files |
| **Completeness measured in every place, not in 8** | **8.2 [m]** on four quiet stretches | **4.5 [e]** | **computers as well**: 68 days for our newest computer, 13 months for the old one, beside 66 days of download |
| Pulses ([#166](https://github.com/0xRowdy/the-search/issues/166)) | below 2 **[e]**: it looks again at lines that are added up already | below 1.1 **[e]** | judging: 23 false alarms in a real channel and not 19 |
| C and X band, 127 TB, more than half of it in pieces | 0.56 of today, by size **[e]** | 0.3 **[e]** | permission, and the program: we have not tried it on pieces, and the Earth bends a tone more there |
| Parkes at 10 cm, 966 sets, 77 TB ([Price et al. 2020](https://arxiv.org/abs/1906.07750)) **[s]** | 0.34, by size **[e]** | 0.2 **[e]** | permission, download |
| **All of the above at once** | about 95 to 175 **[e]** | 50 to 95 **[e]** | **computers**: two to four years for our newest one. Also judging, permission, download |
| Files with fine time steps (`0001`), 17 TB from Green Bank | another kind of search, which we do not have | not estimated | somebody who writes it |
| **Raw voltages** | **more than 100,000 for one set of six scans [e]** | **about 40 for one set with drifts up to 4 Hz/s, about 900 up to 100 Hz/s [e]** | **computers**, and a program and a permission |
| Rubin, all variable stars of ten years, about 50 million ([one paper's number](https://arxiv.org/abs/2511.22634)) **[s]** | we search 3,276 stars now | not estimated. A strip of 200 stars takes minutes, most of it waiting | permission from the services that send light curves, and judging: 8 open dips in 3,276 stars would be about 120,000 |
| Roman, survey of the galactic bulge | 54 TB, if a catalogue there is as large as those of today **[e]** | 0.1 **[e]** | judging. The survey has not begun as far as we know |

**The first case where lent computers help is completeness in every place.** It needs no new kind of search, and it serves our own rule: say what was missed. In 8 places, about 24 MHz of 900, we learn what the search finds on average. In every
place we would also learn where in the band it is blind. There is a middle way: 80 places would take about three times as long as today **[e]**, and that is still less than the download.

**The second case is everything at once:** two to four years for our newest computer beside about four months of download at 40 MB/s (431 TB). Without completeness in every place it is three to six months. For ten volunteers
with a computer like our old one, running day and night, it would be one and a quarter to two and a half years. Each step also makes more tones that somebody has to judge.

**The third case is raw voltages.** That is what SETI@home asked volunteers for.

- **How large:** the three products that Breakthrough Listen makes "take up roughly 2% the disk space of the original" ([Lebofsky et al. 2019](https://arxiv.org/abs/1906.07391)) **[s]**. For one set in L band that is about 5 TB. Counting 8-bit samples of 902 MHz gives 6.3 TB **[e]**.
- **How long:** a job of SETI@home held 107 s of a band 9.766 kHz wide, with drifts up to 100 Hz/s. In the middle case it took a processor 7,746 s of processor time and a graphics card of NVIDIA 548 s from beginning to end, where a processor needed
  8,229. **Graphics cards did 86% of the computing** ([Korpela et al. 2025](https://arxiv.org/abs/2506.14718), table 4) **[s]**. Our six scans in L band are 3.7 million such pieces, in both polarisations and with an overlap of 20 s as there **[e]**. That gives the numbers in the table. A newer computer, a graphics card and a simpler search would each make it faster. We have measured none of
  them.
- **What there is:** "in most cases the raw voltage data files were deleted once those products were generated" ([the project's own history](https://arxiv.org/abs/2610.07482)) **[s]**. But not in all. The [reviewer](https://github.com/0xRowdy/the-search/pull/218#issuecomment-8218954510) counted 42,297 raw files of Green Bank in the index, 560 TB, most of them of one source of
  radio bursts, and at least 101 TB of Parkes. We read the index up to MJD 57990, before it stopped answering: 24,031 files, 251 TB, with **28 complete sets of stars, 34 TB [m]**. 26 have scans of five minutes, in 0.3 to 1.3 TB. Two are of TRAPPIST-1, with scans of about one minute. The reviewer found a third one of it later.
  Six raw scans of Voyager 1 are listed too, so there is something to test a program on. We asked for none of these files.
- **What is missing** is a program and a permission, not data.

**Roman's bulge survey** plans about 8,390 exposures of each field in each of six seasons ([STScI](https://roman-docs.stsci.edu/roman-community-defined-surveys/galactic-bulge-time-domain-survey)) **[s]**. We took six fields, 18 detectors, and
10 MB and 0.6 s for each exposure and detector, as we have now **[e]**.

Seven bends cost next to nothing. The factor of 1.57 in [#165](https://github.com/0xRowdy/the-search/issues/165) is for the sum alone, and the sum is a small part of a search.

## What does a volunteer have that we do not?

| | For today's search | For a deeper one |
|---|---|---|
| Processor | not needed | **needed**: completeness in every place, everything at once, raw voltages |
| A line to the archive | not needed for Roman. For radio more lines help only if the archive wants to send more than the 40 MB/s that one of our computers got alone | the same |
| Disk | not needed: a file can be deleted once it is searched | the same |
| The same search on a computer that is not ours | **useful**: it shows that a result does not hang on our computers | now and then, see [below](#how-rarely-must-a-job-be-done-twice) |
| **Eyes** | **needed most.** Of 330 open Roman dips we glanced at 50, and the other 16 detectors would add about 2,600 **[e]** | more with each search |
| **Ideas for a better search** | **needed**: a check that explains more dips saves more work than any number of people | the same |

## Which work first?

| | Radio | Roman | Heat | Air | Rubin (sky) |
|---|---|---|---|---|---|
| Download for one job | 97 GB; about 310 MB for 3 MHz | 2.0 GB | 93 to 185 MB | 14 MB | 35 MB for a strip |
| Time | 0.7 to 2 processor hours | 2 minutes | minutes | half an hour on six cores | 4 minutes, most of it waiting |
| Left to do | 2,337 sets | 330 dips to look at; 16 detectors | nothing within 300 parsecs | planets that need work by hand first ([#92](https://github.com/0xRowdy/the-search/issues/92)) | a strip each night, and a workflow does it |
| Same bytes on another day? | yes | yes, if the job names the version of each file | mostly | yes | **no**, alerts change every night |
| Open for one job | 0 to 5 tones, and about 2,000 more that only three scans added up show | about 165 dips with 200 exposures, 95 with 100 | 15 stars in all | 1 in all | 0 to 1 dips |
| Licence | **none stated, and nobody has asked** | public domain for most of it: [MAST](https://archive.stsci.edu/publishing/data-use) says that most data of NASA's missions there are "licensed under CC0" | Gaia: CC BY-NC | mostly CC BY | asks not to be overloaded |

**Roman comes first.** The data are free, small and lie on Amazon's servers. The files have versions, so everybody can get the same bytes. We have not searched 16 of the 18 detectors, and we know of no results of others. (There are other public programs for Roman's stars. We did not look at what they found.) It has a weak side, which
people must be told: with one filter over 28 hours no dip can be shown to be more than a pair of stars that eclipse each other ([note 14](14-roman-dips.md)). It is good work to practise on. It is unlikely to turn up anything unusual.

43 more programmes of Roman have public catalogues, 12,830 exposures with programme 1018 **[m]**. We counted them and did not look at which of them watch one field for hours. Our list of variable stars covers only the Large Magellanic Cloud.

**Which radio scans has nobody searched with a program like ours?** The stars in L and S band were searched, scan by scan, down to S/N 10 ([Price et al. 2020](https://arxiv.org/abs/1906.07750)), and the scans of 2,623 stars again in four bands with another
method ([2024](https://arxiv.org/abs/2412.05786)). We found nobody who adds the three scans of a star up. So all but our five sets are open for that.

## What are the judged pictures for?

**They become the last test for new checks.** The program cannot say what a dip looks like. A new check could learn it. Whoever writes one starts with SIMULATED dips and with the pairs of stars that OGLE lists. But nine in ten of these are brighter than AB 21, and half of our open dips are fainter than AB 21.4 **[m]**. For real,
faint dips nobody has an answer. A **judged picture** is a small one: at least four of five people said the same about what its light does. It does not say what the star is, so it is no known answer.

**What to expect from it:**

- **It is little:** 75 judged pictures at most. We looked at 50 open dips once, and each was a V, a U or a part of one ([note 14](14-roman-dips.md#what-the-search-found)). So nearly all will probably be "one dip, the same on both sides", as an ordinary pair of stars makes it. The owner should know that before. The people who judge hear only that each dip most likely has an ordinary reason. More would push them towards A.
- **It saves no time.** One person sees all 330 open dips in under three hours, at 30 s each **[e]**. Five votes for each picture cost five times that. What they give is a number for how far such a look can be trusted, on real and faint light. One person's look has no such number.
- **The light curves are published as numbers, with the votes.** Nobody can test a check on a picture. Half of them are published, and half are kept back, so that a check can be tested on some that its author has not seen.

### What people are not asked

We tried on the published reports of detectors 1 and 2 what the program can decide by itself **[m]**:

- **"Only a part of the dip is there."** The program knows when the observations begin and end. There are two stretches, of 6.9 and 21.0 hours. Of the 330 open dips 71 are cut off by the beginning or the end, or by the first or last measurement of the star. Of the other 259, 253 lie in the 21 hours. Not cut off does not mean whole: the star was measured on both sides, but maybe only on the slope. In 14 of the 253 the light never comes back, on one side, to within its usual scatter ([review](https://github.com/0xRowdy/the-search/pull/245#issuecomment-8236600283)). The report marks the others ([note 14](14-roman-dips.md#light-curves-in-the-report)).
- **"One of its sides is missing."** Such a picture looks lopsided only because its end is not there, so no answer to it is right. **The rule: a dip is seen whole if before it and after it, in the same run, there are five measurements in a row whose median is at most one typical scatter below the star's usual light.** The typical scatter is that of stars as bright. A single measurement that is high by chance does not count, and neither does a side with fewer than five. The rule holds for the open dips, for the real eclipses and for the SIMULATED dips in the same way. We wrote it down before we counted how many it leaves, but then had to change one thing: it first took the larger of that scatter and the star's own, as the search does. A long dip makes the star's own scatter large, up to seven times, so two of the 14 that the reviewer had found came through. Now it leaves out 24 of the 253, and all 14 are among them.
- **"Its bottom is missing."** Some stars were not measured for hours while they were faintest. Then nobody can say whether there is one bottom or two. **The rule: where at least a quarter of the largest loss is gone, no gap in the measurements is longer than a quarter of that stretch.** A longer gap could hide the whole hill between two bottoms as we make them. A gap means that at least one measurement is missing. This rule holds for all dips too. We wrote it down when we saw such a gap in one of the six pictures that explain the choices, and before we counted how many it leaves. It leaves out 17 of the 253.
- **The six pictures that explain the choices have to show more.** The second panel shows both sides whole in all of them. In a SIMULATED one the first five and the last five measurements are at the usual light, by the same rule, and the dip begins after the first five and ends before the last five.
- **"There are two dips."** None of our choices fits that, so nobody is asked about it. **The rule: there is a second dip if, on one side of the lowest part, the light comes back to the usual and is then low again, by more than a quarter of the largest loss and more than twice the scatter of stars as bright.** The median of five measurements counts, so that stray points are no dip. What the search itself would call a second dip is one too: three measurements in a row outside of the dip that are fainter than three times the scatter. That was the whole rule at first. But it uses the star's own scatter, which two dips make larger, so weaker second dips came through, as the third set showed. We wrote this rule down before we counted how many it leaves. It leaves out 38 of the 253, and the old one 24.
- **All rules together leave 184 of the 253, and favour no shape** **[m]**. We put each of our four shapes in place of all 253 dips, as long and as deep as these. At the 184 between 93 and 96 in 100 of each shape get through, and at the other 69 between 49 and 58. We also looked at the nine of the 184 that come closest to a second dip by these rules: none shows one that a person would see.
- **"The points jump."** Such stars exist: of the 20 stars that vary most, ten jump from one exposure to the next. But none of the ten has a dip in the lists. The search asks for many faint points in a row, and with the exposures in random order it found none in either detector ([note 14](14-roman-dips.md#what-the-search-found)). A choice that never fits only
  confuses.

**"It goes up and down all the time" stays**, because such stars do get into the lists. 21 of the dips in the 21 hours are explained by a period that the program found itself, at stars that OGLE does not list, AB 19.4 to 22.1. It tries periods up to 10.5 hours, and it needs a swing that stands out from the noise. What is longer or weaker stays open.

### The test pictures

15 for each choice. A star is used only once.

| | What it is | How it is chosen or made |
|---|---|---|
| **A.** One dip with one bottom, the same on both sides | 8 real eclipses of pairs that OGLE lists as `NC`, not touching | 23 dips at such pairs are seen whole and are the only one in the 21 hours. We take those that lose 7 to 31% at the faintest, as 88 in 100 of the open dips do, and of these the ten faintest, AB 20.0 to 20.7 **[m]**. The open dips have AB 21.4 and lose 15%, in the middle case |
| | 7 SIMULATED | a dip that falls and comes back at the same pace |
| **B.** Up and down all the time | 15 SIMULATED | the swing of a real RR Lyrae star from OGLE's list. There are 102 in the two fields. 87 of them pass three times or more through their middle in the 21 hours, without jumping **[m]**. By themselves they are too easy: AB 18.7 to 20.1, and they swing by 24% in the middle case, up to 63%. So the swing is made as large as an open dip is deep, and multiplied into the light of an ordinary star of its brightness |
| **C.** One dip of another shape | 15 SIMULATED | five that fall in a fifth of their length and come back in four fifths, five the other way round, and five with two equal bottoms |

- **All SIMULATED dips, in A and in C, have one recipe.** The script picks an open dip by chance and takes its time, depth, length and brightness. Then it takes an ordinary star of that brightness without a dip, and multiplies the dip into its real light. Without this one could tell C by a dip that is too shallow.
- **A light that is too quiet would give it away as well.** Stars with open dips are less steady than ordinary ones: they wobble more within hours. So the slow wobble, the fast scatter and the error bars of the ordinary star are each stretched to those of the star with the open dip, and it gets the same gaps. Where the dip takes light away, noise is
  added to that of stars as faint as that.
- **"One bottom" matters.** Two equal bottoms are the same on both sides. The [reviewer](https://github.com/0xRowdy/the-search/pull/218#issuecomment-8219826731) made 840 SIMULATED dips like these: the mirror image differed clearly in about 92% of the lopsided ones and in 6% of the double ones.
- **The second panel is made in the same way for every picture:** a low part of the light with its surroundings, and in grey its mirror image. In B it shows one of several low parts, so the first panel decides.
  - **The mirror line lies where the light and its mirror image fit best.** It is looked for around the middle of the low part, up to a quarter of its length to each side. Before, it was the middle itself, and one point more or less at an edge moved it. Then the grey points of an even dip lay beside the blue ones, as if it were lopsided. In SIMULATED even dips like ours the line now lies within 1% of the dip's length from the true middle, in the middle case, where it was 2%. Lopsided dips do not come closer to even ones by it: of 100 pairs of an even and a lopsided one, the lopsided one differs more from its mirror image in 97, and before in 94 **[m]**.
  - **It hardly ever shows hours in which the star was not measured.** Of several low parts it takes the lowest that has both sides, and else it is narrower. But it always shows the low part and a quarter more. So in 4% of the B's and in 1% of the C's that fall fast it reaches past the first or the last measurement ([second look](https://github.com/0xRowdy/the-search/pull/249#issuecomment-8238755810)).
- **Stray points do not squeeze a picture.** The axis leaves out a point outside of the low part that lies more than five times the scatter from both its neighbours, on the same side. If such a point lies outside of the picture, a small arrow at the edge shows it.
- **The report holds the light curves for that:** those of the dips, of the pulsating stars and of 200 ordinary stars for each detector ([note 14](14-roman-dips.md#light-curves-in-the-report)). Up to version 0.5.0 it held the 10 steadiest and the 10 that vary most.
- **One script chooses and makes everything from one seed**, [`pictures.py`](../../tools/pilot/pictures.py). Whoever has the seed and the light curves of the report can find out what each picture is. So the seed, the list and these light curves are published when the round is over, and then anybody can make the same pictures, pixel by pixel. [Before that we publish what proves that we changed nothing](#what-is-fixed-before-the-round).
- **The files give nothing away by themselves.** They have numbers for names, given by chance after mixing, and are shown in random order. Zooniverse gets no other data with them. They hold no text and no time, and all have the same date.
- **Somebody who wants to cheat can.** The reports of [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5) have been public since before the pilot. They say when each open dip was, how long and how deep. The [reviewer](https://github.com/0xRowdy/the-search/pull/249#issuecomment-8238140029) read the points back from the pictures of eight trial sets and compared them with that list. 86% of the open dips and all real eclipses fit their own entry, and of the SIMULATED ones only 3 to 11% fit any. A SIMULATED dip has its time and depth from an open one, but noise moves them a little, and the list is precise enough to show it. We cannot take the list back. So it is a matter of trust, as with the light curves: we ask people not to look there. The round tests people, and nobody wins anything by cheating.
- **Each picture says "Some pictures here are SIMULATED. This may be one."**, the real ones too. Zooniverse hosts the pictures of every project publicly ([its rules](https://help.zooniverse.org/getting-started/lab-policies/)), and somebody may pass one on without the page around it.
- **Nobody hears during the round whether they were right.** Zooniverse can tell them at once, but then the answer must be in the data that the page loads, and anybody can read it there. So six other pictures explain the choices beforehand, two for each, with their answers. In place of "This may be one" each of them says whether it is Real or SIMULATED. The first A is SIMULATED and steady. The second is a real eclipse of a brighter pair, whose light also drifts slowly beside the dip. Both of C are SIMULATED, because we know no real one in our data that is certain. Real stars do both: [KIC 3542116](https://arxiv.org/abs/1708.06069) got faint fast and bright again slowly, and at [KOI-94](https://arxiv.org/abs/1209.4362) two planets overlapped in front of their star in the middle of a dip, so that they hid less of it.

### Can one tell a SIMULATED dip by anything but its shape?

[`alike.py`](../../tools/pilot/alike.py) compares them with the open dips. For this we made twelve trial sets with other seeds, because one set has only 22 SIMULATED dips in A and C **[m]**:

| | Open dips | SIMULATED | How often the SIMULATED one has more | P |
|---|---:|---:|---:|---:|
| Measurements | 145 | 145 | 49 in 100 | 0.40 |
| Longest gap (hours) | 0.2951 | 0.2951 | 50 in 100 | 0.93 |
| Error far from the dip (%) | 0.7934 | 0.8087 | 52 in 100 | 0.27 |
| Error in the dip, against the others | 0.9557 | 0.9609 | 53 in 100 | 0.20 |
| Scatter far from the dip (%) | 1.13 | 1.163 | 51 in 100 | 0.48 |
| Scatter against the error | 1.39 | 1.376 | 48 in 100 | 0.40 |
| Steps between neighbours far from it (%) | 1.072 | 1.115 | 53 in 100 | 0.18 |
| Steps in the dip, against those | 1.228 | 1.287 | 53 in 100 | 0.085 |
| Highest point (% above usual) | 3.438 | 3.256 | 46 in 100 | 0.074 |
| Points 5 errors off, far from the dip | 0 | 0 | 49 in 100 | 0.41 |
| Largest loss (%) | 14.51 | 13.42 | 48 in 100 | 0.35 |
| Length (hours) | 3.277 | 3.186 | 47 in 100 | 0.21 |
| Size of the file (bytes) | 85,470 | 84,670 | 48 in 100 | 0.37 |

50 in 100 is no difference. The P values (Mann-Whitney) look smaller than they are, because the same 184 open dips come back in several sets. The script prints six more numbers, and none differs more.

- **All numbers together help a little.** A simple program learned the best sum of them from eleven sets and was tried on the twelfth. With everything but the dip itself it was right in 53 of 100 pairs of a SIMULATED and an open dip, where guessing gives 50, and 43 to 64 in the single sets. With the dip it was right in 56. The [reviewer](https://github.com/0xRowdy/the-search/pull/249#issuecomment-8238140029) used a better program and about 40 numbers, and came to **68 of 100, give or take 3**, also without the dip. The reason: 6% of the real stars change smoothly over hours outside of their dip, and only 0.5% of the SIMULATED ones do. That gives away a few real stars. It says nothing about A, B or C.
- **From the picture alone it hardly works.** The reviewer's programs that saw only the pixels were right in 45 to 52 of 100 pairs, for everything but the shape. They were tried on stars that they had never seen.
- **We also compared 173 SIMULATED dips each with the open dip that it copies**, once for A and once for C. Its error bars are 0.4% larger, and it scatters as much. Only the steps in the dip are 3% larger in A, which chance does too, and 11% in C. That is the shape: C has steep sides and two bottoms, and open dips mostly do not.
- **The comparison found a mistake.** At first the SIMULATED dips came out 5% too narrow, in all shapes, because we had measured them in another way than the open ones. Now both are measured as the picture shows them, and in the middle case they are equally long and deep.
- **The eight real eclipses are brighter than most open dips**, AB 20.0 to 20.7, because OGLE lists hardly any fainter ones there. So their error bars are smaller. We cannot change that.
- **This compares numbers.** Agents who do not know the list look at the pictures before anybody else does.

### What the first judges told us

Two agents without the list judged the 45 test pictures of the third set. **Both passed: 45 and 43 of 45 were right**, where 10 of 15 for each choice was asked. So the question works, for them. They also told us what had made them doubt. The mirror line, the narrower panel, the arrows and the rule about a weaker second dip come from that, and so do clearer words in the help.

**Two other agents judged the fourth set, the valid one: both had 41 of 45 right**, 13 of A, 15 of B and 13 of C. They were told to be quick and to follow the help. Both missed the same four, two even and two lopsided dips, all SIMULATED and noisy, and gave the same answer to all 45. So two agents of one kind are hardly two independent people. **The two people who try the project out are still needed.** What made these agents doubt changed only words. The help now says in numbers what it means, and we checked that on our own dips **[m]**:

- **A hill** is three points in a row or more, one and a half times as high as a whole error bar or more. All six SIMULATED hills of the set are, the lowest 1.8 times. Of 175 even dips made for a trial, one shows such a hill by chance.
- **Blue and grey lie apart** if on one side about five blue points in a row are all above or all below the grey ones, and their bars do not reach them. That holds for none of the 15 test pictures of A and for 7 of the 10 lopsided ones. In trial dips it holds for 16 in 100 even and 89 in 100 lopsided ones. So it helps to decide, and is no proof.

**Passing says that people know a clearly lopsided dip, and not from which strength on.** The SIMULATED dips of C are clear ones. Five fall in a fifth of their length and come back in four fifths, and five the other way round, so one side is four times as long as the other. In the last five the hill between the two bottoms is half as high as the dip is deep. The first two agents saw all 15, the other two 13. A weakly lopsided dip may be called A, and nobody would notice. How fast the difference shrinks can be measured for the numbers, though not for the eye **[m]**:

| One side is as long as the other, times | 1 | 1.5 | 2 | 3 | 4 (ours) |
|---|---:|---:|---:|---:|---:|
| Differs more from its mirror image than 90 in 100 of the even ones do | 10 in 100 | 50 | 74 | 89 | 92 |

Each column is about 173 SIMULATED dips, as deep, long and noisy as the open ones. [`lopsided.py`](../../tools/pilot/lopsided.py) makes the table from the two reports. It measures the mean distance between the light and its mirror image, against the middle step from one measurement to the next. **Read the numbers as "about", because they hang on the measure.** Against the scatter of the light the [reviewer](https://github.com/0xRowdy/the-search/pull/249#issuecomment-8238755810) got 39 to 48 for 1.5, 68 to 72 for 2, 77 to 86 for 3 and 85 to 91 for 4. Against the depth of the dip it was only 13 to 15 for 1.5. With each measure a weaker one is harder to tell. To measure where people stop seeing it takes a later round with weaker ones: sides of 3, 2 and 1.5 to 1, and lower hills, with at least 15 pictures for each step. If half of these are seen, 15 pictures give that share to within 13 in 100 **[e]**. Until then "settled as A" means "not clearly lopsided", and no more.

### What is fixed before the round

| | SHA-256 |
|---|---|
| The two reports, from the version that has the light curves, 2026-12-30 | `0eab3157d898532bd619211f31a5a2cde005e7bc5439f1d9d1c4e0c23fa1b51b` and `4868be0726b661984bac39e399ec943fa045853e9eb9ebbfea823ede49e8b4ae` |
| `secret.txt` with the seed, written down before the pictures were made, 2026-12-30 | `f0c7b199f2457325e6ef45f4754e30bfdf1c51d5eec463d68c33b49391ca3ed8` |
| `key.json`, what each picture is, with the SHA-256 of its pixels | `832dcffa18fbc1db50708ef10e29a9ddf7c359a543ea0e204dc7c891c2e2bc69` |

Both files hold 32 random bytes that serve for nothing else. Without these somebody could try seeds, or lists, until the SHA-256 fits.

**How to check this after the round.** Make the pictures from the seed and the two reports with [`pictures.py`](../../tools/pilot/pictures.py) and the versions that it names, numpy 2.4.0 and matplotlib 3.10.8. `key.json` then has the SHA-256 above. We tried it with two trial seeds: macOS on ARM and Linux on x86-64 gave the same `key.json`. The PNG files differ, because each system packs them in its own way. So the key holds the SHA-256 of the pixels: red, green and blue of each, row after row. About one seed in 340 makes no set, because no ordinary star of the right brightness is left ([review](https://github.com/0xRowdy/the-search/pull/249#issuecomment-8238140029)). The script says so and draws nothing.

The pictures of this set were made twice on Linux, with the same bytes. In it none of the numbers above differs between the 75 open and the 22 SIMULATED dips: the smallest P is 0.17. Before the two judges looked at the 120 pictures, nobody had seen them, only the six that explain the choices.

**This is the fourth set.** We threw the first away, because some of its dips had a side missing, and the second, because one of its examples had its bottom missing. The third was judged, and what the judges said led to this one. The first two seeds went with their sets. Of the 120 pictures in each, we had looked at one in the first set and at none in the second.

### When is a picture settled?

**Five people look at it, and at least four of them choose the same of A, B and C.** If four say "I cannot tell", it is not settled. Only votes with an account count, and only one for each person and picture, the first five within four weeks, in the order in which they came. Who saw a picture in the trial does not vote on it again.
[`count.py`](../../tools/pilot/count.py) counts them from the file that Zooniverse exports. During the round it says only how many are in and which pictures lack some, and afterwards it writes the result. A row of the file that is broken is left out, and the result says how many and why. Nothing that it writes holds a name.

What follows from this, if each person is right with a chance of `p`, and wrong answers spread evenly over the other three **[e]**:

| `p` | A test picture is settled, and rightly | All three choices reach 10 of 15 | 45 of the 75 open ones are settled |
|---:|---:|---:|---:|
| 0.90 | 92% | above 99% | above 99% |
| 0.85 | 84% | 92% | above 99% |
| 0.80 | 74% | 56% | above 99% |
| 0.75 | 63% | 13% | 77% |
| 0.70 | 53% | 1% | 13% |

- **A group that is right 85 times in 100 usually passes, and one that is right 75 times usually does not.** In Planet Hunters and Space Warps people found 85 to 90% of the simulated ones ([below](#eyes-how-others-measure-judging)).
- **One weak judge matters.** If the same five people see everything, four of them right 85 times in 100 and one 60 times, they pass in 58% of cases. With more people such a judge sees only a part.
- **Each choice counts by itself.** People who say A to everything have 15 of 15 in A and nothing in the other two.
- **Wrong answers do not spread evenly in life.** If everybody mistakes C for A, C fails, and that is what the rule is for. The table of what was shown against what was said shows it, with the real and the SIMULATED A's apart.

### How many people does it take?

120 pictures with five votes each are 600 looks, if five people do everything. With 6 to 20 people it is about 710, because pictures come by chance and most get a sixth vote before the last one has its fifth **[e]**. At 30 s for each **[e]** that is six hours for all together. In Planet Hunters a person looked at 68 light curves on average, and half of them at 5 or fewer ([Schwamb et al. 2012](https://arxiv.org/abs/1205.6769)) **[s]**. So it
takes about ten people like those, or six who do all 120 in an hour each. We would ask 6 to 10 people, one by one, and that is why the pilot is so small. All 330 open dips would be 14 hours, and all dips of the 16 other detectors, by the same rule, about 110 hours more.

## Eyes: how others measure judging

- **[Space Warps](https://arxiv.org/abs/1504.06148)** (gravitational lenses, on Zooniverse) mixed simulated lenses and pictures known to be empty into the stream: two of five at the beginning, one in ten later. Volunteers were told how often, and heard at once whether they were
  right. From these answers a program worked out how much each person's vote counts. Volunteers found about 90% of the simulated lenses. 37,000 people looked at 430,000 pictures.
- **[Planet Hunters](https://arxiv.org/abs/1205.6769)** hid simulated planets in real light curves. Each curve was seen by 5 people or more, normally 10. They found at least 85% of the planets larger than four times the Earth, and far fewer small ones.
- **Votes for each picture:** 5 for simple and 20 for other sources in [Radio Galaxy Zoo](https://arxiv.org/abs/2412.14502), 40 to 80 in [Galaxy Zoo: CANDELS](https://arxiv.org/abs/1610.03070). We will have fewer people, so fewer votes, and must say so.

**[Zooniverse](https://help.zooniverse.org/getting-started/lab-policies/) can be used by anybody, free.** A "public" project that is not on its list needs no review, shows a banner that says so, and may hold 10,000 pictures for each user. It
stops showing a picture after a number of votes. Its [feedback](https://help.zooniverse.org/next-steps/feedback/) keeps the right answer in the picture's data. We have not made an account, so we have tried none of this.
From its [program](https://github.com/zooniverse/panoptes) we know three more things, read on 2026-12-30. A picture stops being shown after votes without an account too, so we set that number to six, and the first five votes with an account count. Only in a project that is "live" are pictures finished, but then the votes of the trial
count towards the six as well. So the round gets a fresh copy of the workflow. Those who tried the project out have seen some of the pictures, so they do not vote. The texts and the steps are in [`tools/pilot/zooniverse`](../../tools/pilot/zooniverse/steps.md).

## Is a report the same everywhere?

Yes, in every case we tried. Same day, same files, whole report with `--json`, compared by SHA-256 **[m]**:

| Search | Mac (M2 Max) | Linux (i7-7700K) | Bytes | SHA-256 begins |
|---|---|---|---:|---|
| Voyager 1, six scans | 1 and 2 threads | 1 and 4 threads, and 1 thread on an AMD Ryzen 7 9800X3D | 36,641 | `7038ce48` |
| Wolf 359, 1620 to 1623 MHz, crowded with Iridium's satellites | 1 thread | 1 and 4 threads | 435,560 | `69235bd9` |
| Wolf 359, 1575 to 1578 MHz, crowded with GPS | 1 thread | 1 and 4 threads | 599,833 | `4c5288a4` |
| Roman, programme 1018, detector 1, 48 exposures | 1 thread | 1 and 4 threads | 394,511 | `464a5416` |

The [reviewer of this note](https://github.com/0xRowdy/the-search/pull/218#issuecomment-8218954510) found the same with two pieces of other scans and with six exposures of Roman's detector 5, with 1 to 7 threads and with the computers set to other languages and time zones.

The reason is that Blood brings its own sines, exponentials and logarithms, and that the program adds numbers up in an order that does not hang on the number of threads. The AMD
processor had only the Voyager scans, and we have no other Mac. On Linux the program needs a processor with AVX2 and glibc 2.34 or newer, as the release says. Volunteers must be told.

**A report differs all the same in these cases**, and a job must rule them out:

- **The date and the version** (`made`). They are left out of the comparison, and the job names the version.
- **Roman's lists.** The program asks STScI each time which exposures it recommends. If there is no answer, it prints a line and picks from all exposures. It also goes on without OGLE's lists, or when it cannot look closer at a missing star. All of these change the report. So a job has to fix each
  list by its SHA-256.
- **Radio's lists of satellite orbits, up to version 0.4.1.** Later versions bring them along, so this cannot happen any more. Version 0.4.1 gets old ones from web.archive.org. If one is missing, it says so, goes on, and ends without an error. That is not rare: the reviewer got none of the four on one evening, and two addresses answered "too many requests". We blocked the network on purpose: the search of the piece with
  Iridium's satellites found the same 105 tones, but gave other reasons in its checks, and the report was 20% shorter **[m]**.
- **Files that change.** STScI replaces catalogues when it works on them again, and the list of exposures grows. A question to Amazon can name the version of a file, without an account; we tried it. A job has to name every exposure and its version.
- **Rubin**, because of the nightly alerts.

`sources` in each report holds the SHA-256 of every piece of data. So if two reports differ, one can see whether the data did or the computer.

## The second step: searches at home

It starts when the pictures have worked, the program can do a job, and at least ten people want it.

**What it tests** is whether reports come out the same on computers that we have never seen, and whether people get along with our instructions. It does not test honesty: everybody knows that we repeat each job, so nobody has a reason to cheat.

- **The work:** the 16 detectors that we have not searched, 200 exposures each, each done by two people: 32 jobs. One is 2 GB, about a quarter of an hour at the 2 MB/s that we got in many small pieces, and about two minutes of processor time.
- **Volunteers search first, and we repeat it afterwards.** If we ran the jobs beforehand, the volunteers would search nothing that is new. All 16 are 32 GB and an afternoon for us, so every single report is still checked.
- **Success:** at least 31 of 32 fingerprints fit our own report, and we know why the last one did not. At Einstein@Home a little less than 1% of the results fail a first check.
- **Reserving:** each job has its own issue. The first comment reserves it, and after three days without a result it is free again. Nobody gets the same detector twice. Without this, people who start on the same evening would do
  the same job three and four times.
- **A test before:** detector 1 with 48 exposures, 590 MB. Its answer is public. It shows whether the computer and the instructions work.

### The fingerprint, byte by byte

**The first report must not be public before the second is in.** Whoever sees it can copy it. So people hand in a fingerprint, 64 characters and no file. It is the SHA-256 of these bytes, one after the other:

1. the GitHub login in small letters, because GitHub takes `Anna1` and `anna1` for the same;
2. one line break (byte `0a`);
3. the name of the job, as it stands in the job file;
4. one line break;
5. the report as `--json` writes it, in UTF-8 and with the line break at its end, but without `"made":{"on":"…","version":"…"},`. These bytes, up to and with the comma, occur once and are cut out. Nothing else is changed.

The line breaks keep login and job apart. Without them `anna1` with job `018-5` and `anna` with job `1018-5` would give the same. An example with `roman-1.json` of the release [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5), for the login `Anna1` and the job `018-5`, gives
`16d66c5ca2969d2c4f58a06548a762a09ba897cd2db964e55a79d0633591be98` **[m]**. Anybody can repeat it:

    ( printf 'anna1\n018-5\n'; sed -E 's/"made":\{"on":"[0-9-]+","version":"[0-9.]+"\},//' roman-1.json ) | shasum -a 256

The login makes two people's fingerprints differ even if their reports are the same, so nobody can copy one. Whoever has the report can check both. **A login can be changed, and then somebody else may take the old one** ([GitHub](https://docs.github.com/en/account-and-profile/concepts/username-changes)). So the script that reads the
issues also keeps the number of the account, which stays.

### Handing in without a server

| Way | Limits | What speaks for or against it |
|---|---|---|
| **Issue with a form** | 65,536 characters in the text (from an error message, GitHub's documentation does not say); files up to 25 MB beside it ([docs](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files)) | Everybody can do it in a browser. The text of an issue is easy to read safely if we ask for one line |
| Pull request | files up to 100 MB ([docs](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)) | Runs a workflow with a token that can only read, and new people wait for an approval. But a report of 6 MB stays in the history for ever |
| Gist | the API sends the first 1 MB of a file; more than 10 MB only with git ([docs](https://docs.github.com/en/rest/gists/gists)) | The owner can delete or change it later |
| File of a release | 2 GiB each | Only we can put it there |

- **A script on our own computer reads the issues**, started by hand. It takes the author, as GitHub gives it, and one line of a fixed form, and ignores all else. We open a file from a volunteer only if two fingerprints differ and we have to find out why. Then it is data, with a limit of 20 MB.
- **No workflow at first.** Workflows that start with an issue run with the rights of the repository, and text from an issue that gets into a script is run
  ([docs](https://docs.github.com/en/actions/reference/security/secure-use)). On the computers that GitHub itself provides, its terms forbid work that has nothing to do with building and testing the software
  ([terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#actions)). So they are no place to run searches.
- **Too many people, or a flood of issues:** 32 issues are 32 jobs, so more people cannot do more. GitHub can [limit for a time](https://docs.github.com/en/communities/moderating-comments-and-conversations/limiting-interactions-in-your-repository) who may open issues and comment. The script also counts only logins on a list that
  the owner keeps.

### What a volunteer risks and gives away

- **It is a program from the internet that runs under your own account.** Our releases have SHA256SUMS and a signed statement by GitHub from which source and by which workflow they were built. `gh attestation verify` checks it. That shows that it is our program. It does not show that our program
  is free of mistakes. On a Mac the system warns, because it is not notarised.
- **A job file also comes from the internet.** So it holds names of exposures, versions and checksums, and nothing else. An address, a path or a field that the program does not know is an error.
- **The program loads public files with `curl`** and writes only into its own folder. The instructions use `nice` and `BLOOD_THREADS=2`. To stop: Ctrl-C, and delete the folder. Nothing starts by itself again.
- **Public for ever:** the login, the time and the fingerprint. The report holds no path, no name of the computer and no address. The archive sees the volunteer's IP address, as with any download.

### How rarely must a job be done twice?

- **What a number of reports can show.** If none of `n` reports is wrong, at most about 3/`n` are (95%). After 32 reports that is 9%, after 100 it is 3%, after 300 it is 1%.
- **What agreement proves.** Two equal reports show that nothing went wrong by accident. They do not show honesty: one person can have two accounts, although [GitHub's terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) allow a person only one free account, and one more for a machine. Only an answer
  that we know and they do not shows that.
- **What spot checks do.** Whoever makes up every report is caught by the first one that is checked. If one job in ten is done again by chance, that takes at most 29 jobs in 95 of 100 cases. If one in four is checked, it takes 11.
- **What they do not do.** Somebody who makes up only one report in ten gets through 30 jobs in 74 of 100 cases, if one in ten is checked. So spot checks find people who always cheat, and not single bad reports. For a search in which one bad report matters, everything has to be done twice.
- **So:** everything twice for each person's first five jobs, then one in ten by chance, without telling which. That is 10% more download and not 100%. After 300 reports without a wrong one, one in twenty is enough.

### What would the archives notice?

One job for each volunteer each day, each job done once:

| Volunteers | Roman: GB a day | Roman: requests a second | Radio, one set a week each: MB/s all day |
|---:|---:|---:|---:|
| 10 | 20 | 0.2 | 1.6 |
| 30 | 61 | 0.6 | 4.8 |
| 100 | 202 | 1.9 | 16 |

A Roman job asks for 1,634 pieces **[m]**. Amazon says that its storage answers at least 11,000 such requests a second for one folder ([AWS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html)) **[s]**. The whole of
Roman, 16 detectors done twice, is 65 GB. Nobody will notice.

Radio is another matter. A hundred volunteers with one set a week would take 16 MB/s all day from a university's server, and 32 if each set is searched twice. That is most of what one of our computers got when it was alone. It needs a yes. Until Breakthrough Listen names a number, all volunteers
together should stay below 10 MB/s, a quarter of what one computer got.

**An index is a small service, and one has to reckon with a single user overloading it.** On 2026-12-30 the archive's index got some 270 questions from our address, between about 10:00 and 11:30 UTC. The reviewer of this note sent about 220 of them, nearly all small, from 10:43 to 10:52, for a time two at once. We sent 51, one or two at once.
The last ones asked for up to 10,000 raw files each. Three of those answers took almost two and a half minutes, and we broke four questions off, the longest after 2 minutes and 37 seconds. After 11:26 the index answered nothing more, and at 11:31 its web page did not either **[m]**. The files themselves are on another server, which went on answering.
**Whether it was us, we do not know.** But a volunteer's program never asks the index. The job names every file, and the program makes the address from the name, always for the same server.

## Can a radio job be a piece of the band?

Yes, but it costs more time than one would think, and it moves the judging to somebody else.

- **Pieces can be fetched.** The archive answers a request for 16 ranges at once. We fetched one stretch of 3 MHz of one scan, 51 MB in 15.6 s, and got the bytes that are in the whole file **[m]**. The positions of the ranges should be in the job: to find them
  takes 101 reads all over the file.
- **Tones are the same.** All 8 tones that the search of the whole band lists from 1620 to 1623 MHz are in the report of the piece, with the same frequency, drift and S/N **[m]**. Two pieces that overlap, of 12 and of 24 MHz, have the same 6 tones where both
  have data. At the edges tones are lost or change in the last 0.2 MHz, so a job needs one coarse channel
  more on each side ([ADR 0004](../adr/0004-radio-noise-is-local.md)).
- **Checks are not the same.** `lookalikes`, `false-alarms-nearby`, `known-transmitters` and `echo-in-the-recorder` came out differently in the piece **[m]**, because they compare with the rest of the band. They have to be made again for the whole star.
- **Pieces list more.** A report lists at most 100 tones that only three scans added up show. The piece with Iridium's satellites lists 98 for its 3 MHz, where the whole search has room for 8 **[m]**.
- **Pieces take longer**, because in a piece the program measures everywhere what it misses. Four quiet pieces took 191 s of processor time each, and a piece of the whole search 23 s on
  the same computer **[m]**. So a search in pieces is the search with completeness in every place, whether one wants it or not.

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

## What has to be built for the later steps

The steps for the pictures are in the ADR. These wait until they are needed. Each is about one small pull request.

**For searches at home**

1. `roman --job FILE`: exactly the exposures, file versions and lists that the file names, or an error. Everything else in the file is refused.
2. `fingerprint`: as [above](#the-fingerprint-byte-by-byte).
3. The release workflow runs one small job on Linux and on a Mac and compares the bytes, so that a new version cannot break this unnoticed.
4. The list of jobs, the instructions, the form for the issue and the script that reads the issues. Then a dry run with 200 exposures on three computers of ours: a Mac, Linux with Intel and with AMD.

**For radio, if Breakthrough Listen says yes**

1. A job stops if a list of satellite orbits is missing.
2. A search of a stretch of the band. The job names each file, the ranges in it and their SHA-256, so that nobody has to ask the archive's index. It can measure completeness in every place.
3. The checks that need the whole band run once more over all pieces of a star.
4. A check that explains more of the tones that only three scans added up show, about 2,000 for each set. Otherwise more searches only make a longer list.

BOINC makes sense from then on, not before.

## What we could not find out

- Whether Breakthrough Listen agrees to any of this, and how much its server can take.
- How many people would come, how long they stay, and how long a look at a dip takes. The 30 s are a guess.
- How well people do on faint, real light. That is what the pilot is for.
- Time and memory of a Roman job with 200 exposures on a small computer. We measured 48, to keep the download small.
- Whether STScI keeps old versions of its files, and for how long.
- Whether other Roman programmes watch one field long enough.
- Whether crowded scans and Roman give the same report on an AMD processor too. That computer was busy, so it only had the small job.

## How to get these numbers again

**The sets.** [A short script](../../tools/check/count_radio_sets.py) counts them from a folder with the answers of the archive's index. It asks nobody for anything.

**Please do not ask the index for such answers again without asking Breakthrough Listen first.** We got ours on 2026-12-30 with 17 questions for the HDF5 files of Green Bank, each for a slice of time, one after the other, in 5 minutes. Two of the answers were cut off at 10,000 files, so we asked for these slices again in halves. Our folder holds the same files in 28 answers, because we sorted
them anew into slices of 100 days. Later that night the index stopped answering ([more](#what-would-the-archives-notice)). The answers are 36 MB and not in this repository. **So a reader cannot repeat the count today**, and has to take the table from us and from the reviewer, who read the index with another script.

**The same report on two computers**, from the released program. The six scans are those that `verify` fetches:

    BLOOD_THREADS=1 ./the-search radio SCAN1 SCAN2 SCAN3 SCAN4 SCAN5 SCAN6 --json | shasum -a 256
    BLOOD_THREADS=1 ./the-search roman 1018 --detector 1 --exposures 48 --json | shasum -a 256       # 590 MB

`made` holds the date, so run both on the same day or leave it out. `tools/check/cut_scan.py` cuts a stretch out of a scan without changing a stored byte. The pieces above are the stored chunks 102 (Iridium), 117 (GPS) and 163 to 166 (quiet) of the six scans of
Wolf 359 of 2016-05-24. The two variants of the program differ from version 0.4.1 in one number each: `max_steps` in `cli/main.blood` (1568 for 392) and `BENDS` in `radio/together.blood` (7 for 3). They were timed with one thread on the Mac, on the six scans of Voyager 1 (65 s with the released program) and on the piece with Iridium's satellites
(163 s). The wide one hides only a quarter as many simulated tones in a stretch, because each needs more room.

**The dips.** All numbers about them come from `roman-1.json` and `roman-2.json` of the release [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5) and from [OGLE's lists](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/). A dip touches an end if its middle, plus or minus half of its length, comes within 4 minutes of the first or last exposure of its run.
