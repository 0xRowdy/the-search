# Recorded answers

Real answers, asked for on 2026-12-27 (those of the TESS Input Catalog on 2026-12-28) and cut short. Nothing in them
was changed or made up: rows were left out, and from the tables of MAST and ESA also the columns' descriptions, from the
pages of Breakthrough Listen the head of the table, the rest of the page, blanks, and most of the 12,086 names in its
list of targets: 17 are left, or 8 in `listen-hd26965.html` and `listen-61cyga.html`.

| File | Question | What was left out |
|---|---|---|
| `lookup-wasp39b.json` | <https://exoplanetarchive.ipac.caltech.edu/cgi-bin/Lookup/nph-aliaslookup.py?objname=WASP-39%20b> | nothing |
| `lookup-ross128.json` | the same with `objname=Ross%20128` | nothing |
| `lookup-gj667.json` | the same with `objname=GJ%20667` | nothing |
| `lookup-gj667c.json` | the same with `objname=GJ%20667%20C` | nothing |
| `lookup-gj1.json` | the same with `objname=GJ%201` | nothing |
| `lookup-gj832.json`, `lookup-hd26965.json`, `lookup-61cyga.json`, `lookup-kepler16.json`, `lookup-luhman16.json`, `lookup-vb10.json` | the same with `GJ 832`, `HD 26965`, `61 Cyg A`, `Kepler-16`, `Luhman 16` and `VB 10` | nothing |
| `lookup-unknown.json` | the same with `objname=Bob%22%20or%20%271%27%3D%271` | nothing |
| `resolver-ross128.json` | `Mast.Name.Lookup` for `Ross 128` at <https://mast.stsci.edu/api/v0/invoke> | nothing |
| `tic-ross128.json` | `dbo.catalogrecord`, `id = 325275315`, at <https://mast.stsci.edu/vo-tap/api/v0.1/tic/sync> | nothing |
| `tic-gj667c.json`, `tic-gj1.json` | the same with `id = 154385809` and `id = 120461526` | nothing |
| `tic-gj832.json`, `tic-hd26965.json`, `tic-61cyga.json`, `tic-luhman16.json`, `tic-sirius.json`, `tic-vb10.json` | the same with `id = ` 139754153, 67772871, 165602000, 119862115, 322899250 and 176178205 | nothing |
| `tic-lalande21185.json`, `tic-kepler714.json` | the same with `id = ` 166646191 and 123499118 | nothing |
| `planets-gj667c.json` | `ps` where `default_flag = 1` and `pl_name` is one of the six names in `lookup-gj667c.json`, at <https://exoplanetarchive.ipac.caltech.edu/TAP/sync> | nothing |
| `planets-ross128.json` | the same for `Ross 128 b` | nothing |
| `gaia-kic8462852.json` | `gaiadr3.gaia_source` within an arcminute of RA 301.564417, Dec 44.456883, by brightness, at <https://gea.esac.esa.int/tap-server/tap/sync> | all but the 6 brightest stars |
| `gaia-trappist1.json` | the same around RA 346.622502, Dec -5.041341, in any order | all but TRAPPIST-1 and the 3 brightest stars |
| `gaia-luhman16.json` | the same around RA 162.328303, Dec -53.319398 | all but the star nearest to that place and the 3 brightest |
| `gaia-wolf359.json` | the same around RA 164.120497, Dec 7.014722, and within 3 arcminutes for stars that move more than 3500 mas a year | nothing |
| `gaia-vb10.json` | the same around RA 289.240652, Dec 5.151142 | all but VB 10 and the 3 brightest stars |
| `jwst-wasp39.json` | JWST in `dbo.obspointing` within an arcminute of WASP-39, at <https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync> | nothing |
| `jwst-ross128.json` | the same at Ross 128 | nothing: there are no rows |
| `jwst-sn2023ixf.json` | the same at the supernova SN 2023ixf, which has all three kinds of access | 143 of 147 rows |
| `jwst-hd95086.json`, `jwst-hip65426.json` | the same at HD 95086 and HIP 65426 | nothing |
| `jwst-gj832.json` | the same with RA 323.3 to 323.5 and Dec -49.05 to -48.95, around GJ 832 | the column `dataproduct_type` |
| `curves-ross128.json` | TESS, Kepler and K2 in the same table within 5 arcseconds of Ross 128 | nothing |
| `spectra-wasp39b.json` | `spectra` where `pl_name = 'WASP-39 b'` at <https://exoplanetarchive.ipac.caltech.edu/TAP/sync> | 27 of 31 rows |
| `roman-sdor.json` | POST to <https://mast.stsci.edu/search/roman_wfi/api/v0.1/search> for RA 79.559859, Dec -69.250316 (S Doradus) | 805 of 815 rows, and what was not asked for |
| `roman-ross128.json` | the same for RA 176.939543, Dec 0.795386 (Ross 128 in 2026) | nothing |
| `fink-ra62-dec48.json` | <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=62.00000&dec=-48.00000&radius=60.0&columns=r:diaObjectId,r:nDiaSources,r:midpointMjdTai&output-format=json> | all but the first 4 rows |
| `listen-gj447.html` | <https://breakthroughinitiatives.org/opendatasearch?project=all&file_type=HDF5&ra=176.9395&ra_range=0.0500&decl=0.7954&decl_range=0.05&perPage=100&search=Search> | no row |
| `listen-night-57532.html` | <https://breakthroughinitiatives.org/opendatasearch?project=GBT&file_type=HDF5&mjd=57532.0572&mjd_range=0.0243&perPage=100&search=Search> | 22 of 36 rows: files with coarse frequencies |
| `listen-gj1.html` | <https://breakthroughinitiatives.org/opendatasearch?project=all&file_type=HDF5&target=GJ1_S&perPage=100&search=Search> | no row |
| `listen-night-57803.html` | <https://breakthroughinitiatives.org/opendatasearch?project=Parkes&file_type=HDF5&mjd=57803.2081&mjd_range=0.0247&perPage=100&search=Search> | 24 of 33 rows: files with coarse frequencies, and of other stars |
| `listen-trappist1.html` | <https://breakthroughinitiatives.org/opendatasearch?project=all&file_type=filterbank&ra=346.6293&ra_range=0.0502&decl=-5.0450&decl_range=2.2&perPage=100&search=Search> | 91 of 100 rows |
| `listen-hd26965.html` | <https://breakthroughinitiatives.org/opendatasearch?project=all&file_type=HDF5&ra=63.8011&ra_range=0.0505&decl=-7.6785&decl_range=2.2&perPage=100&search=Search> | 44 of 51 rows: one file with fine frequencies is left for each target and night |
| `listen-61cyga.html` | <https://breakthroughinitiatives.org/opendatasearch?project=all&file_type=HDF5&ra=316.7648&ra_range=0.0641&decl=38.7738&decl_range=0.05&perPage=100&search=Search> | 30 of 34 rows, in the same way |
| `listen-none.html` | as `listen-gj447.html`, with `file_type=filterbank` | no row: there are none |
| `snad-trappist1.json` | <https://db.ztf.snad.space/api/v3/data/dr24/circle/full/json?ra=346.62790&dec=-5.04428&radius_arcsec=5.6> | nothing |
