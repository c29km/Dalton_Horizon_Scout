from ._anvil_designer import HomeTemplate
from anvil import *
import anvil.server

from .. import state


class Home(HomeTemplate):
  """Start page: pick an event, then go scout. (Shared: tell the team before big changes.)"""

  def __init__(self, **properties):
    super().__init__(**properties)
    self.event_key_box.text = state.event_key or ""
    self.scout_name_box.text = state.scout_name or ""
    self.load_button.add_event_handler("click", self.load_click)
    self.match_scout_button.add_event_handler("click", lambda **e: self.go("Form1"))
    self.pit_scout_button.add_event_handler("click", lambda **e: self.go("PitScout"))
    self.teams_button.add_event_handler("click", lambda **e: self.go("Teams"))

  def load_click(self, **event_args):
    key = (self.event_key_box.text or "").strip().lower()
    self.status_label.text = "Loading {} from The Blue Alliance...".format(key)
    try:
      result = anvil.server.call("sync_event", key)
    except Exception as e:
      self.status_label.text = "Couldn't load event: {}".format(e)
      return
    state.event_key = key
    self.status_label.text = "Loaded {}: {} teams, {} matches.".format(
      result["event"]["name"], result["teams"], result["matches"])

  def go(self, form_name):
    state.scout_name = (self.scout_name_box.text or "").strip() or None
    if form_name != "Form1" and not state.event_key:
      self.status_label.text = "Load an event first."
      return
    open_form(form_name)
