"""Copy event data from The Blue Alliance into our Data Tables, and read it back.

Owner: Data lead (see TEAM.md).

Why copy instead of calling TBA every time? Venue Wi-Fi is bad, TBA has rate
limits, and it means the rest of the app only ever talks to *our* tables.

Everything a form needs comes back as plain dicts/lists (not table rows), so
the shape of the data is a clear "contract" between server and forms. If you
change a dict's keys here, tell whoever owns the forms that use it.

Callable from forms:
  anvil.server.call('sync_event', '2026nyny')   -> summary dict
  anvil.server.call('list_events')              -> [event dict, ...]
  anvil.server.call('get_event', '2026nyny')    -> event dict or None
  anvil.server.call('get_event_teams', key)     -> [team dict, ...] sorted by number
  anvil.server.call('get_event_matches', key)   -> [match dict, ...] in play order
  anvil.server.call('get_team', 254)            -> team dict or None
"""

from datetime import date, datetime, timezone

import anvil.server
from anvil.tables import app_tables

from . import frc_api

LEVEL_ORDER = {"qm": 0, "ef": 1, "qf": 2, "sf": 3, "f": 4}


# ---------------------------------------------------------------------------
# Row -> dict converters (the "contract" the forms rely on)
# ---------------------------------------------------------------------------

def event_to_dict(row):
  return {
    "key": row["key"],
    "name": row["name"],
    "year": row["year"],
    "city": row["city"],
    "start_date": row["start_date"],
    "end_date": row["end_date"],
    "team_count": len(row["teams"] or []),
    "synced_at": row["synced_at"],
  }


def team_to_dict(row):
  return {
    "number": row["number"],
    "nickname": row["nickname"],
    "name": row["name"],
    "city": row["city"],
    "state_prov": row["state_prov"],
    "country": row["country"],
    "rookie_year": row["rookie_year"],
  }


def match_to_dict(row):
  return {
    "key": row["key"],
    "label": match_label(row["comp_level"], row["set_number"], row["match_number"]),
    "comp_level": row["comp_level"],
    "set_number": row["set_number"],
    "match_number": row["match_number"],
    "red_teams": list(row["red_teams"] or []),
    "blue_teams": list(row["blue_teams"] or []),
    "red_score": row["red_score"],
    "blue_score": row["blue_score"],
    "winning_alliance": row["winning_alliance"],
    "scheduled_time": row["scheduled_time"],
  }


def match_label(comp_level, set_number, match_number):
  """Human-friendly name: 'Qual 12', 'Semi 2-1', 'Final 3'."""
  if comp_level == "qm":
    return "Qual {}".format(match_number)
  names = {"ef": "Eighth", "qf": "Quarter", "sf": "Semi", "f": "Final"}
  name = names.get(comp_level, comp_level)
  if comp_level == "f":
    return "{} {}".format(name, match_number)
  return "{} {}-{}".format(name, set_number, match_number)


# ---------------------------------------------------------------------------
# Sync from TBA
# ---------------------------------------------------------------------------

def clean_event_key(event_key):
  key = (event_key or "").strip().lower()
  if len(key) < 5 or not key[:4].isdigit():
    raise ValueError("Event keys look like '2026nyny' (year + event code). Got: {!r}".format(event_key))
  return key


def _parse_date(text):
  return date.fromisoformat(text) if text else None


def _upsert(table, match_on, values):
  row = table.get(**match_on)
  if row is None:
    return table.add_row(**match_on, **values)
  row.update(**values)
  return row


def _upsert_team(t):
  return _upsert(app_tables.teams, {"number": t["team_number"]}, {
    "nickname": t.get("nickname"),
    "name": t.get("name"),
    "city": t.get("city"),
    "state_prov": t.get("state_prov"),
    "country": t.get("country"),
    "rookie_year": t.get("rookie_year"),
  })


def _upsert_match(m, event_row):
  red = m["alliances"]["red"]
  blue = m["alliances"]["blue"]
  when = m.get("predicted_time") or m.get("time")
  return _upsert(app_tables.matches, {"key": m["key"]}, {
    "event": event_row,
    "comp_level": m["comp_level"],
    "set_number": m["set_number"],
    "match_number": m["match_number"],
    "red_teams": [frc_api.team_key_to_number(k) for k in red["team_keys"]],
    "blue_teams": [frc_api.team_key_to_number(k) for k in blue["team_keys"]],
    "red_score": red["score"] if red["score"] is not None and red["score"] >= 0 else None,
    "blue_score": blue["score"] if blue["score"] is not None and blue["score"] >= 0 else None,
    "winning_alliance": m.get("winning_alliance") or None,
    "scheduled_time": datetime.fromtimestamp(when, tz=timezone.utc) if when else None,
  })


@anvil.server.callable
def sync_event(event_key):
  """Pull an event, its teams and its matches from TBA into our tables.

  Safe to run again and again (it updates rows instead of duplicating them),
  so run it whenever you want fresh scores during a competition.
  """
  key = clean_event_key(event_key)
  info = frc_api.tba_event(key)
  teams = frc_api.tba_event_teams(key)
  matches = frc_api.tba_event_matches(key)  # empty list until the schedule is out

  team_rows = [_upsert_team(t) for t in teams]
  event_row = _upsert(app_tables.events, {"key": key}, {
    "name": info.get("name"),
    "year": info.get("year"),
    "event_code": info.get("event_code"),
    "city": info.get("city"),
    "start_date": _parse_date(info.get("start_date")),
    "end_date": _parse_date(info.get("end_date")),
    "teams": team_rows,
    "synced_at": datetime.now(timezone.utc),
  })
  for m in matches:
    _upsert_match(m, event_row)

  return {"event": event_to_dict(event_row), "teams": len(team_rows), "matches": len(matches)}


# ---------------------------------------------------------------------------
# Read back (fast, no internet needed)
# ---------------------------------------------------------------------------

@anvil.server.callable
def list_events():
  rows = sorted(app_tables.events.search(), key=lambda r: r["start_date"] or date.min, reverse=True)
  return [event_to_dict(r) for r in rows]


@anvil.server.callable
def get_event(event_key):
  row = app_tables.events.get(key=clean_event_key(event_key))
  return event_to_dict(row) if row else None


@anvil.server.callable
def get_event_teams(event_key):
  row = app_tables.events.get(key=clean_event_key(event_key))
  if row is None:
    return []
  return sorted((team_to_dict(t) for t in row["teams"] or []), key=lambda t: t["number"])


@anvil.server.callable
def get_event_matches(event_key):
  row = app_tables.events.get(key=clean_event_key(event_key))
  if row is None:
    return []
  matches = [match_to_dict(m) for m in app_tables.matches.search(event=row)]
  return sorted(matches, key=lambda m: (LEVEL_ORDER.get(m["comp_level"], 9), m["set_number"], m["match_number"]))


@anvil.server.callable
def get_team(team_number):
  row = app_tables.teams.get(number=int(team_number))
  return team_to_dict(row) if row else None
