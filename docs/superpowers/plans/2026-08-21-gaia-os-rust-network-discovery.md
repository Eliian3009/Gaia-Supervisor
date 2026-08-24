# Gaia-OS Rust Network Discovery Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Deliver truthful, read-only Réseau and Connexion Tauri modules.

**Architecture:** `gaia-network` owns platform-safe discovery snapshots and diagnostics. Typed Tauri commands feed industrial React routes; all configuration mutations remain absent pending a separate Trust=0 design.

**Tech Stack:** Rust, sysinfo/platform adapters, Tauri 2, React, TypeScript, Vitest, cargo test.

**Spec:** `docs/superpowers/specs/2026-08-21-gaia-os-rust-network-discovery-design.md`

## Global Constraints

- Local/read-only only; no connect, disconnect, pairing, credential, proxy, or firewall action.
- Unsupported capability must say unavailable, never simulate connectivity.
- Snapshots declare source/timestamp and audit only metadata.
- Preserve existing routes, telemetry, Trust=0, and industrial cockpit contract.

### Task 1: Rust network discovery service
- Add `gaia-network`, typed snapshots, platform adapter abstraction, diagnostics,
  audit metadata, commands and hostile no-mutation tests.

### Task 2: Réseau and Connexion cockpit routes
- Add typed frontend API/routes/navigation and industrial layouts with clear
  unavailable/read-only states.

### Task 3: Trust=0 connection and pairing adapters
- Add platform adapter interfaces for supported Wi-Fi/Ethernet and Bluetooth
  connection operations.
- Add typed preview/request/confirm commands with target-bound confirmation
  drafts, OS permission checks, credential-store references, and audit outcome.
- Test refusal, expiry, replay, wrong target, unsupported platform, permission
  denial, successful mock adapter execution, and secret redaction.

### Task 4: Validation
- Run workspace/frontend/Tauri build; manually inspect both routes; capture,
  journal, push, and update PR.
