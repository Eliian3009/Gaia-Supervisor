# Gaia-OS Rust Local Productivity Modules Design

## Goal

Add the first ordered module batch to the Tauri/Rust Gaia-OS application:
Notes, Contacts, Agenda, Fichiers, and Savoir. All first-release operations are
local/offline and use the existing Copper Console shell.

## Scope

- Notes: create, edit, list, search, and archive local notes.
- Contacts: create, edit, search, and archive local contacts.
- Agenda: create, edit, list, and query local events.
- Fichiers: browse an explicitly selected local workspace and index approved
  readable files.
- Savoir: local full-text search over indexed files and note content.

No OAuth, cloud synchronization, network content fetches, file deletion,
external tool execution, or automatic filesystem scanning is included.

## Architecture

New Rust crates/services expose typed Tauri commands, backed by SQLite:

- `gaia-productivity`: notes, contacts, and agenda schemas/services;
- `gaia-knowledge`: explicit workspace registration, file metadata/indexing,
  and local search;
- `gaia-desktop`: typed command bindings and module registration.

The React frontend adds five routes to the existing module registry and uses
the established command-center layout. No frontend component directly opens
the filesystem or SQLite database.

## Trust and data safety

- Workspace indexing begins only after explicit directory selection in the UI.
- Reads are limited to the registered workspace root after canonical-path
  validation; traversal outside the root fails closed.
- Indexing records metadata and extracted text locally only.
- Archiving a note/contact/event is reversible; permanent delete is out of
  scope for this batch.
- All write/index actions create audit metadata without recording the full
  content in the Trust audit rail.

## Module layouts

- Notes/Contacts: left list, center editor, right metadata/audit rail.
- Agenda: left calendar navigation, center event timeline/grid, right selected
  event inspector.
- Fichiers: left registered workspace/tree, center indexed file list, right
  index status and result inspector.
- Savoir: left source/filter controls, center search results, right indexed
  source details and audit status.

## Verification

1. Rust tests cover CRUD/archive, migrations, search ranking, workspace
   canonicalization, path traversal refusal, and no outside-root reads.
2. Frontend tests cover route navigation, local writes, archive visibility,
   workspace selection, index/search flows, and no cloud controls.
3. Tauri manual walkthrough demonstrates each module using a temporary local
   workspace with no external request or destructive deletion.
