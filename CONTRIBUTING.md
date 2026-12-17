# Contributing: branches, pull requests and merge conflicts in Anvil

Anvil saves your work straight into git. That's convenient, but it means three people
editing the same app can quietly overwrite each other. These rules prevent that.

## The five rules

1. **Never edit on `master`.** `master` is the version that works. You always work on your own branch.
2. **One owner per form.** Two people editing the same form at the same time is the #1 way to lose work in Anvil. If you need a change in someone else's form, ask them, or agree that you'll take it over for a day.
3. **Small pull requests, often.** A PR that changes one thing and is open for one or two days merges easily. A PR open for two weeks never does.
4. **Shared files get announced.** Before you touch `anvil.yaml`, the theme, `Layouts/`, `Home/`, `state.py`, `scouting.py`, or add/rename a data table column, say so in the group chat ("I'm adding a `photo_url` column to pit_scouting, ok?").
5. **Pull `master` into your branch at the start of every session**, so you're building on everyone's latest work.

## Branch names

`yourname/what-youre-doing`, for example `maya/cycle-timer` or `sam/pit-photo-upload`.

## Day-to-day workflow

### Option A: everyone in one shared Anvil app (if your Anvil plan allows collaborators)

1. Open the app and go to **Version History** (the clock/branch icon).
2. **Check which branch you're on before you change anything.** Create your branch from `master` if you don't have one.
3. Work, run, test. Anvil commits as you save.
4. When your piece works, open a **pull request on GitHub** from your branch into `master` (see below).
5. After it's merged, in Version History merge `master` back into your branch (or start a new branch from `master`).

### Option B: everyone has their own copy of the app

1. Each person clones this GitHub repo into their own Anvil account (*Clone from GitHub*).
2. Each copy needs its own `tba_api_key` App Secret, and its own Data Tables (run **Load event** once to fill them).
3. Work on your branch, open PRs on GitHub, and pull `master` into your copy when others merge.

Either way, **GitHub pull requests are how work gets into `master`.**

## Pull requests

- Title says what changed: "Add endgame dropdown to match scouting".
- Fill in the checklist in the PR template.
- **One teammate reviews** before merging. Reviewing means: open it, read the diff, and ideally run it.
- The author merges after approval. Delete the branch after merging.

### Reviewing kindly and usefully

- Ask questions instead of giving orders: "What happens if the team number is blank?" beats "This is wrong."
- Separate *must fix* (it breaks something) from *nice to have* (style, ideas). Prefix nice-to-haves with `nit:`.
- Approve when it works and is clear. It doesn't have to be how you would have written it.

## Merge conflicts: what they look like in an Anvil app, and how to fix them

A conflict means two branches changed the same lines. GitHub shows `<<<<<<<`, `=======` and `>>>>>>>` markers.

| File | Why it conflicts | What to do |
|---|---|---|
| `.anvil_editor.yaml` | Every new form or module adds a line of IDs | **Keep both sides' lines.** Delete only the markers. |
| `anvil.yaml` → `db_schema` | Two people added table columns | Keep both sets of columns. If both added the *same* column differently, talk first. |
| `anvil.yaml` → anything else | App settings changed | Ask the person who changed it. Don't guess. |
| `client_code/*/form_template.html` | Two people edited the same form's layout | Hard to merge by hand. Keep the owner's version, then re-add the other change in the Anvil designer. |
| `*.py` | Normal code conflict | Read both versions, combine them, **run the app** before committing. |
| `theme/assets/theme.css` | Two people restyled things | Keep both rules unless they style the same thing. |

**If a conflict is confusing, stop and ask.** Never "fix" one by deleting someone else's code. A 5-minute call is faster than redoing lost work.

## Committing from outside Anvil (optional)

You can also clone the repo to your laptop and edit `.py` files in VS Code. Push to your branch, then in Anvil pull the branch in. Don't edit `form_template.html` by hand unless you know what you're doing; use the Anvil designer for layouts.

## Never commit

API keys, passwords or tokens. Keys go in **App Secrets**, never in code. If a key ever lands in GitHub, tell your mentor and regenerate it on TBA.
