from ._anvil_designer import PitScoutTemplate
from anvil import *
import anvil.server

from .. import state


class PitScout(PitScoutTemplate):
  """Pit scouting form. Owner: Pit & Insights lead.

  This is a working starter: it saves a team number + notes. After kickoff,
  add this year's questions (drivetrain, mechanisms, auto routines, a photo
  with a FileLoader...) and put the answers in the `data` dict below.
  Write each field name in docs/SCOUTING_FIELDS.md.
  """

  def __init__(self, **properties):
    super().__init__(**properties)
    self.home_button.add_event_handler("click", lambda **e: open_form("Home"))
    self.save_button.add_event_handler("click", self.save_click)

  def save_click(self, **event_args):
    data = {
      # TODO: your fields here, e.g. "drivetrain": self.drivetrain_dropdown.selected_value,
    }
    try:
      anvil.server.call(
        "save_pit_scouting", state.event_key, self.team_box.text,
        state.scout_name, data, self.notes_box.text)
    except Exception as e:
      self.status_label.text = "Not saved: {}".format(e)
      return
    self.status_label.text = "Saved team {}.".format(self.team_box.text)
    self.team_box.text = None
    self.notes_box.text = ""
