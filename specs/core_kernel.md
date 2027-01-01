# Core kernel

Mechanics shared by all eight modules: units, the sign/star/sub division, houses, aspects, retrogression, and the
chart contract. Module files in `specs/adapters/` call these clauses and never repeat them.

- Keywords: MUST / SHOULD as in RFC 2119. A NOTE is INFORMATIVE and never changes an output.
- Every sourced clause carries `source_id`, `locus`, `evidence_tier` and `confidence`. Page numbers are printed page
  numbers, each read on a page image. Structural clauses, which the tradition does not decide, cite an ADR instead.
- Identifiers in backticks resolve in `glossary.yaml`.
- All arithmetic is exact: integers and rationals. An engine MUST NOT use binary floating point for any step below.

## Metamodel

| Slot | Here |
|---|---|
| primitive units | 12 signs, 27 stars, 243 subs, 249 numbered rows |
| placements | nine grahas and twelve cusps, in whole arcseconds |
| cycle engine | Vimshottari dasha (120 years) |
| computed indices | significator tiers, ruling planets, dasha balance |
| relational flags | conjunction, aspect, retrograde, rejected, delayed, unobstructed |

## K0. Chart contract

**K0.1 NORMATIVE.** A chart is computed from exactly three objects: `boundary_params`, `inputs` and `lineage_profile`.
Nothing else, including the clock, the network or an ephemeris library, MUST influence `ChartState`.
- provenance: structural decision, ADR-0008

**K0.2 NORMATIVE. Ports.** `inputs.input_ports` holds three ports. All three keys MUST be present; `null` means not supplied.

| Port | Field | Meaning |
|---|---|---|
| `cast` | `horary_number` | the number the querent gives, 1 to 249 |
| `calendrical` | `civil_date` | Gregorian civil date at the place of judgment |
| | `weekday` | civil weekday of that date |
| | `before_sunrise` | true when the judgment is earlier than that day's local sunrise |
| `astronomical` | `node_model` | `mean` |
| | `grahas` | apparent geocentric tropical longitude of date, and `is_retrograde` (that longitude is falling), of Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn and Rahu at the moment of judgment |
| | `cusps_tropical_arcsec` | tropical cusps II, III, X, XI, XII that belong to `ascendant.tropical_arcsec` (B2.1) at the latitude of judgment |
| | `actual_ascendant_tropical_arcsec` | tropical ascendant really rising at the moment and place of judgment |
| | `transits` | optional: for a body and a row of TBL-HORARY-249, the civil days it enters and leaves that row (E3.3) |

The port is used in two steps: the kernel turns the number and the date into a tropical ascendant, and the port returns
the five cusps for it. Optional caller inputs are `question` (Q1.1), `judgment_houses` (a group of
houses of the caller's own choice) and `stated_balance` (D1.1). `transits` takes a third step: the caller asks for the rows in `transit_rows` and the days
inside `joint_periods`.
- provenance: structural decision, ADR-0008. The two steps follow the founder's own working: SRC-KR6 pp.97-101

**K0.3 NORMATIVE. Sections.** A section is emitted exactly when its inputs are pinned, and is absent otherwise:

| Section | Needs |
|---|---|
| `sub_lord_tables` | `horary_number` |
| `rasi_bhava_core.ayanamsa_arcsec` | `civil_date` |
| `rasi_bhava_core.ascendant` | `horary_number`, `civil_date` |
| `rasi_bhava_core.cusps` | the line above and `cusps_tropical_arcsec` |
| `rasi_bhava_core.grahas` | `civil_date` and at least one graha; `house` also needs `cusps` |
| `vimshottari_dasha` | `civil_date` and either the Moon or `stated_balance` |
| `ruling_planets.actual_ascendant`, `.roles` | `calendrical`, the Moon, `actual_ascendant_tropical_arcsec` |
| `ruling_planets.members`, `.fruitful`, `.strongest` | the line above and all eight port grahas |
| `significators` | `cusps` and all eight port grahas |
| `significators.judgment` | the line above and `judgment_houses` |
| `badhaka_maraka` | `horary_number`; for a `base_house` other than 1 also `cusps`; its two lists need `significators` |
| `topic_judgment` | `significators` and `question` |
| `event_timing` | the line above and a row that names houses or takes the ruling planets (E1.1, E1.4); `joint_periods` also needs `vimshottari_dasha` |
- provenance: structural decision, ADR-0008

**K0.4 NORMATIVE. Boundary parameters.** All eight keys MUST be present with these values. Any other value or key MUST be
answered with `UNSUPPORTED_BOUNDARY_PARAM`; an engine MUST NOT quietly substitute another model.

| Key | Default and supported values | Source of the default |
|---|---|---|
| `ayanamsa_model` | `kp_reader1_year_table` | SRC-KR1 pp.57-59; ADR-0002 |
| `house_system` | `placidus_geographic` | SRC-KR6 pp.98-101 (Raphael's tables at the latitude of judgment); ADR-0002 |
| `node_model` | `mean` | SRC-KR6, Rahu on 16 dated charts; ADR-0002 |
| `ascendant_point` | `sub_commencement` | SRC-KR6 p.65 |
| `day_rollover` | `sunrise` | SRC-KR6 p.138 |
| `dasha_year_basis` | `civil_30_day_month` | SRC-KR6 pp.166-167, 223-224, 277, 285; ADR-0004 |
| `rounding` | `half_up` | SRC-KR6 pp.212, 224; ADR-0004 |
| `ruling_planet_roles` | `five` (default), `four` | SRC-KR6 pp.123, 138 (five); worked lists pp.166-289 (four); ADR-0007 |

**K0.5 NORMATIVE. Errors.** When a check fails, `ChartState` holds only `chart_id`, `lineage_profile`, `boundary_params`
and `error.code`. Checks MUST run in this order and stop at the first failure:

```
1 UNSUPPORTED_BOUNDARY_PARAM     boundary_params differs from K0.4
2 HORARY_NUMBER_OUT_OF_RANGE     horary_number is supplied and not in 1..249
3 JUDGMENT_HOUSES_INVALID        judgment_houses is supplied and is empty, repeats a house, or has a value not in 1..12
4 TOPIC_UNKNOWN                  question.topic has no row in TBL-TOPICS                  (Q1.1)
5 PERSON_UNKNOWN                 question.person is supplied and has no row in TBL-RELATIONS
6 BASE_HOUSE_INVALID             question.base_house is not in 1..12, or differs from the house of person  (Q1.2)
7 AYANAMSA_OUT_OF_RANGE          civil_date.year < 1840                                   (B1.3)
8 CUSP_ORDER_INVALID             the twelve cusps do not run once round the circle        (B2.3)
```
- provenance: structural decision, ADR-0008. Number range: SRC-KR6 p.77

**K0.6 NORMATIVE. Identity and order.**
`chart_id` = `"sha256:"` + lowercase hex SHA-256 of the RFC 8785 (JCS) bytes of
`{"boundary_params": …, "inputs": …, "lineage_profile": …}`. Every list of grahas MUST be in the order of
TBL-GRAHA-ORDER (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu); every list of houses ascending, except
`maraka_houses` (L1.1), `favourable_houses` and `adverse_houses` (Q2.4).
- provenance: structural decision, ADR-0008. Order: source_id: SRC-KR6 · locus: p.289 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K0.7 NORMATIVE.** `ChartState` MUST validate against `specs/schemas/chart_state.schema.json` and MUST NOT carry formulas,
notes or intermediate values. Those belong in `DerivationTrace` (`specs/schemas/derivation_trace.schema.json`), which is
linked only by `chart_id`.
- provenance: structural decision, ADR-0008

**K0.8 NORMATIVE. Quantization.**

| Quantity | Unit | Rule |
|---|---|---|
| longitude, cusp, ayanamsa | whole arcsecond, 0 to 1295999 | the port MUST round its own results half-up to the arcsecond before handing them over |
| dasha balance and dates | whole day | `half_up` (K0.9) |
| everything else | exact | no rounding |

If a difference under one arcsecond moves a graha or cusp across a sign, star, sub or house edge, the change is
CORE_STRUCTURAL and MUST NOT be waived as rounding.
- provenance: structural decision, ADR-0008. The founder prints minutes of arc, and prints seconds only for the 249 rows (SRC-KR6 pp.92-97)

**K0.9 NORMATIVE.** `half_up(x)` = floor(x + 1/2), on exact rationals.
- source_id: SRC-KR6 · locus: p.212 (10½ days printed as 11), p.224 (12½ as 13, 24½ as 25) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## K1. Signs and stars

**K1.1 NORMATIVE.** The circle is 1296000 arcsec, measured from 0 degrees of sidereal Aries. All longitudes are reduced modulo the circle.
- source_id: SRC-KR6 · locus: pp.76, 92-97 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K1.2 NORMATIVE.** `sign_index` = floor(x / 108000). `sign` and `sign_lord` come from TBL-SIGNS. Rahu and Ketu own no sign.
- source_id: SRC-KR6 · locus: pp.92, 94, 96, 97; p.274 and p.276 (owners) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K1.3 NORMATIVE.** `star_index` = floor(x / 48000). `star` and `star_lord` come from TBL-STARS.
- source_id: SRC-KR6 · locus: p.76 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## K2. Subs

**K2.1 NORMATIVE.** Each star is divided into nine subs in dasha order, starting with the star's own lord. The sub of a
graha is `years` × 400 arcsec long (TBL-DASHA-YEARS), so the nine add up to 48000.
- source_id: SRC-KR6 · locus: pp.76-77 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY · also: SRC-KR3 pp.10-12
- NOTE: p.76 misprints Saturn's sub and leaves Venus out of the list; see APP-001.

**K2.2 NORMATIVE.** Every interval holds its start and not its end.
```
lords_at(x):
    n  = floor(x / 48000);  rest = x - n * 48000
    for graha in dasha order beginning with star_lord(n):
        length = years[graha] * 400
        if rest < length: sub_lord = graha; stop
        rest = rest - length
    return sign, sign_lord, star, star_lord, sub_lord
```
- source_id: SRC-KR6 · locus: p.65 (a number stands for the commencement of its sub); pp.92-97 (each row starts where the last ends) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## K3. Houses

**K3.1 NORMATIVE.** House h runs from its cusp to the next cusp, holding its own cusp and not the next.
A graha at x is in the house h for which (x − cusp[h]) mod 1296000 < (cusp[h+1] − cusp[h]) mod 1296000.
- source_id: SRC-KR6 · locus: p.245 (occupants counted from cusp to cusp) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K3.2 NORMATIVE.** The `owner` of a house is the lord of the sign in which its cusp falls. One graha can own several houses.
- source_id: SRC-KR6 · locus: pp.274, 276 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## K4. Conjunction and aspect

**K4.1 NORMATIVE.** A graha is `conjoined` with another when both are in the same sign. Only the seven planets from Sun to
Saturn are ever listed as `conjoined`.
- source_id: SRC-KR6 · locus: pp.232, 250, 274, 296 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K4.2 NORMATIVE.** Planet p aspects graha q when `aspect` = ((sign_index(q) − sign_index(p)) mod 12) + 1 is listed for p in
TBL-ASPECTS: the 7th for all, also the 3rd and 10th for Saturn, the 5th and 9th for Jupiter, the 4th and 8th for Mars.
Degrees play no part.
- source_id: SRC-KR6 · locus: p.v; used on pp.187, 214, 245, 249, 274 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K4.3 NORMATIVE.** Rahu and Ketu cast no aspect.
- source_id: SRC-KR6 · locus: p.v (the list names the planets and gives the nodes none); no worked chart uses one · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: older verses quoted in the Reader do speak of an aspect of Rahu; see APP-009.

## K5. Retrogression

**K5.1 NORMATIVE.** `retrograde` is the port's `is_retrograde` for Mars, Mercury, Jupiter, Venus and Saturn. For Sun, Moon,
Rahu and Ketu it MUST be false, whatever the port says.
- source_id: SRC-KR6 · locus: pp.146, 214, 220-221 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K5.2 NORMATIVE.** A graha is `rejected` when its star lord or its sub lord is retrograde, itself included.
`rejection_reasons` lists `star_lord_retrograde` and `sub_lord_retrograde`, in that order, as they apply.
- source_id: SRC-KR6 · locus: pp.123, 138 (star); pp.176, 185, 187, 202, 212, 274, 276, 289 (star or sub) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**K5.3 NORMATIVE.** A graha that is itself retrograde is `delayed`, not rejected: its result waits until it turns direct.
- source_id: SRC-KR6 · locus: pp.146, 167, 187, 202, 289 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## K6. Historical calendar bridge

**K6.1 NORMATIVE.** Dates are Gregorian. A place that still used another calendar after 1840 MUST be converted by the port
before `civil_date` is pinned. No bridge for older dates is needed, because B1.3 refuses years before 1840.
- source_id: SRC-KR1 · locus: p.58 (first row 1840) · evidence_tier: 2 · confidence: VERIFIED_PRIMARY
- NOTE: every dated chart in Reader VI is Gregorian; the oldest used here is a birth of 6-9-1927 (p.233).
