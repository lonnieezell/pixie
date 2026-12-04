# What a walk needs from a verifier

A code-blind walker knows the app only through the verifier's harness. When the harness misreads the screen, the walker blames the app. In the trial runs behind this skill, most of the noise came from exactly that. Each item below fixed a kind of false finding.

`walk` checks the project's verification skill against this list twice. At the start (step 1), it reads the verifier's SKILL.md, helper docs and feature files' Gotchas, and marks each item **present**, **partial** or **missing**, quoting the line that shows it. If the docs don't settle an item, mark it partial and say what's unclear. After launch (step 3), it runs the **live probes** below, because in the trial runs every harness gap that actually misled a walker was one the docs didn't mention.

`create-verifier` builds these in, and `maintain-verifier` checks them.

## The list

| # | Need | Applies to | When it's missing, these findings are low-confidence |
|---|---|---|---|
| N1 | **Lifecycle.** Launch, Doctor and Cleanup, with isolation from the user's own data, and a documented Baseline the run can return to. | every app | (blocking, see below) |
| N2 | **A role/name outline of the screen** that follows accessible-name rules: a `<label>` that wraps a control names it, as do `aria-labelledby`, `aria-label` and `label[for]`, then the text, then `title`. Content inside `aria-hidden`, `inert` or a collapsed section is left out. Unicode spaces (thin, no-break) read as plain spaces. A long name is cut with `…`, and the cut name still matches by prefix when passed back. | every app with a UI | `discoverability`, `accessibility`, and any "couldn't find it" or "it wouldn't open" finding |
| N3 | **The live menu bar**, as a user sees it now: every menu and item, greyed-out items marked, checked items marked, and a way to do what clicking an item does. Firing an item that is greyed out, or that no item emits, fails and says why. | desktop apps with a native menu bar | any finding about a menu item that "did nothing", is missing, or is in the wrong state |
| N4 | **Windows.** Reports of windows (and sheets or panels drawn as windows) that open or close after an action, and the ability to read and drive any of them. | apps with more than one window | any "nothing happened" finding after an action that could open a window |
| N5 | **Input helpers**: type text, delete it, move focus with Tab (so the field left behind blurs and saves), choose an option in a dropdown (including a native `<select>`), and select a stretch of text. | every app with input | findings about saving a field, forms, dropdowns, or acting on a selection |
| N6 | **Every action reports what it did, and fails on a miss.** A click names what it clicked; a menu command names the item; a miss (no match, something covering the target, an unknown command) is an error, never a silent success. | every app | every `feedback` / Q4 finding ("I did X and nothing happened") |

Also useful, though no finding depends on it: screenshots saved to a path the caller gives, at a modest size; a documented list of what the harness can't do (right-click menus, native dialogs, drag and drop, OS tooltips), so the walker logs those as harness limits instead of UX problems.

## How missing items change the run

- **N1 missing**: there's no safe way to run the app. Stop, and point at `/pixie:create-verifier` or `/pixie:maintain-verifier`. If only isolation is unclear, ask the user before driving anything.
- **Anything else missing or partial**: say which items in one line, carry on, and pass the list to the triager. A finding of a kind in the table's last column is low-confidence when the gap **could have produced what the walker saw**; the triager decides that per finding, and a part it confirmed in the code stays at least medium. Name the gap under **Harness gaps** as well.

## Live probes

Run these once, at the Baseline, through the harness as the walker would use it. Each takes a command or two. Record what each showed in `verifier-check.md` under the need it tests, and downgrade that need to partial when a probe fails. When nothing at the Baseline lets you run a probe (nothing animates), record it as `not tested`, not passed. Probes change the app's state, so afterwards return to the Baseline the way step 8 does: Cleanup, Launch, Baseline and Doctor.

| Probe | How | Tests |
|---|---|---|
| Hidden content | Compare the outline with a screenshot of the same state: is anything in the outline that the screenshot doesn't show (a collapsed section, content clipped out of sight, a window that isn't open yet), or any visible control missing from the outline (inside a zero-size or `display: contents` parent)? Plain text the outline leaves out by design doesn't count. | N2, N4 |
| Names | Pick two buttons with an icon or a symbol: does the outline's name match the accessible name, without text from `aria-hidden` children? | N2 |
| Settling | Open something that animates (a disclosure, a popover, a sheet), wait, then outline and screenshot again: do they agree? A hidden or background window may never run CSS transitions. | N2, N6 |
| Misses fail | Click a name that doesn't exist, and fire a menu command that doesn't exist: does each fail with an error? | N3, N6 |
| Windows | Open a second window (Preferences, a sheet) from its menu item, and check the window list reports it. If the menu item can't be fired, that's an N3 gap: open it another way (its shortcut) to test N4. | N3, N4 |

## Reading app state is perception

A desktop app's menu bar and window list don't show in a screenshot of the web view, so a harness may need a debug-build-only, read-only hook to report them (N3, N4). That doesn't break "drive the real user path": reading what a user's eyes could see is perception, not action. The line is whether the call changes anything. A hook that makes the app do something is still off-limits.
