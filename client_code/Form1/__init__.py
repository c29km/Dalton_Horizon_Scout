from ._anvil_designer import Form1Template
from anvil import *


class Form1(Form1Template):
  def __init__(self, **properties):
    super().__init__(**properties)

  @handle("team_num1", "pressed_enter")
  def team_num1_pressed_enter(self, **event_args):
    """This method is called when the user presses Enter in this text box"""
    pass  # Write Code Here
