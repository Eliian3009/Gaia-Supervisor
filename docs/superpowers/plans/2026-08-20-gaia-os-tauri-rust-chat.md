# Gaia-OS Tauri/Rust Chat First Slice Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver a Windows/Linux Tauri Gaia-OS command center with a Rust-backed Chat module and safe provider selection.

**Architecture:** A Cargo workspace owns domain state, audit, Trust=0 tokens, and chat providers. Tauri exposes narrow Rust commands and events to a React frontend; secrets remain in OS credential storage and external providers require message-bound confirmation tokens.

**Tech Stack:** Rust stable, Tauri 2, React, TypeScript, Vite, SQLite, OS credential store, reqwest, tokio, Vitest, Playwright/Webdriver smoke.

**Spec:** `docs/superpowers/specs/2026-08-20-gaia-os-tauri-rust-chat-design.md`

## Global Constraints

- Target Windows and Linux; no OS-specific path or secret assumptions.
- The first slice ports no Python module and does not execute arbitrary tools.
- Ollama is local/default; OpenRouter and compatible cloud providers are disabled by default.
- Every external chat message requires a short-lived, single-use, provider/conversation/message-digest-bound Trust=0 token.
- Never expose a provider secret to React, logs, error values, audit payloads, or tests.
- SQLite persists metadata/messages/audit; the system credential store persists secrets.
- Use TDD for Rust and frontend behavior; test each task and journal commands/results in `TEST_LOG.md`.

---

### Task 1: Scaffold the cross-platform desktop workspace

**Files:**
- Create: `rust/Cargo.toml`
- Create: `rust/crates/gaia-core/*`
- Create: `rust/crates/gaia-desktop/*`
- Create: `desktop/package.json`
- Create: `desktop/vite.config.ts`
- Create: `desktop/src-tauri/*`
- Create: `desktop/src/*`
- Create: `rust/crates/gaia-core/tests/module_registry.rs`

- [ ] Write a failing Rust test for Hub/Chat module metadata and a frontend test
  for the initial router state.
- [ ] Run both tests; record red results.
- [ ] Create the Cargo workspace and Tauri/Vite app, registering only Hub and
  Chat via a typed module registry.
- [ ] Add Linux/Windows build configuration without platform-specific paths.
- [ ] Run Rust/frontend tests and a local `tauri dev` smoke; record results.
- [ ] Commit.

### Task 2: Implement Rust persistence and Trust=0 confirmation authority

**Files:**
- Create: `rust/crates/gaia-audit/*`
- Create: `rust/crates/gaia-trust/*`
- Modify: `rust/crates/gaia-desktop/*`
- Create: `rust/crates/gaia-trust/tests/confirmation_tokens.rs`
- Create: `rust/crates/gaia-audit/tests/audit_log.rs`

- [ ] Write failing tests for message digest binding, provider/conversation
  mismatch, expiry, single-use rejection, and audit redaction.
- [ ] Run tests and record red results.
- [ ] Implement SQLite migrations, append/query audit API, and a memory-safe
  token authority using cryptographic random values and TTL.
- [ ] Expose only typed Tauri commands for draft confirmation, confirm, and
  audit query; keep secret and raw message content out of audit records.
- [ ] Run tests and record green results.
- [ ] Commit.

### Task 3: Implement Chat providers and streaming orchestration in Rust

**Files:**
- Create: `rust/crates/gaia-chat/*`
- Create: `rust/crates/gaia-chat/tests/providers.rs`
- Modify: `rust/crates/gaia-desktop/*`

- [ ] Write failing tests using mock HTTP servers for local Ollama streaming,
  disabled OpenRouter/cloud providers, confirmation-required external sends,
  cancellation, and normalized provider errors.
- [ ] Run tests and record red results.
- [ ] Define a provider trait and implement Ollama, OpenRouter, and compatible
  cloud adapters. Store provider keys only through the OS credential adapter.
- [ ] Emit typed streaming/chat/audit events through Tauri, and persist
  conversation metadata/messages in SQLite.
- [ ] Run tests and record green results.
- [ ] Commit.

### Task 4: Build the Copper Console hub and Chat frontend

**Files:**
- Create: `desktop/src/features/hub/*`
- Create: `desktop/src/features/chat/*`
- Create: `desktop/src/features/audit/*`
- Create: `desktop/src/features/providers/*`
- Create: `desktop/src/components/copper-console/*`
- Create: `desktop/src/styles/*`
- Create: `desktop/src/**/*.test.tsx`

- [ ] Write failing component tests for navigation, provider state, local send,
  per-message cloud confirmation, denial, stream rendering, and no-secret
  display.
- [ ] Run tests and record red results.
- [ ] Implement the approved command-center layout: left favorites/module
  context, center universal command + Hub/Chat stage, right status/audit rail,
  and responsive zone collapse.
- [ ] Implement the soft Copper Console CRT/analog widgets as supplementary,
  accessible status surfaces; no information is CRT-only.
- [ ] Implement confirmation modal state driven exclusively by Rust-issued
  confirmation requests.
- [ ] Run component tests and record green results.
- [ ] Commit.

### Task 5: Cross-platform validation, packaging, and walkthrough

**Files:**
- Create: `.github/workflows/tauri-smoke.yml`
- Modify: `TEST_LOG.md`
- Create/update: `README.md` Rust/Tauri run instructions
- Create: Tauri screenshots under `docs/validation/tauri/`

- [ ] Run Cargo tests, frontend tests, and `tauri build`/smoke on Linux.
- [ ] Configure and run Windows CI build/test matrix.
- [ ] Record every run in `TEST_LOG.md`.
- [ ] Manually demonstrate: local Ollama send, cloud confirmation cancel,
  confirmed test-endpoint send, audit entry, provider switch, responsive hub.
- [ ] Capture a concise successful walkthrough video and screenshots.
- [ ] Commit, push, update the draft PR, and request a final review.
