# Gaia-OS Rust System Operations Design

## Goal

Add safe local System and Santé modules to Gaia-OS Tauri/Rust, backed by
truthful Rust telemetry and diagnostics. These modules establish the operations
foundation before networking, device control, home automation, and Autopilot.

## Scope

- System: local CPU, memory, disks, OS, uptime, process/service summary.
- Santé: local diagnostic snapshot, thresholds, capability status, and
  remediation guidance.
- Shared local telemetry service feeds Hub, System, and Santé.

No network connection, device mutation, process kill, filesystem repair,
privileged command, or cloud call is included.

## Architecture

`gaia-system` owns a local `sysinfo`-backed snapshot service and normalized
health rules. It emits typed Tauri commands:

- `get_system_telemetry`
- `get_system_snapshot`
- `run_local_diagnostic`

Snapshots expose an explicit `source` and collection timestamp. Missing or
unsupported fields are represented as unavailable, never fabricated.

React routes System and Santé use `ModuleCockpitLayout`: local control/filter
rail, central CRT system/diagnostic view, instrument strip, and inspector with
readable gauges and audit metadata.

## Safety

- Read-only local data only.
- No subprocess shell-out for telemetry.
- No command is exposed for process termination, repair, cleanup, or network
  action.
- Audit records metadata/action outcome but never process command lines or
  user file paths.

## Verification

1. Rust tests mock telemetry snapshots and verify health rule classifications,
   unavailable values, no fake values, and no mutation command surface.
2. Frontend tests cover System/Santé navigation, accessible gauges, empty/error
   state, truthful source labels, and no action controls.
3. Manual Tauri walkthrough verifies live local data and source/timestamp
   presentation.
