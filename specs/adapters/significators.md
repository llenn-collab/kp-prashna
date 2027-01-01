# Module `significators`

Which houses each graha signifies. Base witness: SRC-KR6 (ADR-0001, ADR-0005, ADR-0006). Ports: `cast`, `astronomical`,
`calendrical`. Calls K1 to K5. The houses of a question come from `topic_judgment` and `event_timing`; `judgment_houses` is for a group
of the caller's own.

## S1. Direct houses

**S1.1 NORMATIVE.** `direct(p)` = the house p stands in, together with every house p owns (K3.2). Rahu and Ketu own none.
- source_id: SRC-KR6 · locus: pp.79, 184, 245, 274, 276, 288 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**S1.2 NORMATIVE.** `node_agents[n]` lists, for n = Rahu and Ketu, the planets `conjoined` with it (K4.1), its `star_lord`,
the planets `aspecting` it (K4.2) and its `sign_lord`.
- source_id: SRC-KR6 · locus: pp.187, 212, 214, 232, 249-250, 274, 276, 296, 315-316 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## S2. What each graha signifies

**S2.1 NORMATIVE.** For the seven planets a graha gives its own houses and those of its star lord:
```
star_effect(L) = direct(L)                                                     when L is a planet
star_effect(L) = direct(L) + direct(q) for q in conjoined, aspecting, sign_lord of L   when L is a node
S(p)           = direct(p) + star_effect(star_lord(p))
```
A node passes on what it represents, but not its own star lord.
- source_id: SRC-KR6 · locus: p.79 (occupant, owner and their stars); pp.184 and 288 (tables that show it, node star lords included); p.193 (Venus in Rahu's star is not given the houses of Jupiter, Rahu's star lord) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**S2.2 NORMATIVE.** A node signifies everything signified by the planets it represents, and the houses of its star lord:
```
S(n) = direct(n) + direct(star_lord(n)) + S(q) for q in conjoined, aspecting, sign_lord of n
```
- source_id: SRC-KR6 · locus: pp.157, 212, 214, 249-250, 276 (stated); pp.184, 288 (tables) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: when a represented planet stands in the star of the other node, S(q) carries that node's `star_effect`. No printed table reaches this corner; ADR-0006 gives the reasoning.

`by_graha[p]` is S(p) as an ascending list.

## S3. What signifies each house

**S3.1 NORMATIVE.** For each house h:

| Field | Content |
|---|---|
| `tier_b` | occupants of h |
| `tier_a` | grahas in the star of an occupant of h |
| `tier_d` | the owner of h |
| `tier_c` | grahas in the star of the owner of h |
| `all` | every graha p with h in S(p) |
| `node_agency` | members of `all` that are in none of the four tiers |

The tiers run a, b, c, d from strongest to weakest.
- source_id: SRC-KR6 · locus: pp.79, 156-157, 296 (tiers); pp.166, 184, 288 (house tables) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**S3.2 NORMATIVE.** `tier_e` lists the grahas not in `all` that are in the same sign as a member of tiers a to d, or aspected by one (K4.2).
It is the weakest tier and is never counted in `all`.
- source_id: SRC-KR6 · locus: pp.79, 157, 197, 245 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## S4. Sub lord of a cusp

**S4.1 NORMATIVE.** For each cusp: `sub_lord`, whether it is retrograde, its `star_lord`, whether that is retrograde, and
`houses_signified` = S(sub_lord). `unobstructed` is true when neither is retrograde.
- source_id: SRC-KR6 · locus: pp.146, 178, 192, 210, 214, 220, 222, 287, 314 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: the founder answers the question from the sub lord of the deciding cusp before he dates anything. This clause gives the facts he reads; the answer is Q2.

## S5. Group of houses

**S5.1 NORMATIVE.** With `judgment_houses` = Q, `judgment.significators` = every graha p whose S(p) meets Q.
- source_id: SRC-KR6 · locus: pp.184, 186, 211, 274, 276, 289 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**S5.2 NORMATIVE.** `judgment.rejected` = those that K5.2 rejects; `judgment.fruitful` = the rest.
- source_id: SRC-KR6 · locus: pp.212, 289 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**S5.3 NORMATIVE.** `judgment.common_with_ruling_planets` = members of `judgment.fruitful` that are also in
`ruling_planets.fruitful`. The field is absent when `ruling_planets.fruitful` is.
- source_id: SRC-KR6 · locus: pp.274, 276, 289, 317 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
