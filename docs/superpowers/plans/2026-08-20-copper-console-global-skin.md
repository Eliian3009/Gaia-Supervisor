# Copper Console Global Skin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Apply the Copper Console reference skin consistently across the native Gaia-OS application while preserving all behaviors and hot theme switching.

**Architecture:** `ui/themes.py` remains the palette authority and feeds all shared QSS and painter consumers. Shared surface rules are implemented before module-level exception sweeps, so every `BaseAppPanel` and chrome component inherits the same sculpted-glass hierarchy.

**Tech Stack:** Python 3.12, PyQt6 QSS/QPainter, pytest, `GAIA_SIM=1`, `QT_QPA_PLATFORM=offscreen`.

**Spec:** `docs/superpowers/specs/2026-08-20-copper-console-global-skin-design.md`

## Global Constraints

- Preserve all app, ToolRegistry, confirmation, and Autopilot behavior.
- Keep `ui/themes.py` as the only palette source; consumers use theme tokens.
- Do not apply a texture to child cards; only `#gaia_canvas` owns the canvas texture.
- Keep painter reflections and shadows clipped to the painted shape.
- Preserve the five `core/ui_skin.py` layout variants as layout-only choices.
- Test each shared visual contract before its implementation and record every run in `TEST_LOG.md`.

---

### Task 1: Copper Console palette and global runtime QSS

**Files:**
- Modify: `ui/themes.py`
- Modify: `ui/theme.py`
- Modify: `tests/test_surface_stack.py`
- Create: `tests/test_copper_console_theme.py`

- [ ] Write failing tests that assert `Copper Console` is the default, retains the
  Wasteland canvas-only texture contract, and that the runtime stylesheet uses
  the active palette tokens for fields, controls, and focus.
- [ ] Run the focused tests and record the red result in `TEST_LOG.md`.
- [ ] Add the palette to `THEMES`, set it as the default, and synchronize
  `ui.theme.THEME` defaults and runtime QSS to the same token vocabulary.
- [ ] Ensure `build_qss()` is a compatible wrapper around the runtime rules or
  otherwise cannot drift from `apply_theme_opal()`.
- [ ] Run the focused palette/theme tests, record the result, and commit.

### Task 2: Shared sculpted shells, cards, and insets

**Files:**
- Modify: `ui/card_styles.py`
- Modify: `ui/minimal_qss.py`
- Modify: `ui/ambient_paint.py`
- Modify: `ui/widgets/wasteland_textures.py`
- Modify: `tests/test_surface_stack.py`

- [ ] Write failing tests for 14px raised section cards, recessed input/result
  surfaces, two-edge shell declarations, and canvas-only texture ownership.
- [ ] Run tests and record the red result.
- [ ] Tune Wasteland glass alphas, card/header/input QSS, minimal-shell surfaces,
  ambient backgrounds, and copper texture version/direction from theme tokens.
- [ ] Verify no child card QSS receives `background-image`.
- [ ] Run focused surface tests, record results, and commit.

### Task 3: Copper sculpted custom controls and chrome

**Files:**
- Modify: `ui/amber_glass.py`
- Modify: `ui/amber_glass_pill.py`
- Modify: `ui/controls.py`
- Modify: `ui/shell_chrome.py`
- Modify: `ui/skin_concept_button.py`
- Modify: `ui/agent_tokens.py`
- Modify: `tests/test_amber_glass_pill.py`
- Modify: `tests/test_skin_button_logic.py`

- [ ] Write failing pixel/state tests proving active and idle controls use
  distinct, contained Copper Console contours and agent pills no longer inject
  rainbow accents into the copper chrome.
- [ ] Run tests and record the red result.
- [ ] Derive painter highlights, rims, and glow from active theme tokens; keep
  the existing shape APIs and keyboard/focus behavior.
- [ ] Apply the same token-derived treatment to pill, icon, circle, switch,
  selector, agent rail, and module chips.
- [ ] Run focused control/skin tests, record results, and commit.

### Task 4: Remove active UI token bypasses

**Files:**
- Modify: `apps/base.py`
- Modify: `apps/network/panel.py`
- Modify: `apps/agenda/calendar_widget.py`
- Modify: `apps/settings/panel.py`
- Modify: `apps/studio3d/panel.py`
- Modify: `ui/gaia_minimal.py`
- Modify: `ui/novice_home.py`
- Modify: `ui/media_bar.py`
- Modify: `ui/center_stage.py`
- Modify: `ui/live_creations.py`
- Modify: tests covering the affected panels, adding focused tests only where
  a shared selector/state needs a regression contract.

- [ ] Inventory each active inline color bypass and write a focused failing
  contract for shared named selectors or painter inputs.
- [ ] Replace static decorative colors with `get_t()`/`CARD_QSS` selectors;
  retain semantic success/warning/error token meaning.
- [ ] Add missing selectors for center-stage badges, live feed cards, module
  secondary actions, and Trust=0 status presentation.
- [ ] Run panel/smoke tests for each affected surface, record results, and
  commit.

### Task 5: Full UI verification and gallery refresh

**Files:**
- Modify: `TEST_LOG.md`
- Modify: tracked outputs in `docs/tuto/screenshots/` and
  `docs/validation/screenshots/`

- [ ] Run `python -m tests.test_imports`.
- [ ] Run the full UI-focused suite:
  `python -m pytest tests/test_surface_stack.py tests/test_wasteland_textures.py tests/test_amber_glass_pill.py tests/test_skin_button_logic.py tests/test_ui_skin.py tests/test_insight_rail.py tests/gui/test_smoke_ui.py -q`.
- [ ] Record each executed result in `TEST_LOG.md`; resolve new failures before
  continuing.
- [ ] Run `capture_tuto_screenshots.py`, `capture_minimal_ui.py`,
  `capture_5_modes_screenshots.py`, and `capture_all_modules_screenshots.py`.
- [ ] Manually review expert shell, Imagegen, Network/Trust=0, Agenda, chat,
  insight rail, five layout skins, and palette cycling. Capture a concise video
  walkthrough of successful states.
- [ ] Commit regenerated galleries/log, push, update the PR, and request a
  final code review.
