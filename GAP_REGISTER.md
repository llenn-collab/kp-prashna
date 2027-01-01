# Gap register

Severity: `CORE_STRUCTURAL`, `LINEAGE_DISPUTED`, `BOUNDARY_PRECISION`, `INFORMATIVE` (no effect on outputs).
Status: `OPEN`, `CLOSED`, `CLOSED_BY_ADR`.

| ID | Module | Gap | Severity | Status | How it stands |
|---|---|---|---|---|---|
| GAP-001 | sub_lord_tables | Five pages of the 249-row table (89-91, 93, 95) are missing from the scan of Reader VI | CORE_STRUCTURAL | CLOSED | Read in a second printing by the same author (Astrology for Beginners, pp.640-649). All nine page hashes of an independent transcription agree. APP-002 |
| GAP-002 | rasi_bhava_core | Which ayanamsa, and whether it moves inside the year | CORE_STRUCTURAL | CLOSED_BY_ADR | ADR-0002; the 162 printed rows are normative |
| GAP-003 | rasi_bhava_core | Mean or true node; geographic or geocentric latitude | CORE_STRUCTURAL | CLOSED_BY_ADR | ADR-0002, decided on 16 and 11 printed charts |
| GAP-004 | vimshottari_dasha | Length of the dasha year, and rounding | CORE_STRUCTURAL | CLOSED_BY_ADR | ADR-0004; 60 printed dates exact |
| GAP-005 | significators | How far node agency goes | CORE_STRUCTURAL | CLOSED_BY_ADR | ADR-0005, ADR-0006. Every part of the rule is caught by at least one printed value when it is changed, except the corner named in GAP-010 |
| GAP-006 | ruling_planets | Four or five; which retrogression rejects; where nodes rank | CORE_STRUCTURAL | CLOSED_BY_ADR | ADR-0007, APP-014 to APP-016 |
| GAP-007 | vimshottari_dasha | Ten printed balances 1 to 4 days off, one 15 days off | BOUNDARY_PRECISION | CLOSED | Inside the minute of arc the Moon is printed to; No. 108 is a slip. APP-010. No waiver needed: no vector asserts them |
| GAP-008 | significators | Five printed house lists and a few groups differ from the rule by one planet | CORE_STRUCTURAL | CLOSED | Book slips, each shown by the rule the page itself uses. APP-012, APP-013 |
| GAP-009 | rasi_bhava_core | Exact Placidus differs from the founder's rounded house tables | BOUNDARY_PRECISION | CLOSED | Port matter; vectors pin his cusps. An engine's own cusps can fall up to about 30 minutes from his, which can change a sub lord of a cusp against the page. APP-006 |
| GAP-010 | significators | A node standing for a planet that is in the other node's star: no printed table shows the result | INFORMATIVE | CLOSED_BY_ADR | ADR-0006 follows the founder's general statement. Reported as the weakest-evidenced point |
| GAP-011 | all | Reconstructed inputs: degree of the actual ascendant in 19 charts, place of Mercury in No. 175 | INFORMATIVE | CLOSED | The page prints the sign and star lords but not the degree; the vectors assert only what it prints or what follows from it. Each is marked in `inputs_note` |
| GAP-013 | topic_judgment | Which houses and which cusp belong to each question | CORE_STRUCTURAL | CLOSED | TBL-TOPICS, 98 rows, each with its page. Five rows come from one worked chart only and are marked `worked_chart`. In the annex since RUN-0007 |
| GAP-014 | topic_judgment | Two wordings for what the sub lord speaks for; meaning of connected; motion where a chapter is silent | CORE_STRUCTURAL | CLOSED_BY_ADR | ADR-0010, fixed on the settling charts. In the annex since RUN-0007 |
| GAP-015 | topic_judgment | Outcome when both sides speak, or neither, and the page is silent | LINEAGE_DISPUTED | CLOSED_BY_ADR | ADR-0010: `CONFLICT` and `UNDECIDED`. He gives no rule. In the annex since RUN-0007 |
| GAP-016 | topic_judgment | Few printed denials to test on: 7 of 35 test answers | INFORMATIVE | CLOSED | The rate on yes answers says little by itself. Worked charts from other books of the author would help. In the annex since RUN-0007 |
| GAP-017 | event_timing | How he picks one period among several | LINEAGE_DISPUTED | CLOSED_BY_ADR | ADR-0011: not stated anywhere in the book; all are listed. In the annex since RUN-0007 |
| GAP-018 | event_timing | Periods, arcs and answers that leave his stated rule | CORE_STRUCTURAL | CLOSED | Logged, not built in: APP-017 to APP-025. In the annex since RUN-0007 |
| GAP-019 | badhaka_maraka | Sign class for a person other than the querent | CORE_STRUCTURAL | CLOSED | L1.2, pp.160 and 258. In the annex since RUN-0007 |
| GAP-012 | all | The engine's whole chart was not run (Swiss Ephemeris not installed here) | INFORMATIVE | CLOSED | Run on 13 printed charts after RUN-0006: `02_verification/playbook-conformance.md` |
