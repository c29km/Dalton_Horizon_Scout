# Scouting fields

Every answer a scout gives goes into the `data` dict of a `match_scouting` or `pit_scouting` row.
This page is the single list of field names, so the forms, `stats.py` and anyone reading the data agree.

Rules: `snake_case` names, and never reuse a name for something different. If you rename a field, old entries keep the old name.

## Match scouting (`match_scouting.data`)

| Field | Type | Example | Meaning | Added by |
|---|---|---|---|---|
| `cycles` | list of `[value, cycle_number]` | `[[3.5, 1], [4.0, 2]]` | From `CycleInput.tuples` | _______ |
| | | | | |

## Pit scouting (`pit_scouting.data`)

| Field | Type | Example | Meaning | Added by |
|---|---|---|---|---|
| | | | | |

`stats.team_averages` automatically averages number and true/false fields, and counts list fields (`cycles` → `cycles_count`).
