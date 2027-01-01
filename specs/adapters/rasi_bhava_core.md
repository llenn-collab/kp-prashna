# Module `rasi_bhava_core`

Ayanamsa, cusps and positions. Base witness: SRC-KR6, with SRC-KR1 for the ayanamsa table it refers to (ADR-0001, ADR-0002).
Ports: `cast`, `calendrical`, `astronomical`. Calls K1 to K3 and K5.

## B1. Ayanamsa

**B1.1 NORMATIVE.** For 1840 to 2001, `ayanamsa_arcsec` is the TBL-AYANAMSA row of `civil_date.year`. It holds from
1 January to 31 December. An engine MUST NOT interpolate inside the year or fit a line through the table.
- source_id: SRC-KR1 · locus: p.58 · evidence_tier: 2 · confidence: VERIFIED_PRIMARY
- use in the base witness: SRC-KR6 p.156 (1967: 23 deg 18 min), pp.161, 182, 285, 299 (1968: 23 deg 19 min from February to December), p.65 and the 1969 charts (23 deg 20 min)

**B1.2 NORMATIVE.** After 2001:
```
ayanamsa_arcsec = 85620 + half_up((year - 2001) * 50.2388475)
```
- source_id: SRC-KR1 · locus: p.59 (add the yearly rate beyond the table), p.57 (rate) · evidence_tier: 2 · confidence: VERIFIED_PRIMARY

**B1.3 NORMATIVE.** Before 1840 the answer is the error `AYANAMSA_OUT_OF_RANGE`.
- source_id: SRC-KR1 · locus: p.58 (first row 1840) · evidence_tier: 2 · confidence: VERIFIED_PRIMARY

## B2. Cusps

**B2.1 NORMATIVE.**
```
ascendant.sidereal_arcsec = start_arcsec of the numbered row          # T1.3
ascendant.tropical_arcsec = (sidereal + ayanamsa_arcsec) mod 1296000  # handed to the port
```
- source_id: SRC-KR6 · locus: pp.98-101 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**B2.2 NORMATIVE.**
```
cusp[1]  = ascendant.sidereal_arcsec
cusp[h]  = (port cusp h - ayanamsa_arcsec) mod 1296000                for h = 2, 3, 10, 11, 12
cusp[h'] = (cusp[h] + 648000) mod 1296000                             for (h, h') = (1,7) (2,8) (3,9) (10,4) (11,5) (12,6)
```
Each cusp carries `lords_at` (K2.2); its sign lord is the `owner` (K3.2).
- source_id: SRC-KR6 · locus: pp.98-99, 101 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**B2.3 NORMATIVE.** The twelve arcs (cusp[h+1] − cusp[h]) mod 1296000 MUST all be positive and add up to 1296000.
Otherwise the answer is `CUSP_ORDER_INVALID`.
- provenance: structural decision, ADR-0008

**B2.4 NORMATIVE (port).** The port computes the cusps by Placidus for the geographic latitude of judgment, from
`ascendant.tropical_arcsec`. The sky at the moment of judgment plays no part in them. Where Placidus does not exist
(polar latitudes) the port MUST refuse rather than change the house system.
- source_id: SRC-KR6 · locus: pp.98-101 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: the founder reads cusps from Raphael's tables, which give whole degrees for II, III, XI and XII, so his printed
  cusps differ from exact Placidus by up to about 30 minutes (ADR-0002, APP-006). The vectors pin his cusps, so this never
  decides a vector.

## B3. Grahas

**B3.1 NORMATIVE.** `longitude_arcsec` = (tropical − `ayanamsa_arcsec`) mod 1296000 for the eight port grahas.
Ketu = (Rahu + 648000) mod 1296000.
- source_id: SRC-KR6 · locus: pp.98, 270-271 (subtraction); pp.124, 132, 166, 182, 270, 274 (Ketu opposite Rahu) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**B3.2 NORMATIVE.** Each graha carries `lords_at` (K2.2), `house` (K3.1) and `retrograde` (K5.1). Positions are those of the
moment of judgment, not of the time the numbered ascendant would rise.
- source_id: SRC-KR6 · locus: pp.98-101 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
