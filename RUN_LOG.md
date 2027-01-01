# Run log

Append-only.

| Run | Date | Transition | Summary |
|---|---|---|---|
| RUN-0001 | 2027-01-01 | new → ACTIVE | Bootstrap: witnesses read, four ADRs, manifest, registry, inventory, tables, floors proposed |
| RUN-0002 | 2027-01-01 | ACTIVE → ACTIVE | Rules for all five modules, four ADRs, schemas, 481 vectors, 20 invariants |
| RUN-0003 | 2027-01-01 | ACTIVE → COMPLETE | Mutation audit, oracle comparison, list of engine differences, exit gate |
| RUN-0004 | 2027-01-01 | COMPLETE → ACTIVE | The user asked for the missing rules: questions, yes or no, dates, badhaka and maraka. Topic table, and the split of charts before scoring |
| RUN-0005 | 2027-01-01 | ACTIVE → ACTIVE | Rules for three new modules, two ADRs, schemas, 1,139 vectors, 26 invariants |
| RUN-0006 | 2027-01-01 | ACTIVE → COMPLETE | Mutation audit of the new rules and rows, engine differences E-14 to E-20, exit gate |
| RUN-0007 | 2027-01-01 | COMPLETE → COMPLETE | The user wants chart calculation only. Yes or no and dates moved to an informative annex; exit gate on the six modules that stay |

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

## RUN-0004

- **Transition:** COMPLETE → ACTIVE. The user widened the scope ("Add the missing rules"); ADR-0009.
- **Gap clusters:** houses and deciding cusp of each question (GAP-013); what the sub lord speaks for (GAP-014).
- **Sources:** Reader VI pp.107-323 read again on page images, every topic chapter. Suicide and murder (p.258) were read and left out on purpose.
- **Split:** each printed chart was marked as settling a rule or only testing it, and committed, before any was scored. Whoever marked them had read all the pages.
  So the test charts were not unseen; the promise is that no rule was bent to fit them.
- **First scoring, test charts only, once:** 30 of 35 answers (25 of 28 yes, 5 of 7 no); 18 of 24 periods on the list, 12 in its first five. Always saying yes would have
  scored 28 of 35.
- **After it:** one row had been miscopied from p.263 and was corrected; its chart moved to the settling group. Labels were tightened in some rows, and two rows completed from
  their pages. No test answer changed. Listed in `tests/holdout_split.yaml`.
- **Retry counts:** none used.

## RUN-0005

- **Transition:** ACTIVE → ACTIVE.
- **Gap clusters:** outcome, motion and conditions (GAP-014, GAP-015, GAP-019); choice of the date (GAP-017, GAP-018).
- **Evidence:** 56 questions on his worked charts give 140 printed results for the new modules (answers, labels, lists, periods, arcs); 124 follow the rules, 16 do not and are
  APP-017 to APP-024.
- **Counting note:** the 570 printed results and 22 misses of RUN-0002 do not include the balances listed under `not_vectors` in `sources/primary_examples_inventory.yaml`. Seven stood
  there from RUN-0002 and one was added now (No. 156 of 19-2-1969, APP-029), eight in all. Every one differs from the rule. The 140 above are a separate count.
- **Provenance:** 2,990 expected values printed in a source, 1,457 worked out by hand with the facts and the clause noted, 0 from an oracle, 0 from code. 412 yes-or-no cases were judged by hand from
  sheets that showed the facts of the chart and not the program's answer, and then compared. All but one agreed. That one showed a row at fault: a scholarship refused was still marked as
  one to be repaid. The row was corrected.
- **Retry counts:** none used.

## RUN-0006

- **Transition:** ACTIVE → COMPLETE.
- **Coverage:** 113 single changes to the rules and 109 to the small tables, one at a time; a vector fails for every one. In TBL-TOPICS 993 single changes were tried, and 956 are caught.
  The other 37 are in 16 rows. Some cannot change any answer (for example a second side that one house can never meet); for the rest none of the charts used tells the two readings apart. All 98 rows have
  a vector for the answer and for the date, and every rung and branch is reached.
- **chart_id:** 1,139 of 1,139 match.
- **Glossary:** 515 terms, 0 unresolved identifiers, NFC.
- **Boundary amplification:** no waiver is used.
- **Engine:** seven more differences, E-14 to E-20. Engine code unchanged.
- **Retry counts:** none used.
- **Next:** nothing that blocks. GAP-016 (few printed denials) would gain from worked charts in his other books. GAP-012 waits for work on the engine.

## RUN-0007

- **Transition:** COMPLETE → COMPLETE. The user narrowed the scope to calculating the chart (ADR-0012).
- **Moved to `annex/questions-and-dates/`:** `topic_judgment`, `event_timing`, TBL-TOPICS, TBL-RELATIONS, TBL-TRANSIT-BODY, 644 vectors, INV-22 to INV-26, APP-017 to APP-028, 256 terms,
  and the clauses K5.3, L1.2 and L1.3. Nothing was deleted.
- **Vectors:** 495 stay, with 2,820 expected values, all as they were. Twelve expected values of `unobstructed` and `delayed` went to the annex. All 4,447 expected values of RUN-0006 are in one file or
  the other, and every `chart_id` is unchanged.
- **Same results:** on 2,639 charts the engine gives the same values for all that stays as it gave before.
- **Coverage, tables:** 175 single changes to the small tables. A vector catches 138 and an invariant the other 37, which are names of signs and stars and one star lord.
- **Coverage, rules:** 262 single changes made mechanically to the code of the kernel. A vector catches 244 and an invariant one. Of the 17 left, 12 change nothing that can be seen in a chart (messages, number
  limits, adding half a circle instead of taking it away). The other five touch three points that no vector reached in RUN-0006 either: house 1 in `judgment_houses`, two cusps at one
  point, and who makes a graha `tier_e`. The clauses are plain; `02_verification/test_kernel_readings.py` checks them. RUN-0003 and RUN-0006 counted changes chosen by hand, so the numbers can't be compared.
- **Floors:** met. `badhaka_maraka` has 14 vectors with a printed value, against a floor of 12.
- **Provenance:** 60 normative clauses, each with a page or an ADR. 2,729 expected values printed in a source, 91 worked out by hand, 0 from code.
- **Glossary:** 259 terms, 0 unresolved identifiers, NFC.
- **Retry counts:** none used.
- **Next:** nothing is open.
