# Module `vimshottari_dasha`

Base witness: SRC-KR6 (ADR-0001, ADR-0004). Ports: `astronomical` (Moon), `calendrical`. Calls K0.9, K1.3.

## D1. Balance and calendar

**D1.1 NORMATIVE.** When `stated_balance` is supplied it is used as it stands, as the founder does when he carries on from a
balance already worked out. Otherwise D1.2 applies.
- source_id: SRC-KR6 · locus: pp.223-224, 262-263, 317 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**D1.2 NORMATIVE.**
```
rest          = 48000 - (moon.longitude_arcsec mod 48000)
balance_days  = half_up(rest * years[star_lord(moon)] * 360 / 48000)
balance       = lord star_lord(moon), years = balance_days div 360, months = (balance_days mod 360) div 30, days = balance_days mod 30
```
- source_id: SRC-KR6 · locus: pp.166, 182, 187, 188, 192, 211, 233, 245, 251, 260, 268, 275, 278, 282, 283, 285, 289, 299, 308 (19 printed balances, exact to the day); p.76 (years) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY
- NOTE: ten more printed balances differ by 1 to 4 days, which is within the minute of arc the Moon is printed to, and one by 15 days (APP-010).

**D1.3 NORMATIVE. Day count.** A year is 12 months of 30 days.
```
serial(y, m, d) = y * 360 + (m - 1) * 30 + (d - 1)
label(s)        = year s div 360, month (s mod 360) div 30 + 1, day s mod 30 + 1
```
Day 31 therefore counts as day 1 of the next month, and a period may end on a label such as 30 February. An engine MUST NOT
correct such a label in `ChartState`.
- source_id: SRC-KR6 · locus: pp.166-167, 185, 212, 223-224, 263-265, 276-277, 285, 290, 317 (60 printed dates) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

## D2. Periods

**D2.1 NORMATIVE.** Let J = serial(`civil_date`). The first dasha is that of the balance lord, ends at J + `balance_days`, and
began 360 × its `years` days earlier. The other eight follow in dasha order, each 360 × `years` days long.
- source_id: SRC-KR6 · locus: pp.166, 185, 233, 285, 290 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**D2.2 NORMATIVE.** The bhuktis of dasha a run in dasha order from a itself. Bhukti b lasts 3 × years[a] × years[b] days.
- source_id: SRC-KR6 · locus: pp.166, 185, 223, 276, 285, 317 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**D2.3 NORMATIVE.** The antaras of bhukti b in dasha a run in dasha order from b itself. Antara c lasts
years[a] × years[b] × years[c] / 40 days. Ends are added up exactly and rounded once:
```
end of the n-th antara = start of the bhukti + half_up(sum of the first n exact lengths)
start of an antara     = end of the one before it
```
- source_id: SRC-KR6 · locus: pp.167, 185, 187, 212, 224, 263, 265, 277, 290, 317 · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

**D2.4 NORMATIVE.** A period holds its start day and not its end day. `running` names the dasha, bhukti and antara that hold J.
- source_id: SRC-KR6 · locus: pp.167, 224, 277 (one period ends on the date the next begins); pp.166, 187, 285 (running bhukti) · evidence_tier: 1 · confidence: VERIFIED_PRIMARY

NOTE: three levels are emitted. The founder dates no finer level in the charts used here.
