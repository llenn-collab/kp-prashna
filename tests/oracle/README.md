# Oracle comparison

Oracles find anomalies. They never set an expected value: 0 of the expected values in `golden_vectors.json` have the origin `oracle`.

| Oracle | What was compared | Result |
|---|---|---|
| SRC-MOIRA, page hashes of the Reader VI table | the 249 rows, grouped by Reader VI page 89 to 97 | 9 of 9 SHA-256 hashes equal. This also covers pages 89-91, 93 and 95, which are missing from the scan |
| SRC-ENGINE `divisions.table()` | all fields of the 249 rows | 249 of 249 equal |
| SRC-ENGINE `_significators` | tiers a to d in 28 printed charts | 336 of 336 houses equal |
| SRC-ENGINE dasha arithmetic, 365.25-day year, from the printed balance | 60 printed dates | 26 on the day, 24 one day off, 10 two days off. The playbook rule gives all 60 |

The engine's whole chart was not run, because Swiss Ephemeris is not installed where this was done. Its astronomy lies behind the port, so no vector depends on it.
Other open KP programs listed in `_shared/sources/catalog.md` were not run.
