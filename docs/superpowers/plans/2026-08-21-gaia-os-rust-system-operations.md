# Gaia-OS Rust System Operations Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Ship truthful, read-only System and Santé modules in the industrial Gaia-OS Tauri cockpit.

**Architecture:** A `gaia-system` Rust crate owns sysinfo collection and health classification. Typed Tauri commands feed industrial React routes; no mutation or shell execution is added.

**Tech Stack:** Rust, sysinfo, Tauri 2, React, TypeScript, Vitest, cargo test.

**Spec:** `docs/superpowers/specs/2026-08-21-gaia-os-rust-system-operations-design.md`

## Global Constraints

- Local/read-only telemetry only.
- Every metric declares source and timestamp; unsupported is unavailable.
- No process mutation, shell command, network request, or privileged operation.
- Existing Hub/Chat/Productivity/Trust routes remain functional.
- TDD and TEST_LOG are mandatory.

### Task 1: `gaia-system` telemetry and health rules
- Add typed snapshots, sysinfo collector abstraction, health rule evaluator, and
  Rust tests for normal/degraded/unavailable states.
- Add typed Tauri System/Santé commands.
- Commit after red/green tests.

### Task 2: System and Santé cockpit routes
- Add System/Santé routes, typed frontend bindings, navigation rows and
  industrial layouts.
- Show source/timestamp/unavailable states and no mutating controls.
- Commit after frontend/Rust regression and GUI smoke.

### Task 3: Validation and release integration
- Run all tests/build, manual Tauri telemetry walkthrough, screenshots,
  TEST_LOG, push, and PR update.
