# Calculation engine
## Inputs
- Reference: `../_shared/rules.md`
- Reference: `../GLOSSARY.md`
- Reference: `../_shared/ephe/manifest.json` (initial official corpus; active release selected by active.json).
- Working: CLI number, ISO-8601 timestamp with UTC offset, geographic coordinates and configuration.
## Process
1. Validate the complete Prashna request in request.py.
2. Compute the actual Judgment Sky through ephemeris.py; corpus.py owns data identity. No other calculation module accesses native ephemeris state directly.
3. Compute numbered cusp geometry and use divisions.py for the 249 intervals and lord chains. Shared vimshottari.py owns the proportional partition, lunar classification and periods.
4. Compose the chart, occupancy, significators and ruling factors in engine.py; kp.py is the CLI adapter.
## Outputs
- Chart JSON (stdout); `python3 kp.py table` produces the 249 divisions.
## Check
Run `python3 -m unittest discover -s 02_verification -v` from root; verification stage records verdict.

## H01–H04 revision
request.py validates independent dasha_at and house_frame_model, optional auxiliary points. vimshottari.py selects active periods across 120-year cycles from the immutable chart Moon. ephemeris.py owns actual/numbered apparent-civil geometry and official outer planets. engine.py segregates auxiliary points and classical significators. See [revision report](../stellar-H01-H04-report.md).
