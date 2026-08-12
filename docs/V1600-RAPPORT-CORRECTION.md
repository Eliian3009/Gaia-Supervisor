# V1600 — Rapport de correction Frigate Dashboard

**Version :** Gaia-Opal v3.0.0-opal · **Branche :** `cursor/v1600-correction-56e3`  
**Date :** 2026-08-12

---

## Chaîne V1600

```
Caméra → Frigate :5000 → kernel/frigate_bridge.py (V1450) → EventBus
→ kernel/orchestrator.py (V1520) → Edge LLM :11435
→ ui/frigate_dashboard.py (V1600) — affichage humain
→ apps/vision/panel.py — intégration module Vision
```

---

## Relecture deux équipes

### Équipe A — Backend (kernel)

| Fichier | Rôle |
|---------|------|
| `kernel/frigate_bridge.py` | Polling Frigate → EventBus (`frigate.event.new`, `frigate.health`) |
| `kernel/eventbus.py` | Pub/sub `subscribe` / `emit` / `unsubscribe` |
| `kernel/orchestrator.py` | Routage événements vers Edge LLM (inchangé) |

**Corrections :** champ `box` sur `FrigateEvent`, émission bbox dans EventBus, mode sim `GAIA_FRIGATE_BACKEND=sim`.

### Équipe B — UI (interface)

| Fichier | Rôle |
|---------|------|
| `ui/frigate_config.py` | Source unique URL/caméra (`GAIA_FRIGATE_URL`, alias `GAIA_FRIDGE_URL`) |
| `ui/frigate_dashboard.py` | Widget PyQt6 : snapshot, heatmap bbox réelles, badge, santé |
| `apps/vision/panel.py` | Intégration `FrigateDashboardWidget` dans le module Vision |

**Corrections :** `FrigatePoller` (QObject+QTimer, plus QThread), API EventBus corrigée, `LastDetectionBadge.set_detection`, param `use_poller` pour tests.

---

## Tableau des modifications

| # | Problème initial | Correction | Fichier |
|---|------------------|------------|---------|
| 1 | Widget autonome, non branché | Dashboard intégré dans Vision | `apps/vision/panel.py` |
| 2 | Double polling sans EventBus | Priorité EventBus + poller fallback | `ui/frigate_dashboard.py` |
| 3 | Heatmap fausses bbox | `event_box()` + bbox Frigate réelles | `ui/frigate_config.py`, `HeatmapWidget` |
| 4 | `FrigateAPI` héritait QThread | `FrigatePoller` QObject + QTimer | `ui/frigate_dashboard.py` |
| 5 | URL events hardcodée `cameras=usb` | `frigate_camera()` configurable | `ui/frigate_config.py` |
| 6 | Typo env `GAIA_FRIDGE_URL` | Alias legacy conservé | `ui/frigate_config.py` |
| 7 | `LastDetectionBadge.update()` masquait QWidget | Renommé `set_detection()` | `ui/frigate_dashboard.py` |
| 8 | EventBus API incorrecte (`on`/`off`) | `subscribe`/`unsubscribe` | `ui/frigate_dashboard.py` |
| 9 | Pas de bbox dans EventBus kernel | `box` sur `FrigateEvent` + emit | `kernel/frigate_bridge.py` |
| 10 | Pas de validation sans Frigate réel | Mode sim + script + tests | `scripts/simulate_v1600.py`, `tests/test_v1600_frigate_sim.py` |

---

## Idées d'amélioration (post-V1600)

1. **Désactiver le poller** quand EventBus actif et bridge kernel tourne (éviter double fetch).
2. **Snapshot via EventBus** ou cache partagé bridge ↔ dashboard.
3. **Unifier** `modules/frigate_bridge.py` (V112) et `kernel/frigate_bridge.py` (V1450) sur `ui/frigate_config`.
4. **Webhook Frigate** natif (port 5001) en alternative au polling.
5. **Tests GUI** dans CI avec `QT_QPA_PLATFORM=offscreen` systématique.

---

## Rapport en 5 points

1. **Intégration** — Le dashboard V1600 est désormais visible dans le module Vision, plus un widget orphelin.
2. **Données** — Les bbox Frigate normalisées (0..1) alimentent la heatmap ; le kernel propage `box` sur l'EventBus.
3. **Architecture** — `FrigatePoller` sur le thread GUI (QTimer) remplace l'anti-pattern QThread+QTimer ; EventBus en priorité.
4. **Configuration** — `ui/frigate_config.py` centralise URL/caméra avec rétrocompatibilité `GAIA_FRIDGE_*`.
5. **Validation** — Simulation complète sans réseau : `GAIA_FRIGATE_BACKEND=sim` + `scripts/simulate_v1600.py` + `pytest tests/test_v1600_frigate_sim.py`.

---

## Commandes de validation

```bash
# Simulation CLI
GAIA_FRIGATE_BACKEND=sim python scripts/simulate_v1600.py

# Tests pytest
GAIA_FRIGATE_BACKEND=sim pytest tests/test_v1600_frigate_sim.py tests/test_v112_frigate.py -v

# Suite élargie (hors image_perf/installer)
pytest tests/ -q -k "not image_perf and not installer"
```
