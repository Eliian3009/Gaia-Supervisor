# Sculpted Amber Surfaces Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give every shared Gaia-Opal control and section a coherent sculpted amber surface with realistic, contained reflections and bevelled contours.

**Architecture:** Add a focused `ui.surface_effects` module for the shared painter and QSS declarations. Existing custom-painted controls consume its painter through `ui.amber_glass`; existing QSS-based cards, shells, inputs, and module sections consume its declarations through the theme and card-style generators.

**Tech Stack:** Python 3.12, PyQt6/QPainter/QSS, pytest, `GAIA_SIM=1`, `QT_QPA_PLATFORM=offscreen`.

**Spec:** `docs/superpowers/specs/2026-08-19-sculpted-amber-surfaces-design.md`

## Global Constraints

- Preserve all application behavior, palette names, and hot theme switching.
- Use `ui.themes.get_t()`/`ui.theme.THEME`; do not add hardcoded widget colors.
- Keep paint effects clipped to widget bounds.
- Test every new shared function before implementation.
- Record every test run in `TEST_LOG.md`.

---

### Task 1: Shared Surface Effects

**Files:**
- Create: `ui/surface_effects.py`
- Create: `tests/test_surface_effects.py`

**Interfaces:**
- Produces: `surface_qss(t: dict, level: str, radius_px: int) -> str`
- Produces: `section_spacing_qss(t: dict) -> str`
- Produces: `paint_sculpted_surface(painter, shape, bounds, accent, level: str, active: bool, clip_rect=None) -> None`
- Consumes: theme-token dicts exposing `panel`, `panel2`, `line`, `accent`, and `accent2`.

- [ ] **Step 1: Write the failing tests**

```python
def test_surface_qss_section_contains_two_depth_edges():
    from ui.surface_effects import surface_qss

    qss = surface_qss(_tokens(), "section", 14)

    assert "border-top:" in qss
    assert "border-bottom:" in qss
    assert "border-radius: 14px" in qss


def test_surface_qss_rejects_unknown_level():
    from ui.surface_effects import surface_qss

    with pytest.raises(ValueError, match="Unknown surface level"):
        surface_qss(_tokens(), "unknown", 10)


def test_sculpted_surface_paints_contained_active_control(qapp):
    from ui.surface_effects import paint_sculpted_surface

    image = QImage(80, 36, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    rect = QRectF(1, 1, 78, 34)
    path = QPainterPath()
    path.addRoundedRect(rect, 12, 12)
    paint_sculpted_surface(painter, path, rect, QColor("#f09040"), "control", True, QRectF(image.rect()))
    painter.end()

    assert image.pixelColor(40, 18).alpha() > 0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_surface_effects.py -q`

Expected: FAIL because `ui.surface_effects` does not exist.

- [ ] **Step 3: Implement the shared QSS and painter**

```python
def surface_qss(t: dict, level: str, radius_px: int) -> str:
    if level not in {"shell", "section", "inset"}:
        raise ValueError(f"Unknown surface level: {level}")
    # Return a top-lit, lower-shadowed declaration using theme token colors.


def paint_sculpted_surface(...):
    # Clip first, paint top rim, contained lower shadow, then optional active halo.
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_surface_effects.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add ui/surface_effects.py tests/test_surface_effects.py
git commit -m "ui: add shared sculpted surface effects"
```

### Task 2: Custom-Painted Control Relief

**Files:**
- Modify: `ui/amber_glass.py`
- Modify: `tests/test_amber_glass_pill.py`

**Interfaces:**
- Consumes: `paint_sculpted_surface(... level="control")` from `ui.surface_effects`.
- Preserves: `paint_amber_glass(...)` signature and all existing callers.

- [ ] **Step 1: Write the failing test**

```python
def test_amber_glass_pill_has_distinct_active_and_inactive_pixels(app):
    from ui.amber_glass_pill import AmberGlassPillButton

    idle = AmberGlassPillButton("Idle")
    active = AmberGlassPillButton("Active")
    active.setChecked(True)
    for button in (idle, active):
        button.resize(100, 34)
        button.show()
    app.processEvents()

    assert idle.grab().toImage().pixelColor(50, 4) != active.grab().toImage().pixelColor(50, 4)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_amber_glass_pill.py::test_amber_glass_pill_has_distinct_active_and_inactive_pixels -q`

Expected: FAIL before the shared sculpted painter is integrated.

- [ ] **Step 3: Integrate the surface painter**

```python
def paint_amber_glass(...):
    paint_sculpted_surface(
        painter, shape, bounds, accent, "control",
        active=checked, clip_rect=clip_rect,
    )
    # Keep existing fill and text rendering above the shared contour.
```

- [ ] **Step 4: Run control tests to verify they pass**

Run: `python -m pytest tests/test_amber_glass_pill.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add ui/amber_glass.py tests/test_amber_glass_pill.py
git commit -m "ui: sculpt amber control contours"
```

### Task 3: QSS Surface Hierarchy and Section Spacing

**Files:**
- Modify: `ui/card_styles.py`
- Modify: `ui/theme.py`
- Modify: `ui/controls.py`
- Modify: `ui/minimal_qss.py`
- Modify: `tests/test_surface_effects.py`

**Interfaces:**
- Consumes: `surface_qss()` and `section_spacing_qss()` from `ui.surface_effects`.
- Preserves: `CARD_QSS`, `build_qss()`, `novice_interactive_qss()`, and `minimal_shell_qss()` public APIs.

- [ ] **Step 1: Write the failing integration tests**

```python
def test_card_qss_uses_section_surface_relief():
    from ui.card_styles import sync_from_theme, CARD_QSS

    sync_from_theme()

    assert "border-top:" in CARD_QSS
    assert "border-bottom:" in CARD_QSS


def test_global_qss_recesses_fields_without_accent_outline():
    from ui.theme import build_qss

    qss = build_qss()

    assert "QLineEdit" in qss
    assert "border-top:" in qss
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_surface_effects.py -q`

Expected: FAIL because card/global QSS does not yet consume surface declarations.

- [ ] **Step 3: Migrate shared QSS consumers**

```python
# card_styles.py
section_surface = surface_qss(tokens, "section", 14)
inset_surface = surface_qss(tokens, "inset", 10)
CARD_QSS = f"QFrame#module_shell {{ {section_surface} }} ..."

# theme.py / controls.py / minimal_qss.py
# Apply shell to bars/rails, section to cards, inset to editable/result surfaces.
```

- [ ] **Step 4: Run the focused regression suite**

Run: `python -m pytest tests/test_surface_effects.py tests/test_amber_glass_pill.py tests/test_ui_skin.py tests/test_expert_shell.py tests/test_skin_button_logic.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add ui/card_styles.py ui/theme.py ui/controls.py ui/minimal_qss.py tests/test_surface_effects.py
git commit -m "ui: apply sculpted surfaces to shared qss"
```

### Task 4: End-to-End UI Verification and Gallery Refresh

**Files:**
- Modify: `TEST_LOG.md`
- Modify: tracked screenshots under `docs/tuto/screenshots/` and `docs/validation/screenshots/`

**Interfaces:**
- Consumes: all surface primitives from Tasks 1–3.
- Produces: fresh committed UI galleries and a test journal entry.

- [ ] **Step 1: Run the full relevant UI suite**

Run:

```bash
export QT_QPA_PLATFORM=offscreen GAIA_SIM=1 PYTHONPATH=core
python -m pytest tests/test_surface_effects.py tests/test_ui_skin.py tests/test_expert_shell.py tests/test_amber_glass_pill.py tests/test_apps_action_matrix.py tests/test_skin_button_logic.py tests/gui/test_smoke_ui.py -q
```

Expected: PASS with only pre-existing guarded InsightRail thread warnings.

- [ ] **Step 2: Render representative UI paths**

Run:

```bash
python scripts/capture_tuto_screenshots.py
python scripts/capture_minimal_ui.py
python scripts/capture_5_modes_screenshots.py
python scripts/capture_all_modules_screenshots.py
```

Expected: all four commands exit 0; 50 PNG captures and the gallery index refresh.

- [ ] **Step 3: Review visual artifacts**

Review Imagegen, Network, Agenda, novice home, and the five-skin gallery. Confirm: headers are raised, card bodies are recessed, contours are consistent, reflections stay inside shapes, and no color accents conflict with Orange Rouille.

- [ ] **Step 4: Append factual test evidence to `TEST_LOG.md`**

```markdown
## 2026-08-19 HH:MM — sculpted-amber-surfaces
- **Résultat** : PASS
- **Commande / action** : ...
- **Attendu** : ...
- **Observé** : ...
- **Erreurs** : ...
- **Notes** : ...
```

- [ ] **Step 5: Commit and push**

```bash
git add TEST_LOG.md docs/tuto/screenshots docs/validation/screenshots
git commit -m "docs: refresh sculpted amber UI galleries"
git push origin cursor/setup-cloud-dev-environment-f932
```
