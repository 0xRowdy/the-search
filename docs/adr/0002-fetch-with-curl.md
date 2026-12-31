# 0002: Fetch with curl, not Blood's TLS

Blood's TLS is unaudited and speaks only TLS 1.3. Checked on 2026-12-26, the ESA Gaia archive, MAST
(JWST), Breakthrough Listen and ALeRCE refuse TLS 1.3, so Blood's client cannot reach them.

`archive` therefore runs the system `curl` for every request. It is one audited transport for all
archives, with retry. It ignores the user's `.curlrc`, which could turn off certificate checks.
Every file is stored under its SHA-256 and that digest travels with
every number computed from it.

Some files are far too large to fetch for a few of their channels. Then one request asks for many ranges of bytes, and
the pieces, joined, are pinned by their SHA-256. A server that sends other pieces is refused.

curl tries five times to reach an archive, which takes about two minutes if nobody answers at all. A search that asks about
hundreds of stars did that for each of them, and waited hours for one archive (issue #111). Now the tasks of `heat` and `roman`
wait for the archive together: one task asks, every 15 seconds, and the user is told once for whom it waits.
So an outage of minutes costs no star a check. The user reads from when until when it waits, and that a new run goes on from what
has arrived. After ten minutes nobody waits. If the search can do without that archive, it goes on, and what needs it goes without
an answer. If it cannot, it ends. This layer does not know which it is, so it says both, and the last line of a search that ended says why.
It is still asked now and then, by one task for a quarter of its time, and used again once it is back. The report of
`heat` says how many of the stars found lack an answer, so that nobody takes them for an excess. All other commands say
at once what is missing. We tried to go on at once in a search too, and to skip the archive for five minutes. An outage of two
minutes then cost 402 of 1,808 stars a check, because the stars that need no answer from it are done so fast.

Each archive has ten minutes of its own. If this computer stays offline, that adds up: to about 50 minutes in `heat`, which asks
five servers, and to about 20 in `roman`, which asks two. That is wanted, because a run that waits longer can still recover. We
tried one wait for all archives together, and `heat` then measured none of 40 stars if the network was away for 20 or 40 minutes,
and 26 if it was away for 12. With a wait for each archive it measures 39 in all three cases, and none with either rule after 100
minutes (in made-up time, one star after the other, see PR #236).

The ten minutes are time in which the program could ask. If it is stopped meanwhile, that does not count, and the user is told
the new end of the wait. A part of a file that came slowly until its half hour was over is no stop, and curl says which it was:
"timed out after 1800003 milliseconds". The last try of a program that was stopped is longer. While a computer sleeps, the clock
that the program reads (`Clock.now`) stands still by itself, on Linux and on macOS.

An archive that answers with an error is there, and is asked the next question. No search of stars can do without Gaia. It is waited
for like all others, but if it stays away the search ends. Until 2026-12-30 `ask_gaia` had a rule of its own: six tries for each
question, without a word (issue #237). If Gaia answers with an error, it is still asked up to six times, and the user is told. Once a
question to it is lost, no other is put, and the search ends whatever the reason was: a report from a part of the sample would look
like one from all of it.

This is a layer around `std.sys.Process`, `archive.SkipUnreachable`, so that all channels share it and no function has to know of it.
