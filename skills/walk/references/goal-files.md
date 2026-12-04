# Goal files

A goal is one thing a real user wants to get done, written so the walker can't tell from it where the controls are. Goals live next to the verifier's feature map, in `.claude/skills/verify-<app>/goals/`, one file each, and get committed with the verifier so later runs can repeat them.

## The folder

```
.claude/skills/verify-<app>/goals/
├── README.md                 # default persona + index
├── share-a-plan.md
└── link-two-notes.md
```

`README.md`:

```markdown
# Walk goals

Goals for `/pixie:walk`. Each file is one journey a first-time user might try.

## Default persona

Someone who has kept notes in Apple Notes for years and is trying this app for the
first time. Knows folders, pinned notes and sharing. Doesn't know where this app
keeps anything. Reasonably patient, but expects the app to say what it wants. Never
reads a manual first. Can see the screen and uses a mouse.

## Goals

- [Share a plan](share-a-plan.md): send a colleague a read-only copy of a note.
- [Link two notes](link-two-notes.md): link a mention in one note to another note, then follow it.
```

## A goal file

```markdown
# Link two notes

## Goal

Your note "Quarterly plan" mentions the budget. You keep the numbers in a separate
note called "Budget". Make that mention a link to the Budget note, so you can jump
straight to it later. Then check the link works by following it.

## Stop

Stop once the Budget note is open from the link.

## Persona

(Optional. Replaces the default persona for this goal only.)

## Setup

The orchestrator does this after the Baseline and before the walker starts. The
walker never sees this section.

1. Through the verifier's seed step, add a note titled `Budget` with the body
   `Q3 total: 12,400`.
2. In the scratch copy of "Quarterly plan", change `See [[Budget]] for numbers.`
   to `See Budget for numbers.`
3. Check that the note holds no `[[`, and the app shows the note list with nothing open.
```

What the walker gets: `stage.py` copies everything except `## Persona` and `## Setup` into the run folder as `goal.md`, and the persona as `persona.md`. Only those two headings matter to it: a file with no `## Goal` or `## Stop` heading, the stop point written into the goal text, works too. A Setup that starts with "None" counts as no setup. Setup notes go to the journey's `setup.md`, wherever an older goal file says to put them.

- **`## Goal`**: the user's words, from the user's side. Say what they want and why, and what "done" looks like. Never name a menu, button, mode, panel or the feature's own label ("use the Share sheet", "Insert Note Link…"): that's a hint, and it hides the very discoverability problems a walk exists to find. Data the user would know is fine (their own note names).
- **`## Stop`** (optional): where to stop when the end of the goal can't be driven. A native Save or Open dialog, a payment, an email that would really go out: stop just before it, and say so. The verifier's Gotchas and its "can't do" list tell you where these are.
- **`## Persona`** (optional): see below.
- **`## Setup`** (optional, hidden): state the walk needs that the Baseline doesn't have, done by the orchestrator through the verifier (its scratch data, its documented setup steps), never in the fixture itself and never in the user's real data. It often gives away the answer (the link syntax above), which is why it stays out of the run folder, and why the setup note is written only after the walk.

## Personas

A persona is a short paragraph: who they are, what they already know (and from which apps), what they don't, their patience, and **how they use the computer**. That last line decides what the walker may do:

| The persona... | The walker may... |
|---|---|
| can see the screen and uses a mouse (the usual default) | click by role and name, and also click something it can see that has no role, by its visible text or from a screenshot. Each such click is logged as an `accessibility` finding. |
| uses only the keyboard | reach things only by Tab, arrow keys, Enter and shortcuts the app shows. A control it can't reach this way is a finding. No clicking by text. |
| uses a screen reader | act only on what the role/name outline offers. No screenshots for orientation. No clicking by text. |

The persona comes from, in order: the `[persona]` argument to `/pixie:walk`, the goal file's `## Persona`, the goals README's `## Default persona`. With none of these, propose one from the README and user docs (who the app is for, and the app they most likely come from), and ask the user before writing it to the goals README.

## Seeding goals

When `goals/` is missing or empty, offer to seed three goals from the feature map:

1. Pick features a new user would reach for early, and prefer ones that span more than one screen. One feature can serve several goals, and one goal can cross features.
2. For each, write the goal as the user's outcome, never the feature's name ("send a colleague a copy they can read but not change", not "use the share sheet").
3. Add a `## Stop` where the feature map's Gotchas or the verifier's "can't do" list says the end can't be driven.
4. Add a `## Setup` only when the Baseline lacks something the goal needs, from the fixture table in the feature map's README.

Show the drafts and write them only after the user approves. Write the goals README too.
