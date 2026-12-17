"""Talking to the outside world: The Blue Alliance (TBA) and FIRST's FRC Events API.

Owner: Data lead (see TEAM.md).

Nothing in this file is callable from the browser on purpose. API keys live in
Anvil App Secrets, and only server code can read them. Other server modules
(sync.py, stats.py) import these helpers; forms never call them directly.

Setup (one time, in the Anvil editor):
  1. Get a free TBA "Read API Key": https://www.thebluealliance.com/account
  2. Add an App Secret named  tba_api_key  with that key as its value.
  3. (Optional) For FIRST's official API, request a token at
     https://frc-events.firstinspires.org/services/API and add two secrets:
     frc_events_username  and  frc_events_token.

TBA docs:        https://www.thebluealliance.com/apidocs/v3
FRC Events docs: https://frc-api-docs.firstinspires.org
"""

import base64

import anvil.http
import anvil.secrets

TBA_BASE = "https://www.thebluealliance.com/api/v3"
FRC_EVENTS_BASE = "https://frc-api.firstinspires.org/v3.0"


class FRCApiError(Exception):
  """Raised with a human-readable message when an API call fails."""


def _secret(name, how_to_fix):
  try:
    value = anvil.secrets.get_secret(name)
  except Exception:
    value = None
  if not value:
    raise FRCApiError("Missing App Secret '{}'. {}".format(name, how_to_fix))
  return value


def _get(url, headers, label):
  try:
    return anvil.http.request(url, method="GET", headers=headers, json=True)
  except anvil.http.HttpError as e:
    if e.status == 401:
      raise FRCApiError("{} rejected our key (401). Check the App Secret.".format(label))
    if e.status == 404:
      raise FRCApiError("{} has nothing at {} (404). Check the event key / team number.".format(label, url))
    raise FRCApiError("{} request failed with status {}: {}".format(label, e.status, url))


# ---------------------------------------------------------------------------
# The Blue Alliance (recommended: free key, simple JSON, everything we need)
# ---------------------------------------------------------------------------

def tba_get(path):
  """GET any TBA v3 endpoint, e.g. tba_get('/status'). Returns parsed JSON."""
  key = _secret("tba_api_key", "Get one at thebluealliance.com/account and add it in App Secrets.")
  return _get(TBA_BASE + path, {"X-TBA-Auth-Key": key}, "The Blue Alliance")


def tba_event(event_key):
  """Basic info for one event. event_key looks like '2026nyny' (year + event code)."""
  return tba_get("/event/{}/simple".format(event_key))


def tba_events_for_year(year):
  """Every event in a season, e.g. to build an event picker."""
  return tba_get("/events/{}/simple".format(year))


def tba_event_teams(event_key):
  """Teams at an event: list of dicts with team_number, nickname, city, ..."""
  return tba_get("/event/{}/teams/simple".format(event_key))


def tba_event_matches(event_key):
  """Matches at an event. Scores are -1 until a match is played."""
  return tba_get("/event/{}/matches/simple".format(event_key))


def tba_event_rankings(event_key):
  """Official qualification rankings (None before quals start)."""
  return tba_get("/event/{}/rankings".format(event_key))


def tba_event_oprs(event_key):
  """OPR / DPR / CCWM for each team key, e.g. {'oprs': {'frc254': 61.2, ...}, ...}."""
  return tba_get("/event/{}/oprs".format(event_key))


def tba_team_events(team_number, year):
  """Events a team is registered for in a season."""
  return tba_get("/team/frc{}/events/{}/simple".format(int(team_number), int(year)))


def team_key_to_number(team_key):
  """'frc254' -> 254. TBA identifies teams by key; we store plain numbers."""
  return int(str(team_key).replace("frc", ""))


# ---------------------------------------------------------------------------
# FIRST FRC Events API (optional: official source, needs a requested token)
# ---------------------------------------------------------------------------

def frc_events_get(path):
  """GET any FRC Events v3 endpoint, e.g. frc_events_get('/2026/teams?eventCode=NYNY')."""
  user = _secret("frc_events_username", "Request a token at frc-events.firstinspires.org/services/API.")
  token = _secret("frc_events_token", "Request a token at frc-events.firstinspires.org/services/API.")
  auth = base64.b64encode("{}:{}".format(user, token).encode()).decode()
  return _get(FRC_EVENTS_BASE + path, {"Authorization": "Basic " + auth}, "FRC Events API")


def frc_events_event_teams(season, event_code):
  """Teams at an event from FIRST directly. Note: FIRST uses 'NYNY', TBA uses '2026nyny'."""
  teams, page = [], 1
  while True:
    data = frc_events_get("/{}/teams?eventCode={}&page={}".format(int(season), event_code.upper(), page))
    teams.extend(data.get("teams", []))
    if page >= data.get("pageTotal", 1):
      return teams
    page += 1
