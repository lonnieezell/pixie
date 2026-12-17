---
name: setup
description: Set up a repo for Pixie. Checks that gh and km are ready, maps Pixie's five workflow labels to the names this repo uses, creates any that are missing, records which review bots to expect and whether tackle hands its PRs to babysit, and offers km init and a verification skill. Optional. Every skill works with the defaults without it.
disable-model-invocation: true
allowed-tools: Bash(git remote:*), Bash(gh auth status), Bash(gh repo view:*), Bash(gh label list:*), Bash(gh api graphql:*), Bash(km --version)
---

# Setup

Set up the current repo for Pixie. This is optional: with no setup, every skill uses the default labels. Run it when the repo already has its own workflow labels, or to check that everything is ready.

It writes `docs/agents/pixie-labels.md`, and the `review` key in `docs/agents/pixie.json`. Commit both so everyone's agents use the same settings.

Explore first, show what you found, confirm, then write. Ask one question at a time, with the recommended answer first.

## 1. Explore

Read the current state. Don't assume.

- `git remote -v`: is this a GitHub repo? If it isn't, say the label steps need GitHub and skip to step 4.
- `gh auth status`: is `gh` signed in?
- `gh repo view --json nameWithOwner,viewerPermission`: which repo, and can you create labels? That needs `WRITE`, `MAINTAIN` or `ADMIN`.
- `gh label list --json name,description --limit 200`: the labels the repo already has.
- `docs/agents/pixie-labels.md`: does an earlier run's file exist? If so, read its mapping.
- `docs/agents/pixie.json`: does it have a `review` key from an earlier run?
- **Review bots:** which bots have reviewed this repo's recent PRs. Use OWNER and REPO from `nameWithOwner`:
  ```bash
  gh api graphql -F owner=OWNER -F repo=REPO -f query='
  query($owner:String!,$repo:String!){
    repository(owner:$owner,name:$repo){
      pullRequests(last:30){ nodes{ reviews(first:20){ nodes{ author{ __typename login } } } } }
    }
  }' --jq '[.data.repository.pullRequests.nodes[].reviews.nodes[].author | select(.__typename == "Bot") | .login] | group_by(.) | map({login: .[0], reviews: length})'
  ```
  Also look for a bot's config file at the repo root, such as `.coderabbit.yaml` or `.coderabbit.yml`. A bot that only posts comments, never reviews, such as a deploy preview or a coverage bot, doesn't count.
- `km --version`: is km on the PATH?
- `.kimun.toml` at the repo root.
- `.claude/skills/verify-*/`: is there already a verification skill?

## 2. Report prerequisites

List what's ready and what's missing. For each missing item, give the fix. Don't install anything yourself.

- `gh` missing or signed out: install it, then run `gh auth login`. Without it, skip steps 3 and 4, and ask step 5's questions without the bot lookup.
- No write permission: say so. You can still write the file, but you can't create labels.
- `km` missing: run `cargo install kimun` and make sure `~/.cargo/bin` is on the PATH Claude Code sees. `code-health` and `untangle` need it. Setup goes on without it.

## 3. Choose labels

Ask exactly one question:

> Keep Pixie's default labels? (recommended: **yes**)

On a rerun, show the current mapping from `docs/agents/pixie-labels.md` and ask whether to keep it instead.

The defaults are in [pixie-labels.md](pixie-labels.md). Each role's label equals its name.

If the repo already has labels that look like they fill a role (for example `in progress` for `agent-working`), name them in the question, so the user can map to them instead of adding duplicates.

On **no**, ask for each role's label. Every role needs its own label. Two roles can't share one, or `tackle` can't tell the states apart.

## 4. Confirm and write

1. Show the draft of `docs/agents/pixie-labels.md`, built from [pixie-labels.md](pixie-labels.md) with the chosen labels in the second column. Let the user edit it.
2. Write it. Create `docs/agents/` if needed. On a rerun, overwrite the file.
3. If `gh` is ready and you have write permission, create each chosen label the repo lacks. Quote names that contain spaces or colons:

   ```bash
   gh label create "LABEL" --color COLOR --description "MEANING"
   ```

   | Role | Color |
   |---|---|
   | `needs-triage` | `D4C5F9` |
   | `ready-for-agent` | `0E8A16` |
   | `agent-working` | `FBCA04` |
   | `agent-pr` | `1D76DB` |
   | `agent-blocked` | `D93F0B` |

   Use the meaning from the file as the description. Never pass `--force`: it overwrites colors and descriptions on labels the user already has.

4. If a rerun changed a mapping, the old label stays in GitHub and stays on any issues that have it. Say so, and list those issues with `gh issue list --label "OLD" --state open`. Don't relabel or delete anything.

## 5. Review bots

Ask two questions, one at a time. On a rerun, show the current `review` settings and ask whether to keep them instead.

1. **Which bots to expect.** Name the bots step 1 found and how many reviews each left, and any config file, then ask: "Should Pixie expect a review from these bots on every PR?" Recommend **yes** for each bot that reviewed more than a few of the recent PRs. If none were found, ask whether a bot that hasn't run yet will review PRs, and recommend **none**. Store GraphQL logins, which have no `[bot]` suffix, such as `coderabbitai`.
2. **Babysit after tackle.** "When `tackle` opens a PR, should it run `babysit` on that PR in a fresh context? It waits for CI and the bots, fixes what they find, and ends with the PR mergeable or a list of what's left. It adds roughly 10% to a `tackle` run's cost." Recommend **yes** when the answer to question 1 named a bot, and **no** otherwise.

Then write the answers into `docs/agents/pixie.json`, creating it if needed and keeping its other keys:

```json
{
  "review": {
    "bots": ["coderabbitai"],
    "babysitAfterTackle": true
  }
}
```

`"bots": []` means no bots are expected. `babysit` then waits only for bots that have already reviewed a PR.

## 6. Offer km init

If km is installed and there's no `.kimun.toml`, offer once: "Want me to run `km init`? It writes a `.kimun.toml` tuned to this repo, with thresholds and folders to skip." On yes, run it. On no, move on.

## 7. Offer a verification skill

If step 1 found no `verify-*` skill, offer once: "Want a verification skill, so agents can drive the app the way a user does and prove their changes work? I can make one with `/pixie:create-verifier`." On yes, run that skill. On no, move on.

If the repo has a UI (React components, Blade views or CodeIgniter 4 views) and no `docs/agents/design-system.md`, mention once that `/pixie:design-setup` catalogues its design system, so design work reuses existing components instead of inventing new ones. Don't run it.

## 8. Done

Tell the user:

- which files were written and which labels were created
- that `tackle`, `plan-task`, `poke` and `prune-tests` now read `docs/agents/pixie-labels.md`, and `babysit` and `tackle` read the `review` settings
- to commit `docs/agents/pixie-labels.md` and `docs/agents/pixie.json` (and `.kimun.toml`, if it was created)
- that they can edit the file directly later. Rerunning setup is only needed to create labels or check prerequisites again.
