# H01–H04 revised KP Prashna engine

> **Historical.** The engine now follows [PLAYBOOK.md](PLAYBOOK.md). The ayanamsa, house-frame and geocentric options and the comparison scripts named here no longer exist.
> The last commit that has them is `b83a735`.

**Source-based strict conformance NOT MET. Experimental linear fit meets the supplied planetary/numbered-cusp and available five-level dasha timing targets retrospectively; not independently certified.**

## Architect decision
Two shapes considered: (A) per-chart offsets and an assumed historical query clock, rejected; (B) immutable chart epoch and independently selected dasha instant, an explicit house-frame convention, separate auxiliary points, and a versioned empirical ayanamsa candidate, selected. No legacy defaults changed. No separate coding agent or independent review used.

New CLI: --house-frame apparent-civil, --include-auxiliary, --dasha-now, --dasha-at OFFSET_TIMESTAMP. The latter two are mutually exclusive; neither changes the astronomical chart. --dasha-now snapshots the actual clock once. The reference KP Stellar current query is not configurable; the offline comparison uses a compatible interval witness rather than asserting a capture time. Future chart before its epoch has null current periods.

## Reference provenance
Normalized observations from all four user-supplied JSON files are in [fixture](02_verification/fixtures/stellar-H01-H04-reference.txt); original upload SHA256s stored there. H01 uses London 51.50853 N, -0.12574 E, 2026-12-26 08:25 GMT (same instant as Nashik 13:55 IST), not the earlier guessed location. H01 reference dasha times are interpreted in IST because all five exactly repeat the Nashik reference despite the London chart zone. H02–H03 dates are IST. Actual capture time is unknown.
The inferred common Prana query interval is 13:55:00 to 15:12:16 IST on 2026-12-26. Witness 14:33:38 IST (09:03:38 UTC), not a configurable KP Stellar query nor claimed capture time. H04 chart is in 2045, so no current periods at this witness; no dasha timestamps were supplied.

## Residuals against integer-second reference values
| Chart | Source planets arcsec | Source numbered cusps arcsec | Source max dasha seconds | Fit planets arcsec | Fit numbered cusps arcsec | Fit max dasha seconds |
|---|---:|---:|---:|---:|---:|---:|
| H01 | 0.547859 | 0.613496 | 1908.489536 | 0.727369 | 0.561845 | 0.250010 |
| H02 | 0.582728 | 0.897604 | 1094.717171 | 0.927783 | 0.892410 | 0.584982 |
| H03 | 0.528647 | 0.521024 | 1059.435055 | 0.910573 | 0.552751 | 56.393241 |
| H04 | 0.454351 | 1.004228 | N/A | 0.994434 | 0.948156 | N/A |

Both models match 416/416 lord-chain components (13 positions + 12 cusps + actual Asc per chart), 52/52 occupancies, 192/192 significator groups, 20/20 ruling factors, 15/15 reported dasha lords. Physical planets include nine grahas plus Uranus, Neptune, Pluto; Fortune separately derived from actual Asc + Moon - Sun. Source actual Asc max 0.760167 arcsec, Fortune max 1.339202 arcsec. Source H04 II/VIII raw cusp max 1.004228 arcsec; rounded display within 1 arcsec. Experimental actual Asc H01 1.150934, H04 1.063444 arcsec; H01 Fortune 1.508240 arcsec. These are NOT full angular conformance. Reference rounding/truncation and fractional positions are unknown.

## Why the revised models work
Published New KP quadratic remains source-based. Planetary mean equinox and actual/numbered Placidus apparent equinox differ by nutation. The apparent-civil house convention uses civil UT and geographic-to-geocentric WGS84 latitude. Actual Asc is distinct from the numbered Asc. UTC-TT for source planets is optional, never conflated with house civil UT. All astronomical positions use official pinned Swiss files; no fallback, no replacement data.

The linear model **stellar-fit-v1** is experimental, fitted only to H01 and H02 current MD endpoints using legacy UT. Mean ayanamsa A = 22.374612145027225 deg + 50.26084724471191 arcsec/year × (TT JD - 2415124.5)/365.25 / 3600. H03 not used for the coefficient fit, but its results had been seen before choosing this model, so it is retrospective rather than a blind holdout. H04 angular only. The exact KP Stellar backend formula is unidentified. A single chart has no per-chart correction in this mode. Restrict to 1980-04-15 through 2045-04-15 UTC (observed epoch span); reject UTC-TT and fixed overrides with the fit. Explicit experimental provenance in chart JSON. No default promotion.

Other diagnostic models: constant mean-ayanamsa offset fit H01/H02 gives H03 4.165784 s but training errors >60 s; affine correction of quadratic gives H03 91.339501 s. Linear model passes observed primary limits for all available timing and numbered angular fields, but not actual Asc and not independently proven. MD-only calibration within each chart predicts other four dasha ends within 0.585 s, proving nesting conditional on anchor. Never count fitted MD or previously examined H03 as independent validation.

## Blast radius
The safe fact: query selects a period but never changes the chart epoch, native data, lunar balance, classical significators or planetary positions. Direct tests and 120-year repeat/half-open boundary tests exercise this. Outer bodies and Fortune remain outside the classical nine-graha table. No old JSON fields change without new flags. New optional fields may affect strict schema consumers. Actual date display is separated from chart epoch; snapshot time is explicit. No private backend calls, no external code agents, no Git commits. Future UTC leap seconds unknown, and full historical founder fidelity and unrounded independent reference not established.

## Evidence
- [Full comparison](02_verification/stellar-holdouts.json)
- [Calibration experiments](02_verification/stellar-H01-H04-calibration-experiment.json)
- [Regression log](02_verification/stellar-revision-full-tests.log)
- [Legacy replay](02_verification/stellar-revision-legacy-replay.json)
- [Native audit](02_verification/ephe-audit.json)
- [Plan](02_verification/stellar-holdout-plan.md)
- [Previous precision report](stellar-accuracy-report.md)

Output charts: ~/Desktop/KP-Prashna/02_verification/chart-catalogue/accuracy-lab/revised-H01-H04/ (4 source + 4 experimental charts and comparison.json).
Reproduce: python3 _tools/compare_holdouts.py (strict gate remains exit 1); --no-gate writes diagnostic outputs without certification.
Next: freeze this fit and obtain genuinely unseen charts with unrounded longitudes if possible, recorded current query capture timestamp or its period interval, and all five dasha endpoints. Do not promote fit until independently verified.
