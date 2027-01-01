# Where the current engine differs from the playbook

> **Scope since RUN-0007.** The playbook calculates a chart and judges no question (ADR-0012), and the engine follows. E-14, E-15 and E-17 to E-20 were resolved and then taken out again with the rules
> they belong to; of E-16 the two houses stay. Nothing in the engine differs from the playbook now.

> **All 20 are resolved.** The engine now follows the playbook. All 495 vectors and 21 invariants pass, and whole charts were run with Swiss Ephemeris: see the
> [conformance report](02_verification/playbook-conformance.md). The list below is kept as it was written, about the engine at `b83a735`, and its line numbers belong to that commit.

| # | Now in `01_calculation/` |
|---|---|
| E-01 | `kernel/significators.py` |
| E-02 | `kernel/dasha.py` |
| E-03 | `kernel/positions.py`, `kernel/ruling.py` |
| E-04 | `kernel/ruling.py` |
| E-05 | `kernel/ruling.py` |
| E-06 | `kernel/positions.py`, `conventions.py` |
| E-07 | `kernel/positions.py` |
| E-08 | `kernel/significators.py` |
| E-09 | `kernel/significators.py` |
| E-10 | `kernel/significators.py` |
| E-11 | `kernel/positions.py` |
| E-12 | `engine.py`, `kernel/contract.py` |
| E-13 | `kernel/chart.py`, `kernel/trace.py` |
| E-14 | out of scope (ADR-0012) |
| E-15 | out of scope (ADR-0012) |
| E-16 | `kernel/significators.py` |
| E-17 | out of scope (ADR-0012) |
| E-18 | out of scope (ADR-0012) |
| E-19 | out of scope (ADR-0012) |
| E-20 | out of scope (ADR-0012) |

The options without a witness are answered with `UNSUPPORTED_BOUNDARY_PARAM`. Not in the list, and kept: `--time-scale` and `--cusp-obliquity`, settings of the
astronomy that the playbook does not mention.

---

The playbook is the authority. The engine was read and its pure-Python parts were run, only to find differences; nothing in it
counted as evidence for a rule. **No engine file was changed.** Compared at commit `b83a735`.

Swiss Ephemeris is not installed in the environment used, so the engine's whole-chart command was not run. Differences that depend on it are marked
"read, not run".

## Must change to conform

| # | Playbook clause | Playbook | Engine now | Where | Effect |
|---|---|---|---|---|---|
| E-01 | S1.2, S2.1, S2.2, S3.1 (`node_agency`) | Rahu and Ketu act for planets joined to them, aspecting them, their sign lord and their star lord | nodes signify only the house they stand in and their star links | `01_calculation/engine.py:9` `_significators` | Of the 31 house lists the founder prints that are used as vectors, the engine matches 10. Over 28 printed charts it misses 426 of 1,445 house significators |
| E-02 | D1.2, D1.3, D2.1-D2.3 | dates on 30-day months, whole days, half-up, counted from the rounded balance | real days, 365.25 a year, as Julian days | `01_calculation/vimshottari.py:40`, `01_calculation/request.py:18` | 34 of the founder's 60 printed dates come out 1 or 2 days off, even when started from his own balance |
| E-03 | K5.2, R4.1 | a ruling planet in the star or sub of a retrograde planet is rejected | ruling factors are listed unfiltered | `01_calculation/engine.py:54` | on 17 of 19 charts the set of ruling planets differs, counting E-03 and E-04 together |
| E-04 | R3.1 | nodes join the ruling planets by conjunction, aspect or sign | nodes appear only when they happen to be a star lord | `01_calculation/engine.py:54` | as above |
| E-05 | R5.1-R5.3 | ruling planets have an order of strength and a strongest member | no order | `01_calculation/engine.py:54` | output missing |
| E-06 | B1.1, B1.2 | the founder's yearly ayanamsa table, constant through the year | a continuous Swiss Ephemeris model by default (`kp`), with `vp291`, `kp-new` and `stellar-fit-v1` as options | `01_calculation/conventions.py:5`, `01_calculation/ephemeris.py:18` | read, not run for the default. `kp-new` gives about 30 arcsec more than the table for the start of 1969 and about 42 more for the start of 2026. That can move a planet or cusp across a sub edge |
| E-07 | K5.1 | Rahu and Ketu are never retrograde | `retrograde` is true whenever speed is negative, which for the mean node is always | `01_calculation/engine.py:32` | any rule that reads the flag would wrongly reject every planet in a node's star |
| E-08 | S4.1 | each cusp's sub lord with its star lord, both retrograde flags and the houses it signifies | only the name of the sub lord | `01_calculation/engine.py:35` | output missing |
| E-09 | S5.1-S5.3 | for a group of houses: significators, rejected, fruitful, common with ruling planets | none | | output missing |
| E-10 | S3.2 | weakest tier e: joined with or aspected by the other tiers | none | `01_calculation/engine.py:9` | output missing |
| E-11 | K0.5, B1.3 | years before 1840 are refused | any year from 1 to 9999 is accepted | `01_calculation/request.py:28` | a chart without a founder's ayanamsa is returned as if it had one |
| E-12 | K0.8, K0.1 | whole arcseconds, exact arithmetic | floating-point degrees | throughout | two engines cannot agree byte for byte |
| E-13 | K0.6, K0.7 | `ChartState` and `DerivationTrace` apart, `chart_id`, fixed order of grahas | one JSON with settings, file hashes and results together | `01_calculation/engine.py:42` | output shape |
| E-14 | Q1.1, Q1.2, TBL-TOPICS, TBL-RELATIONS | a question is an input: 98 kinds, each with its houses, and the person it is about | no question is accepted | `01_calculation/request.py` | input missing |
| E-15 | Q2.1-Q2.8, Q3.1, Q3.2 | `topic_judgment`: yes, no, conflict or undecided, with the sub lord and houses that decided it, delay and labels | none | | output missing. The sub lord E-08 asks for is its starting point |
| E-16 | L1.1-L1.3 | `badhaka_maraka`: the two houses from the class of the sign, for any base house, and who signifies them | none | | output missing |
| E-17 | E1.1-E1.4, E2.1, E2.2 | the planets for the date: common to significators and ruling planets, rejected and dropped ones apart, who must turn direct, early or late | none | | output missing. Needs E-01, E-03, E-04 and E-09 first |
| E-18 | E3.1 | `joint_periods`: antaras whose three lords are all selected | all periods, unmarked | `01_calculation/vimshottari.py:40` | output missing. Needs E-02, or its days are off |
| E-19 | E3.2, E3.3 | the rows a transit must cross, and the days from the port inside those periods | no transits | | output and port call missing. The ephemeris the engine already uses can supply the days |
| E-20 | K0.5 | `TOPIC_UNKNOWN`, `PERSON_UNKNOWN`, `BASE_HOUSE_INVALID` | none | `01_calculation/request.py` | errors missing |

E-14 to E-20 are new since RUN-0006. They add to the engine and change nothing it already prints. They rest on E-01 to E-04, so those come first.

`_shared/rules.md` and `GLOSSARY.md` describe the engine as it is. Where they differ from `PLAYBOOK.md`, the playbook holds. In particular, `_shared/rules.md`
says the rejection rule belongs to birth-time work only; Reader VI applies it to horary charts on pp.176, 185, 187, 202, 203, 212, 274, 276 and 289.

## Options the playbook does not support

`--ayanamsa vp291 | kp-new | stellar-fit-v1`, `--ayanamsa-deg`, `--cusp-latitude geocentric`, `--node true`, `--house-frame apparent-civil` and
`--dasha-year-days` have no witness in the founder's books. A conforming engine answers them with `UNSUPPORTED_BOUNDARY_PARAM` (K0.4).
`stellar-fit-v1` in particular is a line fitted to two outputs of another program, not a KP rule.

Levels below antara (sookshma, prana), sub-sub lords, outer planets and Fortune are extra to the playbook. They do no harm outside `ChartState`.

## Already in agreement

| Playbook clause | Check |
|---|---|
| T1.1, T1.2, K2.1, K2.2 | all 249 rows equal |
| S3.1 tiers a to d | equal for all 336 houses of the 28 charts |
| K3.1 | half-open houses, cusp included |
| T1.3 | ascendant at the first point of the row |
| B2.4 | Placidus with geographic latitude by default, polar latitudes refused (read, not run) |
| `node_model` | mean node by default (read, not run) |
| R1.1 | day lord from sunrise to sunrise; roles from the actual ascendant and Moon (read, not run) |
