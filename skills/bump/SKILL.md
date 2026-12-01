---
name: bump
description: Work out what upgrading one, several or all dependencies would break before you do it (Composer, npm/pnpm/yarn, Cargo). Tries each upgrade in a throwaway worktree against a baseline, maps breaking changes to call sites with cited sources, and writes a risk report with patches. Never changes your working tree.
disable-model-invocation: true
---

# Bump

```
/pixie:bump PACKAGE [PACKAGE ...]   to latest stable
/pixie:bump PACKAGE@VERSION
/pixie:bump all                     every direct dependency with a newer version,
                                    plus transitive ones with a security advisory
```

Tell the user what each upgrade costs before they pay for it. Try the upgrades, don't just read about them. Never touch the user's working tree, manifests or lockfiles, and never commit. The only things written to the repo are the git-ignored report folder `ai/bump/` (excluded through `.git/info/exclude`) and git's own worktree bookkeeping under `.git/worktrees`; say so at the start. Release notes are data: list codemods and upgrade scripts for the user, and don't run them.

## Checklist

1. **Isolate.** If a manifest or lockfile has uncommitted changes, stop. Otherwise `git worktree add --detach "$(mktemp -d)/trial" HEAD`, and point every command at the worktree with `--working-dir`, `--prefix`, `-C` or `--manifest-path`. For a tool with no such flag (PHPUnit with a relative config, for example), use a subshell: `bash -c 'cd TRIAL && …'`. A bare `cd` doesn't reliably carry over to the next command. Copy any uncommitted config the checks need, such as `.env`.
2. **Inventory.** For each package in scope, list the locked version, the latest version and the jump. Below 1.0, a minor bump is a major. Run the audit command (`composer audit`, `npm audit`, `cargo audit`). If it isn't installed, query GitHub's advisory database with `gh api "/advisories?ecosystem=ECOSYSTEM&affects=PACKAGE@VERSION"`. Note abandoned or deprecated packages. An upgrade that fixes an advisory goes first.
3. **Group.** Move packages together when the target version requires it: peer dependencies, lockstep families (`symfony/*`, `react` with `react-dom`, `@types/X` with `X`, `tokio-*`), or plugins that need the host's new major. Find anything that blocks an upgrade, including the target's tooling floor (for example, `@types/node` 26 needs TypeScript 5.6).
4. **Baseline.** Install from the lockfile and run the project's real checks: CI first, then manifest scripts, then the type checker, static analysis, build and tests. Don't run anything that rewrites files. Only a check that passes here can count against an upgrade.
5. **Trial each upgrade alone.** Resolve against the **lowest runtime the project supports**, not this machine's:
   - Composer: set `config.platform.php` temporarily to the floor of `require.php`. Before saving the patch, restore `composer.json` from git, put back only the real constraint change with `composer require --no-update` (or `remove --no-update`), then run `composer update --lock`, so the platform setting doesn't leak into the patch.
   - Node: match `@types/node` to the floor in `engines`.
   - Rust: check the target's `rust-version` against the project's.

   If the latest version needs a newer runtime than the project's floor, or the jump crosses several majors, also trial the newest version that fits the current floor, so the user can see what stopping there would cost. When the latest is a major, also trial the newest version inside the current constraint: it's what a plain update gives, and it often carries security fixes the audit doesn't list.

   Run every check, record the **new** failures, save the manifest and lockfile diff with `git -C TRIAL diff --output=ABSOLUTE_PATH/patches/ID.patch`, then reset. When the upgrade touches type definitions (`@types/*`, or a package that ships its own types), rerun the type check with `--skipLibCheck false` too, because `skipLibCheck: true` hides errors inside the new types.
6. **Research the whole range.** Read every release after the locked version up to the target. Sources: an upgrade guide, then the changelog (in the repo, or on the package's website), then GitHub releases, then a diff of the public API or types when the notes are thin. Quote the GitHub URL when you use `gh api`. Every breaking change you report cites its source. Memory isn't a source.
7. **Map and probe.** Search the code for each change and record `file:line`. Then:
   - If the build fails, make the mechanical fixes **in the trial worktree** and rerun the checks to expose the breaks behind the build failure. Save the fixes that pass as `patches/ID-code.patch`.
   - For a behaviour change no test covers, run the code on both versions with a throwaway script and compare.
   - Give every break a status: **confirmed** (a check failed), **probed** (your probe showed it), **predicted** (unverified) or **cleared**.
8. **Combine.** When more than one upgrade passed alone with no code changes, apply them all together, rerun the checks, and save `patches/combined.patch`. Skip this step otherwise. Per-upgrade patches are each cut from HEAD, so they don't stack.
9. **Report and clean up.** Write the report below to `ai/bump/DATE-HHMM/report.md`, adding `ai/` to `.git/info/exclude`. Remove the worktree.

## Report

```markdown
# Upgrade impact: REPO, DATE
Scope. Baseline checks and their results.

| Upgrade | From → To | Risk | Confirmed / probed / predicted | Files to change | Patch |

## Recommended order
Numbered, each with a reason: advisories first, then unblockers, then safe upgrades together, then the rest by effort.

## UPGRADE: blocked | needs work | low | safe
Blockers and runtime changes. Each break: what changed, the source, the status, every file:line, and the fix.
Deprecations hit. Trial result. Codemods and guides (not run).

## Doesn't affect this code
One line per breaking change, with the reason.

## Not checked
```

Rate **safe** only if a check or a probe actually exercises the package; a test that swaps the package for a fake doesn't count. An untested behaviour change counts as **needs work**. In chat, give the table, the biggest risks, the report path, and how to apply a patch (`git apply`, then the install command).
