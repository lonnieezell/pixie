# All tasks and search

The All tasks page lists every task with its project and hours. A search box filters the list by task title.

## Sub-features

- `all-list` lists every task with a link to its project.
- `all-search` filters by title, case-insensitively.
- `all-empty` shows `No matching tasks` when nothing matches.

## How to get to it (user POV)

- Choose `All tasks` in the top navigation.
- Type in `Search` and press Enter (the form submits as a GET with `q`).

## Driving it with curl

Preconditions: a fresh instance with the seed data.

- **List.** `curl -s $URL/tasks`. Expect three rows in `table#all-tasks`, each linking to its project.
- **Search.** `curl -s -G --data-urlencode 'q=copy' $URL/tasks`. Expect one row, `Write copy`.
- **No match.** `curl -s -G --data-urlencode 'q=volcano' $URL/tasks`. Expect `No matching tasks`.

## Gotchas

- Always send `q` with `--data-urlencode` so spaces and symbols reach the app the way a browser encodes them.
