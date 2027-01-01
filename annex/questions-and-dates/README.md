# Questions and dates (annex)

**INFORMATIVE. Nothing in this folder is in force, and no engine follows it.** These rules answered yes or no to a question and listed periods for the date. The
user took them out of scope in RUN-0007 ([ADR-0012](../../adr/ADR-0012-chart-calculation-only.md)). They are kept so that the reading of Reader VI behind them is not lost.

The word NORMATIVE inside these files is as it was written. It no longer holds.

| File | What it holds |
|---|---|
| [topic_judgment.md](topic_judgment.md) | clauses Q1 to Q3: yes or no |
| [event_timing.md](event_timing.md) | clauses E1 to E3: planets, periods and transit arcs for the date |
| [topic_rules.yaml](topic_rules.yaml) | TBL-TOPICS, 98 questions, and TBL-RELATIONS |
| [transit_body.yaml](transit_body.yaml) | TBL-TRANSIT-BODY |
| [vectors.json](vectors.json) | 644 test cases, 12 expected values of two retired fields, INV-22 to INV-26 |
| [schemas/](schemas/) | the input and output formats as they were in RUN-0006 |
| [holdout_split.yaml](holdout_split.yaml) | which printed charts settled a rule and which only tested it |
| [apparatus.yaml](apparatus.yaml) | APP-017 to APP-028 |
| [glossary.yaml](glossary.yaml) | words used only here |

The last engine that followed them is at commit `5d0dfe9`.

## Clauses taken out of files that stay

- **K5.3.** A graha that is itself retrograde is `delayed`, not rejected: its result waits until it turns direct. SRC-KR6 pp.146, 167, 187, 202, 289.
- **S4.1, last part.** `unobstructed` is true when neither the sub lord nor its star lord is retrograde. SRC-KR6 pp.146, 178, 192, 210, 214, 220, 222, 287, 314.
- **L1.1 for another base house.** rel(h) = ((base_house + h - 2) mod 12) + 1; badhaka house rel(11), rel(9) or rel(7); maraka houses rel(2), rel(7).
- **L1.2.** For another person the sign is the one on that person's base house, not on the ascendant. SRC-KR6 pp.160, 258.
- **L1.3.** `badhaka_significators` and `maraka_significators`: each graha that signifies the badhaka house, or one of the maraka houses. SRC-KR6 pp.154-157.
- **K0.2, K0.3, K0.5.** The port field `transits`, the input `question`, the sections `topic_judgment` and `event_timing`, and the errors `TOPIC_UNKNOWN`, `PERSON_UNKNOWN` and
  `BASE_HOUSE_INVALID`.
