# ADR-0008: Contract, ports and scope

- Status: ACCEPTED (RUN-0001)

## Decision

- Three ports are active: `cast`, `calendrical`, `astronomical`. All three keys are always present; `null` means not supplied, and sections
  that need the port are left out. That lets a small printed example be a vector without inventing the rest of its sky.
- Every angle is a whole arcsecond and every date a civil label, so the JSON holds no fractions and JCS has no number-format cases.
- `ChartState` holds facts only. An error replaces all sections.
- `is_retrograde` is the port's astronomical flag; the founder's exception for the nodes is a kernel rule (K5.1), so it can be tested.
- `chart_inputs.schema.json` is added beside the two output schemas so that both engineers read inputs the same way.

## Scope

In: the 249-row table, chart, dasha, ruling planets, significators, and the facts of each cuspal sub lord.
Out: which houses belong to which question, yes/no verdicts, choice of a date, badhaka and maraka houses, fortuna, sub-sub lords,
natal rectification, and everything the manifest excludes. `DELTA_FROM_TRADITION.md` lists what that gives up.
