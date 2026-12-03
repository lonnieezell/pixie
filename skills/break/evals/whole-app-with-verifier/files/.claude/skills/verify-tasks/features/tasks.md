# Tasks

A user adds tasks to a project with a title, an hours estimate and an optional due date, marks them done or reopens them, and sees the project's total hours.

## Sub-features

- `task-add` adds a task from the project page.
- `task-toggle` marks a task done, or reopens it.
- `task-total` shows the sum of the project's task hours.

## How to get to it (user POV)

- Open a project from the Projects page. The `Add task` form is under the task list.

## Driving it with curl

Preconditions: a fresh instance with the seed data.

- **Add.** `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -X POST --data-urlencode 'title=Order logo' -d 'hours=2&due=2027-01-10' $URL/projects/1/tasks`. Expect `303` to `/projects/1`; the page lists `Order logo — 2h — due 2027-01-10` and `Total: 6h`.
- **Toggle.** `curl -s -o /dev/null -w '%{http_code}\n' -X POST $URL/tasks/3/toggle`. Expect `303`; the `Write copy` row starts with `✔` and its button reads `Reopen`.

## Gotchas

- Hours default to 0 when empty.
- Dates are `YYYY-MM-DD`, as a browser date input sends them.
- A blank title redirects back with `?error=Title%20is%20required`.
