# Gaia-OS Industrial Module UX Design

## Goal

Make the Tauri/Rust Gaia-OS usable as a coherent application: one central
industrial Hub and practical, task-specific interfaces for every migrated
module, then port remaining modules without fake controls.

## Central Hub

The Hub is the only global module navigation authority. It provides:

- a single numbered control rail with all module entries;
- clear state per entry: active, local-only, Trust=0, or not yet migrated;
- a central CRT dashboard with truthful local telemetry;
- a lower instrument strip for clock, service health, local mode, and audit;
- a right integrated system/Trust/Audit column, not a separate generic web rail.

The generic `App.tsx` navigation rail is hidden when Hub owns navigation.

## Shared industrial module contract

Every route uses `ModuleCockpitLayout` and receives:

- `IndustrialFrame`: continuous chassis and title plate;
- `ControlRail`: module-specific entities, filters, and actions;
- `CRTPanel`: primary work surface with readable text;
- `InstrumentStrip`: module health, mode, sync/index/task state;
- `AnalogGauge`: one relevant metric, never decoration-only;
- one integrated right inspector/audit region.

All labels default to French technical terminology. CRT/gauge visuals always
have normal text equivalents. Responsive screens collapse contextual rails,
not the primary task surface.

## Module archetypes

| Archetype | Modules | Practical layout |
| --- | --- | --- |
| Conversation | Chat, Ga-ia | conversations left, messages/editor center, provider/Trust inspector right |
| Local records | Notes, Contacts, Agenda | entity list/calendar left, editor/grid center, metadata/audit right |
| Local knowledge | Fichiers, Savoir | workspace/source control left, index/results center, selection/index state right |
| Operations | Santé, Système, Réseau, Connexion, Maison, Autopilot | controls left, live state center, trust/telemetry/audit right |
| Creation | Images, Rêves, Voix, 3D, Unreal | parameters left, preview/editor center, job/history/export Trust rail right |
| Orchestration | Terminal, Skills, Plugins, Code Graph, Deploy, Fleet | command builder left, results/queue center, safety/audit right |
| Integrations | Mail, GitHub, Vision, Sense, World | account/device/source selection left, task data center, authorization/audit right |

## Migration rules

- Only completed Rust modules are active in the Hub.
- Unmigrated modules appear as `NON MIGRÉ` and do not offer an action that
  cannot work.
- Each migrated module owns Rust domain/service/storage commands and typed
  Tauri APIs; frontend never bypasses those boundaries.
- External, hardware, deletion, code write, deploy, or cloud actions use the
  existing Trust=0 policy and audit.

## Definition of done per module

1. Domain behavior and storage/service tests pass.
2. Typed Tauri commands and frontend route tests pass.
3. The industrial contract is visible in a real GUI capture.
4. Empty, loading, error, permission, and offline states are useful.
5. No fake telemetry, secret, destructive operation, or untranslated copy is
   presented as live/available functionality.
