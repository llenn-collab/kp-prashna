# KP Prashna CLI
Local numbered horary calculation engine. Python 3 and pyswisseph 2.10.3.2. No GUI or API server.
## Run
```sh
cd ~/Desktop/KP-Prashna
python3 kp.py --help
python3 kp.py number 74
python3 kp.py table > table.json
python3 kp.py chart --number 74 --at 2026-12-21T16:24:00+05:30 --lat 18.52 --lon 73.86 > chart.json
python3 -m unittest discover -s 02_verification -v
```
For another Python environment: create a venv and install requirements.txt.
Required arguments: user-selected horary number (1–249), actual judgment timestamp including offset, and geographic coordinates of judgment location (north/east positive).
Optional: --ayanamsa kp (default) or vp291; --ayanamsa-deg for historical reproduction; --node mean (default) or true; --ephemeris swiss (the only allowed backend); --ephe-path overrides the local data directory only for files matching the official index. Default: _shared/ephe.
Official Swiss Ephemeris data are stored in [the data shelf](_shared/ephe/CONTEXT.md); every chart includes the actual file names, DE source numbers, coverage and SHA-256 hashes. Missing, altered, or fallback data cause an error, not a chart. To repair the pinned corpus run `python3 _tools/fetch_ephe.py`. Upgrades require explicit staging and activation; see the data shelf contract.
Read [calculation policies](_shared/rules.md), [sources](_shared/sources/catalog.md), and [verification](02_verification/CONTEXT.md). The engine does not make predictive verdicts, claim founder-exact astronomical constants, or support polar Placidus. JSON degrees are absolute ecliptic longitudes, not sign-relative. Significators are raw A/B/C/D groups. Both sunrise-based and civil weekday are returned. Vimshottari balance, active MD/AD/PD and period lists are expressed in Julian days; use --dasha-year-days to select year length.
Licensing: Swiss Ephemeris / pyswisseph have AGPL or commercial terms; review before distributing. Research clones are not imported by the engine.


The complete 102-file Swiss planetary/lunar corpus (117,643,535 bytes) has been acquired and audited. Run `python3 _tools/audit_ephe.py` to repeat the full audit. Python datetime limits CLI years to 1–9999; actual data coverage is broader.

## Architecture
[Domain glossary](GLOSSARY.md) · [Calculation contract](01_calculation/CONTEXT.md) · [Architecture review](architecture-review-2026-12-26.html). The CLI and schema version 1 remain compatible; chart JSON includes the added ephemeris_revision provenance field. Dasha selection uses exact relative intervals before converting absolute dates to floating-point Julian days.

## Experimental KP Stellar precision
[Report](stellar-accuracy-report.md). CLI: --ayanamsa kp-new --cusp-latitude geocentric --time-scale utc-tt --node mean. Legacy defaults preserved; five dasha levels now returned. Strict reference gate: python3 _tools/compare_stellar.py (currently exit 1).

## H01–H04 revision
[Detailed report](stellar-H01-H04-report.md). Source profile: --ayanamsa kp-new --time-scale utc-tt --cusp-latitude geocentric --house-frame apparent-civil --include-auxiliary. For current dasha selection use --dasha-now (snapshot actual UTC clock) or --dasha-at OFFSET_TIMESTAMP for an explicit offline replay; default remains chart epoch. Experimental fit: --ayanamsa stellar-fit-v1 --time-scale legacy-ut --cusp-latitude geocentric --house-frame apparent-civil --include-auxiliary. It meets observed planet/numbered-cusp and available dasha limits but is not independently certified. Strict gate: python3 _tools/compare_holdouts.py (currently exit 1).
