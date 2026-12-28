# 08: Asking the archives about one star

What `the-search about NAME` asks, and what we learned about each archive. Measured on 2026-12-27 by asking them,
unless a line links a page. Times are one computer's, on one day.

The rule behind all of it: **an archive that did not answer is never read as one that has nothing.** Several gave no
answer at some time that day, among them CDS, ESA, MAST for some questions, and Breakthrough Listen.

So each line of the page is one of three: what there is, "none" with who was asked for what, or "not known" with the
reason. "None" is only said if the archive answered in full and nothing that it listed was left out.

## Which star

| Service | What it gives | What to know |
|---|---|---|
| [NASA Exoplanet Archive, name lookup](https://exoplanetarchive.ipac.caltech.edu/docs/sysaliases.html) | other names, the other stars of the system, the TESS Input Catalog number | 3 to 13 s. Knows some stars without planets too. `GJ 667` comes back as several stars |
| The same archive, table `ps` | planets | The name lookup also knows planets that were withdrawn (`alf Cen B b`, `GJ 667 C d`). Only those in `ps` are called planets, and `pl_controv_flag` marks the disputed ones |
| MAST, `Mast.Name.Lookup` ([services](https://mast.stsci.edu/api/v0/_services.html)) | the J2000 place, from SIMBAD | 0.6 s, or 10 s for a name that nobody knows. SIMBAD writes Greek letters as `bet Pic` |
| [CDS Sesame](https://cds.unistra.fr/cgi-bin/Sesame) | the same, first hand | Did not answer that day, nor did its copies. So SIMBAD is asked through MAST |
| [TESS Input Catalog](https://mast.stsci.edu/vo-tap/api/v0.1/tic/), table `dbo.catalogrecord` | place, motion, distance | Fast by number. By place it does not answer within 25 s. Has no distance for TRAPPIST-1, VB 10 and Fomalhaut |
| [ESA Gaia archive](https://gea.esac.esa.int/tap-server/tap/), `gaiadr3.gaia_source` | place in 2016, motion, parallax | 6 to 13 s by place. Asked for what lies within an arcminute, and within three for the few stars that move more than 3.5 arcseconds a year: Wolf 359 had gone 75. Asked if there is no number or no distance. Gave an error (503) again and again that day |

A parallax is turned into a distance by 1/parallax only if it is at least 5 times its error: beyond that the plain
inverse misleads ([Bailer-Jones 2015](https://arxiv.org/abs/1507.02105)). The same goes for a distance of the TESS Input
Catalog. A row that fails this can be of another star, so its motion and numbers are not used either. What we met:

| Star | TESS Input Catalog | Known to be |
|---|---|---|
| Luhman 16, the third nearest system | 2244.64 ± 1640.61 parsecs, and a motion of 9 mas a year: a faint star behind it. NASA's lookup gives that star's Gaia numbers too | 2.0 parsecs, 2.8 arcseconds a year ([Luhman 2013](https://arxiv.org/abs/1303.2401)) |
| Lalande 21185 | 5.68 ± 0.006 parsecs, beside a parallax of 392.4 ± 0.9 mas from Hipparcos. NASA's table of planets has copied both | 2.546 parsecs (Gaia DR3, 392.75 ± 0.03 mas) |
| Sirius | 1.63 parsecs, without an error | 2.64 parsecs ([Hipparcos](https://arxiv.org/abs/0708.1752)) |
| VB 10 | no distance, and a motion of -739 and -1529 mas a year | -599 and -1366 in Gaia DR3. The catalogue's place for 2000 is 3.3 arcseconds off for that reason, so Gaia's row is found by its number |

So the page has no distance and no motion for Luhman 16, and no distance for Sirius. A star that is truly far away, such
as S Doradus, loses its motion by the same rule. If the row has a parallax that is known to a twentieth, the distance
may also not be more than a tenth away from it. For Lalande 21185 it is, so the page takes Gaia DR3's.

One over the parallax would not be better for every star. The catalogue's distances allow for the 0.03 mas by which Gaia
DR2's parallaxes are too small, and that matters far away: Kepler-714 has 2083 parsecs there and 2219 by its parallax.
From Gaia DR3 it is 2044 ([Bailer-Jones et al. 2021](https://arxiv.org/abs/2012.05220)).

**Stars move.** Ross 128 moves 1.4 arcseconds a year, so in 2026 it is 36 arcseconds from its J2000 place. Every
question covers where the star was over the years in which that archive looked. James Webb's rows are then compared with
where the star was on that day: programme 9252 looked at an "offset star" 71 arcseconds from Alpha Centauri B, near where
that had been some years before. So are ZTF's measurements. All other rows are compared with every place where the star was in
those years.

## James Webb

MAST lists observations in `dbo.obspointing` ([CAOM by TAP](https://mast.stsci.edu/vo-tap/api/v0.1/caom/),
[columns](https://mast.stsci.edu/api/v0/_c_a_o_mfields.html)).

- `calib_level = -1` marks a planned observation. `datarights` and `t_obs_release` say whether a taken one is public.
- An observation "of" a star is one that pointed within an arcminute of it. The star may still lie off the detector.
- Files put together from several observations have a `c` in their number, as in `jw10758-c1004_t001_miri`. For most
  images behind a coronagraph MAST has only these at the place of the star: all four files at GJ 832 are of this
  kind, and so are the images of HIP 65426 b with NIRCam and MIRI, beside one observation with NIRISS. They do not say
  how many observations there were, so the page counts "at least 1" for the programme, and names every instrument.
- Asked for CSV, it answers a search without rows with an empty file, the same as a failure. JSON has the columns
  either way.
- It leaves out exposures with the shutter closed. MAST's [other search](https://mast.stsci.edu/search/ui/#/jwst) lists two more
  programmes at TRAPPIST-1, 2742 and 9273. They are such darks (`NRS_DARK`), so the page is right not to name them.
- Usually 0.4 s. Some questions hang: adding `dataproduct_type = 'timeseries'` always did, so we filter afterwards.

Finished spectra of planets are in the `spectra` table of the
[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html): 17 from James Webb for
WASP-39 b, 19 for the planets of TRAPPIST-1. These are what `the-search air` reads.

## Roman

MAST has a [search of its own](https://mast.stsci.edu/search/ui/#/roman_wfi) for Roman, and a program asks it by POST at
`https://mast.stsci.edu/search/roman_wfi/api/v0.1/search`.

- It takes 6 to more than 30 s and says of every file whether it is public. All we saw were.
- It matches the outline of a file. A mosaic is drawn as a full square with parts that were never exposed: programme
  1018 has 216 mosaic files around S Doradus and no exposure that holds it. So the page counts files of single exposures
  and files put together from several apart, and says that such a place is probably blank.
- `dbo.obspointing` gives only the centres of mosaics, so it cannot tell whether one holds a star.
- Whether a catalogue has a row for the star is not asked: that takes a file of hundreds of MB.

Ross 128, TRAPPIST-1 and WASP-39 are in no public file. KIC 8462852 is in one exposure of programme 1087.

## Rubin

Only alerts are public. They come from the broker [Fink](https://api.lsst.fink-portal.org/), which the sky channel asks too.

- Fink answers `[]` for a place without alerts.
- No alert does not mean that Rubin never looked. An alert needs a difference between two images.
- An alert need not be of anything in the sky. In the one place we looked at closely, within an arcminute of RA 62,
  Dec -48, the classifier of another broker, [ALeRCE](https://api-lsst.alerce.online/object_api/docs), calls 37 of 39 objects "bogus".
- The Data Previews [DP1](https://dp1.lsst.io/) and DP2 are for people with
  [data rights](https://rubinobservatory.org/for-scientists/data-products/data-policy) only. They are never asked. The
  page says that they exist.

## Light curves

- **ZTF** through [SNAD](https://ztf.snad.space/), data release 24, as `verify sky` reads it. The page runs the sky
  channel's search on it. TRAPPIST-1 has 271 measurements, on 84 nights in green and 103 in red.
- ZTF lists a star that moves fast as several. Their measurements are joined, but only those of days on which the star was
  there: VB 10 and Barnard's Star go past fainter stars, which ZTF measured at the same places in other years.
- **TESS and Kepler** from the MAST table above. `sequence_number` is the sector or campaign. For Kepler it was 0
  in every row we saw, so it is not shown. They are listed, and no channel reads them yet.
- Light curves that others made from the same images are in other collections, and are not asked for.

## Radio

[Breakthrough Listen's archive](https://breakthroughinitiatives.org/opendatasearch) answers with a web page of 100
files at most. Its other interface, `http://seti.berkeley.edu/opendata/api/`, has no HTTPS, so it is not used.

**Names.** The search by name takes one name, and only the exact one: Proxima Centauri is `PROXCEN_S`, GJ 1 is `GJ1_S`, Ross
128 is `GJ447`. Any other finds nothing. But every page of results holds the list of all 12,086 names, for the web form.
So the page compares the star's names with that list first, and then asks for those that fit. At Parkes `_S` is the
source and `_R` a reference place half a degree away
([Price et al. 2020](https://arxiv.org/abs/1906.07750), section 2). The list was read through for names that no
catalogue has: `PROXCEN`, `ALPHACEN`, `XAP125-EPSIND` (eps Ind) and `SO0253` (Teegarden's Star). Some names are of a whole
system: 40 Eridani A is `HIP19849` and also `GJ166`. The page asks for both and says so. And some files at the place of a star have the
name of its neighbour, as `GJ820B` at 61 Cygni A. One name has more than letters, digits, `+`, `-`, `.` and `_`: `[CKT2009]D09`.

**Places.** Those of southern stars are mostly wrong. We compared the 78 targets with a Hipparcos number that our questions
had brought with [Hipparcos](https://arxiv.org/abs/0708.1752), as ESA's Gaia archive has it:

| | Targets | Declination wrong by more than 0.06 degrees in some file or all |
|---|---|---|
| North (all from Green Bank) | 71 | 0 |
| South (Green Bank and Parkes) | 7 | 6 |

HIP 84709 is wrong by 1.98 degrees, the most: it is 34 degrees and 59 minutes south, and is listed at -34 degrees
*plus* 59 minutes. Such a fault of the sign cannot happen in the north. It is known for
[Green Bank](https://github.com/UCBerkeleySETI/breakthrough/issues/19) too. The right ascensions were right. Some scans
have the place 0, 0. So around a southern star the page asks 2.2 degrees wide. What lies there under another name "may be
this star", and then the answer is "not known" and not "no file".

**Files.**

- Frequencies fine enough for the radio channel are in the files with `0000` in their name (Green Bank), with `_fine`
  (Parkes, channels of 2.8 Hz by their header), and in the folder `PKSUWL` (Parkes since 2019, 3.8 Hz).
- Some listed files are gone. Of two that we tried at `http://blpd8.ssl.berkeley.edu/dl2/` both answered 404.
- Some files are on `blpd0.ssl.berkeley.edu`, whose certificate is for another name. Those addresses stay `http`, as
  the archive gives them.
- Scans of the star are found first. For the latest three nights we then ask what else the telescope looked at, to
  find the scans that pointed away. One scan follows another within 40 minutes: most take 5, but those of Proxima
  Centauri in 2019 took 30 ([Smith et al. 2021](https://arxiv.org/abs/2111.08007)).

Ross 128 has two full cadences from Green Bank: 2016-05-24 around 1475 MHz (92.8 GB) and 2016-11-03 around 2300 MHz
(104.2 GB). TRAPPIST-1 was looked at on 2017-02-23. The page prints the addresses of a cadence and the
command that searches it. It never fetches one.

## Heat

One star cannot be asked cheaply: the channel compares a star with all others near the Sun. The page prints the
command that covers the star's distance, `the-search heat PC`.
