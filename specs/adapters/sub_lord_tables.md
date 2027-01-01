# Module `sub_lord_tables`

The numbered division of the zodiac. Base witness: SRC-KR6 (ADR-0001). Port: `cast`. Calls K1, K2.

**T1.1 NORMATIVE.** `number`, `start_arcsec` and `end_arcsec` are those of the TBL-HORARY-249 row whose `number` is
`horary_number`.
- source_id: SRC-KR6 · locus: pp.77, 92, 94, 96, 97; the rows on scan pages that are missing are read in SRC-KAB pp.640-649, the same table by the same author · evidence_tier: 1 (rows 75-105, 138-169, 204-249), 2 (the rest) · confidence: VERIFIED_PRIMARY

**T1.2 NORMATIVE.** `sign`, `sign_lord`, `star`, `star_lord`, `sub_lord` are `lords_at(start_arcsec)` (K2.2). They MUST equal the row.
- source_id: SRC-KR6 · locus: pp.76-77, 92-97 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**T1.3 NORMATIVE.** The number fixes the ascendant at the first point of its row, not the middle.
- source_id: SRC-KR6 · locus: p.65 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

NOTE: 243 subs become 249 rows because six subs cross a sign edge and are numbered twice.
