# Using FRC data in Horizon Scout

## The two APIs

| | The Blue Alliance (TBA) | FIRST FRC Events API |
|---|---|---|
| Who runs it | Community (volunteers) | FIRST (official) |
| Key | Free, instant: thebluealliance.com/account | Request a token: frc-events.firstinspires.org/services/API |
| Event IDs | `2026nyny` (year + code, lowercase) | season `2026` + code `NYNY` |
| Team IDs | `frc254` | `254` |
| Good for | Teams, schedules, scores, rankings, OPR | Official data, detailed score breakdowns |
| In this app | `frc_api.tba_*` functions, used by `sync.py` | `frc_api.frc_events_*` (starter, optional) |

Start with TBA. Add FRC Events only if you need something TBA doesn't have.

## Where the key lives

API keys go in **Anvil App Secrets** (`tba_api_key`), and only **server code** reads them. That's why every API call is in `server_code/`. If a form called TBA directly, anyone could open the browser dev tools and steal the key.

## Finding an event key

Search for the event on thebluealliance.com. The key is the end of the URL: `thebluealliance.com/event/2026nyny` → `2026nyny`. Past seasons work too, which is great for testing before your season starts.

## The pipeline

```
TBA ──(frc_api.py: one function per endpoint)──▶ sync.py: sync_event() ──▶ Data Tables ──▶ forms
```

- `frc_api.py` only knows how to *fetch*. It returns TBA's JSON untouched.
- `sync.py` decides what we *keep* and stores it in our tables.
- Forms call `get_event_teams`, `get_event_matches` etc., which read our tables (no internet needed).

## Adding a new TBA endpoint (worked example)

Say you want each team's **record at the event** from TBA's `/event/{key}/teams/statuses`.

1. Find it in the docs: <https://www.thebluealliance.com/apidocs/v3>. You can try it there with your key.
2. Add a fetch function in `frc_api.py`:
   ```python
   def tba_event_team_statuses(event_key):
     return tba_get("/event/{}/teams/statuses".format(event_key))
   ```
3. Try it from a server function or the **Server Console** in Anvil:
   ```python
   from . import frc_api
   print(frc_api.tba_event_team_statuses("2025nyny"))
   ```
4. Decide: is this live info (call it each time, like `event_oprs` in `stats.py`) or worth storing (add columns and update `sync_event`)?
5. Expose it with `@anvil.server.callable`, return plain dicts, and list it at the top of the file.

## Being a good API citizen

- Don't call TBA in a loop for every team; use event-level endpoints.
- Re-sync every few minutes during a competition, not every second.
- TBA scores are `-1` until a match is played; `sync.py` stores those as empty (`None`).

## Ideas to explore

- An event picker built from `tba_events_for_year(2027)` instead of typing keys
- "Next match for team X" from the `matches` table and `scheduled_time`
- Comparing your scouts' numbers against TBA's OPR (`event_oprs`)
- TBA webhooks for live match results (advanced)
