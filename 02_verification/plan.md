# KP Prashna Implementation Plan
> For agentic workers: execute inline with TDD and verification; user requested working deliverable.
Goal: numbered chart CLI with inspectable provenance.
Architecture: exact integer arcseconds for the table; Swiss Ephemeris adapter plus ARMC geometry; JSON CLI.
Tech stack: Python 3, pyswisseph 2.10.03, stdlib unittest.
Spec: [rules](../_shared/rules.md).
- [x] Write tests for table endpoints, original number 74/137, split boundaries, all numbered charts, time/location validation and independent actual sky.
- [x] Run tests red before implementation.
- [x] Implement divisions, chart geometry and CLI.
- [x] Run full tests, source clone audit and ICM link check.
- [x] Record verification and source fidelity limitations.
Review focus: boundary rounding, false midpoint, synthetic time used for planets, polar failure, actual day vs sunrise, ayanamsa variants.


Additional scope: sunrise-based weekday and MD/AD/PD were added by test-first extension; Reader VI all-page hash verification added as independent acceptance test. No separate reviewer was available.

## Strict file-backed ephemeris revision
- [x] Observe failing acceptance tests against previous analytic default.
- [x] Fetch official complete planetary/lunar data corpus, validate upstream hashes.
- [x] Enforce Swiss-only flags, verified file metadata and integrity.
- [x] Reject missing, corrupted, fallback and unapproved files; check sunrise search coverage.
- [x] Run full tests, native corpus audit and ICM link check.
