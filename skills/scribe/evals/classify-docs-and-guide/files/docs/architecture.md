# Architecture

Inkwell is a SwiftUI `DocumentGroup` app. Each project is a file package (`.inkwell`) containing:

- `project.json`: the binder tree, serialized from `BinderItem`
- `content/<uuid>.md`: one file per scene
- `snapshots/<uuid>/<timestamp>.md`: snapshot copies

## Sync

`SyncManager` watches the ubiquity container with `NSMetadataQuery`. When `NSFileVersion.unresolvedConflictVersionsOfItem` returns versions, we surface a `SyncConflictSheet`. `keepBoth` writes the other version as a sibling file and marks it resolved.

## Export pipeline

`ExportView` builds an `ExportJob` and hands it to the format-specific `Exporter` (EPUB via `EPUBKit`, DOCX via our own writer, PDF via `PDFKit`).
