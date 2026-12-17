from ._anvil_designer import TeamsTemplate
from anvil import *
import anvil.server

from .. import state


class Teams(TeamsTemplate):
  """Teams & stats view. Owner: Pit & Insights lead.

  Starter version: lists teams at the event with whatever averages exist.
  Make it yours: a DataGrid, sorting, charts (Plot component), a picklist...
  """

  def __init__(self, **properties):
    super().__init__(**properties)
    self.home_button.add_event_handler("click", lambda **e: open_form("Home"))
    self.refresh()

  def refresh(self):
    teams = anvil.server.call("get_event_teams", state.event_key)
    averages = anvil.server.call("team_averages", state.event_key)
    self.summary_label.text = "{} teams at {}".format(len(teams), state.event_key)
    lines = []
    for team in teams:
      stats = averages.get(team["number"], {})
      scouted = stats.get("matches_scouted", 0)
      lines.append("{:>5}  {}  ({} matches scouted)".format(team["number"], team["nickname"], scouted))
    self.teams_label.text = "\n".join(lines)
