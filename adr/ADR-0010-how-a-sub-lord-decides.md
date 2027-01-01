# ADR-0010: How the sub lord decides

- Status: ACCEPTED (RUN-0005); SUPERSEDED by ADR-0012 (RUN-0007)
- Rests on: Reader VI pp.107-318, tables of the charts marked `settle` in `tests/holdout_split.yaml`.

## Context

The topic chapters state their rules in running prose, with wording that varies from page to page. Four points need one fixed reading.

## Decision

1. **Two wordings, two levels.** "The sub lord is in the constellation of a planet in house X" is read from the star lord alone: the houses it stands in or
   owns (`star`). "The sub lord is a significator of X" is read from everything the sub lord signifies (`sub`).
   - For `star`: No. 156 (p.253) turns on the house the star lord stands in; No. 43 (p.257) on a house it owns; No. 3 (p.214) has a node as star lord, and the
     houses come from the planets the node stands for.
   - For `sub`: No. 175 (pp.192-194) prints the whole table of houses for each planet and reads the sub lord from it.
2. **Connected** is taken in the wide sense he uses on pp.171-172 and 200-203: the same planet, star lord, sub lord, sign lord, the same sign, or an aspect received.
3. **Motion.** The general statement on p.146 (star lord retrograde: no; sub lord retrograde: yes, later) holds wherever a chapter has no rule of its own.
4. **When both sides speak, or neither.** The result follows the page where it says what happens. Where it is silent the result is `CONFLICT` or `UNDECIDED`. It is
   not forced to yes or no, because he gives no rule for choosing.

## Rejected

- Reading both wordings at the `sub` level: No. 156 then signifies houses on both sides, while he finds one.
- Reading both at the `star` level: No. 175 then loses the houses he counts for the sub lord itself.
- Breaking a conflict by the strength of the significators: no page does so for a yes or no.

## Consequences

Two programs give the same answer. A good share of charts come out `UNDECIDED` or `CONFLICT`, and that is what the book supports.
