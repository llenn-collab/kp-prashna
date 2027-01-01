# KP Prashna

A command-line engine for KP horary: a number from 1 to 249, a moment, a place and a question go in; a yes or no and dates come out. It follows
[PLAYBOOK.md](PLAYBOOK.md), which was written from K.S. Krishnamurti's Reader VI. It is a faithful calculator of a book's rules. Nothing here shows that the
rules predict anything.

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

## Ask a question

1. Find the question. There are 98.

   ```sh
   python3 kp.py topics vehicle
   ```

2. Ask it with the number, the moment you judge it, and the place where you judge it.

   ```sh
   python3 kp.py ask --topic buy_vehicle --number 74 --at 2026-12-21T16:24:00+05:30 --lat 18.52 --lon 73.86
   ```

`--at` needs the offset from UTC (`+05:30` for India). North and east are positive.

The answer gives: yes, no, conflict, undecided or not judged, with the sub lord and houses that decided it; the ruling planets; the planets for the date; and
the periods they rule. Three things to know when reading it:

- **The periods are a shortlist.** They cover the whole 120-year cycle, and the book gives no rule for choosing one.
- **Period dates use the book's 30-day months**, so they can be a few days off the wall calendar.
- **Conflict and undecided are real answers.** The rule does not settle those charts.

Useful options:

| Option | What it does |
|---|---|
| `--person first_child` | the question is about someone else; `kp.py topics --persons` lists them |
| `--horizon same_day`, `within_month`, `within_year` or `years` | adds the times or days when the ascendant, Moon, Sun or Jupiter crosses the right arcs |
| `--event-date 2027-05-04` | the day of the examination, for `competitive_examination` |
| `--houses 2,7,11` | significators for a group of houses of your own |
| `--roles four` | count four ruling planets, without the star lord of the ascendant |
| `--record DIR` | save the full record: `chart_state.json`, `derivation_trace.json`, `inputs.json`, `provenance.json` |
| `--sensitive` | needed for the two questions about death |

`kp.py ask --help` lists the rest.

## Other commands

```sh
python3 kp.py chart --number 74 --at 2026-12-21T16:24:00+05:30 --lat 18.52 --lon 73.86   # the whole chart as JSON
python3 kp.py replay DIR/inputs.json      # the same chart again from a saved record, no ephemeris needed
python3 kp.py replay DIR/inputs.json --trace   # which clause gave each part of it
python3 kp.py number 74                   # one of the 249 rows
python3 kp.py table                       # all of them
```

`chart` prints a `ChartState` (K0.6): whole arcseconds, lower-case names, and only what the playbook defines. File hashes, settings and the actual ascendant are in
`provenance.json`. Ecliptic longitudes are counted from 0° Aries, not from the start of the sign. Two runs with the same inputs give the same `chart_id` and the same
bytes. An input the playbook refuses gives a `ChartState` with one error code, and exit code 2.

## Check it

```sh
python3 02_verification/conformance.py                    # 1,139 test cases and 26 general checks; needs nothing installed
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

- `chart` prints a new JSON shape. The old schema version 1 is gone, and with it sookshma and prana, Julian-day dates, planet speeds and decimal degrees.
- `--dasha-at` and `--dasha-now` give the dasha, bhukti and antara lords of that day, beside the chart. They no longer change it.
- Years before 1840 are refused, because the yearly table starts there.
- `_tools/compare_stellar.py` and `_tools/compare_holdouts.py` are gone. They measured the KP Stellar options.

The engine before this change is at commit `b83a735`.

## Where things are

[Rules](PLAYBOOK.md) · [words](GLOSSARY.md) · [calculation](01_calculation/CONTEXT.md) · [verification](02_verification/CONTEXT.md) ·
[sources](_shared/sources/catalog.md) · [data files](_shared/ephe/CONTEXT.md)

Swiss Ephemeris and pyswisseph come under AGPL or a commercial licence. Review that before you distribute this.
