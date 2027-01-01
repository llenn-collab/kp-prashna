# Module `topic_judgment`

> **INFORMATIVE annex.** Out of scope since RUN-0007 (ADR-0012). See [README.md](README.md).

Yes or no to a question, with the sub lord that decides it. Base witness: SRC-KR6 (ADR-0009, ADR-0010). Ports: all three.
Calls K0 to K5, S1, S2, D2 and L1. The questions and their houses are data: TBL-TOPICS in `topic_rules.yaml`, one row for each, with its page.

What comes out is the founder's judgment of the chart. It is not evidence that the event will happen, and it is no advice. Rows marked `sensitive`
touch death, health, crime or private life; a program built on this MUST decide for itself whether to show them.

## Q1. The question

**Q1.1 NORMATIVE.** `inputs.question` holds `topic`, and optionally `person` or `base_house`, `horizon` and `event_date`. An unknown `topic` is
`TOPIC_UNKNOWN`. The engine MUST NOT guess a topic from free text.
- provenance: structural decision, ADR-0009

**Q1.2 NORMATIVE.** Every house in TBL-TOPICS is counted from `base_house`, the house of the person asked about: `rel(h)` of L1.1. It is the house given in
`base_house`, or that of `person` in TBL-RELATIONS, or 1. When both are given and differ, the chart is refused with `BASE_HOUSE_INVALID`.
- source_id: SRC-KR6 · locus: pp.160, 174, 216, 218, 222, 231, 235, 241; worked for another person on p.175 (No. 114), p.211 (No. 247), p.218 (No. 139), p.260 (No. 139) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**Q1.3 NORMATIVE.** The section is emitted when a question is asked and the chart has cusps and all eight port grahas.
- provenance: structural decision, ADR-0008

## Q2. Deciding

**Q2.1 NORMATIVE.** A row has one or more `deciders`. For each, take the cusp `rel(cusp)`; `sub_lord` is its sub lord and `star_lord` the star lord of that
sub lord.
- source_id: SRC-KR6 · locus: pp.134, 146, 166, 178, 192, 214, 220, 252, 313 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**Q2.2 NORMATIVE. What the sub lord speaks for.** `level` names the set of houses X that is compared with the row:

| `level` | X |
|---|---|
| `star` | `star_effect(star_lord)` (S2.1): the houses the star lord stands in or owns, and for a node those of the planets it stands for |
| `star_occupied` | only the house the star lord stands in |
| `sub` | S(sub_lord) (S2.1, S2.2) |
| `null` | nothing is compared; the motion and the conditions decide |

`star` is used where the page speaks of the sub lord being "in the constellation of" a planet connected with the houses; `sub` where it asks for
the sub lord to be a significator of them. The groups are

| Group | Houses |
|---|---|
| `badhaka` | TBL-BADHAKA for the sign on cusp `base_house` |
| `maraka` | 2, 7 |
| `six_or_ten` | 6, 10 |
| `two_six_or_eleven` | 2, 6, 11 |
| `eight_or_twelve` | 8, 12 |

A group counts as met when X holds any of its houses.
- source_id: SRC-KR6 · locus: pp.252-253 (No. 156, `star`, occupant), p.257 (No. 43, owner), p.214 (No. 3, node), pp.192-194 (No. 175, `sub`), p.158 (`star_occupied`) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY · ADR-0010

**Q2.3 NORMATIVE. Motion.** Before the houses, retrogression is read (K5.1). `motion` in the row says how:

| `motion` in the row | denied when retrograde | delayed when retrograde |
|---|---|---|
| `general` | star lord | sub lord |
| `either` | sub lord or star lord | |
| `star` | star lord | |
| `sub` | sub lord | |
| `sub_falls_through` | star lord, or the sub lord of the sub lord | sub lord |
| `none` | | |

Denied comes before delayed. In the output `motion` is `denied`, `delayed` or `clear`. `general` is used for every chapter that gives no rule of its own.
- source_id: SRC-KR6 · locus: p.146 (`general`); pp.168-169, 174-175, 192-194, 213-215, 220-224, 271-273, 283 (`either`); pp.124-126, 130, 171, 313-314 (`star`); pp.124-126, 218-219, 263-266, 278 (`sub`); pp.252, 254 (`sub_falls_through`); pp.164-165, 256, 299-300, 315-318 (`none`: the page decides without it) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**Q2.4 NORMATIVE. Outcome of a decider.**
```
fav = favourable is null, or X meets all / any (its mode) of its entries
adv = adverse is given: X meets all / any of its entries;  adverse is null: adverse_conditions are given
adv = adv and every one of adverse_conditions holds
cm  = every one of conditions holds                                       (Q3)

motion denied                -> DENIED
not cm                       -> DENIED when adv, or otherwise = denied, or level is null; else UNDECIDED
fav and adv                  -> both:  favourable PROMISED, adverse DENIED, conflict CONFLICT
fav                          -> PROMISED
adv                          -> DENIED
neither                      -> otherwise:  denied DENIED, undecided UNDECIDED
```
`both` and `otherwise` are set only where the page says what follows; where it is silent they are `conflict` and `undecided`.
`favourable_houses` and `adverse_houses` list the houses of each side found in X, in the order they follow `base_house`.
- source_id: SRC-KR6 · locus: each row's `locus`; pp.163, 246-251, 256, 299-300 (`both` = favourable); pp.158, 308, 322 (`both` = adverse); pp.164-165, 174-178, 192-194, 213-215, 262, 283, 307, 313-318 (`otherwise` = denied) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY · ADR-0010

**Q2.5 NORMATIVE. Several deciders.** `combine` = `all`: the first of DENIED, CONFLICT, UNDECIDED, PROMISED that occurs. `combine` = `any`: the first of
PROMISED, CONFLICT, UNDECIDED, DENIED. A row without deciders gives NOT_JUDGED: the chapter dates the matter and states no yes-or-no rule.
- source_id: SRC-KR6 · locus: pp.124-126, 173, 256-257 (`all`); pp.181-182, 186, 256 (`any`) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**Q2.6 NORMATIVE. Delay and labels.** `delayed` is true when the outcome is PROMISED and a decider is delayed. A label says more about the event. It is given
when its houses are met at its own `level` and its conditions hold; with `needs_promise` only if the outcome is PROMISED. `denied_label` is given when
that decider is denied by motion.
- source_id: SRC-KR6 · locus: each row's `locus`; p.146 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**Q2.7 NORMATIVE. Ladder.** For `report_true` the rungs are tried from the top, and the first whose conditions hold gives the outcome; none gives UNDECIDED.
- source_id: SRC-KR6 · locus: pp.171-172 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**Q2.8 NORMATIVE. Lords on a day.** For `competitive_examination`, `lords_at_date` are the lords of the dasha, bhukti and antara that hold `event_date` (D2.4).
Each must have one of `houses_at_date` in S. `lords_not_signifying` lists those that do not, each once; any gives DENIED, none PROMISED. Without `event_date`
the outcome is NOT_JUDGED.
- source_id: SRC-KR6 · locus: pp.188-190 (No. 171) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## Q3. Conditions

**Q3.1 NORMATIVE.** `conditions` is a list of clauses that must all hold; a clause is a list of tests of which one must hold.
An empty list holds.
- provenance: structural decision, ADR-0010

**Q3.2 NORMATIVE.** x is the sub lord in tests that begin with `sub_lord`, the star lord in those that begin with `star_lord`.

| Test | Holds when |
|---|---|
| `sub_lord_in`, `star_lord_in` | x is listed in `of` |
| `sub_lord_not_in`, `star_lord_not_in` | x is not listed |
| `sub_lord_sign_in`, `star_lord_sign_in` | the sign x stands in is listed |
| `sub_lord_sign_not_in`, `star_lord_sign_not_in` | it is not listed |
| `star_lord_owns_sign_in` | x owns a listed sign |
| `sub_lord_connected`, `star_lord_connected` | for a listed p: x is p, or p is the star lord, sub lord or sign lord of x, or both stand in one sign, or p aspects x (K4.2) |
| `sub_lord_aspected_by`, `star_lord_aspected_by` | a listed p aspects x |
| `sub_lord_afflicted_by` | a listed p other than x stands in the sign of x or aspects x |
| `direct` | no listed p is retrograde |
| `houses_linked` | for the two listed houses a and b, in either direction: a planet that stands in or owns the one stands in or owns the other, or aspects the sign on its cusp |

- source_id: SRC-KR6 · locus: pp.134-136, 163-165, 204, 210-211, 256 (signs); pp.158, 173-174, 181-182, 191, 306, 307, 321 (connected); pp.220-224, 229-233 (aspect); pp.134-136 (afflicted); p.191 (direct); p.263 (houses linked) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY · ADR-0010

## Evidence

Every chart was marked as settling a rule or only testing it before any was scored: `holdout_split.yaml`. Of 35 printed answers on test charts, 30
agreed when they were first scored; of the 28 where he says yes, 25, of the 7 where he says no, 5. A rule that always said yes would have scored 28,
so the test bears mostly on the questions he denies, which are few. After that scoring one row was found to be miscopied and was corrected; its chart was
moved to the settling group, where all 15 answers agree, and 30 of 34 remain on the test side. The four answers that differ are APP-017 to APP-019.
