from ._anvil_designer import CycleInputTemplate
from anvil import *


class CycleInput(CycleInputTemplate):
  def __init__(self, **properties):
    self._question = "Cycle value"
    self._tuples = []
    super().__init__(**properties)

  @property
  def question(self):
    return self._question

  @question.setter
  def question(self, value):
    self._question = "Cycle value" if value is None else str(value)
    self.question_label.text = self._question

  @property
  def tuples(self):
    return tuple(self._tuples)

  def keep_textbox_focus(self, event):
    event.preventDefault()

  def input_cycle(self, event):
    raw_value = (self.value_box.text or "").strip()
    try:
      value = float(raw_value)
      if value != value or value in (float("inf"), float("-inf")):
        raise ValueError
    except ValueError:
      self.status_label.text = "Enter a valid number first."
      self.value_box.focus()
      return

    cycle_number = len(self._tuples) + 1
    self._tuples.append((value, cycle_number))
    self.value_box.text = ""
    self.status_label.text = "Recorded ({}, {}).".format(value, cycle_number)
    self.value_box.focus()
