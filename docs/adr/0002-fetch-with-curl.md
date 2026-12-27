# 0002: Fetch with curl, not Blood's TLS

Blood's TLS is unaudited and speaks only TLS 1.3. Checked on 2026-12-26, the ESA Gaia archive, MAST
(JWST), Breakthrough Listen and ALeRCE refuse TLS 1.3, so Blood's client cannot reach them.

`archive` therefore runs the system `curl` for every request. It is one audited transport for all
archives, with retry. It ignores the user's `.curlrc`, which could turn off certificate checks.
Every file is stored under its SHA-256 and that digest travels with
every number computed from it.

Some files are far too large to fetch for a few of their channels. Then one request asks for many ranges of bytes, and
the pieces, joined, are pinned by their SHA-256. A server that sends other pieces is refused.
