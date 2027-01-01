# Module `badhaka_maraka`

The badhaka house and the two maraka houses of the chart. Base witness: SRC-KR6 (ADR-0009, ADR-0012). Port: `cast`. Calls K0 and K1.

## L1. The houses

**L1.1 NORMATIVE.** They follow from the sign of the numbered ascendant alone:
```
sign_class    = TBL-SIGN-CLASS[sign of the numbered row]
badhaka_house = TBL-BADHAKA[sign_class]        movable 11, fixed 9, common 7
maraka_houses = [2, 7]
```
- source_id: SRC-KR6 · locus: p.154 (the three classes, and 2 and 7); p.254 (No. 156: fixed, ninth house) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: these are names of houses. The grahas that signify them are in `significators.by_house`, and none of them is thereby harmful.
