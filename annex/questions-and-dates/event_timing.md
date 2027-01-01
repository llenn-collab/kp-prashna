# Module `event_timing`

> **INFORMATIVE annex.** Out of scope since RUN-0007 (ADR-0012). See [README.md](README.md).

When: the planets that can bring the matter about, the joint periods they rule together, and the arcs a transit must cross. Base witness: SRC-KR6
(ADR-0009, ADR-0011). Ports: all three. Calls K1, K5, S1, S2, D2, R4, R5 and Q1. The houses for each question are `timing_houses` in TBL-TOPICS.

The module gives every window the rules allow. The founder names one window out of several, mostly the nearest that is reasonable for the matter, and states
no rule for that last step. So the list is a shortlist, and an engine MUST NOT present its first entry as his date.

## E1. The planets

**E1.1 NORMATIVE.** For a row with `timing_source` = `significators`:
```
event_houses  = timing_houses counted from base_house, groups opened out (Q2.2), ascending
significators = each p with S(p) meeting event_houses
rejected      = those whose star lord or sub lord is retrograde (K5.2)
```
A row whose `timing_houses` is null gives no `event_timing` section: its chapter names no houses for the date.
- source_id: SRC-KR6 · locus: pp.166, 176, 184-187, 212, 215, 245, 274, 276, 289, 302 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**E1.2 NORMATIVE.** When the ruling planets are known, `selected` = the significators that are neither rejected nor dropped and are also `fruitful` ruling
planets, and `basis` is `common`. When none is in common, or the ruling planets are not known, `selected` = the significators that are neither rejected nor
dropped, and `basis` is `significators`.
- source_id: SRC-KR6 · locus: pp.167, 185, 187, 215, 274, 276, 289, 302 (`common`); pp.162, 169, 212, 219, 251, 268, 272, 291 (`significators`) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**E1.3 NORMATIVE.** When the row has `drop_houses`, `dropped` lists the significators not rejected that stand in or own one of them (S1.1). They are left out
before E1.2.
- source_id: SRC-KR6 · locus: p.215 (No. 3); pp.235-236 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**E1.4 NORMATIVE.** For a row with `timing_source` = `ruling_planets`, `selected` is the list of `fruitful` ruling planets, `basis` is `ruling_planets`, and
`event_houses`, `significators` and `rejected` are absent. Without that list there is no `event_timing` section.
- source_id: SRC-KR6 · locus: pp.127-128, 130-131, 202-208, 220-224 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## E2. Waiting and pace

**E2.1 NORMATIVE.** `wait_for_direct` lists the selected grahas that are retrograde: they give their result after they turn direct.
- source_id: SRC-KR6 · locus: pp.167, 187, 275, 289 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**E2.2 NORMATIVE.** `pace` is read from house 11 counted from `base_house`. Take its occupants, or its owner if it is empty, and the owner:
`slow` when Saturn is among them, `fast` when all of them are the Sun, the Moon or Mercury, `medium` otherwise.
- source_id: SRC-KR6 · locus: pp.214, 302 (Saturn, slow); p.277 (fast) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: he uses it to choose between an early and a late window. He gives no number of months, so none is given here.

## E3. Periods and transits

**E3.1 NORMATIVE.** `joint_periods` lists, in time order, every antara whose dasha lord, bhukti lord and antara lord are all in `selected` and whose end is later
than the day of judgment. `antara_strength_rank` is the `strength_rank` of the antara lord among the ruling planets (R5.2), or null. For a `horizon` of
`same_day` or `within_month` the list is absent: the periods are too long to help.
- source_id: SRC-KR6 · locus: pp.131, 166-167, 185, 187, 215, 245, 277, 290, 303; pp.136, 221 (near dates) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**E3.2 NORMATIVE.** With a `horizon`, `transit_body` is the body whose passage fixes the day (TBL-TRANSIT-BODY): the ascendant for the same day, the Moon
within a month, the Sun within a year, Jupiter beyond. `transit_rows` are the rows of TBL-HORARY-249 whose sign lord, star lord and sub lord are all in
`selected`. `transit_rows_without_sign` are the rows where the star lord and sub lord are and the sign lord is not.
- source_id: SRC-KR6 · locus: p.131 (bodies); pp.167, 185, 195, 203, 212, 216, 224, 226, 269, 275, 318 (all three lords); pp.224, 246, 277, 303 (star and sub only) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**E3.3 NORMATIVE.** When the port supplies `transits` and the question has a `horizon`, `date_windows` lists the overlap of each transit of `transit_body`
through one of `transit_rows` with each joint period, or the whole transit when `joint_periods` is absent. Entries run by `start`, then `end`, then `number`.
A period's last day belongs to the next period (D2.4); a transit's `start` and `end` are the days it enters and leaves the row. An overlap with no length is left
out, unless the transit itself starts and ends on one day.
- source_id: SRC-KR6 · locus: p.131 (stated); pp.185, 212, 216, 224, 275, 318 (the Sun in such an arc inside the period) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY · ADR-0011
- NOTE: his own Sun dates are often 2 to 5 days away from the arc he names (APP-023). The arc is his rule; the date is his arithmetic.

## Evidence

On charts that only tested the rules (`holdout_split.yaml`), 18 of 24 periods he names are on the list, 12 of them among its first five. Of 11 printed
transit arcs on test charts, 7 meet E3.2 in full, 2 by star and sub only, 2 not at all. On settling charts it is 7 of 8 periods, and of 11 arcs 6 in full,
4 by star and sub only, 1 not at all. The misses are APP-020 to APP-022.
