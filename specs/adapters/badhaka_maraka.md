# Module `badhaka_maraka`

The house that obstructs and the houses that end life. Base witness: SRC-KR6 (ADR-0009). Ports: `cast`; the two lists also need
`astronomical` and `calendrical`. Calls K0 to K3 and S2.

## L1. The houses

**L1.1 NORMATIVE.** Houses are counted from `base_house` (Q1.2), the base house itself being 1:
```
rel(h)        = ((base_house + h - 2) mod 12) + 1
sign_class    = TBL-SIGN-CLASS[sign on cusp base_house]
badhaka_house = rel(TBL-BADHAKA[sign_class])        movable 11, fixed 9, common 7
maraka_houses = [rel(2), rel(7)]                    in this order
```
When no cusps are pinned the sign is that of the numbered row, and the section is then emitted only for `base_house` 1.
- source_id: SRC-KR6 · locus: p.154 (the three classes, and 2 and 7); p.254 (No. 156: fixed, ninth house) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**L1.2 NORMATIVE.** For another person the sign is the one on that person's base house, not on the ascendant.
- source_id: SRC-KR6 · locus: pp.160, 258 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**L1.3 NORMATIVE.** With a full chart, `badhaka_significators` lists each graha p with `badhaka_house` in S(p), and
`maraka_significators` each graha p with at least one of `maraka_houses` in S(p).
- source_id: SRC-KR6 · locus: pp.154-157 (No. 246, lords of the period picked from these) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: a planet on either list is not thereby harmful. The houses matter for questions of life, health and travel, which name them in TBL-TOPICS.
