# Calculation engine

## Inputs
- Reference: `../PLAYBOOK.md` and `../specs/` (the rules), `../tables/` (the tables)
- Reference: `../_shared/rules.md` (what the playbook leaves to the engine)
- Reference: `../GLOSSARY.md`
- Reference: `../_shared/ephe/manifest.json` (initial official corpus; the active release is selected by active.json)
- Working: number, timestamp with UTC offset, place, question and boundary choices

## Process
1. `request.py` checks the request. `conventions.py` maps old options to boundary parameters, so that the kernel can refuse them.
2. `ephemeris.py` reads the sky, the numbered cusps and the transits. `corpus.py` owns the identity of the data. Nothing else touches the ephemeris.
3. `engine.py` rounds those facts to whole arcseconds and packs them as pinned inputs.
4. `kernel/` derives the chart from them. Exact arithmetic only, no ephemeris, no clock.

   | File | Clauses |
   |---|---|
   | `contract.py`, `schema.py` | K0: checks, error codes, `chart_id`, schemas |
   | `tables.py`, `playbook_tables.json` | T1, B1, the tables |
   | `positions.py` | K2, K3, B2, K5.1 |
   | `significators.py` | S1 to S5, K4, L1 |
   | `ruling.py` | R1 to R5, K5.2 |
   | `dasha.py` | D1, D2 |
   | `questions.py` | Q1 to Q3 |
   | `timing.py` | E1 to E3 |
   | `chart.py`, `trace.py` | the order of the steps, `ChartState`, `DerivationTrace` |
5. `reading.py` words a finished chart for `kp.py ask`. It decides nothing.

`playbook_tables.json` is made from the YAML files. After a change in `tables/` or `specs/`, run `python3 _tools/build_tables.py`; never edit it by hand.

## Outputs
- `ask`: plain text. `chart`: `ChartState`. `--record DIR`: the four files of a run.

## Check
Run `python3 02_verification/conformance.py` and `python3 -m unittest discover -s 02_verification -v` from the root.
