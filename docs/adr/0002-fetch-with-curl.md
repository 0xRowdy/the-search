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
hundreds of stars did that for each of them, and waited hours for one archive (issue #111). Now `heat` and `roman`, which go on
without an answer, wait for the archive together: one task asks, every 15 seconds, and the user is told once for whom it waits.
So an outage of minutes costs no star a check. After ten minutes they go on, and what needs that archive goes without an answer.
If one archive after the other cannot be reached and none answers in between, this computer is most likely offline. Then they all
share the ten minutes, so `heat` waits once and not once for each of five archives. An archive that is gone while others answer
uses up none of their time, and neither does an hour in which a laptop sleeps.
It is still asked now and then, by one task for a quarter of its time, and used again once it is back. The report of
`heat` says how many of the stars found lack an answer, so that nobody takes them for an excess. All other commands say
at once what is missing. We tried to go on at once in a search too, and to skip the archive for five minutes. An outage of two
minutes then cost 402 of 1,808 stars a check, because the stars that need no answer from it are done so fast.

An archive that answers with an error is there, and is asked the next question. Gaia is always asked: no search can do without
it, so `ask_gaia` waits for it. This is a layer around `std.sys.Process`, `archive.SkipUnreachable`, so that all channels share it
and no function has to know of it.
