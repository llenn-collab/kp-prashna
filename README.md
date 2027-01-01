# KP Prashna

A command-line calculator for the KP horary chart: a number from 1 to 249, a moment and a place go in; the prashna chart comes out. It follows
[PLAYBOOK.md](PLAYBOOK.md), which was written from K.S. Krishnamurti's Reader VI. It takes no question, gives no yes or no and picks no date. Reading the
chart is up to you.

## Set up once

```sh
cd ~/Desktop/KP-Prashna
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 _tools/fetch_ephe.py
```

`requirements.txt` holds one package, pyswisseph 2.10.3.2. `fetch_ephe.py` brings the 102 official Swiss Ephemeris files (about 118 MB) into `_shared/ephe` and
checks each against its pinned hash. It skips files that are already right. If pyswisseph fails to build, upgrade pip and setuptools first.

## Calculate a chart

```sh
python3 kp.py chart --number 74 --at 2026-12-21T16:24:00+05:30 --lat 18.5204 --lon 73.8567 --text
```

`--at` needs the offset from UTC (`+05:30` for India). North and east are positive. Latitude and longitude take any number of decimals. Without `--text` the whole
chart comes as JSON.

The chart holds:

- the row of the number, with its sign lord, star lord and sub lord
- the twelve cusps and nine grahas, each with sign, star and sub lord, and the house and motion of each graha
- the dasha balance, every dasha, bhukti and antara for 120 years, and the ones running now (`--text` shows the dashas and the running ones)
- the ruling planets
- the significators of every house, the houses each graha signifies, and the sub lord of each cusp with the houses it signifies
- the badhaka house and the two maraka houses, which follow from the sign of the ascendant

Dasha dates use the book's 30-day months, so they can be a few days off the wall calendar.

| Option | What it does |
|---|---|
| `--text` | the main parts as plain text |
| `--houses 2,7,11` | also the significators of a group of houses |
| `--roles four` | count four ruling planets, without the star lord of the ascendant |
| `--dasha-at 2030-01-01T00:00:00+05:30` | also the lords that run on that day |
| `--record DIR` | save the full record: `chart_state.json`, `derivation_trace.json`, `inputs.json`, `provenance.json` |

`kp.py chart --help` lists the rest.

Two words in the JSON can mislead. `rejected` and `fruitful` speak of a planet: its star lord or sub lord is, or is not, retrograde. `judgment` is the group of houses you
typed. None of them answers a question.

## Other commands

```sh
python3 kp.py replay DIR/inputs.json      # a chart again from a saved record, no ephemeris needed
python3 kp.py replay DIR/inputs.json --trace   # which clause gave each part of it
python3 kp.py number 74                   # one of the 249 rows
python3 kp.py table                       # all of them
```

The JSON is a `ChartState` (K0.6): whole arcseconds, lower-case names, and only what the playbook defines. File hashes, settings and the actual ascendant are in
`provenance.json`. Ecliptic longitudes are counted from 0° Aries, not from the start of the sign. Two runs with the same inputs give the same `chart_id` and the same
bytes. An input the playbook refuses gives a `ChartState` with one error code, and exit code 2.

## Check it

```sh
python3 02_verification/conformance.py                    # 495 test cases and 21 general checks; needs nothing installed
python3 -m unittest discover -s 02_verification -v        # the engine's own tests; needs pyswisseph and the data
python3 _tools/audit_ephe.py                              # every data file against its hash
python3 02_verification/whole_charts.py                   # 13 printed charts cast again from time and place
```

What these showed, what they can't show, and where the playbook is unclear: [conformance report](02_verification/playbook-conformance.md).

## What no longer works

The playbook finds no witness for these in the founder's books, so they are answered with `UNSUPPORTED_BOUNDARY_PARAM` (K0.4):

- `--ayanamsa kp`, `vp291`, `kp-new` and `stellar-fit-v1`, and `--ayanamsa-deg`. The only ayanamsa is the yearly table in Reader I.
- `--cusp-latitude geocentric`, `--house-frame apparent-civil`, `--node true`, and `--dasha-year-days` with any value.

Also changed or gone:

- **Questions, yes or no, and dates.** `ask`, `topics`, `--topic`, `--person`, `--base-house`, `--horizon`, `--event-date` and `--sensitive` are gone. The rules behind them are kept as
  background in the [annex](annex/questions-and-dates/README.md), and the last engine that had them is at commit `5d0dfe9`.
- `chart` prints a new JSON shape. The old schema version 1 is gone, and with it sookshma and prana, Julian-day dates, planet speeds and decimal degrees.
- `--dasha-at` and `--dasha-now` give the dasha, bhukti and antara lords of that day, beside the chart. They no longer change it.
- Years before 1840 are refused, because the yearly table starts there.
- `_tools/compare_stellar.py` and `_tools/compare_holdouts.py` are gone. They measured the KP Stellar options.

The first engine, with the options above, is at commit `b83a735`.

## Where things are

[Rules](PLAYBOOK.md) · [words](GLOSSARY.md) · [calculation](01_calculation/CONTEXT.md) · [verification](02_verification/CONTEXT.md) ·
[sources](_shared/sources/catalog.md) · [data files](_shared/ephe/CONTEXT.md)

Swiss Ephemeris and pyswisseph come under AGPL or a commercial licence. Review that before you distribute this.
