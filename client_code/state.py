"""Shared state for the browser side of the app.

Any form can do:   from .. import state
and then read or set state.event_key / state.scout_name.

It resets when the page reloads. If you want it to survive reloads (handy at
competitions), look up anvil.js.window.localStorage.
"""

event_key = None
scout_name = None
