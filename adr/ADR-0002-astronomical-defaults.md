# ADR-0002: Ayanamsa, house system and node

- Status: ACCEPTED (RUN-0001)

## Decision

1. `ayanamsa_model` = `kp_reader1_year_table`: the printed yearly table, held constant through the civil year; after 2001 the
   yearly rate the same page gives.
2. `house_system` = `placidus_geographic`.
3. `node_model` = `mean`.

## Why

**Ayanamsa.** Reader I prints one value per year, and Reader VI uses one value from February to December 1968. A straight line
reproduces only 149 of the 162 rows, so the table itself is the rule.
One chart of October 1969 (No. 144) uses 23 deg 21 min, and two pages print impossible values; see APP-004.

**Houses.** The founder takes cusps from Raphael's tables at the latitude of the place. On 11 printed charts, exact Placidus
with the geographic latitude puts the 10th cusp within 2 to 8 minutes of his; the geocentric latitude does worse. The other
cusps scatter by up to about 30 minutes because Raphael prints whole degrees.

**Node.** Rahu on 16 dated charts lies within 1.5 minutes of the mean node on average. The true node is off by as much as 94 minutes.

The checks of houses and node were arithmetic on printed charts, done to choose between models. None of their output is an
expected value.

## Not selected

Old KP as a continuous formula, New KP (Balachandran), Lahiri, VP291, geocentric-latitude cusps, true node. They are listed in
APP-005 and answered with `UNSUPPORTED_BOUNDARY_PARAM`.
