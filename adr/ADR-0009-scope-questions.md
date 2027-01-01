# ADR-0009: The playbook now answers questions

- Status: ACCEPTED (RUN-0004); SUPERSEDED by ADR-0012 (RUN-0007), except the badhaka and maraka houses
- Changes: the scope set in ADR-0008 and SYSTEM_MANIFEST.yaml. ADR-0008 itself stays as it was written.

## Context

Runs 1 to 3 stopped at the facts a reading rests on. The houses each question uses, the yes or no, the choice of the date, and the badhaka and maraka
houses were left out on purpose. On 2027-01-01 the user asked for them ("Add the missing rules").

## Decision

Three modules are added: `badhaka_maraka` (L), `topic_judgment` (Q) and `event_timing` (E). `topic_verdicts` and `house_groups_per_topic` leave the list of
exclusions. Every topic chapter of Reader VI that states a rule gets a row in `tables/topic_rules.yaml`.

The results are structured values with the row that produced them. Prose readings, screens and engine code stay out.

## What stays out, and why

| Left out | Locus | Why |
|---|---|---|
| "Shall I commit suicide?", "Will I commit murder?" | p.258 | A program must not answer these. Nobody in danger should get a yes from a table |
| Which gem to wear, whom to pray to | pp.318-320, 322-323 | advice, not a judgment of the question |
| Progress of an institution | pp.284-287 | a reading of one dasha after the other, with no rule stated |
| How a thief looks, where he is, who he is | pp.226-228, 235 | description |
| Character, appearance, illness by sign and planet | pp.107-115, 151-152 | prose |
| The number within 108 | pp.195, 236-240 | he says it is given up (p.240) |

Rows that touch death, health or private life carry `sensitive`, so that whoever builds on them can decide how, or whether, to show them.

## Evidence rule for these modules

The pages mostly give one chart per question. So every chart is marked in `tests/holdout_split.yaml` as one that settled a rule or one that only tested
it, before any is scored, and the two rates are reported apart. What he answers is evidence of his rule, not that the event took place.
