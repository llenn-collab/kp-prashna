# KP Stellar numerical conformance — 2026-12-26

> **Historical.** The engine now follows [PLAYBOOK.md](PLAYBOOK.md). The ayanamsa, house-frame and geocentric options and the comparison scripts named here no longer exist.
> The last commit that has them is `b83a735`.

**Engineering PASS; strict external acceptance NOT MET.**

Reference: user chart 117, Nashik, 2026-12-26 13:55 IST, 19.9975 N 73.7898 E, KP New, mean node, Placidus. Longitudes printed to integer arcseconds; rounding policy unknown.

| Profile | Max planet error arcsec | Max cusp error arcsec | Max dasha error seconds | Lord chains |
|---|---:|---:|---:|---:|
| Legacy | 23.359503 | 89.247999 | 282710.676743 | 82/84 |
| New KP, legacy UT | 0.372380 | 1.017048 | 4881.288297 | 84/84 |
| New KP, UTC-TT | 0.547859 | 1.017048 | 1908.489536 | 84/84 |
| MD-calibrated diagnostic | 0.700642 | 1.020276 | 0.250010 | 84/84 |

Calibrated row inverts only observed Mahadasha end, then predicts four remaining ends; not independent acceptance. Source profile all nine occupancies, five ruling factors and five dasha lords agree. Strict gate exit 1.

## Architecture and blast radius
Explicit immutable request conventions instead of global correction; native state owned by Judgment Sky, no ephemeris replacement or fallback. New KP uses published Balachandran quadratic (continuous TT interpretation); mean equinox; optional WGS84 geocentric cusp latitude and true/mean obliquity. Geocentric latitude is experimental parity hypothesis, not standard Swiss Placidus. Explicit UTC-TT/UT1 path preserves legacy defaults. Five levels share exact half-open rational partition. Calibration stays in comparison utility.
47/47 tests pass; 102/102 hashes, 51/51 native pairs pass; ten replayed legacy charts identical in all original fields; 249 table rows identical. Schema 1 additive keys may affect strict consumers. H01 location/timezone change at same instant leaves all nine longitudes identical. No other downstream consumer or independent reviewer inspected.
The Saturn sensitivity is 208.1925 minutes per arcsecond; target lunar residual 0.004803 arcsec. Source phase error -0.15278244 arcsec versus MD-inferred phase. Exact backend formula is not identified. One epoch cannot separate ayanamsa, lunar epoch and astronomical convention. Public KP Stellar client confirms 365.25-day year and proportional nesting but receives MD anchor from backend. No copied code or private API calls. Before 1972 Swiss treats historical civil time as UT1; future leap seconds unknown.
## Evidence
- [Regression](02_verification/stellar-full-tests.log)
- [Fixture](02_verification/fixtures/kp-stellar-117.json)
- [All residuals](02_verification/stellar-conformance.json)
- [Legacy replay](02_verification/stellar-legacy-replay.json)
- [Native audit](02_verification/ephe-audit.json)
- [Plan](02_verification/stellar-accuracy-plan.md)
- [New KP interpretation](https://ephetron.org/ayanamsa/new-kp)
- [Swiss documentation](https://sources.debian.org/src/libswe/2.10.03-3.1/doc/swephprg.md)
- [KP Stellar public client](https://app.kpstellar.in/main.c994047da2b536b0.js), SHA256 4ab8645a15f3ef1177b31cffcc1be67b7bcfb914e2a2636fe9deae4cf9d5e162.
## Next
Four frozen predictions in ~/Desktop/KP-Prashna/02_verification/chart-catalogue/accuracy-lab/holdouts. Obtain reference longitudes and all five ends. H01 same instant different location; H02 historical; H03 withheld from fitting; H04 future exploratory. Compare raw residuals and rounded outputs separately. Do not promote fitted correction without holdout acceptance. Obtain unrounded longitudes if available.
Run python3 _tools/compare_stellar.py for strict gate (currently exit 1).

## H01–H04 revision
Superseding investigation: [H01–H04 revised engine report](stellar-H01-H04-report.md). Source vs experimental modes and actual reference query-window handling recorded separately.
