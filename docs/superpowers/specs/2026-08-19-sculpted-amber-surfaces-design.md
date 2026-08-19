# Sculpted Amber Surfaces Design

## Goal

Create one realistic Orange Rouille surface language for all shared Gaia-Opal
controls: well-spaced sub-sections, a clear depth hierarchy, bevelled contours,
contained shadows, and restrained reflections.

## Scope

The design applies to shared primitives and their consumers:

- custom painted controls: amber pills, icon buttons, circles, toggles, and mode
  switch;
- QSS controls: standard buttons, fields, lists, menus, progress bars, cards,
  module shells, headers, side shells, and chat bubbles;
- section layout: module headers and card interiors use a consistent external
  margin, header/body separation, and 8px sub-section rhythm.

It does not change application behavior, text, theme palettes, or individual
module-specific layouts.

## Surface hierarchy

| Layer | Role | Visual treatment |
| --- | --- | --- |
| Canvas | Root background | Existing dark texture and ambient vignette |
| Shell | Chrome, rails, side columns | Dark translucent glass with a soft upper rim |
| Section | Module/card container | 1px outer amber-tinted top edge, 1px deep lower edge, 14px radius |
| Inset | Card body, text/result field | Darker recessed surface with an inner highlight at top and shadow at bottom |
| Control | Button, chip, switch | Existing painted glass, with lower relief reduced on inactive controls |
| Active control | Selected button/chip/switch | Brighter top reflection, amber edge, shallow contained halo |

The hierarchy uses only current theme tokens (`panel`, `panel2`, `line`,
`accent`, `accent2`, `ink`, and `muted`). The result therefore remains valid
for all hot-swappable themes.

## Component architecture

`ui/surface_effects.py` becomes the shared source for visual geometry:

- `surface_qss(tokens, level, radius_px)` returns QSS declarations for
  `shell`, `section`, and `inset` levels.
- `section_spacing_qss(tokens)` returns common section header/body spacing and
  divider rules.
- `paint_sculpted_surface(painter, shape, bounds, accent, level, active,
  clip_rect)` paints contained rim light, inset lower shadow, and optional
  active halo for custom-painted widgets.

`ui/amber_glass.py` calls the painter for control relief so pills, icon
buttons, circles, switches, and the mode selector share the same lighting
direction. `ui/card_styles.py`, `ui/theme.py`, `ui/controls.py`, and
`ui/minimal_qss.py` consume the QSS helpers instead of duplicating surface
rules.

## Layout rules

- A module/card outer shell uses 14px radius and 12px external gap.
- Its header has 10px × 14px padding; its body begins after an 8px separator
  gap.
- Nested sub-sections have 8px vertical spacing; nested items use 6px spacing.
- Inset fields/results are visually recessed, never outlined with a full
  bright accent border unless focused or active.
- A divider is a 1px line fading from transparent to `accent` and back; it
  separates content without creating an extra box.

## Interaction states

- Default: matte dark body, restrained upper rim, deep lower contour.
- Hover: slightly brighter upper rim and a low-opacity accent border.
- Active/checked: stronger upper reflection, contained amber halo, text remains
  `on_accent` only when the fill is sufficiently bright.
- Focus: existing accessible 2px accent outline remains authoritative.
- Disabled: no halo and reduced text contrast, preserving the existing semantic
  disabled state.

## Verification

1. Unit tests cover each surface level's QSS output and assert the required
   upper-rim, lower-shadow, and radius declarations.
2. A painter smoke test renders all custom control shapes (pill, icon, circle,
   switch) in default and active states without a null pixmap.
3. Existing UI suites run under `GAIA_SIM=1` and `QT_QPA_PLATFORM=offscreen`.
4. Offscreen screenshots of Imagegen, Network, Agenda, the novice home, and
   all five skins are reviewed. The expected result is clear depth without
   clipped shadows, overlapping reflections, or unrelated color accents.
