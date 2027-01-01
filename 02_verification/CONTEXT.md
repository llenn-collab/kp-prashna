# Verification

## Inputs
- Reference: `../PLAYBOOK.md`, `../tests/golden_vectors.json` (vectors and invariants)
- Reference: `../_shared/rules.md`
- Working: `../01_calculation/`

## Process
1. Run `python3 02_verification/conformance.py`: every vector, schema and invariant. It needs no ephemeris.
2. Run `python3 -m unittest discover -s 02_verification -v`.
3. Run `python3 _tools/audit_ephe.py`, `python3 _tools/build_tables.py --check` and the link check.
4. After a change in the astronomy, run `python3 02_verification/whole_charts.py` and compare with [whole-charts.json](whole-charts.json).

An expected value in `golden_vectors.json` is never edited to make a run pass, and the engine never looks at a vector's id.

## Outputs
- [playbook-conformance.md](playbook-conformance.md): results, readings of unclear clauses, problems found in the playbook.

## Check
Exit zero for 1 to 3.

## History
`check.md`, `plan.md`, `architecture-*`, `stellar-*`, `example.json`, `table.json` and the logs belong to the engine before it followed the playbook (last at commit `b83a735`). They are kept as
a record and can't be run again on this version. See the [accuracy report](../stellar-accuracy-report.md) and the [H01 to H04 report](../stellar-H01-H04-report.md).
