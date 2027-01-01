# Frozen source-model predictions; no KP Stellar holdout outputs have been seen.

- H01: number 117, 2026-12-26T08:25:00+00:00, 51.5074, -0.1278: London — same instant, different location
- H02: number 74, 1980-04-15T05:30:00+05:30, 19.9975, 73.7898: Nashik — historical epoch
- H03: number 48, 2025-06-21T13:55:00+05:30, 19.9975, 73.7898: Nashik — different lunar phase and nutation
- H04: number 196, 2045-04-15T05:30:00+05:30, 19.9975, 73.7898: Nashik — future epoch; UTC leap-second extrapolation

Settings: KP New, mean node, Placidus. Request nine planetary and twelve cusp longitudes and five current dasha ending timestamps with timezone. H01 tests geometry and time-zone invariance. H02 and H04 span epochs; H03 is an independent date. Reserve H03 from any fit. H04 is exploratory because future UTC leap seconds are not known.
