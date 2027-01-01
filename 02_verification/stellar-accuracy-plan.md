# KP Stellar numerical conformance — implementation plan
Goal: planets and cusps ≤1 arcsecond and all five active Vimshottari period end timestamps ≤60 seconds, with exact lord identities.
Architecture alternatives:
A. Globally replace Swiss KP conventions and adjust every chart to the screenshot. Reject: breaks established founder-oriented conventions, confounds ephemeris accuracy with reference-frame choices, and overfits a single chart.
B. Keep the legacy defaults; make the ayanamsa model, cusp latitude and obliquity explicit immutable request choices. Extend the existing rational partition to five levels. Keep reference-derived calibration only in a comparison tool, never as a default. Select B.
Tasks:
1. Preserve a snapshot of the current engine and freeze the screenshot transcription as a test fixture. Write regression cases for missing five-level output, new model and latitude options, native-file-only behavior, and legacy compatibility.
2. Implement conventions.py (New KP published quadratic at TT epoch; WGS84 latitude conversion), validate options in request.py, route them through ephemeris.py and engine.py, expose CLI flags.
3. Extend vimshottari.py through Sookshma and Prana using the same exact half-open relative partition; no rounding of Moon or dates before active selection.
4. Implement a differential validation runner that reports raw residuals and rounded display residuals separately. Invert reference Mahadasha end for a single-chart effective ayanamsa diagnostic; compare the other four endpoints without fitting them. No calibrated default.
5. Run full regression suite, official native corpus audit, legacy chart replay, and comparison against screenshot. Report strict thresholds explicitly; do not call near misses passes.
Source: Balachandran, KP & Astrology Year Book 2003, reproduced at https://www.indiadivine.org/content/topic/1434713-in-defence-of-kp-ayanamsa-by-prof-k-balachandran/ ; continuous TT interpretation https://ephetron.org/ayanamsa/new-kp ; Swiss geographic-latitude guidance https://sources.debian.org/src/libswe/2.10.03-3.1/doc/swephprg.md ; related independent True Astrology Pro compatibility experiment https://github.com/girishbp-wq/KP-Astrology/blob/main/README.md (not proof of KP Stellar's internals).
Review focus: native state leakage when alternating conventions; mean/apparent longitude and speed coherence; preservation of all 249 divisions; absolute-time endpoint precision; malformed or incomplete fixture; explicitly separate reference rounding from raw error. No new ephemeris backend or data changes. No external coding agents authorized.

