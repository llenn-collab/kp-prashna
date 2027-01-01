# ADR-0001: Base witnesses

- Status: ACCEPTED (RUN-0001). Immutable; only `SWITCH_LINEAGE` replaces it.

## Decision

| Module | Base witness |
|---|---|
| `sub_lord_tables`, `rasi_bhava_core`, `vimshottari_dasha`, `ruling_planets`, `significators` | SRC-KR6: K. S. Krishnamurti, *Krishnamurti Padhdhati, Reader VI: Horary Astrology* |
| the ayanamsa table inside `rasi_bhava_core` | SRC-KR1: K. S. Krishnamurti, *Reader I: Casting the Horoscope*, pp.57-59 |

## Why

Krishnamurti founded the method, and Reader VI is his own book on numbered horary. It states the rules and then works dozens
of dated charts with positions, cusps, balances, significator tables and ruling planets. Reader VI gives no ayanamsa table;
it uses the values Reader I prints.

Same-author texts that corroborate: SRC-KR3 (subdivision) and SRC-KAB (the 249-row table, a second printing).

## Consequences

- When a worked chart breaks a rule that the book states and that most of its charts follow, the rule is kept and the cell
  is logged in `tables/apparatus_criticus.yaml`.
- The Readers are in copyright. The repository cites pages and records facts and numbers; it holds no scans and no passages.
