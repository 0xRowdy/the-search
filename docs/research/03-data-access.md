# 03. What data can be fetched today, without credentials or data rights

Tested live on 2026-12-26 (evening, US time; 2026-12-27 from 06:37 UTC) with small anonymous requests from one machine.
Anything marked **UNVERIFIED** was not confirmed by a live request or an official page. Timings are single observations, not benchmarks.

## What this means for our design

| Source | Usable today? | Best endpoint | Format | Main caveat |
|---|---|---|---|---|
| Rubin LSST alerts, live | **Yes** | Fink `https://api.lsst.fink-portal.org/api/v1/` | JSON, CSV, Parquet, VOTable; cutouts as JSON arrays, PNG, FITS | Solar system endpoint failed for every object tried |
| Rubin LSST alerts, second source | **Yes** | ALeRCE `https://api-lsst.alerce.online/`; ANTARES `https://api.antares.noirlab.edu/v1/` | JSON (ALeRCE also has TAP with CSV) | No published rate limit found |
| Rubin alerts and PPDB, bulk | **Yes** | `https://data.lsdb.io/hats/rubin_ppdb/`, `.../rubin_alert_archive/` | Parquet (HATS), nested light curves | Snapshots (2026-11-30 and 2026-10-20), not live |
| Rubin DP1, DP2, images | **No** | Rubin Science Platform | n/a | Data rights required; proprietary for 2 years |
| Roman, **real** on-sky | **Yes, since 2026-12-08** | `https://stpubdata.s3.us-east-1.amazonaws.com/` prefix `roman/public/` | Catalogs Parquet; images ASDF | Commissioning data only; science operations start 2027-01-01 |
| Roman, **simulated** | **Yes** | `nasa-irsa-simulations` bucket, `openuniverse2024/` | FITS, Parquet | Keep strictly apart from the real data |
| JWST | **Yes** (public files) | `stpubdata` bucket, `jwst/public/`; MAST search API | Spectra FITS only; white-light curves ECSV text | One x1dints file is 635 MB; 12-month exclusive period is common |
| NASA Exoplanet Archive | **Yes** | `https://exoplanetarchive.ipac.caltech.edu/TAP/sync` | JSON, CSV | Spectrum data points not reachable by a URL we could find |
| Gaia DR3 and **DR4** | **Yes** | ESA TAP **async**; bulk CDN `https://cdn.gea.esac.esa.int/Gaia/gdr4/` | CSV, JSON, VOTable; bulk is Parquet | **CC BY-NC 3.0 IGO: non-commercial.** Anonymous limits: 60 s, 50,000 rows |
| 2MASS, AllWISE | **Yes** | HATS / S3 Parquet; IRSA TAP for cones | Parquet, CSV | IRSA TAP cones can take close to a minute |
| CatWISE2020, unWISE | **Partly** | IRSA TAP and Gator | CSV, IPAC table | No anonymous Parquet copy of CatWISE2020 found |
| DESI Legacy Surveys DR11 | **Yes** | Sky viewer `https://www.legacysurvey.org/viewer/ls-dr11/cat.fits?ralo=…&rahi=…&declo=…&dechi=…` | FITS table | About 90 KB and 0.6 s for a small box. Without sources it answers with a line of text and status 200. No terms for copies found |
| SPHEREx | **Yes** | IRSA SIA2; `nasa-irsa-spherex` bucket | Metadata CSV; images FITS only | No API found for extracted spectra |
| TESS | **Yes** | `https://data.lsdb.io/hats/tess/tess_lightcurve/`; `stpubdata` bucket, `tess/public/tid/` | Parquet snapshot; newest sectors FITS | Parquet copy dates from 2026-01-27 |
| Breakthrough Listen | **Yes** | `http://seti.berkeley.edu/opendata/api/` | Metadata JSON; data HDF5, filterbank, raw | **[One small question at a time](#breakthrough-listen), never in bulk.** Files up to about 16 GB; southern declinations can be wrong |
| SIMBAD, VizieR, XMatch (CDS) | **Partly** | Mirrors at CfA and IDIA | TSV, XML | **CDS Strasbourg is offline after a cybersecurity incident** |
| Interstellar objects | **Yes** | MPC and JPL APIs | JSON | MPC needs a GET request with a JSON body |

### Seven decisions this forces

1. **Make Parquet over HTTP range requests the main path.** Rubin PPDB, Rubin alerts, Gaia DR4, 2MASS, AllWISE and Roman catalogs are all anonymous Parquet. Reading a footer cost 64 to 205 KB.
2. **The Parquet reader needs this feature set** (seen in the actual files): codecs ZSTD, SNAPPY, UNCOMPRESSED; encodings PLAIN, PLAIN_DICTIONARY, RLE, RLE_DICTIONARY, DELTA_BINARY_PACKED, BYTE_STREAM_SPLIT; and struct-of-list columns for the Rubin light curves. Gaia's files also name BIT_PACKED, but only for columns without lists, where there is nothing in that encoding to read.
3. **Parse 64-bit integers exactly.** Rubin and Gaia IDs exceed 2^53 and arrive as bare JSON numbers. A parser that goes through a double corrupts them silently.
4. **FITS can wait, but not forever.** Only JWST spectra, SPHEREx images and the newest TESS sectors require it. HDF5 matters only for Breakthrough Listen, which also serves filterbank files.
5. **Never depend on one host.** CDS, ARI Heidelberg and the Gaia sync queue all failed during this test. Every source needs a mirror list, a timeout and backoff.
6. **Carry a licence tag on every record.** Gaia is non-commercial; NASA archive data is mostly CC0. Any product that mixes in Gaia inherits the Gaia restriction.
7. **Tag every record as real or simulated.** Real and synthetic Roman products now sit in the same buckets.

---

## 1. Vera C. Rubin Observatory

### Status, December 2026

| Item | State | Source |
|---|---|---|
| Public alert stream | Running since 2026-02-24 | Rubin, RTN-011 |
| LSST survey start | 2026-06-29 | RTN-011 (rev. 2026-11-19) |
| DP1 | Released 2025-06-30. Proprietary for 2 years | RTN-011, Rubin |
| Early DP2 (catalogs, deep coadds) | Released 2026-07-27 | RTN-011 |
| PPDB (prompt catalog database) | Released 2026-11-30 | Rubin |
| DP2 | Released 2026-12-15. Proprietary for 2 years | Rubin |
| Nightly images (PVIs) | Forecast January to March 2027 | RTN-011 |
| DR1 | About 24 months after survey start, mid-2028 | RTN-011 |

**Rights.** Rubin states that alerts, solar system data at the MPC and the *contents* of the PPDB are public and may be shared with people without data rights. The PPDB *service* on the Rubin Science Platform does need data rights. RTN-011 says users without them can get the same data from the brokers.

By inference from the two-year rule, DP1 would open around mid-2027 and DP2 around December 2028.

**Observed volume, from Fink statistics.** 127 nights and 18,926,748 alerts in 2026. The peak was 2,867,529 on 2026-02-24. December had 16 nights with data, from 2,868 to 341,734 alerts. This is far below the design figure of roughly 10^7 per night, so size for growth.

### Broker comparison for LSST data

| Broker | Anonymous LSST objects | Light curves | Cutouts | Evidence |
|---|---|---|---|---|
| **Fink** | Yes | Yes | Yes | Live, HTTP 200 |
| **ALeRCE** | Yes | Yes | Yes | Live, HTTP 200 |
| **ANTARES** | Yes | Yes | UNVERIFIED | Live, HTTP 200 |
| Lasair | No | No | No | HTTP 401. Free account token needed; documented limit 100 calls/hour |
| Babamul | No | No | No | HTTP 401 `Missing or invalid Authorization header`. Signup needed |
| Pitt-Google | No | No | No | Bucket is requester-pays; needs a Google Cloud project |
| AMPEL | No endpoint found | No | No | Old API host `ampel.zeuthen.desy.de` does not resolve |

ZTF is also served by Fink (`https://api.ztf.fink-portal.org`), ALeRCE and ANTARES. The older Fink host `api.fink-portal.org` did not answer.

### Fink (recommended primary)

- **Base URL:** `https://api.lsst.fink-portal.org`. Swagger at `/swagger.json`. GET or POST.
- **Endpoints:** `conesearch`, `sources`, `objects`, `fp` (forced photometry), `cutouts`, `tags`, `sso`, `statistics`, `resolver`, `schema`.
- **Formats:** `output-format=json|csv|parquet|votable`. Cutouts: `PNG`, `FITS`, `array`. All seven tested.
- **Limits:** documented query timeout 120 s; cone radius up to 18,000 arcsec; default 1,000 rows. No request-rate limit found.
- **Units:** fluxes in nJy, positions in degrees, time in MJD (TAI). Prefix `r:` is a Rubin field, `f:` is added by Fink.
- **Licence and citation terms:** none found on the pages checked. UNVERIFIED.

```
GET https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=2&columns=r:diaObjectId,r:diaSourceId,r:midpointMjdTai,r:ra,r:dec,r:band,r:psfFlux,r:psfFluxErr&output-format=json

[{"r:band":"i","r:dec":-40.1464975452,"r:diaObjectId":171396312498438202,
  "r:diaSourceId":171396312675123613,"r:midpointMjdTai":61401.1947882621,
  "r:psfFlux":3726.3528,"r:psfFluxErr":265.56998,"r:ra":49.8530991372}, ...]
```

That observation was about two hours old when fetched.

```
GET .../api/v1/sources?diaObjectId=313695088187277353&columns=r:diaSourceId,r:midpointMjdTai,r:band,r:psfFlux,r:psfFluxErr,r:snr&output-format=csv
GET .../api/v1/conesearch?ra=53.16&dec=-27.78&radius=60&n=3&output-format=json
GET .../api/v1/cutouts?diaSourceId=171396312675123613&kind=Difference&output-format=array
```

The last call returned a JSON 2-D array. The matching PNG was 30 x 30 pixels. **This gives us image pixels with no FITS reader.**

**Not working:** `/api/v1/sso` returned HTTP 400 for `3I`, `8467` (Fink's own documentation example) and `33803`. Use the MPC for moving objects.

### ALeRCE

- **Base URL:** `https://api-lsst.alerce.online`, with `/object_api`, `/lightcurve_api` and `/stamps_api`. Each has an `openapi.json`.
- **TAP:** `https://tap.alerce.online/tap/sync` returned CSV. Tables include `alerce_tap.lsst_dia_object`, `lsst_detection`, `lsst_forced_photometry` and `lsst_ss_object`.
- **Terms and rate limit:** none found. UNVERIFIED.

```
GET https://api-lsst.alerce.online/object_api/list_objects?survey_id=lsst&page_size=2
{"items":[{"oid":313721466436714578,"meanra":11.0632,"meandec":-43.3351,
  "firstmjd":60994.0853,"lastmjd":61399.0689,"n_det":42,"n_forced":94,
  "class_name":"notSNoffnuclear","classifier_name":"stamp_sn_offnuclear_rubin_beta", ...}]}

GET .../lightcurve_api/lightcurve?survey_id=lsst&oid=313721466436714578
{"detections":[{"band":1,"mjd":61217.42049,"measurement_id":170587117302317141,
  "psfFlux":635.97314,"psfFluxErr":86.79201,"snr":7.0578384, ...}],
 "band_map":{"6":"u","1":"g","2":"r","3":"i","4":"z","5":"y"}, ...}

GET .../stamps_api/stamp?survey_id=lsst&oid=313721466436714578&measurement_id=170587117302317141&stamp_type=cutoutScience&file_format=png
```

Classifiers carry "beta" in their names. Treat the labels as hints.

### ANTARES

- **Base URL:** `https://api.antares.noirlab.edu/v1/`, JSON:API style. Holds ZTF and LSST together.
- The `lightcurve` field of a locus is a **CSV string inside the JSON**. Magnitudes, not fluxes.

```
GET https://api.antares.noirlab.edu/v1/loci?sort=-properties.newest_alert_observation_time&page%5Blimit%5D=1
GET https://api.antares.noirlab.edu/v1/loci/ANT2026ku79k47sacf9

time,alert_id,ant_mjd,ant_survey,ant_ra,ant_dec,ant_passband,ant_mag,ant_magerr,ant_maglim,...
2026-12-19 04:48:23.306807,lsst:171361126802522116,61393.2002,4,51.5035,-40.2970,i,23.4374,0.1718,...
```

### Bulk Rubin data as Parquet (important)

`https://data.lsdb.io/hats/` is a plain HTTPS server run by LINCC Frameworks. Range requests work and no login is needed.

| Catalog | Rows | Approx. size* | Snapshot |
|---|---|---|---|
| `rubin_ppdb/dia_object_lc` | 5,536,740 | 3.7 GB | 2026-11-30 |
| `rubin_alert_archive/rubin_alert_archive` | 16,466,969 | 15.4 GB | 2026-10-20 |

*From `hats_estsize`, read as KiB (unit assumed).

- Light curves are nested: `diaSource` and `diaForcedSource` are structs of lists.
- Partition path pattern: `dataset/Norder=0/Dir=0/Npix=4.parquet`. `partition_info.csv` lists the partitions.
- Update schedule and licence text: not found. UNVERIFIED.
- **Warning:** the same server has `dp1/` and `dp2/` folders. Those releases are proprietary. Only the folder listings were viewed; do not ingest them.

### Solar system and interstellar objects

**Minor Planet Center.** `https://data.minorplanetcenter.net/api/get-obs` and `/get-orb`. These use **GET with a JSON body**, so our HTTP client must allow that. One object per call. Formats: `XML`, `ADES_DF`, `OBS_DF` (JSON), `OBS80` (80-column text). No rate limit or licence text found. UNVERIFIED.

```
curl -X GET -H "Content-Type: application/json" \
  -d '{"desigs":["3I"],"output_format":["OBS80"]}' \
  https://data.minorplanetcenter.net/api/get-obs

0003I        0C2025 07 02.03042518 05 47.465-18 41 05.63         18.13iWER101X05
```

3I/ATLAS returned 8,515 lines from 347 station codes. Nine are from Rubin (`X05`).

**JPL SBDB.** This query finds hyperbolic objects directly:

```
GET https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=full_name,e,q,i,first_obs&sb-cdata=%7B%22AND%22%3A%5B%22e%7CGT%7C1.05%22%5D%7D

{"fields":["full_name","e","q","i","first_obs"],"data":[
 ["'Oumuamua (A/2017 U1)","1.2011","0.256","122.74","2017-10-14"], ...
 ["C/2019 Q4 (Borisov)","3.3565", ...], ["C/2025 N1 (ATLAS)","6.1235", ...]],"count":5}
```

It returned five objects; two (C/1954 O1 and C/1980 E1) are ordinary comets, so eccentricity alone is not proof of interstellar origin.

JPL's Fair Use Policy allows **one request at a time** and asks automated clients for an application-specific User-Agent with contact information. The project needs a public contact address before it ships a JPL client.

---

## 2. Nancy Grace Roman Space Telescope

### Status

- **Launched 2026-08-30.** Source: STScI Roman documentation.
- First sky images 2026-09-14, defocused and unguided. Closed-loop guiding 2026-09-22. Final focus work 1 to 23 October.
- First public images 2026-12-07. **Archive opened to everyone 2026-12-08**, with more than 500 TB of commissioning data.
- Science operations formally start **2027-01-01**.
- Formal data releases: no earlier than late 2027. Until then only "prompt" products exist.
- **Policy:** new data becomes available "as soon as they have been processed". Files we listed carry `"access":"PUBLIC"`.

### Real on-sky data

- **S3:** `https://stpubdata.s3.us-east-1.amazonaws.com/?list-type=2&delimiter=/&prefix=roman/public/`. Anonymous. 53 programme folders today, for example `1054/L2/`, `L3/`, `L4/`.
- **Search API:** POST to `https://mast.stsci.edu/search/roman_wfi/api/v0.1/search`. Also `list_products` and `retrieve_product`, all anonymous. Coronagraph: replace `roman_wfi` with `roman_cgi`.
- **Observed speed:** S3 under 0.4 s; search 7 to 17 s.

| Product | File | Format | Typical size seen |
|---|---|---|---|
| L2 calibrated image | `*_cal.asdf` | ASDF | 207 MB |
| L3 coadd | `*_coadd.asdf` | ASDF | 3 to 10 MB |
| **L4 source catalog** | `*_cat.parquet` | **Parquet, uncompressed** | 2 to 9 MB; 44 MB in crowded fields |
| L4 segmentation | `*_segm.asdf` | ASDF | 69 MB |
| Preview | `*_preview.png` | PNG | 2.4 MB |
| Association | `*_asn.json` | JSON | 1.2 KB |

ASDF has a YAML header followed by binary blocks. STScI says Python is the only complete implementation. **Start with the L4 Parquet catalogs.**

```
POST https://mast.stsci.edu/search/roman_wfi/api/v0.1/search
{"conditions":[{"program":"1096"}],"limit":2}

{"totalResults":11224,"results":[{"fileSetName":"r01096_p_v02005001005001_264p65x31y51_f184",
 "productLevel":"3, 4","optical_element":"F184","program":1096,"program_category":"COM",
 "ra":266.8253,"dec":64.6399,"exposure_start_time":"2026-11-28T18:59:07.1650000", ...}]}

GET https://stpubdata.s3.us-east-1.amazonaws.com/roman/public/1096/L4/r0109602005001005001_0001_wfi03_f184_cat.parquet
rows 5125, columns 80
{'label':101,'ra_psf':268.035635,'dec_psf':65.005195,'psf_flux':98993.64,'psf_flux_err':555.50,'is_extended':False,'fwhm':0.4467}
```

Units come from the file: fluxes nJy, `kron_abmag` AB magnitudes, `fwhm` arcsec.

**Which programmes to use.** STScI publishes a [curated list](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets) and advises against others. Best for us:

| Dataset | Programme | Dates (2026) | Caveat |
|---|---|---|---|
| J: Galactic Bulge time series | 1054 | Sep 15 to 30 | All before final focus; some unguided |
| L: M13 time series | 1055 | Oct 2 to Nov 5 | Some before final focus |
| M: LMC crowded-field time series | 1018 | Nov 17 to 30 | Neither problem |

**What the catalogues of 1018 and 1055 hold** (detector 1, filter F146, measured on 2026-12-27 with
`the-search roman`)

- 1018 has 865 exposures in two runs, of 7 and 21 hours, with 12 days between them. Each lists about 100,000
  sources. Light curves need 3.4 of each file's 44 MB. An exposure in which a star that is shown has no point needs
  up to 7.7 MB more. Half of that is the segmentation map, which is read only if its rows do not say why.
- 70 of the 865 are on none of STScI's [visit lists](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets).
  STScI [says](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/commissioning-data-considerations)
  that such data "are not recommended for use, as the observatory configuration or data characteristics may
  be highly non-standard". One of them, visit `0101801004001001001`, points at Beta Carinae, 20 degrees away;
  the other 69 show the same field as the rest. The command reads only what is on a list.
- 1055 has 1,468 exposures of two different fields, half of them each. All are on a list. Being on a list does
  not make an exposure good: the positions in the catalogue of visit `0105501001001010001`, exposure 5, are 22″
  off (11.8″ in right ascension, 18.5″ in declination, against exposure 4 of the same visit).
- Positions of stars of AB magnitude 18 to 20 repeat to 1.0 mas per axis in 1018 and 1.3 mas in 1055.
- Brightness repeats to 0.67% to 0.78% at AB 17 to 19 in 1018, 1.0% at 20 and 1.9% at 22. The errors in the
  catalogues are smaller: 3.3 to 3.6 times at AB 17 to 18, 2 to 2.5 times at 19 to 20 and 1.4 times at 22. So
  those errors alone cannot tell whether a star varies.
- **Changes near 1% between the two runs of 1018 cannot be trusted.** From the first run to the second, stars in
  one place on the detector lose up to 0.6% against the average and stars in another gain as much. STScI says
  that ice on the detectors dims some places more than others, and that the telescope was dried from November
  20, between the runs. We correct each exposure only as a whole.
- **Single stars change by more between those runs**: half of them by more than 1%, and one in 13 by more than 5%. The
  telescope had turned by 13 degrees. So [the search for stars that dim](14-roman-dips.md) never compares the two.
- **In other data the false changes are larger.** STScI
  [says](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/commissioning-data-considerations)
  that ice changes the throughput by a few percent in about a month, and by 10 to 15% in F062 and F087. What is
  left of that after levelling, in programme 1043 (detector 1, listed visits, stars with errors below 1%), is
  the difference between two dates that one star in ten exceeds:

  | Time between | F146 | F087 | F062 |
  |---|---|---|---|
  | 3 to 4 days | 1.2% | 1.6% | 1.9% |
  | 28 to 32 days | 1.6 to 2.2% | 2.2 to 3.5% | 4.1 to 7.0% |

- STScI adjusted the focus on October 3, 8 and 12, 2026 and calls what is older than the last one "before final
  focus". Measured in the same way, September 20 and 21 differ by 13 to 31% from later dates of 1043, although
  those exposures are on a list. The command says how many of the exposures it used are from before October 12.
- **A star without a point in an exposure need not be gone.** Measured with pyarrow on the 36 exposures of
  `the-search verify roman`, for the 105,000 light curves with 15 or more points and a steady position. They lack
  330,000 points:

  | What the exposure has there | Brighter than AB 21 | Fainter |
  |---|---|---|
  | a row without a usable fit within 0.2″: seen, not measured | 323 | 26 |
  | a measurement 0.05 to 0.2″ off, nearly always of the star itself | 5,224 | 42,269 |
  | nothing: the place is outside the detector or at its edge | 21,962 | 59,939 |
  | nothing: not listed | 6,951 | 192,828 |

  `tools/check/roman_missing.py` says for any place what a catalogue has there, and checks the reasons that the command
  gives.
- **Whose light it became.** The segmentation map (`_segm.asdf`, "L4 segmentation" above) says for each pixel which row of
  the catalogue has it, or none. In 1018 its labels are the rows of the catalogue one for one. In the exposure where this
  was counted, 99.4% of the rows have the pixel at their own middle. For the points of the last line of the table, on the
  same 36 exposures (2026-12-28; counted again there are 199,754 of them, 25 fewer than above):

  | The star's pixel belongs to | Brighter than AB 18 | 18 to 21 | 21 to 22 | Fainter |
  |---|---|---|---|---|
  | a neighbour's row: its light curve and the star's share an exposure | 31 | 4,255 | 15,826 | 7,146 |
  | a row that is never seen beside the star | 46 | 989 | 2,061 | 2,163 |
  | no row | 338 | 1,279 | 23,627 | 141,993 |

  - **The neighbour's row mostly has the star's light as well.** Its `segment_flux` is higher than when both are listed, by
    1.00 times the star's own in the middle case for stars of AB 18 to 21 (0.90 to 1.08 for half of the 1,361 that share
    five exposures or more), and by 0.62 to 0.81 times at AB 21 to 23.5. But for 6 in 100 of the first, and 13 to 20 of the
    second, it is less than a quarter. So the command says whose the pixel is, and not where the light went. One shared
    exposure is enough to call it a neighbour: the 74 of AB 18 to 21 that have only one get 0.94.
  - **The row that is never seen beside the star** can be the star itself. Of those with their middle within 0.2″ of
    stars of AB 22 to 23.5 57% are never seen beside them, and they are as bright as the star, only fitted
    further than 0.2″ off. So neither is said.
  - **No row does not mean no light.** Of three bright cases looked at in the image, two have light of the star in the pixel,
    up to 43,000 nJy, and the third lies in a gap of 8 by 8 pixels without data. A [review](https://github.com/0xRowdy/the-search/pull/99#pullrequestreview-6529074360)
    looked at the pixels of 613 fainter ones in three exposures. At AB 21 to 22 they hold 0.08 to 0.10 of the star's usual
    light in the middle case, as those of listed stars do, and 87% are brighter than the brightest pixel of the faintest
    tenth of the rows. So being too faint does not explain them. At AB 22 to 23.5 only 40% are.
  - **Bounding boxes would have misled.** 97% of the missing stars brighter than AB 18 lie in the box of a listed row,
    but only 19% on a pixel that belongs to one. Between AB 18 and 21 it is 91% and 80%.
  - The pixel comes from the rows around the star, which say where they are on the sky and on the detector. Twelve
    nearest rows fit a plane to 0.003 pixels.
  - 43 programmes had a map for each catalogue of a single exposure on 2026-12-28. One of each was opened: the
    labels are packed with LZ4, 0.4 to 5 MB, and are the second block of data, but the first in programme 1008.

  The second row of the table is hardly ever a neighbour. A [review](https://github.com/0xRowdy/the-search/pull/67#issuecomment-8130723354)
  counted all 47,505 such points: in 99.4% of them the light curve of what was measured never has a point in the same
  exposure as the star, and of the stars that do have their point only 0.007% have a second measured row that near. For
  stars of AB 20 to 25 it is as bright as the star, within 3% in the middle case. So the star was measured off its place.
- **How a row without a fit finds its star.** `ra` and `dec` are the middle of the light (`ra_centroid`, `dec_centroid`),
  finite in all 1,858 such rows. For stars that are measured well this is 21 mas from the usual fitted place in the
  middle case, below 84 mas for 95 in 100, and below 180 mas for 9 in 10 of those brighter than AB 16. Of the 1,858, 349
  lie within 200 mas of a star that lacks a point there. Moved by 1.5 to 3″ they do so 5 or 6 times on average, and 8 are
  expected from how many there are further out. Between 300 and 500 mas there are 24, and 31 after moving them.
- **The outline of an exposure** (`s_region`) is good to 0.5″. On detector 1 measured sources lie up to 0.32″ outside it, and
  from 0.25″ inside it on, stars brighter than AB 21 are measured nearly as often as elsewhere (96 to 99%). Over all 18
  detectors the true edge lies between 0.50″ outside it and 0.40″ inside ([the same review](https://github.com/0xRowdy/the-search/pull/67#issuecomment-8130723354)).
- An image flag only says that one of the source's pixels has a remark. Nearly every star brighter than AB 18
  has one, so flagged points are counted and shown, not left out. A flag on the fit is on 1 star in 10.
- **STScI publishes no such numbers for catalogues.** The nearest is how still the telescope holds: about
  [3 mas per axis](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/commissioning-data-considerations)
  by December, against a requirement of 8.

**Derived products from real Roman data**

- `https://data.lsdb.io/hats/roman_gbtds_commissioning/`: 57,476,924 sources in the bulge survey fields, eight filters, Parquet, **CC BY 4.0**. Cite Terry et al. 2026, arXiv:2612.19240. It has no magnitude errors.
- `s3://roman-rapid-rally` (us-east-1, anonymous): 18.08 TB from the RAPID difference-imaging team, with 14,087,328 alerts in Avro. Its README calls it unvetted test output, not a release. `cosmos/`, `hltds/` and `kepler/` are real; **`synthetic/hltds-injected/` contains fake sources.** The object light curves are also Parquet at `data.lsdb.io/hats/roman_rapid_rally_dia_object/` (7,844,067 rows).

A regular public RAPID alert stream: UNVERIFIED. The README mentions one Kafka topic holding these test alerts for 30 days.

### Simulated data (never mix with the above)

| Dataset | Location | Format | Notes |
|---|---|---|---|
| OpenUniverse2024 | `https://nasa-irsa-simulations.s3.us-east-1.amazonaws.com/` prefix `openuniverse2024/` | FITS, Parquet | Preview DOI 10.26131/IRSA569; full DOI 10.26131/IRSA596. One image seen: 41 MB. Total size UNVERIFIED |
| STScI pipeline simulations | `stpubdata` prefix `roman/nexus/soc_simulations/` | ASDF; input catalogs FITS | Input catalogs about 500 to 560 MB each |
| OpenUniverse copy | `stpubdata` prefix `roman/nexus/open_universe/` | not opened | `TDS/` and `WAS/` |

"Roman I-Sim" is simulation software, not a dataset. **No public download of simulated Galactic Bulge light curves was found.** UNVERIFIED whether one exists.

**Attribution.** Use the text on STScI's [Roman citation page](https://roman-docs.stsci.edu/roman-acknowledgements-and-citation-guidelines), naming the programme IDs used.

---

## 3. JWST

- **S3 mirror:** `stpubdata`, prefix `jwst/public/`. Level-3 time series sit at `jwst/public/jw<program>/L3/t/o<obs>/`.
- **Search API:** POST to `https://mast.stsci.edu/search/jwst/api/v0.1/search`. Took 3 to 8 s.
- **Older API:** `https://mast.stsci.edu/api/v0/invoke`. **Unreliable today:** answers took from 1 to 127 s, and several requests timed out. Prefer the search API plus S3.
- **Download without S3:** `https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:JWST/product/<file>`. Range requests work.

```
POST https://mast.stsci.edu/search/jwst/api/v0.1/search
{"conditions":[{"exp_type":"NRS_BRIGHTOBJ"},{"access":"PUBLIC"},{"productLevel":"3"}],
 "limit":2,"sort_by":["publicReleaseDate"],"sort_desc":[true]}

303 public filesets. Newest:
 TOI-1801  observed 2025-12-22  public 2026-12-23
 K2-18     observed 2025-12-09  public 2026-12-10
```

**Files for TRAPPIST-1e** (programme 1331, observation 2, prefix `jwst/public/jw01331/L3/t/o002/`):

| File suffix | Size | Format | Use |
|---|---|---|---|
| `_x1dints.fits` | 634,798,080 bytes | FITS | One spectrum per integration |
| `_whtlt.ecsv` | 579,995 bytes | **ECSV text** | White-light curve; no FITS needed |
| `_x1dints.png` | 86 KB | PNG | Preview |

```
MJD_UTC_NRS1 BJD_TDB_NRS1 whitelight_flux_NRS1
60245.94265064885 60245.947171189844 11.234779909742741
```

ECSV is space-separated text after `#` header lines. Flux is in Jy; time is in days. This file has 10,497 integrations.

**Exclusive access (Cycle 6 policy).** Default 12 months for GO programmes up to Medium size and for Survey programmes, chosen shorter by some teams. Large, Treasury and Calibration programmes start public. Metadata is searchable during the exclusive period, but the files need authorisation.

**Licence.** Most MAST data is CC0. Community high-level products are CC BY 4.0. The Guide Star Catalog and DSS are CC BY-NC-SA 4.0. No numeric MAST rate limit was found.

---

## 4. Catalogs and other archives

### NASA Exoplanet Archive

- **Endpoint:** `https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=...&format=json|csv`. Default is VOTable. About 1 s per query.
- **Tables:** `pscomppars` (6,488 rows today), `ps`, `stellarhosts`, `toi`, `ml`, `spectra`, `transitspec`, `emissionspec`, `object_aliases`.

```
GET .../TAP/sync?query=select+top+2+pl_name,hostname,gaia_dr3_id,sy_dist,pl_rade,pl_eqt,pl_insol,st_teff+from+pscomppars+where+hostname='TRAPPIST-1'&format=json

[{"pl_name":"TRAPPIST-1 b","hostname":"TRAPPIST-1","gaia_dr3_id":"Gaia DR3 2635476908753563008",
  "sy_dist":12.42988881,"pl_rade":1.11600000,"pl_eqt":397.60,"pl_insol":4.1530,"st_teff":2566.00}, ...]
```

- **Units:** `sy_dist` pc, `pl_rade` Earth radii, `pl_bmasse` Earth masses, `pl_orbper` days, `pl_eqt` K, `pl_insol` Earth flux, `pl_trandep` percent, `pl_trandur` hours, `st_rad` solar radii.
- `gaia_dr3_id` is a string with a `Gaia DR3 ` prefix; strip it before joining.
- `sy_w1mag` was null even for TRAPPIST-1. Do not rely on it for infrared excess work.
- **Atmospheric spectra:** the `spectra` table lists metadata, including 413 JWST spectra, and a `spec_path` such as `80/70/32/30/WASP_39_b_3.11466_3868_2.tbl`. Five guessed base URLs returned 404. **The data points are UNVERIFIED as machine-fetchable.** Ask the archive's helpdesk.
- Rate limit and licence text: not found. UNVERIFIED.

### Gaia: DR4 is out

Released **2026-12-02**. `gaiadr4.gaia_source` has 2,000,033,276 rows. `all_source_*` tables cover 2,793,009,568 sources.

**TAP:** `https://gea.esac.esa.int/tap-server/tap/`. Formats: CSV, JSON, VOTable.

- **Sync** returned HTTP 503 on 2 of 4 tries (`maximum number of synchronous queued jobs (150) reached`).
- **Async** accepted every job and valid queries finished within about 15 s: POST to `/async` with `PHASE=RUN`, poll `/phase`, then read `/results/result`.

| Anonymous quota (ESA) | Value |
|---|---|
| Sync and async timeout | 60 s each |
| Rows per query | 50,000 |
| Job retention | 24 h |
| Active queries | 100, **shared by all anonymous users** |

**Bulk:** `https://cdn.gea.esac.esa.int/Gaia/gdr4/`. Regular Parquet (ZSTD, 123 columns), range requests work. `gaia_source` is 586 GB in total. File listing: `https://gaia-dr4.eu-1.cdn77-storage.com/?prefix=Gaia/gdr4/GaiaSource/&max-keys=8`. A sky-partitioned copy is at `https://data.lsdb.io/hats/gaia_dr4/gaia/`, better for region reads.

**New DR4 tables of direct interest** (row counts from the live archive):

| Table | Rows | Use |
|---|---|---|
| `gaia_exoplanet_candidates` | 9,595 | Astrometric companions |
| `vari_planetary_transit` | 1,007 | Transits seen by Gaia |
| `nss_two_body_orbit` | 5,901,111 | Binary false-positive check |
| `ap_class_ir` | 533,490,385 | Classification using infrared photometry |

**Licence: CC BY-NC 3.0 IGO.** Free to use with credit, but not commercially. This needs a project decision, since open-source users may not expect it.

Other hosts: ARI Heidelberg returned 503 after 136 s. AIP Potsdam gave one 503 on a query, then reported itself available.

### 2MASS, AllWISE, CatWISE2020, unWISE

| Catalog | Parquet | IRSA table |
|---|---|---|
| 2MASS | `https://data.lsdb.io/hats/two_mass/two_mass/` (470,992,970 rows, ZSTD) | `fp_psc` |
| AllWISE | `https://nasa-irsa-wise.s3.us-west-2.amazonaws.com/` prefix `wise/allwise/catalogs/p3as_psd/healpix_k5/` (747,634,026 rows, 340 GB, SNAPPY) | `allwise_p3as_psd` |
| unWISE time-domain | same bucket, prefix `unwise/neo7/catalogs/time_domain/healpix_k5` (not opened) | `unwise_2019` |
| CatWISE2020 | none found | `catwise_2020` |

AllWISE has 12,288 files split by sky tile, for example `wise-allwise.parquet/healpix_k0=6/healpix_k5=6390/part0.snappy.parquet` (21 MB).

```
GET https://irsa.ipac.caltech.edu/TAP/sync?QUERY=SELECT+source_name,ra,dec,w1mpro_pm,w2mpro_pm,pmra,pmdec+FROM+catwise_2020+WHERE+CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',346.6264,-5.0435,0.003))=1&FORMAT=csv

J230630.12-050234.7,346.6255090,-5.0429806,11.117,10.917,1.14971,-0.57304
```

That query took **52 s**. IRSA's older Gator service answered a similar cone in 1.3 s, but in the fixed-width IPAC table format:
`https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?catalog=catwise_2020&spatial=cone&objstr=346.6264+-5.0435&radius=10&radunits=arcsec&outfmt=1`

IRSA limits: sync 5 minutes, async 3 days. Most IRSA data is CC0. Magnitudes are in the Vega system for WISE and 2MASS (general knowledge, not checked here).

### SPHEREx

- **DR1 was released in November 2026** and weekly quick releases continue as QR3. Use DR1 and QR3 together. QR2 leaves direct download after February 2027.
- **S3:** `https://nasa-irsa-spherex.s3.us-east-1.amazonaws.com/`, prefixes `dr1/`, `qr3/`, `qr2/`. The newest QR3 folder seen was `2026W47_2A`, about five weeks behind today.
- **Search:** `https://irsa.ipac.caltech.edu/SIA?COLLECTION=spherex_qr3&POS=circle+346.6264+-5.0435+0.01&RESPONSEFORMAT=CSV&MAXREC=2`. Took 0.6 s. Each row gives a direct FITS link and the S3 key.
- **Units:** `em_min` and `em_max` in metres; pixel scale 6.15 arcsec; coverage 0.75 to 5.0 micron.
- **Format:** images are FITS only, about 66 MB each.
- **Gap:** IRSA's Spectrophotometry Tool extracts spectra at a position, but only a web page was found. No API: UNVERIFIED.
- **Cite:** DOIs 10.26131/IRSA678 (DR1 images), 10.26131/IRSA679 (all-sky cube), 10.26131/IRSA662 (QR3), plus the acknowledgement text on IRSA's page.

### TESS

- **S3:** `stpubdata`, `tess/public/tid/s<sector>/<TIC as 16 digits, split in fours>/`. Sector 109 is present, uploaded 2026-12-03.
- For TRAPPIST-1 (TIC 278892590), sector 70:

```
tess/public/tid/s0070/0000/0002/7889/2590/tess2023263165758-s0070-0000000278892590-0265-s_lc.fits   1,863,360 bytes
```

- **Parquet copy:** `https://data.lsdb.io/hats/tess/tess_lightcurve/tess_lightcurve/` has 1,592,430 light curves, about 1.6 TB, built 2026-01-27. Each row holds one star and sector (`ticid`, `sector`), with the light curve as nested lists. Footer read successfully; ZSTD. The one partition opened was 395 MB with a single row group, so read only the columns needed.
- **Format on S3:** FITS. Needed for sectors newer than the Parquet copy.
- The TESS Input Catalog is available as Parquet at `stpubdata`, `tess/public/hats/tic/`.

### Breakthrough Listen

- **API:** `http://seti.berkeley.edu/opendata/api/` with `list-targets` (12,087 names), `list-telescopes` (GBT, Parkes, APF), `list-file-types` and `query-files`. Plain HTTP. At most 500 files per query.
- **Ask it one small question at a time, and never in bulk.** Its answers can take very long. Keep them, so that nobody has to ask twice. On
  2026-12-30 it stopped answering at 11:26 UTC, after some 270 questions from us. Whether that was the cause, we do not know ([note
  20](20-volunteer-pilot.md#what-would-the-archives-notice)).
- **By position:** all of `target=` (empty), `pos-ra`, `pos-dec` and `pos-rad`, in degrees.

```
GET http://seti.berkeley.edu/opendata/api/query-files?target=HIP99427

{"result":"success","data":[{"target":"HIP99427","telescope":"GBT","file_type":"HDF5",
 "center_freq":1475.09765625,"mjd":57752.9609375,"ra":302.7191,"decl":77.2411125,
 "size":241777264,"md5sum":"a6666bc6...","url":"https://bldata.berkeley.edu/pipeline/.../...0002.h5"}]}
```

- **Units:** frequency MHz, size bytes, coordinates degrees. File downloads support range requests.
- **Formats:** HDF5, filterbank, raw baseband. Filterbank is the simplest to parse.
- **Known fault:** many GBT HDF5 files carry a wrong declination for southern targets, by up to about 2 degrees ([issue 19](https://github.com/UCBerkeleySETI/breakthrough/issues/19), open). Search by name, or widen the radius by 2 degrees.
- **TRAPPIST-1 returned no files.** Licence text: not found. UNVERIFIED.

### SIMBAD and VizieR: currently degraded

The CDS homepage says it is handling a cybersecurity incident and has taken systems offline. The Strasbourg SIMBAD, VizieR and TAPVizieR addresses returned 404 or timed out. **The X-Match service is listed as unavailable.**

| Service | Mirror | Result |
|---|---|---|
| VizieR cone search | `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv` | Works, 1.3 s, TSV |
| VizieR cone search | `https://vizier.idia.ac.za/viz-bin/asu-tsv` | Works, 3.0 s, TSV |
| Name resolver | `https://vizier.idia.ac.za/viz-bin/nph-sesame/-ox/?TRAPPIST-1` | Works, 1.4 s, XML |
| SIMBAD TAP | `https://simbad.cfa.harvard.edu/simbad/sim-tap/` | Timed out on every try |
| SIMBAD TAP | `https://simbad.idia.ac.za/simbad/sim-tap/` | Could not connect |

```
GET https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=II/328/allwise&-c=346.6264-05.0435&-c.rs=10&-out=AllWISE,RAJ2000,DEJ2000,W1mag,W2mag,W3mag,W4mag&-out.max=3

AllWISE              RAJ2000      DEJ2000      W1mag   W2mag   W3mag  W4mag
J230630.02-050234.1  346.6251050  -05.0428184  10.068  9.807   9.510  8.565
```

CDS warns that the largest catalogs are missing from some mirrors, and that the CfA SIMBAD copy stops at 2026-10-14. Licence terms could not be read because the page is down. UNVERIFIED.

---

## 5. Cross-matches that save us work

| Join | Where | Status |
|---|---|---|
| Gaia DR3 to AllWISE | `gaiadr3.allwise_best_neighbour` | Works |
| Gaia DR3 to 2MASS | `gaiadr3.tmass_psc_xsc_best_neighbour` | Works |
| Gaia DR4 to DR3 | `gaiadr4.dr3_neighbourhood` (2,448,832,159 rows) | Works |
| Gaia DR4 to AllWISE or 2MASS | **No table in DR4** | Go through DR3, as below |
| CatWISE2020 inside the Gaia archive | `external.catwise2020` | Listed; no ready-made match table |
| Exoplanets to Gaia DR3 | `pscomppars.gaia_dr3_id` | Works |
| TESS to Gaia | `GAIA` column of the TESS Input Catalog | Works; the ID arrives as a string |
| LSST alerts to Gaia, SIMBAD, Milliquas | Fink `f:xm_*` fields | Present |
| Any two VizieR tables | CDS XMatch | **Down** |

**One query that links a DR4 star to its infrared counterparts** (ran in about 15 s, async):

```sql
SELECT d4.source_id, n.dr3_source_id, n.angular_distance AS dr3_dist_mas, n.probable_match,
       w.original_ext_source_id AS allwise, w.angular_distance AS wise_dist_arcsec,
       t.original_ext_source_id AS tmass, d4.phot_g_mean_mag
FROM gaiadr4.gaia_source AS d4
JOIN gaiadr4.dr3_neighbourhood AS n ON n.source_id = d4.source_id
LEFT JOIN gaiadr3.allwise_best_neighbour AS w ON w.source_id = n.dr3_source_id
LEFT JOIN gaiadr3.tmass_psc_xsc_best_neighbour AS t ON t.source_id = n.dr3_source_id
WHERE d4.source_id = 2635476908753563008
```

```
2635476908753563008,2635476908753563008,0.10103004,true,J230630.02-050234.1,0.09265511,23062928-0502285,15.624415
```

**Traps**

- `angular_distance` is in **milliarcseconds** in `dr3_neighbourhood` but **arcseconds** in `allwise_best_neighbour`.
- Gaia source IDs can change between releases. Always join through `dr3_neighbourhood`, even though TRAPPIST-1 kept its ID.
- The catalogs were taken years apart. TRAPPIST-1 moves about 1 arcsec per year, so a naive position match fails for exactly the nearby stars we care about. Apply proper motion first.

**For our own large matches,** the HATS catalogs on `data.lsdb.io` are already split by HEALPix sky tile and include margin tables for tile edges. Matching tile by tile locally replaces the missing XMatch service.

---

## 6. Suggested build order

1. HTTP client with range requests, timeouts, backoff and one queue per host.
2. JSON and CSV readers with exact 64-bit integers. This unlocks Fink, ALeRCE, the Exoplanet Archive, Gaia TAP, MPC and JPL.
3. Parquet reader with the features in decision 2, plus a HEALPix index function. This unlocks PPDB, Gaia DR4, AllWISE, 2MASS and Roman catalogs.
4. ECSV reader (small). This unlocks JWST white-light curves.
5. FITS binary tables, for JWST spectra and new TESS sectors.
6. Filterbank reader, for Breakthrough Listen.

## 7. UNVERIFIED, collected

- Fetchable address for the Exoplanet Archive's spectrum files.
- Numeric rate limits for Fink, ALeRCE, ANTARES, MAST, MPC and the Exoplanet Archive.
- Licence text for Fink, ALeRCE, ANTARES, MPC, Breakthrough Listen, the Exoplanet Archive, SIMBAD, VizieR and the two Rubin Parquet snapshots.
- LSST cutouts from ANTARES.
- Any public AMPEL endpoint for LSST.
- A steady public RAPID alert stream for Roman.
- Simulated Galactic Bulge light curves for Roman, and the total size of OpenUniverse2024.
- An API for SPHEREx extracted spectra.
- Contents of the unWISE Parquet (listed, not opened), and which sectors the TESS Parquet covers.
- The unit of `hats_estsize`.

## 8. Main sources

- Rubin: [recent data releases](https://rubinobservatory.org/for-scientists/data-products/recent-data-releases), [alerts and brokers](https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers), [RTN-011](https://rtn-011.lsst.io/RTN-011.pdf)
- Brokers: [Fink LSST docs](https://doc.lsst.fink-broker.org/), [Lasair REST docs](https://lasair-lsst.readthedocs.io/en/main/core_functions/rest-api.html), [Pitt-Google listings](https://mwvgroup.github.io/pittgoogle-client/listings.html)
- Roman: [data access FAQ](https://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq), [commissioning datasets](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets), [archive opening](https://www.stsci.edu/contents/newsletters/2026-volume-43-issue-02/announcing-the-opening-of-the-nancy-grace-roman-space-telescope-data-archive), [OpenUniverse2024](https://irsa.ipac.caltech.edu/data/theory/openuniverse2024/overview.html)
- JWST and MAST: [data use policy](https://archive.stsci.edu/publishing/data-use), [Cycle 6 key policies](https://jwst-docs.stsci.edu/jwst-opportunities-and-policies/jwst-call-for-proposals-for-cycle-6/jwst-key-policies) (read through a search summary)
- Gaia: [DR4 contents](https://www.cosmos.esa.int/web/gaia/dr4), [quotas](https://www.cosmos.esa.int/web/gaia-users/archive/collaborate), [licence](https://www.cosmos.esa.int/web/gaia-users/license), [Exoplanet Archive note giving the release date](https://exoplanetarchive.ipac.caltech.edu/docs/GaiaMission.html) (read through a search summary)
- IRSA: [cloud access](https://irsa.ipac.caltech.edu/cloud_access/), [SPHEREx DR1](https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_dr1.html), [SPHEREx quick releases](https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_qr.html), [terms of use](https://irsa.ipac.caltech.edu/data_use_terms.html)
- Others: [MPC observations API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/), [JPL SSD APIs](https://ssd-api.jpl.nasa.gov/doc/index.php), [CDS status](https://cds.unistra.fr/), [LSDB data access](https://docs.lsdb.io/en/latest/data-access/datalsdb.html)
