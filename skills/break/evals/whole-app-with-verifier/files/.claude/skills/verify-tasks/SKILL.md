---
name: verify-tasks
description: Drive the Tasks web app (projects, tasks, all-tasks search) the way a user does, over HTTP with curl, and capture proof. Use whenever you need to launch Tasks, check a change in the running app, or exercise a feature end to end.
---

# Verify Tasks

Tasks is a server-rendered web app with plain HTML forms. Every user action is a link (GET) or a form post (POST, `application/x-www-form-urlencoded`, answered with `303` and a `Location`). Driving it with curl is the same path a browser takes.

## Launch

From the repo root:

```bash
mkdir -p .verify/evidence && rm -rf .verify/data && (DATA_DIR=.verify/data node server.js > .verify/server.log 2>&1 & echo $! > .verify/pid)
```

Ready when `.verify/server.log` holds a line `tasks listening on http://127.0.0.1:<port>`. The port is random, so read the URL from that line and use it in every command below (shown as `$URL`). A fresh data directory starts with the seed data: projects `Website` (tasks `Write copy` 3h, `Pick fonts` 1h done) and `Garden` (task `Plant tomatoes` 2h).

Two instances can run side by side: give each its own folder in place of `.verify`.

## Doctor

```bash
curl -s $URL/health
```

Healthy is `{"ok":true,"app":"tasks","dataDir":".verify/data"}`. A different `dataDir` means it isn't your instance: don't drive it.

## Drive

- Read a page: `curl -s $URL/projects`
- Submit a form: `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -X POST --data-urlencode 'name=Value' $URL/projects`
- Follow the redirect and read the result: add `-L` and drop `-o /dev/null`.
- Stable handles: `ul#projects`, `ul#tasks`, `li[data-task=<id>]`, `p#total`, `table#all-tasks`, `p[role=alert]` for validation messages.

See `features/` for each feature's recipe.

## Evidence

Save response bodies and the status line to `.verify/evidence/<feature>-<step>.html`. Prove a change by reading it back from a second page (for example, the project page and the All tasks page). Server errors are logged to `.verify/server.log` with a stack trace.

## Cleanup

```bash
kill $(cat .verify/pid) && rm -rf .verify/data .verify/pid
```

Keep `.verify/evidence/` and `.verify/server.log`.
