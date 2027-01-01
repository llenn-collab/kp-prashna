# Calculation rules and decisions

**The rules are in [PLAYBOOK.md](../PLAYBOOK.md), and it overrules this page.** This page records only what the playbook leaves to the engine: how the real sky is read.

## What comes from the book

Every step from the positions onward: the 249 rows, star and sub lords, houses, significators with the nodes' agency, ruling planets with the rejection rule,
dasha on 30-day months, badhaka and maraka, yes or no, and dates. Clause numbers are in the code and in each `derivation_trace.json`. The ayanamsa is the yearly
table of Reader I (B1.1 to B1.3), constant through the calendar year.

## What the engine decides

- **Positions:** apparent geocentric tropical longitudes at the moment of judgment, from official Swiss Ephemeris files only, rounded half up to a whole arcsecond.
- **Rahu and Ketu:** mean node, Ketu opposite.
- **Numbered cusps:** Placidus, geographic latitude of the place of judgment. The ascendant is the first point of the row; the sidereal time follows from it.
  Polar latitudes are refused rather than given another house system.
- **Actual ascendant:** used only for the ruling planets, apart from the numbered cusps.
- **Day lord:** from sunrise to sunrise. Sunrise is the upper limb at sea level with the standard atmosphere of the Swiss routine. The record also keeps the civil weekday.
- **Time scale and obliquity:** `--time-scale` and `--cusp-obliquity` stay as settings of the astronomy. The playbook does not mention them.
- **Transits (E3.3):** found by searching the same ephemeris. The ayanamsa is the one for the year in which the body stands there. The readings are listed in the
  [conformance report](../02_verification/playbook-conformance.md).

## Data files

Each loaded file must match the pinned manifest: upstream Git blob, SHA-256, size and DE441 source. The flags that the ephemeris returns are checked on every call, so
a missing or altered file, or a silent fallback to another model, is an error and not a chart. The sunrise routine does not report its own flags, so the Sun and Moon
files are checked before it is called and its result is checked after. Repairs use commit-qualified addresses. See the [data shelf](ephe/CONTEXT.md).

Astrology is not scientifically validated. The outputs are reproducible calculations, not validated predictions.
