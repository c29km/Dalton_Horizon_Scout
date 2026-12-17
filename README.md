# Horizon Scout

An FRC scouting app built with [Anvil](https://anvil.works) (web apps in pure Python) by Dalton students.

> **Make this README yours.** Replace this line with what Horizon Scout is, who it's for, and a screenshot once you have one.

## Getting started (first day)

1. **Open the app in Anvil.** If it's not in your account yet: Anvil editor → *Clone from GitHub* → this repo's URL.
2. **Add the API key.** Get a free *Read API Key* at <https://www.thebluealliance.com/account>. In Anvil, open **App Secrets** and add a secret named `tba_api_key` containing that key. (Only one person needs to do this per Anvil app.)
3. **Run it.** Click **Run**, type an event key like `2026nyny` on the Home page, and click **Load event**. You should see "Loaded … N teams, M matches". Open the **Data Tables** panel to see the rows it made.
4. **Read [TEAM.md](TEAM.md) and [CONTRIBUTING.md](CONTRIBUTING.md)** before your first change.

## How the app is put together

```
Browser (client_code/)                    Server (server_code/)                 Internet
─────────────────────                     ─────────────────────                 ────────
Home ──── anvil.server.call ───────────▶  sync.py      ── frc_api.py ───────▶   The Blue Alliance
Form1 (match scouting) ────────────────▶  scouting.py                           FRC Events API (optional)
PitScout ──────────────────────────────▶  scouting.py
Teams ─────────────────────────────────▶  stats.py
            ▲                                   │
            └────── plain dicts / lists ◀── Data Tables (events, teams, matches,
                                               match_scouting, pit_scouting)
```

- **Forms never talk to the internet or the tables directly.** They call server functions with `anvil.server.call(...)` and get back plain dicts and lists.
- **Server functions are the contract between teammates.** Their names, inputs and returned dict keys are listed at the top of each server file. Change them only after telling the people who use them.
- **TBA data is copied into our tables** by `sync_event`, so the app is fast and keeps working on bad venue Wi-Fi. Run it again any time for fresh scores.

## Who owns what

| Area | Files | Owner |
|---|---|---|
| Data & API | `server_code/frc_api.py`, `server_code/sync.py`, Data Tables | _Data lead_ |
| Match scouting | `client_code/Form1/`, `client_code/Components/` | _Match Scouting lead_ |
| Pit scouting & insights | `client_code/PitScout/`, `client_code/Teams/`, `server_code/stats.py` | _Pit & Insights lead_ |
| Shared (announce changes first) | `anvil.yaml`, `theme/`, `client_code/Layouts/`, `client_code/Home/`, `client_code/state.py`, `server_code/scouting.py` | Everyone |

Fill in names in [TEAM.md](TEAM.md). "Owner" means you have the final say and do most of the edits. It doesn't mean nobody else may help.

## Data tables

| Table | One row per… | Filled by |
|---|---|---|
| `events` | event we've loaded | `sync_event` |
| `teams` | FRC team we've seen | `sync_event` |
| `matches` | match at a loaded event (teams, scores, time) | `sync_event` |
| `match_scouting` | one scout watching one robot in one match | match scouting form |
| `pit_scouting` | one pit visit to one team | pit scouting form |

Scouting rows keep the game-specific answers in a `data` column (a dict), so adding a question never needs a table change. Agree on field names in [docs/SCOUTING_FIELDS.md](docs/SCOUTING_FIELDS.md).

## More docs

- [docs/FRC_API.md](docs/FRC_API.md): how to use The Blue Alliance & FRC Events APIs from this app
- [docs/ROADMAP.md](docs/ROADMAP.md): suggested milestones from now to your first competition
- [CONTRIBUTING.md](CONTRIBUTING.md): branches, pull requests, and fixing merge conflicts in Anvil
- [TEAM.md](TEAM.md): how you three work together and settle disagreements
