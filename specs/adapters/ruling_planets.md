# Module `ruling_planets`

The planets that rule the moment of judgment. Base witness: SRC-KR6 (ADR-0001, ADR-0007). Ports: `calendrical`,
`astronomical`. Calls K1, K2, K4, K5. The horary number plays no part here.

## R1. Roles

**R1.1 NORMATIVE.**

| Role | Value |
|---|---|
| `day_lord` | TBL-WEEKDAY-LORDS of `weekday`, or of the weekday before it when `before_sunrise` is true |
| `moon_sign_lord`, `moon_star_lord` | sign lord and star lord of the Moon |
| `ascendant_sign_lord`, `ascendant_star_lord` | sign lord and star lord of the actual ascendant at the moment and place of judgment |
- source_id: SRC-KR6 · locus: pp.123, 138 (roles; the day runs from sunrise to sunrise); pp.125, 127, 156, 194, 232, 263, 315 (worked) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## R2. Role set

**R2.1 NORMATIVE.** With `ruling_planet_roles` = `five` all five roles count. With `four` `ascendant_star_lord` is still shown in
`roles` but does not make its graha a ruling planet.
- source_id: SRC-KR6 · locus: pp.123, 138 (five); pp.166, 176, 185, 187, 203, 215, 221, 223, 265, 274, 276, 289 (lists that count four) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**R2.2 NORMATIVE.** `members` has one entry per ruling planet and per node added by R3.1. `roles` lists the roles the graha holds,
in the order `ascendant_sign_lord`, `moon_star_lord`, `moon_sign_lord`, `day_lord`, `ascendant_star_lord`; it is empty for a node that only represents.
- provenance: structural decision, ADR-0007

## R3. Nodes

**R3.1 NORMATIVE.** Rahu or Ketu joins the ruling planets when a ruling planet (a graha holding a counted role) is conjoined
with it, aspects it, or is the lord of the sign it stands in. `represents` lists those planets under `conjoined`,
`aspecting` and `sign_lord`. The star lord of the node does not bring it in.
- source_id: SRC-KR6 · locus: pp.167, 176, 185, 187, 215, 221, 223, 232, 265, 274, 276 (nodes added); p.289 (no node added although Jupiter's star holds Rahu and the Sun's star holds Ketu, the Sun being a ruling planet) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: four lists leave out a node that the rule brings in (APP-014).

## R4. Rejection

**R4.1 NORMATIVE.** `rejected` and `rejection_reasons` follow K5.2. `fruitful` is the list of members that are not rejected.
- source_id: SRC-KR6 · locus: pp.123, 138, 185, 203, 289 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: both words speak of the planet, whose star lord or sub lord is or is not retrograde, and not of the answer to a question.

## R5. Strength

**R5.1 NORMATIVE.** Let r = 1 for `ascendant_sign_lord`, 2 for `moon_star_lord`, 3 for `moon_sign_lord`, 4 for `day_lord`.
A graha scores 4r for each of these roles it holds. `ascendant_star_lord` has no printed place in the order and scores nothing.
- source_id: SRC-KR6 · locus: pp.185, 203, 265 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**R5.2 NORMATIVE.** A node ranks just above the ruling planet it represents: for a represented planet with role r it scores
4r − 3 when conjoined, 4r − 2 when aspected, 4r − 1 when in that planet's sign. `strength_rank` is the smallest score, or null when there is none.
- source_id: SRC-KR6 · locus: pp.221, 265, 275 (node stronger than the planet it represents); pp.187, 212, 214, 274, 276, 315-316 (conjunction before aspect before sign) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**R5.3 NORMATIVE.** `strongest` is the fruitful member with the smallest `strength_rank`, or null when no fruitful member has one. Two fruitful members can never share a rank.
- source_id: SRC-KR6 · locus: pp.185 (Venus), 221 (Ketu), 265 (Saturn), 274 (Rahu) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
