# Gaia-OS Tauri/Rust First Slice Design

## Goal

Create a new cross-platform Gaia-OS desktop application using Tauri: a Copper
Console command-center hub and a fully Rust-backed Chat module. Future modules
will be added as Rust feature crates without rebuilding the shell or weakening
Trust=0 controls.

## Scope

The first slice includes:

- a Tauri desktop shell for Windows and Linux;
- the approved Copper Console command-center hub;
- module navigation and a persistent system/audit rail;
- Chat conversation state, provider selection, streaming responses, and audit
  history;
- three chat providers: local Ollama, OpenRouter, and a configurable
  OpenAI-compatible cloud endpoint;
- Trust=0 confirmation for every cloud/OpenRouter message before any content
  leaves the device.

It does not port Python modules, execute arbitrary tools, or add network,
mail, filesystem, or deployment mutations.

## Architecture

```text
Tauri desktop host
├── React/TypeScript frontend
│   ├── Copper Console command center
│   ├── module router (Hub, Chat)
│   ├── confirmation dialog and audit rail
│   └── accessible keyboard and status states
└── Rust core
    ├── app state and module registry
    ├── SQLite persistence (settings, conversations, audit)
    ├── OS keychain secret storage
    ├── provider adapters (Ollama, OpenRouter, compatible cloud)
    ├── streaming chat events
    └── Trust=0 confirmation-token authority
```

The frontend never receives provider secrets. Rust issues a short-lived,
single-use confirmation token only after explicit UI consent and validates it
against the provider, conversation, and message digest before a cloud request.

## Provider behavior

| Provider | Default | Network | Confirmation |
| --- | --- | --- | --- |
| Ollama local | Enabled | local loopback | none |
| OpenRouter | Disabled | external | every message |
| Compatible cloud | Disabled | external | every message |

Provider selection is stored per conversation. Switching from local to a cloud
provider resets any pending confirmation. A denied, expired, reused, or
provider-mismatched token fails closed and writes an audit entry.

## Data and secrets

- SQLite: module preferences, conversation metadata/messages, and immutable
  audit entries.
- OS credential store: OpenRouter key and compatible-cloud endpoint/key.
- No secret is persisted in JSON, the frontend store, logs, error strings, or
  screenshots.
- Offline mode remains functional without any provider key.

## Command-center layout

- left: favorites, recent conversations, module navigation;
- center: universal command/search input, domain actions, active module stage;
- right: system/provider status, compact analog/CRT visual widgets, and audit;
- responsive behavior: three zones wide, two zones at medium widths, stacked
  rail at compact widths.

The visual language is soft Copper Console: restrained patina and analog
instruments as supplementary status displays, never as a replacement for
readable text or accessible controls.

## Rust module boundary

The workspace uses a stable shell crate and independent Rust library crates:

- `gaia-core`: domain types, module metadata, config, errors;
- `gaia-audit`: append/query audit trail;
- `gaia-trust`: confirmation issuance and verification;
- `gaia-chat`: conversations, provider trait, streaming orchestration;
- `gaia-desktop`: Tauri command bindings and application startup.

Future modules become a crate implementing the same module metadata and
command boundary, then register in `gaia-core`; they do not call provider,
storage, or UI internals directly.

## Verification

1. Rust unit/integration tests cover provider selection, message-digest-bound
   confirmation tokens, token expiry/reuse refusal, and audit records.
2. Frontend tests cover provider confirmation flow, local send flow, command
   center navigation, and no-secret rendering.
3. Tauri smoke tests start on Linux and Windows CI.
4. Manual walkthrough demonstrates local Ollama chat, cancelled cloud send,
   confirmed cloud send with a test endpoint, and persisted audit entries.
