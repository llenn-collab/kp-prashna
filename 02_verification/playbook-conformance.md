# How far the engine conforms to the playbook

## Result

`python3 02_verification/conformance.py`

| Check | Passed |
|---|---|
| Golden vectors | 495 of 495 (2,820 expected values) |
| `chart_id` of each vector | 495 of 495 |
| Schemas and sections (K0.3) of inputs, `ChartState` and `DerivationTrace` | 495 of 495 |
| Invariants, on 788 charts, 300 of them random | 21 of 21 |

No expected value was edited, and no code looks at a vector's id.

Before RUN-0007 there were 1,139 vectors and 26 invariants. The other 644 and 5 test the rules for yes or no and dates, which are out of scope (ADR-0012) and kept in the
[annex](../annex/questions-and-dates/README.md). The engine passed all of them at commit `5d0dfe9`. On 2,639 charts, everything that stays has the same value as it had there.

Other checks: 520 random whole charts from 1841 to 2099, at latitudes up to 65 degrees, ran without an error, and the schemas and invariants held. The `jsonschema` library finds no fault in any
vector's inputs, chart or trace. All 102 data files match their hashes. `test_engine.py` checks that no verdict, chosen date or question appears in any output.

## Whole charts

`python3 02_verification/whole_charts.py`, full figures in [whole-charts.json](whole-charts.json)

Thirteen printed charts of Reader VI whose time and place could be read in the scan were cast from number, time and place alone.

| No. | Time | Planets more than 5' off | Largest cusp difference, II to VI |
|---|---|---|---|
| 72 | 1968-05-20 07:30 | none | 27' |
| 5 | 1968-09-21 12:30 | Moon 36' | 35' |
| 217 | 1968-12-01 17:30 | none | 14' |
| 37 | 1969-04-19 19:30 | Rahu and Ketu 10' | 29' |
| 29 | 1969-05-06 17:30 | none | 29' |
| 71 | 1969-05-11 08:30 | Mercury 36' | 24' |
| 247 | 1969-07-01 17:30 | none | 33' |
| 63 | 1969-07-06 06:30 | Saturn 9' | 39' |
| 125 | 1969-07-10 11:00 | Moon 14', Venus 7' | 287' |
| 114 | 1969-07-27 13:40 | none | 21' |
| 21 | 1969-07-30 15:32 | Moon 72', Mercury 11', Venus 6' | 20' |
| 171 | 1969-08-13 19:30 | none | 24' |
| 248 | 1969-10-06 06:30 | Mars 360' | 111' |

- **Planets:** the median difference is 0.4 minutes of arc, and 100 of 117 are within 2. All 117 fall in the house he prints, and 111 have the sub lord he prints.
- **Cusps:** the median is 2' for the fourth and 10' to 23' for the others. 123 of 156 cusps have the sub lord he prints. He read rounded tables of houses and the engine
  computes them, which GAP-009 expects. Nos. 125 and 248 are further off than rounding explains, and no latitude fits No. 125.

## Problems found in the playbook

Nothing in the playbook was changed for these.

1. **No. 248 holds a misprint.** The chart on p.290 prints Mars at 10-06 Sagittarius. His text on p.291 puts Mars in the star of Venus and the sub of the Sun, which is 16-06, and the sky agrees. The
   chart now stands only in the annex, and moving Mars changes none of its expected values.
2. **No. 21 is printed for 3-32 P.M.** (p.172), but every moving body fits 5-32 P.M. within 2'. The vectors use the printed positions, so they are not affected.
3. **Not every change of a rule is caught by a vector.** These points rest on the words of the clause:
   - which roles a member lists when four count (R2.2)
   - who makes a graha `tier_e`, and nodes in it (S3.2)
   - the star lord's effect or its direct houses for a node (S2.2), and a node standing for a planet in the other node's star (GAP-010)
   - house 1 in `judgment_houses` (K0.5), and two cusps at the same point (B2.3)

   `test_kernel_readings.py` checks the roles, tier e and the last two.

## Readings taken where the words leave room

| # | Clause | Left open | Reading taken |
|---|---|---|---|
| R-02 | R2.2 | whether a member lists a role that does not count, with four roles | it does; the words say every role |
| R-05 | K0.5 | no code for an unknown lineage profile, a malformed input, or a stated balance longer than its dasha | refused before there is a `ChartState` |

Both are fixed in `test_kernel_readings.py`. R-01, R-03, R-04 and R-06 to R-09 were about questions and dates and went with them.

## Still unproven

- Whether the engine's cusps or his are off in Nos. 125 and 248. Nobody else has checked them.
- Only 13 charts had a readable time and place, so the path from the real sky has had a small test.
