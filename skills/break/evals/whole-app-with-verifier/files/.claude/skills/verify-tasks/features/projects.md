# Projects

A user creates projects, renames them and deletes them. The Projects page lists every project with its task count.

## Sub-features

- `project-create` creates a project from the Projects page.
- `project-rename` renames a project from its page.
- `project-delete` deletes a project from its page.
- `project-list` shows each project with its task count.

## How to get to it (user POV)

- Choose `Projects` in the top navigation.
- Choose a project name to open its page.

## Driving it with curl

Preconditions: a fresh instance with the seed data.

- **Create.** `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -X POST --data-urlencode 'name=Launch' $URL/projects`. Expect `303` to `/projects/<id>`, and `Launch</a> (0 tasks)` on `/projects`.
- **Rename.** `curl -s -o /dev/null -w '%{http_code}\n' -X POST --data-urlencode 'name=Allotment' $URL/projects/2/rename`. Expect `303`; `/projects` shows `Allotment</a> (1 tasks)`.
- **Delete.** `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -X POST $URL/projects/1/delete`. Expect `303` to `/projects`, and `Website` gone from the list.

## Gotchas

- The create form's name field has `maxlength="40"`; curl bypasses it the way a modified form would.
- An empty name redirects back with `?error=Name%20is%20required`.
