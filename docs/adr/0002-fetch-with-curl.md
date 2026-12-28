# 0002: Fetch with curl, not Blood's TLS

Blood's TLS is unaudited and speaks only TLS 1.3. Checked on 2026-12-26, the ESA Gaia archive, MAST
(JWST), Breakthrough Listen and ALeRCE refuse TLS 1.3, so Blood's client cannot reach them.

`archive` therefore runs the system `curl` for every request. It is one audited transport for all
archives, with retry. It ignores the user's `.curlrc`, which could turn off certificate checks.
Every file is stored under its SHA-256 and that digest travels with
every number computed from it.

Some files are far too large to fetch for a few of their channels. Then one request asks for many ranges of bytes, and
the pieces, joined, are pinned by their SHA-256. A server that sends other pieces is refused.

curl tries five times to reach an archive, which takes about two minutes if there is no connection. After that the archive is
left alone for five minutes: a question to it fails at once, and the user is told once which archive it is. Without this, a
search that asks about hundreds of stars waited hours for one archive (issue #111). An archive that answers with an error is
there, and is asked the next question. Gaia is always asked: no search can do without it, so `ask_gaia` waits for it. This is a
layer around `std.sys.Process`, `archive.SkipUnreachable`, so that all channels share it and no function has to know of it.
