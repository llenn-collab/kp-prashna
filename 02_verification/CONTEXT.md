# Verification
## Inputs
- Reference: `../_shared/rules.md`
- Reference: `plan.md`
- Reference: `architecture-plan.md`
- Working: `../01_calculation/`
## Process
1. Run `python3 -m unittest discover -s 02_verification -v`.
2. Run `python3 _tools/audit_ephe.py` and ICM link check, then CLI smoke test.
## Outputs
- `check.md` and test logs.
## Check
Exit zero for tests and links; founder reference gaps must be explicitly recorded.

## H01–H04 revision
[H01–H04 fixture](fixtures/stellar-H01-H04-reference.txt), [comparison](stellar-holdouts.json), [plan](stellar-holdout-plan.md), [legacy replay](stellar-revision-legacy-replay.json), [report](../stellar-H01-H04-report.md). Strict source conformance remains exit 1. Experimental observations are not independent validation.
