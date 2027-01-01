# ADR-0005: The significator rule

- Status: ACCEPTED (RUN-0002)

## Context

The book states the four tiers and says that a node acts for the planets it is linked to. It does not write out how far
that goes. It does print complete house tables for three charts (Nos. 29, 217, 247), a planet table for No. 175 and group lists for others.

## Decision

Clauses S1.1 to S3.2 in `specs/adapters/significators.md`.

## Fit to the printed tables

| Printed table | House cells that agree |
|---|---|
| No. 247 (p.288), 12 houses | 12 of 12 |
| No. 217 (p.184), 12 houses | 10 of 12; the Moon is missing from I and XII |
| No. 29 (p.166), 12 houses | 9 of 12; Venus and Rahu sit in III and IV instead of II |

The group lists of Nos. 37, 47, 109, 217, 247 and 247 of March 1969 agree in full. No. 3 leaves out Venus.

Readings that were tried and dropped: no aspects to the nodes, no conjunction, no sign lord, a node's star lord passed on to
planets in its star (against p.193), and the star lord's own star counted for a node (against p.288). Each breaks a printed
cell that the chosen rule keeps, and each is now caught by a vector.

## Consequences

The five cells that differ are one planet each way in two tables. They are logged as APP-012 and APP-013 and are not waived, because
nothing in the specification departs from a stated rule.
