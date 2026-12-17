# Roadmap (suggested; change it to fit you)

Turn each bullet into a GitHub Issue with an owner.

## Milestone 1: Everyone can run it (this week)
- [ ] Everyone opens the app in Anvil and loads a past event (e.g. a 2025 event key) **(all)**
- [ ] Fill in TEAM.md together and sign it **(all)**
- [ ] Each person makes one tiny PR (e.g. put your name in the README) to practice the workflow **(all)**

## Milestone 2: The data flows end to end (before kickoff, early January)
- [ ] Match scouting form saves to `match_scouting` with `save_match_scouting`, including `CycleInput.tuples` **(Match Scouting)**
- [ ] A Home button on `Form1` **(Match Scouting)**
- [ ] Pick a match from `get_event_matches` instead of typing it **(Match Scouting + Data)**
- [ ] Event picker using `tba_events_for_year` **(Data)**
- [ ] Teams page shows a real table (DataGrid) **(Pit & Insights)**

## Milestone 3: This year's game (after kickoff)
- [ ] Watch the game reveal together; list what's worth scouting in SCOUTING_FIELDS.md **(all)**
- [ ] Build the real match and pit questions **(Match Scouting, Pit & Insights)**
- [ ] Decide how to score/rank teams in `stats.py` **(Pit & Insights)**

## Milestone 4: Competition-ready
- [ ] Test with real scouts during a practice match video. Time how long a form takes!
- [ ] Works on a phone, on slow Wi-Fi
- [ ] Publish the app; write a one-page "how to scout" for the scouts
- [ ] Re-sync plan during the event (who presses the button, how often) **(Data)**

## Later ideas
- Offline saving when Wi-Fi drops (store entries in the browser, send later)
- Picklist builder for alliance selection
- Charts per team over the event
