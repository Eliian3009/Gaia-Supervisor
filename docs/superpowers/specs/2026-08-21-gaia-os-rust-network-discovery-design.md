# Gaia-OS Rust Network Discovery Design

## Goal

Add practical, safe `Réseau` and `Connexion` cockpit routes to Gaia-OS
Tauri/Rust. The first increment is local read-only discovery: network
interfaces, connectivity state, Wi-Fi/Bluetooth capability, and diagnostics.

## Scope

- local interface and IP summary;
- connectivity and DNS reachability status;
- read-only Wi-Fi/Bluetooth adapter capability/status;
- local connection diagnostics and audit metadata;
- industrial routes for Réseau and Connexion.

No connect/disconnect, pairing, credential entry, proxy change, firewall
change, packet capture, network scan beyond OS-provided local capability, or
external cloud call is included.

## Architecture

`gaia-network` exposes a typed local `NetworkSnapshot` and diagnostic result.
Platform adapters return `Unavailable` when a capability is unsupported rather
than fabricating data. `gaia-desktop` binds:

- `get_network_snapshot`
- `run_network_diagnostic`

React presents both routes through the industrial module contract, with source,
timestamp, read-only policy, unavailable state, and audit inspector.

## Trust=0 connection mutations

Connecting, disconnecting, pairing, or changing configuration must be separate
typed Rust commands. Each requires a user-visible preview, a single-use
Trust=0 confirmation token bound to target and requested change, permission
checks, and an audit result.

The next increment adds:

- Wi-Fi/Ethernet connect and disconnect for supported adapters;
- Bluetooth pair, unpair, connect, and disconnect for supported adapters;
- system credential-store references for network secrets, never secret values
  in React, SQLite, audit logs, or command payload history.

Every adapter checks its platform capability and privilege before presenting a
confirmable action. A refused, expired, mismatched, replayed, unsupported, or
permission-denied operation fails closed with an audit result.

## Verification

1. Rust tests cover adapter normal/unavailable/error snapshots, no mutation
   command surface, and metadata-only audit.
2. Frontend tests cover routes, source/timestamp, unavailable states, and no
   connection/pairing controls.
3. Manual Tauri walkthrough verifies all data remains local/read-only.
