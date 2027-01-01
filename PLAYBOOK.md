# KP prashna playbook

The specification for numbered horary in the method of K. S. Krishnamurti: the chart, the answer to a question, and when. **It overrules the engine in this repository.** Where the two differ, the
engine is wrong until it is changed: see [ENGINE_DIVERGENCES.md](ENGINE_DIVERGENCES.md).

It holds rules, tables and test cases, and no program. Two people who build from it separately should get the same bytes.

State: see [RUN_STATE.yaml](RUN_STATE.yaml), read first in every run.

## Where things are

| For | Read |
|---|---|
| what this system is, ports, defaults | [SYSTEM_MANIFEST.yaml](SYSTEM_MANIFEST.yaml) |
| contract, units, subs, houses, aspects, retrogression | [specs/core_kernel.md](specs/core_kernel.md) |
| the 249 rows | [specs/adapters/sub_lord_tables.md](specs/adapters/sub_lord_tables.md), [tables/horary_249.yaml](tables/horary_249.yaml) |
| ayanamsa, cusps, positions | [specs/adapters/rasi_bhava_core.md](specs/adapters/rasi_bhava_core.md), [tables/ayanamsa_years.yaml](tables/ayanamsa_years.yaml) |
| balance, dasha, bhukti, antara | [specs/adapters/vimshottari_dasha.md](specs/adapters/vimshottari_dasha.md) |
| ruling planets | [specs/adapters/ruling_planets.md](specs/adapters/ruling_planets.md) |
| significators, cuspal sub lords, groups of houses | [specs/adapters/significators.md](specs/adapters/significators.md) |
| the houses that obstruct and end life | [specs/adapters/badhaka_maraka.md](specs/adapters/badhaka_maraka.md) |
| yes or no to a question | [specs/adapters/topic_judgment.md](specs/adapters/topic_judgment.md), [tables/topic_rules.yaml](tables/topic_rules.yaml) |
| when it happens | [specs/adapters/event_timing.md](specs/adapters/event_timing.md) |
| which printed charts settled a rule and which only tested it | [tests/holdout_split.yaml](tests/holdout_split.yaml) |
| small tables | [tables/kernel_tables.yaml](tables/kernel_tables.yaml) |
| input and output formats | [specs/schemas/](specs/schemas/) |
| test cases | [tests/golden_vectors.json](tests/golden_vectors.json), [tests/sample_trace.json](tests/sample_trace.json) |
| cross-check with other programs | [tests/oracle/README.md](tests/oracle/README.md) |
| words and identifiers | [glossary.yaml](glossary.yaml) |
| sources, worked examples, disagreements | [sources/registry.yaml](sources/registry.yaml), [sources/primary_examples_inventory.yaml](sources/primary_examples_inventory.yaml), [tables/apparatus_criticus.yaml](tables/apparatus_criticus.yaml) |
| decisions | [adr/](adr/) |
| what is left out | [DELTA_FROM_TRADITION.md](DELTA_FROM_TRADITION.md) |
| gaps, history | [GAP_REGISTER.md](GAP_REGISTER.md), [RUN_LOG.md](RUN_LOG.md) |

## Order of calculation

```
horary_number, civil_date ─► T1 row ─► B1 ayanamsa ─► B2.1 tropical ascendant ─► port: five cusps
                                                                                    │
port: eight grahas ───────────────► B3 positions ◄──────── B2.2 twelve cusps ◄──────┘
                                        │
             ┌──────────────────────────┼─────────────────────────┐
             ▼                          ▼                         ▼
   D1-D2 balance and periods   R1-R5 ruling planets      S1-S4 significators
             │                          └────────► S5 common to both ◄┘
             │                          │                         │
             │                          │     question ─► L1 badhaka, maraka ─► Q1-Q3 yes or no
             ▼                          ▼                         ▼
             └────────────────► E1-E3 planets, joint periods, transit rows ─► port: transits ─► windows
```

## Base and lineage

Base witness: *Krishnamurti Padhdhati, Reader VI: Horary Astrology*; the ayanamsa table is from Reader I
([ADR-0001](adr/ADR-0001-base-witnesses.md)). One lineage profile: `ksk_reader_vi` ([ADR-0003](adr/ADR-0003-lineage-profile.md)).
The books are in copyright: cite pages, do not copy passages or scans into this repository.

## How to check an engine

For every vector: build the chart from `boundary_params`, `inputs` and `lineage_profile`, compare `chart_id`, then compare the value at each pointer in
`expected` (`match` says how when it is not plain equality). Then run the invariants at the end of the file. All must pass.
