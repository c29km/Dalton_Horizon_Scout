"""Turning scouting entries into numbers you can make picklists from.

Owner: Pit & Insights lead (see TEAM.md).

This is a deliberately small starting point. Deciding what "a good robot"
means for this year's game, and how to rank teams, is the fun part and
it's yours. Ideas: weighted scores, consistency (std dev), trends over
the event, comparing your numbers to TBA's OPR.

Callable from forms:
  anvil.server.call('team_averages', event_key)  -> {team_number: {...}, ...}
  anvil.server.call('event_oprs', event_key)     -> {team_number: opr, ...}
"""

import anvil.server

from . import frc_api
from .scouting import get_match_scouting
from .sync import clean_event_key


def _numeric_summary(entries):
  """Average every number field, and the length of every list field.

  e.g. data {"cycles": [[3.5, 1], [4.0, 2]], "defense_rating": 3}
  becomes {"cycles_count": 2.0, "defense_rating": 3.0}
  """
  totals, counts = {}, {}
  for entry in entries:
    for field, value in entry["data"].items():
      if isinstance(value, bool):
        name, number = field, 1 if value else 0
      elif isinstance(value, (int, float)):
        name, number = field, value
      elif isinstance(value, (list, tuple)):
        name, number = field + "_count", len(value)
      else:
        continue
      totals[name] = totals.get(name, 0) + number
      counts[name] = counts.get(name, 0) + 1
  return {name: round(totals[name] / counts[name], 2) for name in totals}


@anvil.server.callable
def team_averages(event_key):
  by_team = {}
  for entry in get_match_scouting(event_key):
    by_team.setdefault(entry["team_number"], []).append(entry)
  return {
    team: dict(_numeric_summary(entries), matches_scouted=len(entries))
    for team, entries in by_team.items()
  }


@anvil.server.callable
def event_oprs(event_key):
  """Live from TBA (not stored). Empty dict before any matches are played."""
  data = frc_api.tba_event_oprs(clean_event_key(event_key)) or {}
  return {frc_api.team_key_to_number(k): round(v, 1) for k, v in (data.get("oprs") or {}).items()}
