# Run log

Append-only.

| Run | Date | Transition | Summary |
|---|---|---|---|
| RUN-0001 | 2027-01-01 | new → ACTIVE | Bootstrap: witnesses read, four ADRs, manifest, registry, inventory, tables, floors proposed |
| RUN-0002 | 2027-01-01 | ACTIVE → ACTIVE | Rules for all five modules, four ADRs, schemas, 481 vectors, 20 invariants |
| RUN-0003 | 2027-01-01 | ACTIVE → COMPLETE | Mutation audit, oracle comparison, list of engine differences, exit gate |

## RUN-0001

- **Transition:** no state → ACTIVE.
- **Gap clusters:** the 249-row table (GAP-001); ayanamsa, node and houses (GAP-002, GAP-003).
- **Sources:** Reader VI read through on page images; Reader I pp.57-59, Reader III pp.10-12 and Astrology for Beginners pp.640-649 read for the tables.
  Plain-text copies were not usable, and direct download was not possible from here, so the pages were read in a browser.
- **Baselines:** ADR-0001 base witnesses, ADR-0002 astronomical defaults, ADR-0003 one lineage profile, ADR-0008 contract and scope.
- **Floors proposed:** `sub_lord_tables` 20, `rasi_bhava_core` 12, `vimshottari_dasha` 12, `ruling_planets` 8, `significators` 6. The book has more than that for each.
- **Retry counts:** none used.
- **Next:** rules and vectors.

## RUN-0002

- **Transition:** ACTIVE → ACTIVE.
- **Gap clusters:** dasha calendar (GAP-004, GAP-007); significators and ruling planets (GAP-005, GAP-006, GAP-008, GAP-010). Two clusters, all tested on printed charts before they were written down.
- **Evidence:** 42 worked examples give 570 printed results; 548 follow the rules, 22 do not and are in the apparatus.
- **Provenance:** 2,700 expected values printed in a source, 93 worked out by hand with the arithmetic noted, 0 from an oracle, 0 from code.
- **Readings dropped for node agency:** see ADR-0005. They were alternatives compared on the same tables, not failed fixes; the retry budget was not touched.
- **Checks:** 481 of 481 vectors, 20 of 20 invariants, also on 400 random charts.
- **Next:** audit.

## RUN-0003

- **Transition:** ACTIVE → COMPLETE.
- **Coverage:** 48 single changes to the rules and 76 single changes to the small tables were tried one at a time; a vector fails for every one. All 249 numbered rows and all 162 ayanamsa years have their own vector.
  The first audit let two rule changes through (half-up against half-even for antaras, and a node passing on its star lord). V-DA-ANTARA-TIE and V-KR6-175-NODE were added and both are now caught. The second rests on a printed value (p.193).
- **Provenance:** every normative clause has a page or a structural ADR; 0 clauses and 0 rows are PROVISIONAL or BLOCKED_EXTERNAL.
- **chart_id:** 481 of 481 match. Inputs hold only integers, strings, booleans and null.
- **Oracles:** Moira 9 of 9 page hashes; engine 249 of 249 rows and 336 of 336 tier lists (`tests/oracle/README.md`).
- **Boundary amplification:** no waiver is used, so none to check.
- **Glossary:** 0 unresolved identifiers, NFC.
- **Engine:** 13 differences in `ENGINE_DIVERGENCES.md`; engine code unchanged.
- **Retry counts:** none used.
- **Next:** nothing is open in the playbook. GAP-012 waits for work on the engine itself.
