# Gaia P0 Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the Tauri/Rust runtime safe and durable enough for real local use by closing the terminal allowlist bypass, persisting application state, and using the operating-system credential store.

**Architecture:** Keep the existing in-memory constructors for isolated tests, but make the production Tauri bootstrap construct file-backed SQLite databases and a keyring-backed credential store. Replace permissive argument matching with exact command/argument tuples so the secure terminal remains read-only.

**Tech Stack:** Rust workspace, Tauri 2, SQLite via rusqlite, OS keyring via keyring v1 API, Rust integration tests.

**Spec:** Derived from the repository code audit on 2026-09-03; no project narrative documents are used as acceptance evidence.

## Global Constraints

- Production state must live below the Tauri application data directory.
- Missing OS keyring access must return an explicit error; never silently fall back to plaintext or memory.
- Secure-terminal commands must use exact executable and exact argument matching.
- Existing in-memory constructors remain available for deterministic tests.
- No secrets may be printed, audited, or returned in status payloads.

---

### Task 1: Close secure-terminal argument bypass

**Files:**
- Modify: `rust/crates/gaia-network/src/secure_terminal.rs`
- Test: `rust/crates/gaia-network/src/secure_terminal.rs` unit tests

**Interfaces:**
- Consumes: `TerminalCommand`.
- Produces: `execute()` accepts only exact allowlisted command/argument vectors.

- [x] **Step 1: Add failing tests** for `systemctl stop foo`, `ipconfig /release`, and `route delete` being refused while `systemctl list-units --type=service --no-legend` remains allowed.
- [x] **Step 2: Run the focused Rust test** with `cargo test -p gaia-network secure_terminal` and verify the malicious cases fail under the current implementation.
- [x] **Step 3: Replace permissive matching** with exact `args == patterns` matching.
- [x] **Step 4: Run the focused test and the crate tests**.

### Task 2: Add real OS credential storage

**Files:**
- Modify: `rust/Cargo.toml`
- Modify: `rust/crates/gaia-chat/Cargo.toml`
- Modify: `rust/crates/gaia-chat/src/credentials.rs`
- Modify: `rust/crates/gaia-chat/src/lib.rs`
- Modify: `rust/crates/gaia-desktop/src/lib.rs`
- Test: `rust/crates/gaia-chat/tests/credentials.rs`

**Interfaces:**
- Consumes: provider key names such as `openrouter_api_key`.
- Produces: `KeyringCredentialStore` implementing `CredentialStore` using `keyring::Entry`, with missing entries represented as `Ok(None)` and backend failures surfaced as `ChatError::Credential`.

- [x] **Step 1: Add failing round-trip and missing-entry tests** against a test-only credential store abstraction.
- [x] **Step 2: Add `keyring` with the `v1` feature and implement `KeyringCredentialStore`.
- [x] **Step 3: Use the keyring store only in production `AppState::open`; keep `AppState::default` deterministic for tests.
- [x] **Step 4: Run credential and desktop tests; skip OS integration when no Secret Service/Windows Credential Manager is available, with an explicit test guard.

### Task 3: Persist Tauri application state

**Files:**
- Modify: `rust/crates/gaia-knowledge/src/db.rs`
- Modify: `rust/crates/gaia-desktop/src/lib.rs`
- Modify: `rust/crates/gaia-desktop/tests/tauri_commands.rs`

**Interfaces:**
- Consumes: Tauri `app.path().app_data_dir()`.
- Produces: `AppState::open(data_dir)` opening `audit.sqlite`, `chat.sqlite`, `productivity.sqlite`, and `knowledge.sqlite`; `create_app` manages this state during Tauri setup.

- [x] **Step 1: Add a persistence test** that opens a temporary directory, writes a conversation/note/workspace, reopens the databases, and verifies the records remain.
- [x] **Step 2: Add `KnowledgeDb::open` matching the existing `in_memory` schema initialization.
- [x] **Step 3: Implement `AppState::open` and wire it into Tauri setup; return a startup error if the app data directory cannot be created or opened.
- [x] **Step 4: Run persistence tests and all available Rust tests.

### Verification

- [x] Run `cargo fmt --all -- --check`.
- [x] Run `cargo test --workspace`.
- [x] Run `npm ci` and `npm test` in `desktop` when the local toolchain is available.
- [x] Confirm `git status` contains only intended changes.
