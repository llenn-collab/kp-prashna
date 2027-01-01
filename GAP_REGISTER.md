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
| GAP-012 | all | The engine's whole chart was not run (Swiss Ephemeris not installed here) | INFORMATIVE | OPEN | No effect on the playbook. Needed when the engine is brought into line |
