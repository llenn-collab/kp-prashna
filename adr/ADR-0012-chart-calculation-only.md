# ADR-0012: The playbook calculates a chart and judges nothing

- Status: ACCEPTED (RUN-0007)
- Supersedes: ADR-0009 (except the badhaka and maraka houses), ADR-0010, ADR-0011.

## Context

Runs 4 to 6 added a yes or no for 98 kinds of question, and a list of periods and transit arcs for the date. On 2027-01-01 the user decided against that:
the system must not settle a question by rule. It calculates the prashna chart, and a person reads it. This is the user's choice of scope. It says nothing
about whether the rules were copied rightly from Reader VI.

## Decision

1. `topic_judgment` and `event_timing` leave the active modules, with their inputs (`question`, `transits`), tables, error codes, schemas, vectors and
   invariants INV-22 to INV-26. They are kept unchanged in `annex/questions-and-dates/`, which is INFORMATIVE. No engine follows it.
2. Six modules stay: `sub_lord_tables`, `rasi_bhava_core`, `vimshottari_dasha`, `ruling_planets`, `significators`, `badhaka_maraka`.
3. `badhaka_maraka` keeps the houses that follow from the sign of the numbered ascendant (L1.1). Counting from another person's house (L1.2) goes, since no person is
   named any more. The two lists of grahas (L1.3) go as well: `significators.by_house` holds the same facts without naming a planet as harmful.
4. Two fields go because they say how a matter will turn out: `unobstructed` (S4.1) and `delayed` (K5.3, R4.1). Each only repeated the retrograde flags, which stay.
5. `rejected` and `fruitful` stay. They speak of a planet, whose star lord or sub lord is or is not retrograde, and belong to his rule for ruling planets.
   A group of houses in `judgment_houses` is any group the caller types; the answer lists planets and gives no verdict.

## Consequences

Every value that stays is calculated as before. Vectors were moved whole. In the vectors that stay, twelve expected values of the two fields in point 4 were
moved to the annex; no expected value was changed.
