# 07: Asking the archives about one star

What `the-search about NAME` asks, and what we learned about each archive. Measured on 2026-12-27 by asking them,
unless a line links a page. Times are one computer's, on one day.

The rule behind all of it: **an archive that did not answer is never read as one that has nothing.** Several gave no
answer at some time that day, among them CDS, MAST for some questions, and Breakthrough Listen.

## Which star

| Service | What it gives | What to know |
|---|---|---|
| [NASA Exoplanet Archive, name lookup](https://exoplanetarchive.ipac.caltech.edu/docs/sysaliases.html) | other names, planets, the TESS Input Catalog number | 3 to 13 s. Knows some stars without planets too. `GJ 667` comes back as several stars |
| MAST, `Mast.Name.Lookup` ([services](https://mast.stsci.edu/api/v0/_services.html)) | the J2000 place, from SIMBAD | 0.6 s, or 10 s for a name that nobody knows. SIMBAD writes Greek letters as `bet Pic` |
| [CDS Sesame](https://cds.unistra.fr/cgi-bin/Sesame) | the same, first hand | Did not answer that day, nor did its copies. So SIMBAD is asked through MAST |
| [TESS Input Catalog](https://mast.stsci.edu/vo-tap/api/v0.1/tic/), table `dbo.catalogrecord` | place, motion, distance, WISE brightness | Fast by number. By place it does not answer within 25 s. Has no distance for TRAPPIST-1 |
| [ESA Gaia archive](https://gea.esac.esa.int/tap-server/tap/), `gaiadr3.gaia_source` | place in 2016, motion, parallax | About 13 s by place. Asked if there is no number or no distance |

A parallax is turned into a distance by 1/parallax only if it is at least 5 times its error: beyond that the plain
inverse misleads ([Bailer-Jones 2015](https://arxiv.org/abs/1507.02105)).

**Stars move.** Ross 128 moves 1.4 arcseconds a year, so in 2026 it is 36 arcseconds from its J2000 place. Every
question covers where the star was over the years in which that archive looked. Each row that comes back is then
compared with where the star was at the time of the row, if it has one.

## James Webb

MAST lists observations in `dbo.obspointing` ([CAOM by TAP](https://mast.stsci.edu/vo-tap/api/v0.1/caom/),
[columns](https://mast.stsci.edu/api/v0/_c_a_o_mfields.html)).

- `calib_level = -1` marks a planned observation. `datarights` and `t_obs_release` say whether a taken one is public.
- An observation "of" a star is one that pointed within an arcminute of it. The star may still lie off the detector.
- Asked for CSV, it answers a search without rows with an empty file, the same as a failure. JSON has the columns
  either way.
- Usually 0.4 s. Some questions hang: adding `dataproduct_type = 'timeseries'` always did, so we filter afterwards.

Finished spectra of planets are in the `spectra` table of the
[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html): 17 from James Webb for
WASP-39 b, 19 for the planets of TRAPPIST-1. These are what `the-search air` reads.

## Roman

MAST has a [search of its own](https://mast.stsci.edu/search/ui/#/roman_wfi) for Roman, and a program asks it by POST at
`https://mast.stsci.edu/search/roman_wfi/api/v0.1/search`.

- It takes 6 to more than 30 s and says of every file whether it is public. All we saw were.
- It matches the outline of a file. A mosaic is drawn as a full square with parts that were never exposed: programme
  1018 has 216 mosaic files around S Doradus and no exposure that holds it. So the page counts exposures and mosaics
  apart, and says that such a place is probably blank.
- `dbo.obspointing` gives only the centres of mosaics, so it cannot tell whether one holds a star.
- Whether a catalogue has a row for the star is not asked: that takes a file of hundreds of MB.

Ross 128, TRAPPIST-1 and WASP-39 are in no public file. KIC 8462852 is in one exposure of programme 1087.

## Rubin

Only alerts are public. They come from the brokers that the sky channel uses:
[Fink](https://api.lsst.fink-portal.org/) first, and [ALeRCE](https://api-lsst.alerce.online/object_api/docs) if Fink fails.

- Fink answers `[]` for a place without alerts.
- No alert does not mean that Rubin never looked. An alert needs a difference between two images.
- An alert need not be of anything in the sky. In the one place we looked at closely, within an arcminute of RA 62,
  Dec -48, ALeRCE's classifier calls 37 of 39 objects "bogus".
- The Data Previews [DP1](https://dp1.lsst.io/) and DP2 are for people with
  [data rights](https://rubinobservatory.org/for-scientists/data-products/data-policy) only. They are never asked. The
  page says that they exist.

## Light curves

- **ZTF** through [SNAD](https://ztf.snad.space/), data release 24, as `verify sky` reads it. The page runs the sky
  channel's search on it. TRAPPIST-1 has 271 measurements, on 84 nights in green and 103 in red.
- ZTF lists a star that moves fast as several. All pieces that lie on its way are joined.
- **TESS and Kepler** from the MAST table above. `sequence_number` is the sector or campaign. For Kepler it was 0
  in every row we saw, so it is not shown. They are listed, and no channel reads them yet.

## Radio

[Breakthrough Listen's archive](https://breakthroughinitiatives.org/opendatasearch) answers with a web page of 100
files at most. Its other interface, `http://seti.berkeley.edu/opendata/api/`, has no HTTPS, so it is not used.

- The names in it are the observers' own: Ross 128 is `GJ447`. So we ask by place and compare the names after that.
- Whether a file has frequencies fine enough for the radio channel is in the file's name (`0000`).
- Some files are on `blpd0.ssl.berkeley.edu`, whose certificate is for another name. Those addresses stay `http`, as
  the archive gives them.
- Scans of the star are found first. For the latest three nights we then ask what else the telescope looked at, to
  find the scans that pointed away.

Ross 128 has two full cadences from Green Bank: 2016-05-24 around 1475 MHz (92.8 GB) and 2016-11-03 around 2300 MHz
(104.2 GB). TRAPPIST-1 was looked at on 2017-02-23. The page prints the commands that fetch and search a cadence. It
never fetches one.

## Heat

One star cannot be asked cheaply: the channel compares a star with all others near the Sun. The page prints the
command that covers the star's distance, `the-search heat PC`.
