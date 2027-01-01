# How far the engine conforms to the playbook

## Result

`python3 02_verification/conformance.py`

| Check | Passed |
|---|---|
| Golden vectors | 1,139 of 1,139 (4,447 expected values) |
| `chart_id` of each vector | 1,139 of 1,139 |
| Schemas and sections (K0.3) of inputs, `ChartState` and `DerivationTrace` | 1,139 of 1,139 |
| Invariants, on 1,427 charts, 300 of them random | 26 of 26 |

No expected value was edited, and no code looks at a vector's id. The kernel was written from the specs; the vectors were run against it only when it was whole, and all passed the first time.

Other checks: 52 tests of the engine pass. 510 random whole charts from 1840 to 2100, at latitudes up to 65 degrees and over all 98 questions, ran without an error, and the schemas
and invariants held. The kernel's own schema checker gave the same verdict as the `jsonschema` library on 720 altered documents. All 102 data files match their hashes.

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
- **Yes or no:** the engine reaches all 11 printed answers it could be compared with. This flatters it: the vectors only hold answers that the playbook already gives.
- **Periods:** 6 of 9 printed periods are on the engine's list. No. 29 misses because the exact eleventh cusp falls at the end of Aquarius and his rounded one at 0 degrees Pisces, so
  Jupiter no longer signifies the eleventh. Nos. 72 and 248 miss because their pages give no ruling planets: the vectors then use all significators, while the real sky
  supplies ruling planets, which shorten the list.

A modern chart, No. 74 at Pune on 2026-12-21 16:24, runs from start to finish. There is nothing printed to compare it with.

## Problems found in the playbook

Nothing in the playbook was changed for these.

1. **No. 248 holds a misprint.** The chart on p.290 prints Mars at 10-06 Sagittarius, and the vectors take that. His text on p.291 puts Mars in the star of Venus and the sub of the
   Sun, which is 16-06, and the sky agrees. Moving Mars to 16-06 changes none of the expected values, so no rule rests on the slip.
2. **No. 21 is printed for 3-32 P.M.** (p.172), but every moving body fits 5-32 P.M. within 2'. The vectors use the printed positions, so they are not affected.
3. **Not every change of a rule is caught.** Twenty-four other readings were tried against the vectors. These were caught by none, so they rest on the words of the clause or on an invariant:
   - `not_tested` or `clear` as the name when motion is not read (Q2.3)
   - which roles a member lists when four count (R2.2)
   - whether delay may come from a decider that does not itself promise (Q2.6)
   - whether `needs_promise` looks at the decider or at the whole answer (Q2.6)
   - what `conditions_met` and the two sides show when motion already denies
   - nodes in tier e, by sign and as candidates (S3.2)
   - whether nodes count for `pace` (E2.2)
   - whether `antara_strength_rank` is given for a rejected ruling planet (E3.1)
   - the order of the sides when the houses are counted from another person's house
   - a joint period that ends on the day of judgment (E3.1)
   - the star lord's effect or its direct houses for a node (S2.2), and a node standing for a planet in the other node's star (GAP-010)
4. **Crime is named as sensitive but marked nowhere.** The spec and the glossary list it; no question carries it, and imprisonment and raid are unmarked.
5. **The periods have no upper end.** E3.1 covers the whole 120 years. For No. 74 the first period for going overseas starts in 2119.

## Readings taken where the words leave room

| # | Clause | Left open | Reading taken |
|---|---|---|---|
| R-01 | Q2.3 | lists denied, delayed and clear; the schema and glossary also have `not_tested` | `not_tested` when the row reads no motion |
| R-02 | R2.2 | whether a member lists a role that does not count, with four roles | it does; the words say every role |
| R-03 | Q2.6 | order of several labels | the order of the row, which the vectors support |
| R-04 | Q2.8 | an event date outside the 120 years | `NOT_JUDGED`, as without a date |
| R-05 | K0.5 | no code for an unknown lineage profile, a malformed input, or a stated balance longer than its dasha | refused before there is a `ChartState` |
| R-06 | E3.3 | the ayanamsa for a transit | the one for the year in which the body stands there |
| R-07 | E3.2, E3.3 | the length of each horizon | same day to midnight, one calendar month, one calendar year, and for `years` up to the last joint period |
| R-08 | E3.3 | a transit that began before the judgment | it keeps its real first day |
| R-09 | D1.3, E3.3 | labels such as 30 February when asking the sky | the last day of that month |

R-01, R-02, R-04 and R-05 are fixed in `test_kernel_readings.py`; R-06 to R-09 in `test_transits.py` and `engine.py`.

## Still unproven

- Whether the engine's cusps or his are off in Nos. 125 and 248. Nobody else has checked them.
- How the whole engine does on charts whose answers the playbook does not already give. Only 13 charts had a readable time and place.
- R-06 to R-09: the book does not say.
- Whether any of it predicts anything. No test here asks that.
