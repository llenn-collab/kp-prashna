# Four architectural deepening decisions
Date: 2026-12-26. Requested scope: candidates 1–4 from the architecture review; tests only after all implementation changes.
1. Verified Judgment Sky owns native configuration lifetime, actual epoch, physical grahas, actual Ascendant, sunrise and provenance; one supported native adapter.
2. Vimshottari partition uses exact relative fractions and shared half-open interval semantics; serialization moves a rounded nonzero relative endpoint one representable Julian-day step away from judgment.
3. PrashnaRequest validates direct and CLI inputs; engine composes one coherent result. Preserve old chart() entry and numbered_cusps import; retain timing compatibility import. Schema 1 keeps existing fields and adds ephemeris_revision provenance.
4. Official corpus manifest pins upstream commit 7311318f62f59e7b91d2021415d80cbcd86579e0, confirmed against the prior 102 blob identities. One trust manifest per release; repair stage, explicit upgrade stage, native audit, atomic activation pointer. No actual data upgrade requested.
Final verification: full suite including added architecture regression cases, full native corpus audit, ICM link check, sample chart comparison. No red-green intermediate test runs, as specifically requested.

