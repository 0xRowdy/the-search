# 0005: How a radio tone is explained away

Nearly every tone a telescope records comes from people. Three five-minute scans of the star Ross 128 at 1.0
to 1.9 GHz hold about 453,000 signals above S/N 8 (Green Bank, 2016; the files are listed below). So the value
of the radio channel lies in its checks, and in what it says when a check could not run.

**One signal, not many lines.** A transmitter that carries data fills a block of channels with lines. Lines
are one signal if the areas they fill touch for at least half the scan. Lines that cross at a wide angle stay
apart, so that interference does not swallow a tone that drifts through it. Lines that cross at a narrow angle
do not: see the limits below.

**One transmitter, one drift.** In each scan of the target a tone has to be where its drift puts it. A line of a broad signal hardly
tells that drift, because the brightest one may cross the signal from side to side. In SIMULATED bands of noise, 100 to 1000 Hz wide, in the
scans of Ross 128, it was wrong by 0.84 of the width per scan in the middle case and by up to 1.1 in nine of ten. But 94% of the signals lay
inside the band that was put in (1511 scans, from a build that also prints each signal). So the drift of a broad signal is as uncertain as the
signal is wide, but its place, from edge to edge, is known as well as that of a thin one. And all steps have to fit one drift, so
each sighting narrows down where to look for the next. Before, every step had room for the breadth twice, in the drift and in the place, and began
anew. Then bursts that had nothing to do with each other passed for one track. When we listen elsewhere the room is still the wide one: there
it can only make a copy likelier.

**Elsewhere means on the same track.** For each scan that points away from the target we listen along the
track of the tone, more weakly than the search itself does. The scans are judged one by one, together by their
chances (Fisher's method), and added up along one path, because a copy too weak for one scan shows in three.
Quiet means quiet with everything on the track counted. If the track is loud only because another signal
crosses it, the check is `NotRun`: it could be a copy or not. A line that disappears without the samples it has on
the track is no other signal. It is a copy too short to show how it drifts.

**Not heard is not silent.** If dropped data or other signals take a quarter of the track, the check is
`NotRun`. A stretch of band that lost a quarter of its spectra counts as dropped. If it lost fewer, the others are
used, as if the lost ones had never been taken: they get the level of the noise, which adds nothing to any sum, and
the noise is measured on what is left. The report says how much was left out, because what was only there then was
missed. Data counts as lost where 8 or more samples side by side are equal.

**Nor is a scan that could not have heard it.** A tone of S/N 20 in 30 minutes has 8 in 5 minutes and less than 3 in one.
So we work out the S/N the tone would have elsewhere, from its S/N on the target and the length, the noise and the lost data
of each scan. More noise than on the target counts against a scan. Less does not count for it, because the
receiver may have been turned down, and the tone with it. If that S/N would be missed more than once in 100 times, the check
is `NotRun` and the report gives the numbers.

**One turn away proves nothing.** A transmitter that stops for good, or for one scan, while the telescope looks elsewhere does
what a tone from the target does. So the target has to be seen, left and seen again at least twice, and the tone must be loud
enough to be heard elsewhere even without the scans of any one turn away. Scans that overlap in time are refused: two
recordings of one moment are one sighting.

**Where the receiver is not known to hear, a tone stays open.** Green Bank's L-band receiver hears 1.10 to 1.90 GHz, but for a filter from
1.20 to 1.34 GHz, and its files hold 1.02 to 1.93. A tone in the rest may have come in behind the receiver, and then it is not from the target.
Such a tone is followed as any other, and the check `through-the-receiver` is `NotRun`, so it cannot reach `FollowUp`. If only three scans added up show
it, it comes after all others in their list ([0007](0007-three-scans-added-up.md)).

It is not `Explained`, because a filter weakens and does not shut out, and nobody has measured how much S/N a signal loses in it. The power
recorded there does not tell. In the first spectrum of Ross 128 it is 185 times less at 1270 MHz than at 1350, but the noise that comes in
before the filter is weakened together with the signal, and S/N is their ratio. The loss depends on how much of the noise recorded there was
added behind the filter. It can be anything from nothing upwards. So a signal from the star could be in there, and `Explained` would hide it.

Nor can we say what is missed there: no simulated tones are added, and the completeness and the powers beside it are for the rest. Where the
receiver hears there is no such check. That a tone lies there does not show that it came through the receiver, so `Survived` would say too
much. If the receiver is not in our table, or the band could be from two, the report says that it is not known.

**Copies elsewhere in the band.** Electronics put copies of a tone at other frequencies, and that is what
unmasked blc1 ([Sheikh et al. 2021](https://arxiv.org/abs/2111.06350)). We look for signals that move as the
tone does, by as many hertz, in proportion to their frequency, or mirrored, and that are also there when
pointing elsewhere. They may be right beside the tone, and broader than it. At least three scans must agree, and
more of them than if the signal stood still, because most interference does. If the tone moves too little to tell, the
check is `NotRun`.

**A copy explains a tone only if chance would not.** There are two kinds of chance, and each has to be less than one in a hundred.
If one of them is not, the check is `NotRun`: something fits, so the tone has not survived, and it could be chance, so it is not explained.

- Signals that come and go agree with a tone by accident. How often follows from how many there are close by in each scan.
- One line that lasts, or a family of them, may happen to drift as the tone does. Then it agrees in every scan. More scans do not
  help, nor does counting such lines, because they belong together. What helps is that a tone from far away has a drift of its own, which has
  nothing to do with the band. So we ask how well the band follows 400 other drifts that the tone could have had, evenly spread in their
  logarithm, as many slower as faster, and at most as fast as the search goes. The tone is explained only if at most three of them do as
  well as its own. That is right about 99 times in 100 if the tone could as well have had any of those drifts. If tones and interference
  keep to the same narrow range of drifts it is wrong more often: for up to 5 tones in 100 in simulated bands where both have 0.05 to 0.15 Hz/s.

Lines that stand still are left out before this, or something would fit every slow tone in a crowded band.
[Research note 09](../research/09-copies-by-chance.md) has the measurements.

The search has to find a copy by itself in three scans, and in a short scan only a strong one is found. A copy may also be off
during one turn away, as the tone may. So copies are ruled out only if three scans remain, one of them elsewhere, that each give a
tone 0.9 of the S/N it has in the longest scan of the target, whichever turn away is left out. That is 0.81 of the spectra, if the noise is
the same. And in one of the three the track has to be more than five channels, for a thin tone, from its place in the scan elsewhere:
until then a copy looks like something that stands still. If there are no such scans, the check is `NotRun` and says how strong a copy
would have to be, if any strength would do.

**How a copy comes and goes is not compared with the tone.** We tried it: a line that stays as loud elsewhere cannot be the source of a tone that is there only at the star. But two lines of one clock change so much against each other that the rule has to allow a scatter of 0.85 (ln),
and then a steady line still fits a SIMULATED tone with S/N 70. In whole bands none of 503 such tones would pass. With 0.4, the least that keeps blc1 explained, only 16 would, because so many signals are there that some come and go in the same way. The rule had its bar before it had its numbers, failed it, and is
not built ([note 24](../research/24-copies-by-strength.md)).

**A tone too weak cannot rule copies out.** Each of those three scans has to find a copy that is as loud as the tone, 99 times in
100 for all three. With equally long scans that takes S/N 11.1 in each. Below that the check is `NotRun` and gives the numbers. The first version asked only
for the 0.9, which is a ratio. So a tone of S/N 9 in each scan could survive beside a copy just as loud, and in 4.6 of 100 SIMULATED cases it did
([issue 163](https://github.com/0xRowdy/the-search/issues/163), `tools/check/copy_missed.py`). None of the tones we published up to results-3 had survived this check.

**Bands clear almost nothing.** Only where all transmission is prohibited, as around the hydrogen line, does a
frequency count in a tone's favour. In a band used by satellites, aircraft or the ground the check is
`NotRun`, because we do not know who was there, with the two exceptions that follow. In the bands for deep space a tone is explained by a
spacecraft: the ON-OFF test cannot tell one from a star.

**An Iridium satellite explains a tone only by its own bursts.** Old public lists of orbits say who was up, and we know
which channels each of them has. A list can miss a satellite or put it in the wrong place, so it never says that nobody was up. A
tone is explained if no scan of the target would have shown it without the spectra
where it lies in a burst that is centred on a channel of a satellite above the horizon, moved as its motion moves it, and
if satellites at wrong times hardly ever do as well. That a satellite was up is not enough, because one always is. If anything is left,
or if the tone in those spectra is a line too narrow for a burst of 20 ms, which something else may have sent at the same moments,
the check stays `NotRun`, never `Survived`: a satellite missing from our list must not make a tone look better.
What is left is weighed against noise that is measured in the file, where the fewest bursts are: how far it scatters, and its mean. A line with
nothing on it must get S/N 0 and scatter by 1, however many channels it crosses. That is a test, because we broke it three times. The noise
was worked out from time and width, as if the files held one polarisation. They add up two, and no header says so
([issue 64](https://github.com/0xRowdy/the-search/issues/64)). Its level came from the channels that are lowest, which lies below the mean. And each
spectrum was asked by itself, so where bursts fill the band around the tone, their power passed for noise
([issue 76](https://github.com/0xRowdy/the-search/issues/76)). The first and the last made tones too easy to explain, the second too hard.

**So the spectra of all scans of the target are compared, and a check that cannot tell does not explain.** The receiver's gain drifts by up to
8.7% within a scan, but by the same everywhere from 1610 to 1632 MHz. So the check measures it just above Iridium's band, where hardly
anybody sends, and takes it out. Then the noise at one place is the same in all scans, and bursts can only add to it. The lowest spectra and
those up to 1% above them are noise, and an eighth of all, at least four, have to be. If fewer are, nobody can tell noise from bursts there,
and the check is `NotRun`. The same goes for files that do not hold that quiet band. Of the six tones that satellites alone explained in the
reports we published, one still is, at 1622.140830 MHz.

A first version of this rule compared only the spectra of one scan, and took up to 2% for drift. We had measured the drift in three
scans of one star, where it is 1.7% at most, and wrote it as if it held for all. The review of
[pull request 95](https://github.com/0xRowdy/the-search/pull/95) found up to 8.7% in others. There the rule took the receiver for bursts. The new one
needs a quiet band near by, which not every file has. What it cannot see is bursts that lift nearly all spectra of all scans by the same.

Where channels are too wide to tell a line from a burst, the check is `NotRun` too.
[Research note 07](../research/07-satellites-overhead.md) has the measurements and what the check gets wrong.

**An open tone among Iridium's bursts says that it lies there.** A tone is open if neither chance nor a check explains it, and one check could not run (status `Unvetted`). In this band the search finds a few short bursts on one
steep path and takes them for a tone. Which paths it finds hangs on small changes of the noise ([issue 159](https://github.com/0xRowdy/the-search/issues/159)):

- *Another way to measure the noise.* From version 0.2.0 to 0.3.0, in the scans of four stars, 3 of 17 open tones there stayed, 14 went and 11 came. From version 0.3.0 to 0.4.1 it was the other way round: 11 of 14 stayed, 3 went (echoes, as we know now) and 1 came.
- *A little more noise.* With independent noise added to every sample, so that the noise is 1% stronger, three times. This was done with the scans of Barnard's star from 1.1 to 1.9 GHz and with no others. Of the 5 open tones 1, 3 and 2 stayed, and 0, 2 and 2 new ones came. Of the tones there that only the sum shows
  and that are quiet elsewhere, half stayed (347 of 693 in the three runs), and of those at other places 203 of 240.
- *Steep.* All that each scan shows drift by 94% or more of the most that is searched, 4.12 Hz/s. A steep line covers more of a short burst.

So the report counts the open tones in this band apart, from 1617.775 to 1626.5 MHz, and each of them says that it lies there. If it drifts by nine tenths of the most that is searched, or more, it says that too. Nothing else changes: it
stays in the list, and no check has another answer. Where a tone lies explains nothing, because a star could send there as well. The remark hangs on the place and not on the tone, so a steady tone in this band would get it too.
It says that fast ones there say little, and not that slow ones do: nothing shows that. Slow is up to one channel in a spectrum, 0.16 Hz/s. Of the 231 tones in the band that only the sum shows and that are quiet elsewhere one is slow, and it stayed in all three
runs with more noise ([the review of pull request 229](https://github.com/0xRowdy/the-search/pull/229#issuecomment-8227294014)).

*What the search cannot see there.* Completeness is measured at about eight places, and mostly none of them is in this band. So it is measured at one more, in the middle of it. The report gives that beside the others and leaves it out of its
completeness, which stays what it was. If this place is one of the eight anyway, it counts, and the report says so. Simulated tones of S/N 30 that came back, whether or not the list had room for them:

| Scans of | Up to 1 channel in a spectrum: here | At the 8 other places | Faster: here | At the 8 other places |
|---|---:|---:|---:|---:|
| Ross 128 | 77 of 80 (96%) | 591 of 640 (92%) | 41 of 80 (51%) | 577 of 640 (90%) |
| Barnard's star, 1.1 to 1.9 GHz | 82 of 83 (99%) | 628 of 664 (95%) | 55 of 82 (67%) | 605 of 656 (92%) |

In the scans of these two stars, slow tones are found among the bursts as well as anywhere, and fast ones much less often. The open tones there are all fast. Other scans were not measured for this table, but each new report gives its own numbers. A report also counts a tone as missed if its list has no room for it: for Barnard's star it says 30% of the fast ones here,
against 83% at the other places.

**A GPS satellite explains a tone only by the other lines of its code.** The civil code of each satellite repeats every millisecond, so its power is
in lines 1 kHz apart, some strong and some weak, in an order that is its own. From 10 to 12 satellites were up in each scan we looked at, so a
steady tone from anywhere may lie on a line of one of them. That the satellite is there explains nothing yet. A tone is explained if, in every scan
of the target, three things hold for one satellite that was up:

- *It is where the line is.* The whole signal lies within 100 Hz of the place that the orbit gives. What the search sees of a line of this code is no broader.
- *The other lines say that this one should be that strong.* We measure the 127 lines on each side as the search measures the tone. By them, the
  tone's own line has to have at least half of the S/N that the tone was found with. So a signal that is stronger than the line it lies on is not
  explained. A few loud signals on those lines change little, because we take a weighted median and not a fit.
- *They are its lines and no others.* Their strengths have to follow the code better than the same code turned by any number of lines, 1 to 1022.

Otherwise the check stays `NotRun` and says what was missing. It never says `Survived`: a list can miss a satellite here too, and GPS sends more than
this code. Within 1.1 MHz of 1575.42 MHz it does not run. The lines of all satellites are strong there, so a tone that lies on one is too easily put
down to it.

This is the second version of the rule. A review showed that one loud neighbour, or a signal broader than a line, got past the first. Both were written
down before they were measured ([first](https://github.com/0xRowdy/the-search/issues/77#issuecomment-8140771468),
[second](https://github.com/0xRowdy/the-search/issues/77#issuecomment-8144882264)), but the second after the first had met the two tones that the
check was made for. We put SIMULATED steady tones into cuts of the scans of Ross 128, Wolf 359 and Lalande 21185. The search found 10,790 that no
other check explains, and this one explains none of them. In no star and no kind of tone is the 95% limit above 0.9%.

Two things bound that number. It holds only with scans that point elsewhere. With one scan of the star alone nothing else catches a tone on a
satellite's line. And the cut of Lalande 21185 ends 3 MHz below the carrier, though the check runs nearer to it. [The second
review](https://github.com/0xRowdy/the-search/pull/82#pullrequestreview-6530130184) measured 1.1 to 3 MHz on both sides, and we repeated it: up to
3.4% of the lines there would explain a star's tone of S/N 10. On at most 0.11% nothing is heard elsewhere either, so that no other check would
catch the tone.
[Research note 11](../research/11-tones-from-gps.md) has the measurements.

**Cordless phones have a band of their own, and explain nothing.** From 1920 to 1930 MHz the United States allow unlicensed devices for personal communications
([47 CFR 15.301, 15.303 and 15.323](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15/subpart-D)). The rules name two kinds. Those that send at regular intervals are "typified by time-division voice systems", and the others by local data networks. Each has to look for a free channel and time before it sends, so what is on there changes by itself. In the six scans of GJ 699 of 2016 October 28
494 tones lie there that only three scans added up show ([0007](0007-three-scans-added-up.md)) and that are quiet elsewhere. We looked at the spectra (`tools/check/cordless_phones.py`), and they fit phones of the DECT standard:

- *The time pattern.* DECT repeats its slots in frames of 10 ms ([ETSI EN 300 175-2 V2.8.1](https://www.etsi.org/deliver/etsi_en/300100_300199/30017502/02.08.01_60/en_30017502v020801p.pdf), clause 4.2.1), so its spectrum is a comb of lines 100 Hz apart. That is what is there, in all six scans, also in those
  that point elsewhere. Moved by whole numbers of 100 Hz the spectrum is like itself: 0.15 to 1.0 within 0.3 MHz of the carriers, where 0 is no comb and 1 a perfect one. For 130 Hz it is 0.01 at most.
  Other systems have frames of 10 ms too, and [the review](https://github.com/0xRowdy/the-search/pull/195#issuecomment-8198230922) found weaker combs like that above 1931 MHz. So this alone does not say DECT; the channels do.
- *The channels.* Five carriers of the standard lie in the band, 1.728 MHz apart, from 1921.536 to 1928.448 MHz (its table F.1). The comb is around all five. Half-way between two of them it is 0.00, but for the first two (up to 0.13).
- *The tones.* A carrier with 1,152 symbols in a millisecond is some 1.152 MHz wide, and 477 of the 494 lie within half of that of one. By chance it would be 285. All but two of them stand around three of the five: it is 57, 0, 2, 236 and 182 from the lowest carrier to the highest. 412 stand in 30 groups of four or more within 20 kHz, and in most of these all tones are whole numbers of 100 Hz apart: the
  median agreement is 0.99, where 1 is perfect and chance gives 0.31.

So the band is in the table (`radio/bands.blood`), and false alarms are counted in it by themselves. Of the tones of the sum that are quiet elsewhere, and of those with the roles swapped:

| MHz | Quiet elsewhere | With the roles swapped |
|---|---:|---:|
| 1710 to 2170, one band before | 522 | 200 |
| 1710 to 1920 | 7 | 8 |
| 1920 to 1930 | 494 | 192 |
| 1930 to 2170 | 21 | 0 |

That is at `f669b04`, with and without this band. Six of the 7 below 1920 MHz are the same phones once more: the review found that a loud transmitter near the border of two coarse channels has an echo one coarse channel away ([issue 201](https://github.com/0xRowdy/the-search/issues/201)).

The band changes which 100 tones of the sum are listed, and not only their order. Phones took 44 of the places, and now the last 20, so 24 others are listed instead. It can also change how many SIMULATED tones of the sum count as found, because one that the list has no room for counts as missed.
Since then the rule for borrowed power leaves 42 quiet tones outside of this band (536 less 494, [0007](0007-three-scans-added-up.md)), so phones should take the last 58 places. We have not searched again to see it. No tone has another status. Of the 21 from 1930 to 2170 MHz other checks explain 19, and `false-alarms-nearby` stays `NotRun` for all, because a false alarm as loud could have been missed. Two tones that each scan
shows, at 2000.000001 and 2002.929689 MHz, survive it now, and two other checks explain both.

`known-transmitters` names the phones and stays `NotRun`, because nobody lists which of them were on. To lie in the band explains no tone, and we do not test each one against the comb. One tone that we published in results-2 and results-3 lies there, at 1928.503200 MHz, as `Unvetted`.
In the first scan, and in the second, which points elsewhere, there is a line at each of the 60 places 100, 200, … 3,000 Hz to both sides of it, half of them as loud as the tone or louder, and none half-way between them. Results-4 does not list it.

**A tone near the border of a coarse channel can be an echo.** Green Bank's recorder first cuts the band into coarse channels of 187.5 / 64 MHz and samples
each just often enough ([MacMahon et al. 2018](https://arxiv.org/abs/1707.06024), section 2.2). Its filter is not sharp at the border. So what lies just
beyond one edge of a coarse channel is folded in at the other, and is heard once more exactly one coarse channel away
([issue 201](https://github.com/0xRowdy/the-search/issues/201)). The check `echo-in-the-recorder` asks it of every tone:

- *The borders come from the file.* It has to say that it is from Green Bank and hold a whole number of coarse channels, three at least, each a whole number of
  channels wide. Where they begin the recorder shows itself: it leaves a line of its own in the middle channel of each. We look at up to 16 of them, spread over
  the file. In three quarters of these the middle has to be higher than the 64 channels to each side, with S/N 20 or more. If somebody cut the file inside a
  coarse channel, by 1 channel or by half, the line is not there. If somebody took it out or filled it in, it is not there either. Then the check is `NotRun`. So
  it is for a file with fewer than three coarse channels. What is in the middle of one, such as those of Voyager 1, may be what the file was cut around. And a
  loud line and its echo are exactly one coarse channel apart, so a file that begins at the right place has them in the middles of two. A cut of GJ 411 like that
  made an echo look like a tone of its own ([review of pull request 209](https://github.com/0xRowdy/the-search/pull/209#issuecomment-8207845322)). Three are no
  proof either, but it takes bad luck: of cuts at every possible first channel of a scan, in one scan each of three stars, that review found 6 of three to
  five coarse channels that would pass wrongly, and none of the larger ones that it tried. The check is `NotRun` too for other telescopes, for a source outside the file and for
  missing data. No tone from another telescope can reach `FollowUp` until somebody looks up how its recorder cuts the band.
- *How strong the echo is, is measured in the scan.* No formula gives it: near loud transmitters it is 0.27 to 4.5 times what a filter gives that fits
  elsewhere ([review of pull request 204](https://github.com/0xRowdy/the-search/pull/204#issuecomment-8200827494)). So we compare, sample by sample, the fine
  structure within 2.9 kHz of the tone with that at the source. Noise is folded in like all else, so this needs no loud signal. The tone's own channels are left
  out: a tone must not be put down to an echo because something happens to lie one coarse channel away.
- *It explains a tone only if nobody would have found it without the echo.* For a tone that each scan shows, it is enough if too little is left in one of them.
  For a tone of the sum ([0007](0007-three-scans-added-up.md)) we ask what the search asks: too little is left of the sum, or what is left is no longer there
  each time. The second has to hold whether we take the echo out of all scans or only of those that are mostly echo. Or a scan that is loud by an echo could
  make a weaker one look too weak ([second look at pull request 206](https://github.com/0xRowdy/the-search/pull/206#issuecomment-8205959769)). That a single scan has less than the limit says nothing there. At least half of the S/N in question has to be echo, as for a satellite of GPS, so
  that a real tone just above the limit is not explained by a little help. We count the least that the error of the strength allows.
- *`Survived` means that an echo is ruled out*: the tone would have been found even without the most that an echo can be. That is what the error allows, or, if that is more, 4.5 times
  what the filter gives (but not more than all of the source): the most that anybody has seen in L band, near the loudest transmitters. There the error alone is too small: by it 20 of 97 single
  scans were cleared that hold as much as the filter lets through (the review). If the answer lies between the two, the check is `NotRun`.
- *Farther than 0.4 MHz from a border it is `Survived` too*, and nothing is measured. Less than 7 millionths of a loud line come through there
  (`tools/check/echoes.py loud`). Where the receiver hears there is no check `through-the-receiver`, because that a tone lies there does not show how
  it came in. Here the cause itself is ruled out: we know how loud its echo could be.

*What it says of tones we know.* It explains the three of issue 201, each of which was found in one scan of its star only because of the echo, and four that only the sum shows:

| Tone, MHz | Star | Source, MHz | Scan | S/N there | What the echo adds | At least |
|---|---|---|---|---|---|---|
| 1624.350863 | Ross 128 | 1621.421176 | first | 14.0 | 11.9 | 10.4 |
| 1624.351598 | GJ 406 | 1621.421910 | second | 10.5 | 12.0 | 11.3 |
| 1621.463025 | Lalande 21185 | 1618.533338 | second | 17.7 | 13.9 | 11.5 |
| 1378.487589 | Lalande 21185 | 1381.417276 | second | 12.8 | 11.2 | 11.1 |
| 1536.655452 | Lalande 21185 | 1539.585139 | all three | 15.2, 14.7, 12.1 | 14.9, 14.6, 12.0 | 14.7, 14.5, 11.9 |
| 1542.455006 | Lalande 21185 | 1539.525318 | all three | 16.4, 11.8, 15.6 | 16.2, 11.8, 15.7 | 15.9, 11.7, 15.6 |
| 1548.144954 | Lalande 21185 | 1545.215266 | all three | 9.5, 20.5, 16.9 | 10.9, 21.6, 20.1 | 10.0, 19.3, 18.1 |

It also explains 1624.392404 MHz towards Ross 128, which only the sum shows. Its S/N of 20.5 would be enough without the echo, but 11.6 of the 11.7 in the first scan are echo, so the tone is not there each time.

*How many real tones it explains wrongly.* We took three neighbouring coarse channels at ten places in the scans of these stars and added 100 SIMULATED tones to the first two of each, with S/N 5.5 to 20 in each scan of the target
(`tools/check/echo_tones.py`). What lies around the border between these two is heard once more at the outer edges of the pair, and there we put 80 of the tones. The borders are at 1747.559, 1621.582 and 1454.590 MHz
(Ross 128), 1688.965 and 1621.582 (GJ 406), and 1806.152, 1618.652, 1545.410, 1539.551 and 1381.348 (Lalande 21185). Six of them have loud transmitters beside them, all but 1806.152, 1747.559, 1688.965 and 1454.590:

| From the nearest border | Found | Explained | Left open |
|---|---:|---:|---:|
| less than 60 kHz | 65 | 0 | 16 |
| 60 to 160 kHz | 123 | 0 | 14 |
| 160 to 400 kHz | 287 | 0 | 6 |
| farther | 122 | 0 | 0 |

So it is less than one in a hundred beside these borders (none of 475), and none farther away, where nothing is measured. Beside the loudest transmitters it can be more: of 1,198 SIMULATED tones on the paths of loud echoes at 1557.129 MHz (GJ 406),
which only the sum shows, 21 were explained that the search would have listed without the echo, and 15 of 2,395 at 1551.27 MHz (GJ 406 and Ross 128). Most have S/N just above the limit
([review of pull request 209](https://github.com/0xRowdy/the-search/pull/209#issuecomment-8207845322)). To see rarer cases, we asked the check alone about 33,960 SIMULATED tones in the same places, most of them
just above the limit. It explained 7: three on the path of an echo by chance, and four where the echo was measured too strong. It left 2,657 open: 22% of those less than 60 kHz from a border, 14% from 60 to 160 and 2% from
there on (the code is in [pull request 206](https://github.com/0xRowdy/the-search/pull/206), which still explained 8). An open check keeps a tone from `FollowUp`. That is the price of a `Survived` that rules an echo out: with the error alone as the limit 1,403 of
34,275 were open.

*In S band.* Before [issue 208](https://github.com/0xRowdy/the-search/issues/208) we took the borders from the frequency of the first channel: divided by 187.5 / 64 MHz it is a whole number and a half in L band, and for Voyager 1 in X band. The two S-band files of the
public archive that we looked into, one of GJ 699 (57689_78091) and one of GJ 411 (57660_50750), begin 0.2 of a coarse channel from there, so every tone in S band was left open. What we know of S band, all of it from pieces of these two files (`tools/check/borders.py`):

- The line is in the middle of each of the 22 coarse channels that we looked at, with S/N 2,999 or more in a single spectrum. In L band it is so in all 924 of three scans, with 142 or more. 1 or 2 channels after it nothing has more than S/N 5.
- The filter does the same. What the noise on the two sides of a border has in common, one coarse channel apart, shows how much is folded in, without any loud line:

| From the border | GJ 411 in S band | GJ 447 in L band | By the filter |
|---|---:|---:|---:|
| 3 to 15 kHz | 0.23 to 0.24 | 0.25 to 0.26 | 0.248 |
| 15 to 40 kHz | 0.24 to 0.25 | 0.22 to 0.24 | 0.235 |
| 40 to 80 kHz | 0.17 to 0.19 | 0.18 to 0.19 | 0.189 |
| 80 to 140 kHz | 0.10 to 0.11 | 0.10 to 0.12 | 0.107 |
| 140 to 220 kHz | 0.03 to 0.04 | 0.03 to 0.04 | 0.034 |
| 220 to 350 kHz | 0.00 to 0.01 | 0.00 to 0.01 | 0.004 |

- The check gives an answer. We added 300 SIMULATED tones around the border at 2249.121 MHz to three coarse channels of one scan of GJ 699, which stood in for all six. The search found 237. Of the 186 within 0.4 MHz of a border none was explained and 5 were left open. Asked alone about 3,453
  tones there, the check explained none and left 133 open.
- We have not seen the echo of a loud transmitter in S band: near the eleven borders of GJ 411 around its numbers 156 to 165 there was none. That an echo is up to 4.5 times as strong as the filter gives, we know from L band only.

*Whether `Survived` is right.* In the 18 scans, from 1522 to 1569 MHz, we looked where the echoes of lines fall that do not drift, have S/N over 1,000 and are the loudest within 200 channels, and found something with S/N 10 or more in 662 places. Taken as single scans, the
error alone cleared 7 of them, among them S/N 28,179 at 1536.428603 MHz. The wider limit clears one, 1542.167869 MHz in the third scan of GJ 406: S/N 402, where the filter gives 0.3. That is a line of its own. Of lines that are chosen in another way, up
to 40 on each side of a border with S/N over 1,000 on the path, it clears 14 of 1,358, nearly all of them at 1545.09 to 1545.10 MHz, and each has at least 11 times what the filter gives
([second look at pull request 206](https://github.com/0xRowdy/the-search/pull/206#issuecomment-8205959769)).

What it cannot do:

- Beside loud transmitters the strength is wrong more often than its error says. [The review](https://github.com/0xRowdy/the-search/pull/206#issuecomment-8203937113) followed random paths. In Iridium's band 8 of 101 echoes that should have S/N 5 or more were at least 3 below
  the least that the error allows, and 15 of 5,052 elsewhere. In five of the eight a burst with S/N 30 to 158 in a single spectrum has no echo at all, where the filter lets 27 to 71% through. One of these is an echo itself, and an echo has no echo. Why the others
  have none is not known. For a real tone this matters little: a SIMULATED one of S/N 10 on such a path was explained in 11 of 54,000 cases in Iridium's band and in 38 of 202,500 elsewhere, for one scan. The first three tones in the table lie in that band; what is there fits what the echo gives.
- If there is only noise beside the tone, the strength is known to a factor of up to 4. Then the first number in the text, as in "adds S/N 6.7 (6.2 to 29.0)", is the low end and not the best value. The echo of a loud tone in a quiet band mostly stays open for that reason.
- A tone of its own on the path of an echo is taken for the echo if the echo is the louder one. If not, it mostly stays open.
- The strength changes with the distance from the border, by up to 7% within the 2.9 kHz. At 1548.144954 MHz it makes the echo up to a fifth louder than all that is there.
- The source has to be in the same file. If a scan comes in several bands, a source in the next one leaves the check `NotRun`.
- The completeness beside a null result counts tones that are found, with or without this check. How far they get, the ceiling says: its SIMULATED tones are asked too.

**Does interference pass the same test here?** With the roles of target and elsewhere swapped, `off-source` can pass nothing that comes
from the target. So what passes is a false alarm, and `false-alarms-nearby` gives both numbers for the band around each tone. The
reasons for each choice:

- *What it means.* Take a transmitter that goes on and off by itself, and scans T o T o T o. Run backwards, "on in each T and off in each o"
  is "on in each o and off in each T". So if it does not care where the telescope points, and neither dies away nor builds up, the one
  is as likely as the other, however long it stays on. If its odds of being on halve from each scan to the next, it is heard only on the target
  8 times as often as only elsewhere, and a cadence always begins with the target. This needs as many scans of each, in turn and equally long. T o T o T is not so: a line that is on in a share *p* of
  the scans is heard only on the target with a chance of p³(1-p)², and only elsewhere with p²(1-p)³. Nor are short scans elsewhere, or
  two places in a row. There the check is `NotRun`. If it said nothing instead, a tone would gain by the loss of the last scan.
- *How wide.* The band of the FCC's table that `known-transmitters` uses, or the gap between two of them. That was fixed before any scan was
  searched, and who may transmit decides what comes and goes there. `FollowUp` can only be reached in a protected band, and a false tone
  could turn up anywhere in one, so all of it counts. The search hides simulated tones in these bands on purpose, and its ceiling says how many of
  them got to `FollowUp` (below). Width matters: within 0.1 MHz of the 14 satellite-phone tones below there is
  no false alarm at all, and within 1 MHz there is one near each of them.
- *One band was added later.* 1920 to 1930 MHz, for cordless phones, was cut out of the gap from 1710 to 2170 MHz after we had seen what comes and goes there. Its limits are those of the regulation and not of the tones ("Cordless phones", above).
- *How many.* One is enough. Where fewer than one in 100 cadences has a false alarm, as `evidence.NOISE_P` asks of noise, seeing one is
  that rare too. "As many as on the target" would let more interference by in a busy band, as the table shows.
- *Not `Explained`.* A count says what the band does, not what this tone is, and it would reject every real tone in a
  busy band. `lookalikes` answers `NotRun` for the same reason when chance does as well as the tone.
- *`Survived` is weak.* None seen still allows as many as 3 to be expected (95% limit: Particle Data Group, Statistics, Poisson
  limits), and the report says so. To show that a band is quiet to 1 in 100 takes some 300 cadences without a false alarm. If the check were
  `NotRun` until then, nothing could ever reach `FollowUp`, and that would tell a reader nothing about any one tone.
- *A scan that hears less.* A false alarm has to be found by itself in each scan elsewhere. If one as loud as the tone would be missed in the weakest of them more than once in 300 times, the check is `NotRun`. That is the limit
  that `lookalikes` has for a copy: in three scans that hear equally well it is S/N 11.13 in each, and then 99 in 100 are counted (`tools/check/copy_missed.py`). Up to version 0.4.1 it was enough that one *should* have S/N 8. Of
  those as loud as a tone of S/N 9 only 57 in 100 are counted ([issue 170](https://github.com/0xRowdy/the-search/issues/170)). Weaker ones can be missed, and the report says from which S/N on nearly all count. We do not ask for scans that hear equally well: in the
  cadence of Voyager 1 the levels differ by a factor of two, and that cannot be told from more noise. What this limit costs stands below.
- *Tones that only three scans added up show* ([0007](0007-three-scans-added-up.md)). They are compared with every false alarm in the band: those that each scan elsewhere shows by itself, and those that three scans elsewhere show
  only together. Tones found scan by scan are compared with the first kind alone, as before. Nearly all tones of the sum are close to the threshold, where noise hides many false alarms as loud, so few of them can get `Survived`.
- *Only `off-source` is asked.* A false alarm that another check would explain counts too, which errs on the side of caution.
- *One that nobody can judge is enough as well.* With the roles swapped, a tone can be there each time the telescope pointed elsewhere, while in a scan of the target data are missing on its track or
  another signal crosses it. Then nobody can tell whether it was gone at the target. If it was, it is a false alarm. So one of them in the band gives `NotRun`, with a reason and a number of its own. Up to version 0.4.1
  such a tone counted on neither side ([issue 158](https://github.com/0xRowdy/the-search/issues/158)), and we could not show that this lets no interference through. The number for the target leaves such tones out, and it decides nothing.
  For tones of the sum it is the same: with the roles swapped 162 of the 817 for Barnard's star from 1.1 to 1.9 GHz are such tones, and 184 of the 908 at the star itself. The report gives these two numbers as well.
- *The check and the control do not count quite alike.* For tones that each scan shows, the check also takes those that the scans of the target would show too faintly to be sure. The control does not, and nor does the check for tones of the sum, because nearly all of those are that faint. In results-5
  there is none: all 31 that nobody can judge lack data or are crossed by another signal.
- *The report says where no tone can pass.* One false alarm, or one tone that nobody can judge, keeps every tone in its band from passing, however loud it is. Such a band is searched like the rest, and tones there are listed by the same rules. But the search cannot tell them from interference that comes and goes
  with the telescope. The report names these parts of the band, with the reason, and says how much of the band they are.
- *Tones that belong together.* Lines of one broad signal count one by one, so the numbers can be compared with the tones in
  the report. The outcome does not depend on it, because one is enough.

What each rule costs, by Poisson's distribution, if as many false alarms are expected on the target as elsewhere:

| Expected in the band | Cadences with a false tone on the target | "One is enough": it still survives | and a real tone gets `NotRun` | "As many as on the target": it still survives | and a real tone gets `NotRun` |
|---:|---:|---:|---:|---:|---:|
| 0.01 | 1.0% | 1.0% | 1.0% | 1.0% | 1.0% |
| 0.1 | 9.5% | 8.6% | 9.5% | 8.7% | 8.7% |
| 0.3 | 26% | 19% | 26% | 20% | 20% |
| 1 | 63% | 23% | 63% | 35% | 35% |
| 3 | 95% | 4.7% | 95% | 42% | 42% |
| 10 | 100% | 0.0% | 100% | 46% | 46% |

So the check says little about a band where interference comes and goes once in ten cadences, and much about one where it does so all the time. A
real tone loses nothing by it outside the protected bands, because it cannot reach `FollowUp` there anyway.

- *Simulated cadences*, 240 of each kind, with lines that go on and off at random (`tools/check/false_alarms.py`). With 0.3, 1 and 3
  expected, 64, 160 and 223 cadences had a false tone on the target, and 55, 58 and 11 had one that still survived. Both counts were those put in for 64, 152 and
  197 of them. In the rest the search missed some of the lines. These are six runs of 40 for each kind, with seeds 1 to 6:
  `python3 -I tools/check/false_alarms.py bin/the-search FOLDER EXPECTED 40 SEED`.
- *The same cadences, counted again* on 2026-12-31 ([issue 60](https://github.com/0xRowdy/the-search/issues/60)). The program of then (927c53a in [#56](https://github.com/0xRowdy/the-search/pull/56)) gives these nine numbers again. Commit 8b10871, with the
  radio search of 0.7.0, gives 64, 159 and 223 with a false tone, 55, 58 and 11 with one that still survives, and 64, 152 and 202 with both counts as put in.
- *A new draw* of 240 each with 1 and 3 expected, seeds 11 to 16 and 31 to 36, and the same commit 8b10871: 159 and 231 with a false tone, 57 and 9 with one that still survives, 152 and 215 with both counts as put in. That is within chance of the first
  draw: the smallest of the six p-values is 0.026 (Fisher's exact test).
- *Simulated tones in the real scans of Ross 128.* In the protected band, 1400 to 1427 MHz, 161 of 240 with S/N 20 were followed and quiet elsewhere. There is
  no false alarm in either role, and all 161 survived with the limit of then, S/N 8 in the weakest scan elsewhere. Among the satellite phones, 1617.8 to 1626.4 MHz, it was 52 of 240, and with S/N 40 109 of 240. All of them
  get `NotRun`, and none is rejected by the count.
- *Such tones with the limit of now.* These are not the 240 of then but a new draw, put in with `tools/check/add_tones.py` from 1400.2 to 1426.8 MHz (seed 20). Half drift by less than 0.16 Hz/s, half by up to 3.9 Hz/s, which spreads
  them over several channels. Again there is no false alarm in either role, and no tone that nobody can judge:

  | S/N | Followed and quiet elsewhere, of 240 | `Survived` if S/N 8 were enough | `Survived` now | Of the slow half | Of the fast half |
  |---:|---:|---:|---:|---:|---:|
  | 15 | 119 | 119 | 51 | 51 of 115 | 0 of 4 |
  | 20 | 134 | 133 | 119 | 116 of 116 | 3 of 18 |
  | 30 | 170 | 168 | 141 | 116 of 116 | 25 of 54 |

  This band is protected, so here a tone that loses `Survived` loses the chance of `FollowUp`. At S/N 20 that is 14 of 134, all of them fast. That fewer are followed than the 161 of then can come from the other tones or from the rules since then. We did not measure which.
- *The real scans, 1024 to 1926 MHz.* From 1610 to 1626.5 MHz, the band of the satellite phones, 14 tones pass only on the target and 21 only
  elsewhere. That is 8 and 15 if lines closer than 1.5 kHz are one signal. All 14 get `NotRun`. One other tone passes, at 1555.5 MHz, with none elsewhere
  from 1518 to 1559 MHz. That is no more than chance allows, and satellites transmit there too, so it stays `Unvetted`. No status changes.
- *Since then* the search no longer makes lines of nothing where it takes a bright one out ([0004](0004-radio-noise-is-local.md)), which it
  did among those bursts. The tones counted above and below are from before. In the same scans it is now 5 tones and 9, or 4 signals and 7,
  and none at 1555.5 MHz in either role. All 5 still get `NotRun`. The 5 are one draw: with the noise blocks 256 or 512 channels earlier it
  is 10 and 9, or 3 and 10, and mostly other tones. The raw samples hold the power of all 5, nearly all of it in one to three of 16 spectra.
  So none looks like a steady tone. Two that the raw samples support are gone. The lines at 1625.300 MHz are still found, but not on one track.
  At 1555.5165 MHz another line takes the samples in the third scan.
- *Then all steps had to fit one drift* (above), and it is 3 tones and 1. Of the 14 between 1617 and 1632 MHz, 2 of 5 on the target and 3 of 9
  elsewhere were followed only because they were broad. In most of the others each step by itself was near enough for a thin steep line, but the
  two do not fit one drift. In all, 59,977 tones are followed, not 61,861. Two thirds of those lost are thin lines that hardly drift, nearly
  all in the bands of satellites, and move by 6 to 14 channels more in one step than in the other. The three that pass get `NotRun`.
- *This too is one draw.* With the noise blocks 256, 512 or 768 channels earlier it is 7 and 4, 2 and 6, or 5 and 6. Over these four draws for Ross 128 and four for
  Barnard's star, 62 tones on the target became 34, and 70 elsewhere became 35. So the rule takes away about half.
- *Since the noise is measured around each channel* ([0004](0004-radio-noise-is-local.md)), no block is left to move. For Ross 128 it is 3 tones and 4:
  1619.361106, 1619.528069 and 1624.350863 MHz, and none of the three from before. Bursts lie along them all, and where one line passes a limit in one scan,
  a tone comes or goes. All three get `NotRun`.
- *One tone that should go stayed until then.* The first signal of 1623.798 MHz was 193 channels broad, so its drift could be almost anything. Its places fit
  only 439 to 487 steps in a scan, and we search at most 392 ([issue 75](https://github.com/0xRowdy/the-search/issues/75)).
- *A tone also has to keep its frequency.* Of SIMULATED thin tones that are off by 6 Hz from scan to scan, 4 parts in 10⁹, 173 of 240 come back, before 197.
  Steady ones all do that did before, 203 of 240. So a transmitter whose clock wanders is the real tone that this rule loses. Completeness counts only steady ones.
- *What the search finds there are bursts, and most at the edge of its range.* 32 of the 42 lines of those 14 tones get stronger in the raw samples if they
  are steeper than the 392 steps we try. The steeper a line, the more of a short, wide burst it covers.
- *SIMULATED signals, broad and thin, in the same scans* (`tools/check/broad_signals.py`), 960 in each band, 0 to 1500 Hz wide, S/N 12 to 40: in the protected band
  610 come back, before 611. Among the satellite phones it is 215 both times, and tones where nobody put one are 16, not 32. Of those
  1500 Hz wide 33 of 240 come back, before 34: too little of such a band is seen in each scan.
- *The same signals, since the noise is measured around each channel* ([0004](0004-radio-noise-is-local.md)). The counts above are from version 0.2.0. A new run of it gives
  them again: 610 in the protected band, and 216 among the satellite phones, from a slightly narrower cut. Now it is 601 and 232, and of those 1500 Hz wide 32 of 240 and not 33.
  What the protected band lost are mostly the signals shaped like a bell and 1000 or 1500 Hz wide: 9 of 64 come back, not 20. Tones where nobody put one are 0 in the protected band, before 1,
  and 15 among the satellite phones, before 12.
- *How firm the counts are.* For Voyager 1 in 2020 they are 3 and 0, as with turboSETI. Among the satellite phones it hangs on details which tones a search
  finds. If ours does not look again behind what it has found, it has 6 and 9. A plain sum along every line, written without our code
  (`tools/check/on_off_counts.py`), has 35 and 22, and hardly the same ones: 1 of our 14 and none of our 21. Both
  are too high. It keeps one line for each channel, so a copy beneath a brighter line passes for silence, and a reviewer who summed along the same
  tracks found 9 and 4 of them loud on the other side. Where the scans are cut matters too: from 1615.7 to 1627.4 MHz ours are 12 and 20.
  All of these find that the band fools a search in both roles. None confirms a number.
- *What the count cannot see.* Interference that depends on where the telescope points, and comes in from the side. The target is one place, and the others are
  often three. A transmitter that never stops and is heard from one place in ten is heard only on the target 81 times as often as only
  elsewhere (0.1 × 0.9³ against 0.1³ × 0.9). So no false alarm elsewhere does not mean none on the target.

**What the two stricter rules cost.** Fewer tones get `Survived` for `false-alarms-nearby` since false alarms as loud have to be counted nearly all (issue 170), and since one that nobody can judge is enough (issue 158).

The first alone, in SIMULATED scans that all hear equally well, 344 tones of each strength in the longest scan with the drifts that completeness uses ([the review of pull request 222](https://github.com/0xRowdy/the-search/pull/222#issuecomment-8221744354)):

| S/N | Followed and quiet elsewhere | `Survived` before | With the limit of now |
|---:|---:|---:|---:|
| 15 | 162 | 162 | 20 |
| 20 | 194 | 194 | 169 |
| 30 | 235 | 234 | 204 |

Both, in the real scans of results-5, for the simulated tones of all strengths at the eight places where completeness is measured. Counted are those that came back scan by scan, from a build that prints each of them. The outcomes are worked out beside the program from what it prints:

| Scans of | Came back | `Survived` in version 0.4.1 | With the limit of now | And one that nobody can judge is enough | Bands where only this lets no tone pass |
|---|---:|---:|---:|---:|---|
| Ross 128 | 4,394 | 3,486 (79%) | 2,658 (60%) | 2,658 (60%) | none |
| Barnard's star, 1.1 to 1.9 GHz | 4,688 | 4,200 (90%) | 3,307 (71%) | 3,307 (71%) | none |
| Barnard's star, 1.8 to 2.7 GHz | 4,648 | 3,464 (75%) | 2,709 (58%) | 2,709 (58%) | none |
| Wolf 359 | 4,442 | 3,820 (86%) | 2,959 (67%) | 2,705 (61%) | 1164 to 1300 and 1518 to 1559 MHz |
| Lalande 21185 | 4,337 | 3,361 (77%) | 2,655 (61%) | 2,196 (51%) | 960 to 1164 and 1559 to 1610 MHz |

The limit costs weak tones most: at S/N 15 24 of 412 keep it for Ross 128, at S/N 20 424 of 518, at S/N 70 978 of 992. The second rule costs whole bands or nothing. In the bands of the table every tone gets `NotRun`, however loud it is. They are searched all the same.
All that it costs for Wolf 359 is at one of the eight places, 1529.3 MHz, where 254 of 419 had `Survived` and none has it now: with the roles swapped three tones come up from 1518 to 1559 MHz, nobody can judge any of them, and so no tone in that whole band can pass.
For Lalande 21185 it is two places: 1142.6 MHz, where 437 of 551 had it, and 1611.3 MHz, where it takes the last 22 of 549, those below 1610 MHz.
No tone loses the chance of `FollowUp` by it there: others may send in all four bands, and `known-transmitters` clears a tone only in a protected one.

Lalande 21185 was measured on the parts of its scans that the search reads at these places, not on whole scans checked again. Each part had the same SHA-256 where it came from and where it was searched. What was not copied cannot be unpacked,
and the search ends with an error if it reads it, so a gap cannot pass as quiet sky. For Barnard's star from 1.1 to 1.9 GHz such parts gave the same answer as the whole scans, byte for byte. In all five searches the tones that came back, together with those for which the list had no room, add up to the completeness in results-5.

False alarms that can be judged keep every tone in their band from passing too, and did so before. In how much of the band no tone can pass, however loud it is, from the scans of results-5 searched with the roles swapped:

| Scans of | By false alarms | Only by tones that nobody can judge | Together |
|---|---:|---:|---:|
| Ross 128 | 1.8% | 0% | 1.8% |
| Barnard's star, 1.1 to 1.9 GHz | 7.7% | 0% | 7.7% |
| Barnard's star, 1.8 to 2.7 GHz | 14.6% | 0% | 14.6% |
| Wolf 359 | 1.8% | 19.6% | 21.4% |
| Lalande 21185 | 21.4% | 21.2% | 42.6% |

For tones that only the sum shows such parts are much larger, because far more of them come up with the roles swapped: 90.3% for Barnard's star from 1.1 to 1.9 GHz. For the other scans that was not measured, but each new report says it.

**A finer rule that we did not take.** It would count a tone that nobody can judge only if at least one scan of the target shows that it is quiet there. In the scans of results-5 tones could pass again from 1164 to 1300 MHz for Wolf 359, and from 1559 to 1610 MHz for
Lalande 21185. In the two other bands still none could. Nobody has shown that this rule lets no interference through: where no scan of the target can say anything about a tone, it may have been gone in all of them.

**How far a tone gets where nobody may send.** Only there can a tone reach `FollowUp`, because `known-transmitters` clears none anywhere else. The places where completeness is measured are spread evenly over the band and can all miss these stretches. In results-5 they did: none
of the 500 simulated tones that the checks looked at lay in one. So the search hides more SIMULATED tones there on purpose ([issue 162](https://github.com/0xRowdy/the-search/issues/162)), and its ceiling has a line for each strength in each stretch.

- *Where.* In every band of the FCC's table in which all transmission is prohibited, as far as it was searched and the receiver hears it. If that is only a part, tones begin in that part only, and the report names its borders. If the scans do not take turns, no tone can
  reach `FollowUp` anywhere. The report says so, and none are hidden.
- *How many.* As many of each strength as completeness hides at one of its places: about 160 to 180 in scans like those of results-5. The 95% limits of a share are then at most 8 points away from it, if the places are alike. Four times as many would halve that, and take four times as long. They are spread over
  about ten windows of the stretch, not put into one, because interference differs from place to place. If a stretch has fewer windows, each gets more of them.
- *Which.* The same strengths and the same mixture of drifts as in completeness, so that the two can be compared. Every tone goes through every check like the others, against the real scans.
- *What is counted.* How many pass every check of all that were hidden, found or not. The 95% limits are those of completeness: they are wider if the places differ.
- *What is not.* These tones never count in the completeness, because their places were chosen for what they are.

Measured so far on a piece of the scans of Ross 128: 36 coarse channels, 1369.6 to 1475.1 MHz, with tones hidden from 1400 to 1427 MHz. As a check, a script that shares no code with the program put 180 SIMULATED tones of each strength into copies of the same scans, and the program searched those.

| S/N | Hidden | Found | Pass every check | Put in by the script | Pass every check |
|---:|---:|---:|---:|---:|---:|
| 5, 6.5, 8 | 164 each | 1, 27, 70 | 0 | 180 (S/N 8 only) | 0 |
| 11 | 164 | 88 | 0 (0 to 2%) | 180 | 0 (0 to 2%) |
| 15 | 164 | 101 | 0 (0 to 2%) | 180 | 0 (0 to 2%) |
| 20 | 164 | 125 | 0 (0 to 2%) | 180 | 1 (0 to 3%) |
| 30 | 164 | 156 | 5 (1 to 7%) | 180 | 3 (1 to 5%) |
| 45 | 162 | 160 | 29 (12 to 26%) | 180 | 35 (14 to 26%) |
| 70 | 164 | 163 | 76 (39 to 54%) | 180 | 77 (36 to 50%) |

**It is `lookalikes` that holds the loud ones back, and in two whole bands none of them passed.** In this piece, of the 87 with S/N 70 that were found and do not pass, it was that check for all 87, and for 80 of them because matches "could be there by chance". One match in three of the six scans is enough for that. If such
matches held nothing back, at most 156 of the 164 would pass (91 to 98%). In this quiet piece every slow tone has matches: none of 81 that drift by less than 0.16 Hz/s passes, and 76 of 82 faster ones do. In the five reports of results-5 no listed tone that could be compared is without
matches: each of the 600 has at least 10, and in four of the reports at least 45.

So a whole band was searched too: Barnard's star, 1126 to 1876 MHz, with 1,520 SIMULATED tones hidden from 1400 to 1427 MHz. **None of them passes every check**, at any strength.

| S/N | Hidden | Found | Pass every check but `lookalikes` | Pass every check | Fewest matches of one that moves enough |
|---:|---:|---:|---:|---:|---:|
| 20 | 169 | 130 | 82 | 0 (0 to 2%) | 46 |
| 30 | 169 | 159 | 85 | 0 (0 to 2%) | 37 |
| 45 | 169 | 167 | 124 | 0 (0 to 2%) | 42 |
| 70 | 168 | 168 | 167 | 0 (0 to 2%) | 44 |

The whole band of Ross 128, 1024 to 1926 MHz, gives the same: 1,474 were hidden there, 902 were found, and none passes, so none of the 161 with S/N 70 that were found.

Here fast tones are held back as well as slow ones. So we have no sign that any tone could have reached `FollowUp` in results-5, also where nobody may send. That none did says little about the sky. [Note 09](../research/09-copies-by-chance.md#how-many-tones-chance-holds-back) says what the matches are.
The check is not changed by this. What a fair rule would be is a question of its own ([issue 30](https://github.com/0xRowdy/the-search/issues/30)).

In that piece the hidden tones made the search 8% longer (499 s, not 462 s, with three threads; 7% more processor time) and its own memory 4% larger (3.17 GB, not 3.04 GB). In the whole band of Barnard's star, with five threads, it took 11% more processor time (3,438 s, not 3,086 s) and 9% more memory of its own (5.10 GB, not 4.66 GB). By the clock the two cannot be compared, because other jobs ran beside the second. Nothing else in the report changed: not the
tones, their checks and statuses, the controls or the completeness.

**Scans need not be alike.** The scans of Proxima Centauri with blc1 last 30 minutes and those of other places 5.
Two other places come in a row, and each band is a file of its own ([Sheikh et al.
2021](https://arxiv.org/abs/2111.06350)). So:

- Drifts are counted over the same time in every scan of a cadence. How well a scan knows a drift, or a place to
  look in next, follows from its own length.
- When scans are added up, each counts by the square root of its length, as if all their spectra were one scan.
- Which scans point at the target comes from the name of the source in the files, not from every other file. Capitals, spaces
  and underscores do not count: `HIP 123` and `hip_123` are one star. The report lists the names it took for other places.
  It does not compare coordinates.
- A tone is followed inside its band. Copies are looked for in every band given, and the report names the bands.
- For scans of 16 spectra, all equally long, this changes nothing about how a tone is followed or copies are matched. For
  other lengths it does: with 18 spectra an independent reviewer saw `lookalikes` go from `NotRun` to `Explained` for 5 tones in 2 cadences.

Consequences:

- `FollowUp` is hard to reach on purpose: three or more scans of the target, two turns away between them, at least
  100 MHz of band with data in every scan, a protected frequency, nothing else on the track in any scan, and no false alarm in the same
  band. For that, as many scans elsewhere, in turn and equally long.
- **Where the scans are not alike, `FollowUp` cannot be reached at all**, because false alarms cannot be counted. blc1 cannot reach it. Its
  scans elsewhere are also too short for `lookalikes`, because a weaker copy could have been missed. That is so where they are much
  shorter than the longest of the target, in all turns away or all but one, or where only one scan of the target is long, unless enough
  scans elsewhere are.
  Adding up all the short scans along the track of a copy, as is done for the tone itself, would change that. It is not built.
- `lookalikes` can still say `Survived` though there is a copy, if the copy is weaker elsewhere than we reckon. We go by the noise and
  the lost data at the tone's own frequency. An independent reviewer simulated six scans of 107 spectra and a copy as strong as its
  tone, S/N 20. With twice the noise elsewhere in the copy's band, 29 of 40 tones got `FollowUp`; with a copy half as strong
  elsewhere, 24 of 40.
- The drift of a tone may change only as fast as the turning Earth changes it at that frequency ([0004](0004-radio-noise-is-local.md)). A transmitter on a fast orbit
  of its own would be missed, and the report says so.
- Injected tones leak into neighbouring channels and beat against the noise, as real ones do. In
  Voyager 1's cadence a slow one needs an S/N of about 15 in each of the three scans to be found nine times
  in ten. `tools/check/recovery.py` simulates the same thing wave by wave, as an independent check.
- A simulated tone counts as found if it is followed through every scan of the target, or found in all three added up, and not heard elsewhere. If only the sum shows it, it also has to
  get into the list of a hundred ([0007](0007-three-scans-added-up.md)): a tone that nobody sees is not found. What the checks
  would say of it is not counted, and the report says so. In the cadence of blc1 and simulated noise an independent reviewer got back 96%
  and more at S/N 30, yet none of those tones can reach `FollowUp`, because `lookalikes` cannot run there.
- Simulated tones are counted in three kinds, by their drift. The slowest move at most a quarter of a channel per spectrum. In
  a crowded band they come back least often, because a short scan cannot tell them from the many lines that stand still: in the band and
  cadence of blc1, 44 of 80 with S/N 30, against 63 of 72 slow ones and 142 of 144 faster ones. blc1 is one of the slowest. A
  strength is that in the longest scan of the target; in a shorter scan the tone has less.
- Tones added at one place in the band are found or lost together. So the interval of a rate allows for how much the places
  differ, by the method of Korn and Graubard (1998), which the [CDC writes
  out](https://wwwn.cdc.gov/nchs/nhanes/tutorials/reliabilityofestimates.aspx), but with Wilson's interval. The report gives
  the worst and the best place.
- A tone has to be there in **every** scan of the target. One that comes and goes is not followed, and the report
  only says how many signals were heard and how many were followed. blc1 is missing from two of that day's seven
  scans, so it is followed through the first four but not through the whole day.
- The search tries 392 steps of drift. That is 4 Hz/s in Green Bank's scans of 5 minutes but 0.7 Hz/s in Parkes'
  scans of 30. The report gives the number.

- In a band full of interference, copies cannot be told from chance. That errs towards `NotRun`, but it hides copies. Of
  87,033 tones followed in the 128 MHz around blc1 four are left, blc1 among them, and all four stay `Unvetted`. We
  chose the four scans because blc1 is in all of them. With cuts from the bands of its lookalikes, made where the paper has them, blc1 is explained
  ([06](../research/06-blc1.md)).

Limits, all measured on simulated tones by independent reviewers or by us. S/N is that of one scan, if all the power
fell in one channel. The report gives what the search measures, which is less: 16.5 on average for tones of S/N 25
that drift by 5 to 14 channels a scan.

- A tone of S/N 40 that crosses a line of S/N 60 in one scan is joined with it, and so lost, in all 45 cases if
  their drifts differ by 10 or 20 channels a scan and in 24 of 45 if by 40. With a line of S/N 1000 and 40
  channels it is lost in all 45; with 100 channels, in none.
- A copy in the scans of other places is missed in 14 of 120 cases if it has S/N 4 in each of three scans, and in
  55 of 120 if it has 3. In 3 of 120 cases with no copy, noise is taken for one. That holds for slow tones. One
  that moves 300 channels a scan is spread out: a copy of S/N 12 is missed in 26 of 110 cases, of S/N 8 in 46 of 60.
- Copies elsewhere in the band are only looked for among signals the search itself found in each scan. A tone of
  S/N 25 with a copy in all six scans still reaches `FollowUp` in 102 of 120 cases if the copy has S/N 10, in 4 of
  120 at 12, and in none of 240 at 13 and 15. With 3 of 16 spectra lost in every scan it does so in 7 of 60 at 13.
  The report gives the threshold. Those are scans of 16 spectra. In long ones a line is spread over more channels, and a
  copy is missed more often. With six scans of 107 spectra: in 66 of 118 cases at 12, 19 of 118 at 13 and 1 of 118 at 15. With 87
  spectra elsewhere, the fewest that will do: 79, 35 and 2 of 120. A copy that is off during one turn away is missed more often
  still: in 8 of 40 cases at 14 and none of 40 at 18. If only three scans are then left that can show it, in 39 of 80 at 14, 10 of
  80 at 16, 2 of 80 at 18 and none of 80 at 22.
- **Unrelated lines that drift still explain away about one real tone in a hundred.** They only have to drift alike and be there in every scan.
  Simulated with 5 to 100 such lines in the band: 0.6 to 1.4% of tones. In real scans: 7 of 1000 made-up tones in those of Ross 128, and 1 of
  600 in those with blc1. Until the band was asked about other drifts it was 14 to 91% in the same simulated bands.
  That is an average over drifts, and the mistakes come together. The harmonics of 12.5 MHz in the scans of Ross 128 drift by 102 to 106 parts in
  10^12 of their frequency each second. Of made-up tones that do so too, 45 of 90 are explained away, and 1 of 130 with 96 to 100 parts.
  Steady tones of one star in one night all have the same share: that night the turning Earth gave those of Ross 128 about 89.
- **Copies seldom explain a slow tone, or any tone in a crowded band.** In a quiet simulated band one copy explains 294 of 300 tones that move
  150 to 300 channels during the scans, 198 of 300 that move 60 to 150, and 4 of 300 that move 8 to 20. In the scans of Ross 128 ten strong copies
  explain 5 of 60. The rest is `NotRun`. A drift is known to one or two parts in a hundred, so in a band with several families of drifting
  lines it cannot tell a copy from chance ([09](../research/09-copies-by-chance.md)).
- A transmitter that is much weaker while the telescope points elsewhere, as one seen through a sidelobe is, can pass for a tone from
  the target. Simulated by an independent reviewer with six scans of 107 spectra, `FollowUp` in 40 cases each:

  | Strength elsewhere, as a share of that on the target | S/N 20 on the target | S/N 40 |
  |---|---|---|
  | 0.3 | 0 | 0 |
  | 0.2 | 9 | not measured |
  | 0.1 | 25 | 5 |
  | 0.05 | 36 | 33 |

- So can a transmitter that goes on and off nearly in step with the pointing. Simulated by the same reviewer with S/N 30: `FollowUp`
  in 5 of 60 cases if it is on for half of a period within 2% of the time from one scan of the target to the next. With a period of
  half to two times that, and on for 30, 50 or 70% of it: 3, 1 and 0 of 60.
- Only straight tones are injected. One that bends as much as the turning Earth can bend it comes back less often: with S/N
  30 in scans of 30 minutes, in 26 of 29 cases at 982 MHz but in 10 of 29 at 4 GHz. With half that bend all 29 came back.
- Broad and short copies are harder to see. `FollowUp` with a copy in all six scans: 20 of 50 for a bell-shaped one,
  100 channels wide, with S/N 12 in each line; 5 of 50 for a flat one, 88 wide, with S/N 9, and none with 30, but 5
  of 50 for a bell-shaped one 200 wide with 30; 8 of 125 for one of S/N 25 that lasts for 2 of 16 spectra.
- Lost data that leaves no 8 equal samples side by side is not noticed: a narrower hole, or a spectrum that lost part of
  its power. If 8 of 16 spectra in the scans of other places have half their power from 100 channels below the track
  on, a copy of S/N 12 is missed and the tone reaches `FollowUp` in 11 of 28 cases.
- A line in the scans of other places that runs 10 to 20 channels beside the track is not mentioned. If it has S/N
  40 and changes sides at random, 191 of 375 tones reach `FollowUp`.
- One damaged sample can hide tones up to 100,000 channels away, and the report does not say so, if it is so large
  that a transmitter could still have made it: up to 1e10 times the middle level of the channels around it, added up
  over the scan (`LOUDEST` in `radio/noise.blood`). That level is far above the noise. Larger ones are left out.
  SIMULATED, 20,000 channels from a tone of S/N 30: a sample of 9e9 times the level hides the tone, and one of
  1.1e10 does not.
- Noise is taken to be independent from channel to channel. In spectra made with a tapered transform it is not,
  and chances are then too small.

The three scans: `https://bldata.berkeley.edu/pipeline/AGBT16A_999_200/holding/` followed by
`spliced_blc0001020304050607_guppi_57532_` and

| File | SHA-256 |
|---|---|
| `03272_GJ447_0009.gpuspec.0000.h5` | `79117b302b2303ef245977fd38bb8e40518c238d5c601373016d83475883eb36` |
| `03953_GJ447_0011.gpuspec.0000.h5` | `98528b49f8757ccd848a2750d8c727c7aa222f540e84ce1e18d7925b1da9022d` |
| `04637_GJ447_0013.gpuspec.0000.h5` | `fd412d6c29de987893e94456287b332db82f1a19b6fa33152d86498b0b11f0e0` |
