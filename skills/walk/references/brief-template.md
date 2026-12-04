# The driving brief

`brief.md` is the walker's only description of the harness. You write it once per project from the verifier's Drive section, save it as `ai/walk/brief-<app>.md`, and reuse it for every journey until the verifier changes. `stage.py` copies it into each run folder. Its first line is an HTML comment with the commit it was written from (`<!-- verifier at 1a2b3c4 -->`), so a later run can check whether `git log 1a2b3c4.. -- <verifier folder>` shows any change.

It says **how to look and how to act**, never **where anything is**. The walker must find the app's features the way a user does, so:

- **In:** the commands for the outline, screenshots, clicks by role and name, typing, deleting, Tab, dropdowns, selecting text, waiting, the menu bar, windows; what each action reports and how it fails; what the harness can't do. Not a one-time harness fix (such as a script that makes a hidden window run animations): the orchestrator runs that itself before the walk (step 4), so the walker never runs page script. Look for such fixes in the feature files' Gotchas too, not just the verifier's SKILL.md.
- **Every command written out in full**, with each flag in its place. A placeholder flag with no position gets put in the wrong place, and the harness may then take it as a file name.
- **Out:** feature names, feature-map content, sub-feature IDs, the app's own CSS classes or test IDs, selectors from recipes, file names in the app's source, the fixture's contents, and anything from a goal's Setup. When a verifier example uses a real handle (`click("treeitem", "Manuscript")`), replace it with a placeholder (`click("<role>", "<name>")`).
- **No raw DOM.** If the harness runs arbitrary scripts in the page, the brief lists only the user-level helpers and says not to write other script: no `document.`, no `querySelector`, no app internals. `audit.py` flags any call that does.

Use this shape, filled with the verifier's real commands:

```markdown
<!-- verifier at SHORT_SHA -->
# How to drive this app

Run every command from the repo root. Save every file you make in your run
folder, `RUN` below.

## Look
- The screen as a list of roles and names: `<command>`. Run it after every action.
- A screenshot: `<command> RUN/NN-label.png`. Save one per step. Open one only when the
  outline leaves you unsure what a person would see.
- Long names end in `…`: pass them back exactly as shown, `…` included.

## Act
- Click a control: `<command with role and name>`.
- Click something you can see that has no role: `<command by visible text>`.
  (Only if your persona sees the screen and uses a mouse.)
- Type: `<command>`. Delete: `<command>`. Keys a control handles (Enter, Escape): `<command>`.
- Move to the next field the way a user does, so the field you leave saves: `<Tab command>`.
- Choose from a dropdown, by the text of the entry: `<command>`.
- Select text, as if you'd dragged across it: `<command>`.
- Wait for something to appear: `<command>`.
- Every action prints what it did, and fails with an error when it couldn't. An error
  means nothing happened, so don't log it as the app doing nothing.

## The menu bar            (desktop apps with a native menu bar)
- Read it as it is now, greyed-out and ticked items included: `<command>`.
  Reading the menu you'd open counts as one step.
- Do what clicking an item does: `<command>`, copying the item's command exactly
  as the menu listing prints it.

## Windows                 (apps with more than one window)
- After every action, check for windows that opened or closed: `<command>`.
- Look and act in another window: `<outline command with the window flag in place>`,
  `<screenshot command with the window flag in place> RUN/NN-label.png`.

## What this harness can't do
- <right-click menus, native dialogs, drag and drop, OS tooltips, ...>
If you'd naturally try one, log a `harness-limit` finding with what you expected,
then carry on another way.
```

Leave out a section that doesn't apply (no menu bar on a web app). Where the verifier lacks a command (a gap from step 1), say so in that section, so the walker logs the limit instead of guessing.
