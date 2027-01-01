# ADR-0007: Ruling planets

- Status: ACCEPTED (RUN-0002)

## Decision

1. `ruling_planet_roles` defaults to `five`; `four` leaves out the star lord of the ascendant.
2. Nodes join by conjunction, aspect or sign, not by star.
3. Planets in the star or sub of a retrograde planet are rejected; a retrograde planet is only delayed.
4. Strength: ascendant sign lord, Moon's star lord, Moon's sign lord, day lord; a node just above the planet it represents.

## Why

The stated rule names five rulers (pp.123, 138), and the Matale charts, p.127, No. 245 and No. 90 use five. Twelve worked lists
count only four. Both are the founder's own, so the choice is a boundary parameter with the stated rule as default, and every vector
pins the one its page uses.

Star alone does not bring a node in: in No. 247 (p.289) both nodes are in stars of Jupiter and the Sun, the Sun rules, and no node is listed.

The sub lord counts for rejection on pp.176-289; pp.123 and 138 name only the star. The wider rule is the one the horary charts use.

`strength_rank` is a number invented here to hold his order; he prints the order in words.
The star lord of the ascendant has no place in that order, so it gets none.
