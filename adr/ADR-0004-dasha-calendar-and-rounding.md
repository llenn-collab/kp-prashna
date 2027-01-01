# ADR-0004: Dasha calendar and rounding

- Status: ACCEPTED (RUN-0002)

## Decision

Dasha dates use a year of 12 months of 30 days on year-month-day labels. The balance is rounded half-up to a whole day, and
every later date is counted from that rounded balance. Antara ends are added up exactly and rounded half-up once.

## Why

The founder adds years, months and days to the date column by column. With this rule all 60 printed dates used as vectors come
out to the day. Counting real days with a year of 365.25 misses 34 of the same 60 by one or two days.
Half-up is fixed by exact halves that he prints: 10½ days as 11 (p.212), 12½ as 13 and 24½ as 25 (p.224).

## Consequences

- Day labels can be 29 or 30 February. They are kept as they fall.
- Two printed dates differ by one and two days and are logged as slips (APP-011).
- In No. 47 he drops 0.7 day from the balance instead of rounding it up. One case against the rest; APP-010.
