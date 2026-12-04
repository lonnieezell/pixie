# ADR 0001: Store projects as file packages

Status: accepted

## Context

A single SQLite file syncs badly through iCloud: any change re-uploads the whole database, and conflicts are all-or-nothing.

## Decision

Store each project as a file package with one Markdown file per scene, so iCloud syncs and conflicts per scene.

## Consequences

Conflicts are smaller and easier to resolve. The binder tree in `project.json` can still conflict; we merge it with a three-way merge on item IDs.
