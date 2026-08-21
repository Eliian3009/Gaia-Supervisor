# Gaia-OS Industrial Module UX Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver one usable industrial Hub and practical industrial interfaces for migrated and future Gaia-OS modules.

**Architecture:** The Hub owns global navigation and module state. Each module adopts the shared industrial cockpit layout but maps its own task workflow into context, primary work, and inspector/audit zones.

**Tech Stack:** Tauri 2, Rust services/crates, React/TypeScript, SQLite, Vitest, cargo test.

**Spec:** `docs/superpowers/specs/2026-08-21-gaia-os-industrial-module-ux-design.md`

## Global Constraints

- One global navigation authority; no duplicate module rails.
- Default UI language is French.
- Show only truthful data; simulated telemetry is explicit.
- Every route uses the industrial kit and accessible text equivalents.
- Unmigrated modules are visibly unavailable and non-actionable.
- Preserve all Rust Trust=0 and typed command boundaries.

---

### Task 1: Unify shell, Hub, and Chat
- Make Hub the sole global navigation authority.
- Integrate Provider/Trust/Audit into the industrial chassis.
- Convert Chat to `ModuleCockpitLayout`.
- Add typed local telemetry Rust command or conspicuous simulated labels.
- Remove duplicated/legacy copper-console UI components.
- Test navigation, responsive rail behavior, French lexicon, truth labels, and
  industrial landmarks.

### Task 2: Finish local productivity UX
- Align Notes, Contacts, Agenda, Fichiers, and Savoir to the final Hub
  navigation/inspector model.
- Add practical empty/loading/indexing/archive states and module-relevant
  instruments.
- Remove redundant grid CSS and responsive conflicts.
- Test each route in GUI and component suite.

### Task 3: System and operations modules
- Add Rust domains/routes for Santé, Système, Réseau, Connexion, Maison, and
  Autopilot.
- Implement real telemetry through Rust system adapters where available; label
  unavailable data accurately.
- Require Trust=0 for mutating/network operations.

### Task 4: Creation modules
- Add Images, Rêves, Voix, 3D, Unreal, and Création routes.
- Use local job queues, previews, artifact history, and explicit export/write
  confirmation.

### Task 5: Orchestration and integrations
- Add Terminal, Skills, Plugins, Code Graph, Deploy, Fleet, Mail, GitHub,
  Vision, Sense, and World in ordered safety batches.
- Every route must have typed Rust service commands and no fake availability.

### Task 6: Whole-product validation
- Verify all module states, routes, Trust boundaries, localization, responsive
  behavior, CI, and real GUI captures.
