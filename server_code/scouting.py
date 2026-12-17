"""Saving and reading scouting entries.

Owner: shared. The Match Scouting lead uses the match functions, the Pit &
Insights lead uses the pit functions. Agree before changing a signature.

What goes inside `data` is YOURS to design once the game is revealed at
kickoff. It is a plain dict, for example:

    data = {
      "auto_leave": True,
      "cycles": [[3.5, 1], [4.0, 2]],   # straight from CycleInput.tuples
      "endgame": "deep climb",
      "defense_rating": 3,
    }

No table changes are needed when you add a field: just put it in the dict and
write it down in docs/SCOUTING_FIELDS.md so everyone uses the same name.

Callable from forms:
  anvil.server.call('save_match_scouting', event_key, match_key, team_number, alliance, scout_name, data, notes)
  anvil.server.call('save_pit_scouting', event_key, team_number, scout_name, data, notes, photo)
  anvil.server.call('get_match_scouting', event_key, team_number=None)
  anvil.server.call('get_pit_scouting', event_key, team_number=None)
"""

from datetime import datetime, timezone

import anvil.server
from anvil.tables import app_tables

from .sync import clean_event_key


def _event_row(event_key):
  row = app_tables.events.get(key=clean_event_key(event_key))
  if row is None:
    raise ValueError("Event {} isn't loaded yet. Load it on the Home page first.".format(event_key))
  return row


def _team_row(team_number):
  try:
    number = int(team_number)
  except (TypeError, ValueError):
    raise ValueError("Team number must be a number, got {!r}".format(team_number))
  row = app_tables.teams.get(number=number)
  if row is None:
    raise ValueError("Team {} isn't in our tables. Is it at this event?".format(number))
  return row


def _check_data(data):
  if data is None:
    return {}
  if not isinstance(data, dict):
    raise ValueError("data must be a dict of field name -> value")
  return data


def _scout_name(name):
  name = (name or "").strip()
  if not name:
    raise ValueError("Please enter the scout's name.")
  return name


@anvil.server.callable
def save_match_scouting(event_key, match_key, team_number, alliance, scout_name, data, notes=""):
  event = _event_row(event_key)
  match = app_tables.matches.get(key=match_key) if match_key else None
  if alliance not in ("red", "blue"):
    raise ValueError("alliance must be 'red' or 'blue'")
  row = app_tables.match_scouting.add_row(
    event=event,
    match=match,
    team=_team_row(team_number),
    alliance=alliance,
    scout_name=_scout_name(scout_name),
    data=_check_data(data),
    notes=notes or "",
    created=datetime.now(timezone.utc),
  )
  return row.get_id()


@anvil.server.callable
def save_pit_scouting(event_key, team_number, scout_name, data, notes="", photo=None):
  row = app_tables.pit_scouting.add_row(
    event=_event_row(event_key),
    team=_team_row(team_number),
    scout_name=_scout_name(scout_name),
    data=_check_data(data),
    notes=notes or "",
    photo=photo,
    created=datetime.now(timezone.utc),
  )
  return row.get_id()


def _entry_to_dict(row):
  return {
    "id": row.get_id(),
    "team_number": row["team"]["number"] if row["team"] else None,
    "scout_name": row["scout_name"],
    "data": dict(row["data"] or {}),
    "notes": row["notes"],
    "created": row["created"],
  }


@anvil.server.callable
def get_match_scouting(event_key, team_number=None):
  query = {"event": _event_row(event_key)}
  if team_number is not None:
    query["team"] = _team_row(team_number)
  out = []
  for row in app_tables.match_scouting.search(**query):
    entry = _entry_to_dict(row)
    entry["match_key"] = row["match"]["key"] if row["match"] else None
    entry["alliance"] = row["alliance"]
    out.append(entry)
  return out


@anvil.server.callable
def get_pit_scouting(event_key, team_number=None):
  query = {"event": _event_row(event_key)}
  if team_number is not None:
    query["team"] = _team_row(team_number)
  out = []
  for row in app_tables.pit_scouting.search(**query):
    entry = _entry_to_dict(row)
    entry["photo"] = row["photo"]
    out.append(entry)
  return out
