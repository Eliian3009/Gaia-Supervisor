# Gaia-OS Rust Local Productivity Modules Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add local/offline Notes, Contacts, Agenda, Fichiers, and Savoir modules to the Tauri/Rust Gaia-OS shell.

**Architecture:** Typed Rust services own SQLite data and registered-workspace access. React routes consume narrow Tauri commands and render the existing Copper Console three-zone layout; no module accesses files, SQLite, cloud, or secrets directly.

**Tech Stack:** Rust, Tauri 2, React, TypeScript, SQLite, Vitest, cargo test.

**Spec:** `docs/superpowers/specs/2026-08-21-gaia-os-rust-local-productivity-design.md`

## Global Constraints

- Offline/local only; no OAuth, cloud sync, or external HTTP calls.
- Registered workspace roots are explicit, canonicalized, and cannot be escaped.
- Archive is reversible; permanent delete is out of scope.
- No raw note/contact/event/file content in Trust audit entries.
- Preserve the existing Hub/Chat routes and Trust=0 provider behavior.
- Use TDD and add every actual test run to `TEST_LOG.md`.

---

### Task 1: Productivity persistence and typed Rust commands

**Files:**
- Create: `rust/crates/gaia-productivity/*`
- Modify: `rust/Cargo.toml`
- Modify: `rust/crates/gaia-desktop/*`
- Create: `rust/crates/gaia-productivity/tests/productivity.rs`

- [x] Write failing tests for note/contact/event create, edit, list, search, and
  reversible archive.
- [x] Run red tests and journal results.
- [x] Implement SQLite migrations, typed repositories/services, and Tauri
  commands with no permanent delete command.
- [x] Run green Rust tests and journal results.
- [x] Commit.

### Task 2: Local workspace and knowledge indexing

**Files:**
- Create: `rust/crates/gaia-knowledge/*`
- Modify: `rust/Cargo.toml`
- Modify: `rust/crates/gaia-desktop/*`
- Create: `rust/crates/gaia-knowledge/tests/workspace_index.rs`

- [x] Write failing tests for explicit root registration, canonical root checks,
  traversal refusal, readable text indexing, and local full-text search.
- [x] Run red tests and journal results.
- [x] Implement workspace registry, safe walker, extraction limits, SQLite
  index, and typed Tauri commands.
- [x] Run green Rust tests and journal results.
- [x] Commit.

### Task 3: Productivity React routes

**Files:**
- Create: `desktop/src/features/productivity/*`
- Create: `desktop/src/test/productivity_routes.test.tsx`
- Modify: `desktop/src/App.tsx`
- Modify: `desktop/src/services/tauri.ts`
- Modify: `desktop/src/types/index.ts`
- Modify: `desktop/src/styles/copper-console.css`

- [x] Write failing route/UI tests for Notes, Contacts, Agenda archive flow and
  module navigation.
- [x] Run red tests and journal results.
- [x] Implement the left list/center editor/right metadata layouts with typed
  backend commands.
- [x] Run green frontend tests and journal results.
- [x] Commit.

### Task 4: Fichiers and Savoir React routes

**Files:**
- Create: `desktop/src/features/knowledge/*`
- Create: `desktop/src/test/knowledge_routes.test.tsx`
- Modify: `desktop/src/App.tsx`
- Modify: `desktop/src/services/tauri.ts`
- Modify: `desktop/src/types/index.ts`
- Modify: `desktop/src/styles/copper-console.css`

- [ ] Write failing tests for explicit workspace selection, index status,
  search result rendering, and no cloud controls.
- [ ] Run red tests and journal results.
- [ ] Implement local file/index/search routes in the Copper Console layout.
- [ ] Run green frontend tests and journal results.
- [ ] Commit.

### Task 5: Validation and walkthrough

**Files:**
- Modify: `TEST_LOG.md`
- Modify: `README.md`
- Create: local productivity Tauri screenshots under `docs/validation/tauri/`

- [ ] Run all Rust and frontend tests plus Tauri build.
- [ ] Manually test each module using a temporary local workspace.
- [ ] Confirm path traversal is rejected, archive is reversible, and no external
  request is made.
- [ ] Capture a successful walkthrough video/screenshots, commit, push, and
  update the existing draft PR.
