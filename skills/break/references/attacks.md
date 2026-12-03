# Attack catalogue

Pick the attacks that fit the feature's inputs, states and flows. You don't need to run them all. Each one names what a user does, so it works the same in a browser, a desktop app, a CLI or an API. Adapt each one to the surface you're driving.

## Contents

- Text input
- Numbers, money and quantities
- Dates and times
- Files and uploads
- Choices, lists and selection
- Timing and repetition
- Navigation and interrupted flows
- Sessions, accounts and permissions
- State and persistence
- Cross-feature effects
- Environment
- CLI surfaces
- API surfaces

## Text input

- Empty, whitespace only, and leading or trailing spaces (does `"  Bob "` match `"Bob"`?).
- Exactly at, one under and one over any stated limit; then something very long (10,000 characters) with no spaces.
- Unicode: accents (`Zoë`), CJK (`東京`), emoji including joined ones (`👩‍👩‍👧`), right-to-left (`שלום`), combining marks, zero-width space.
- Markup and template text that should show literally: `<b>bold</b>`, `<img src=x onerror=alert(1)>`, `{{7*7}}`, `${7*7}`, `%s%s%n`.
- Quote and SQL characters: `O'Brien`, `"quoted"`, `' OR '1'='1`, `; --`, a lone backslash.
- Path-like text: `../../etc`, `a/b`, `.`, `CON`, a name ending in a dot or space.
- A newline or tab pasted into a single-line field.
- The same value twice where values should be unique, including case variants (`Report` and `report`).
- Paste instead of typing (skips key handlers), and autofill.
- Search fields: a query with only special characters, a regex (`.*`, `[`), and a term that matches everything.

## Numbers, money and quantities

- `0`, `-1`, `-0`, `1.5` where whole numbers are expected, and `0.1 + 0.2`-style sums in totals.
- Very large (`99999999999999999999`), `1e309`, `NaN`, `Infinity`.
- Leading zeros (`007`), a thousands separator (`1,000`), a comma decimal (`1,5`), a currency symbol, spaces.
- A quantity of zero in a cart or order, and a negative one; a discount bigger than the price.
- Rounding: three items at 1/3 of a price, totals across currencies.

## Dates and times

- 29 February (leap and non-leap years), 31 of a 30-day month, 00:00 and 23:59:59.
- End before start, start equal to end, a range across midnight, a month end or a year end.
- Far past and far future (`1900-01-01`, `9999-12-31`), and today exactly.
- A daylight-saving change day; a user and server in different time zones.
- Typed dates in another format (`03/04/2026`: March or April?).

## Files and uploads

- A 0-byte file, a file just over the size limit, and a very large one.
- A wrong type with the right extension (a text file named `.png`), and the right type with no extension.
- Unicode, spaces, and very long file names; two files with the same name.
- Cancelling mid-upload, uploading the same file twice, and uploading while offline.
- An image with odd dimensions (1×10000), or with EXIF rotation.

## Choices, lists and selection

- None selected, all selected, and the only item selected.
- An empty list, a single item, and a lot of items (paging, scrolling, sort order with `item2` and `item10`).
- Selecting an item, then deleting or changing it elsewhere before acting on the selection.
- Sorting or filtering, then editing a row: does the edit land on the right record?

## Timing and repetition

- Double-click or double-submit a button that creates, pays or sends.
- Act while something is still loading: type before the form is ready, click a row before the list settles.
- Fire the same action rapidly five times.
- Start a slow action, then start another that depends on the same data.
- Let a long-lived screen sit idle, then act.

## Navigation and interrupted flows

- Browser back after submitting, then submit again.
- Refresh in the middle of a multi-step flow; close and reopen the window mid-edit.
- Open a deep link to step 3 of a flow without doing steps 1 and 2; open a link to something deleted.
- Navigate away with unsaved changes: is there a warning, and is the draft kept?
- Esc, the close button and clicking outside on every dialog: do they cancel cleanly?

## Sessions, accounts and permissions

- Log out in one tab, keep working in another.
- Let the session expire mid-form, then submit.
- Change a user's role or remove their access while they're on the page.
- Open a URL for another user's record by changing an id in the address bar (your own test accounts only).
- Sign up or invite with an email that already exists, in a different case.

## State and persistence

- Reload after every change: is it still there, exactly as entered?
- Restart the app (desktop, CLI with saved state): do settings, layout and drafts come back?
- Undo and redo after create, edit, delete and move.
- Delete something that other records point to (a category with items, a user with posts).
- Edit the same record in two tabs, save both: which wins, and is the loser told?

## Cross-feature effects

- Rename or delete in feature A, then look in every feature that shows it (lists, search, reports, exports, notifications).
- Create in A while B is open on the same data: does B update, or show stale data?
- Export, then import the export back.
- Data made with one entry point (UI), read back through another (CLI, API, export).

## Environment

- A narrow window (390 px wide), a short one, and 200% zoom.
- Keyboard only: can every action be reached, and is focus visible and sensible?
- Offline or a dropped connection mid-action, then back online.
- A slow network (throttle in the browser tool if it supports it).
- System dark mode, and a different system language or locale if the app follows it.

## CLI surfaces

- No arguments, `--help`, an unknown flag, a flag given twice, a flag missing its value.
- Paths with spaces and unicode, a path that doesn't exist, a directory where a file is expected, a file with no read permission.
- Output piped to another command or a file (no TTY): does it still work, without colour codes?
- Input from stdin that's empty, closed early, or very large.
- Ctrl-C in the middle of an operation that writes: is anything left half-written?
- Check exit codes: errors should exit non-zero, success zero.

## API surfaces

- Missing required fields, extra unknown fields, wrong types (`"5"` for `5`, `null`, an array for an object).
- An empty body, a malformed JSON body, and a very large body.
- The same create request sent twice; two updates to one record at once.
- The wrong HTTP method on a known route, and a trailing slash.
- Paging past the end, a page size of 0 or 10,000.
- Error responses: right status code, and no stack traces or internal details.
