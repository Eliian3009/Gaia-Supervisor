# Copper Console — Global Skin Design

## Goal

Apply the supplied dark copper desktop reference to the whole Gaia-OS native
application: all shells, cards, inputs, controls, side rails, dialogs, and
module panels share one realistic, sculpted-glass visual language.

## Visual contract

- Canvas: near-black brown with a subtle copper grain, never a bright flat fill.
- Shells: dark smoked glass, fine copper upper rim, restrained lower contour.
- Cards: 12px external rhythm, 14px rounded raised container, readable hierarchy.
- Insets: darker than their parent, shallow top highlight and lower recession.
- Controls: copper active state, matte idle state, contained reflections, 1px
  copper contour; focus remains the accessible 2px focus outline.
- Text: warm ivory for primary, muted copper for secondary; red only denotes a
  Trust=0 risk or failure.
- Trust=0: action summaries are explicit and visually distinct, but retain the
  existing confirmation behavior and wording.

## Theme architecture

`ui/themes.py` remains the palette authority. A new `Copper Console` palette
becomes the default and supplies all colors through `ui.theme.THEME`,
`ui.card_styles`, and `ui.themes.apply_theme_opal()`. Existing palette cycling
remains supported: all shared rules must derive from the active theme token,
not fixed Orange Rouille colors.

`ui/themes.apply_theme_opal()` is the runtime QSS authority. `ui.theme.build_qss()`
must either delegate to that same declaration set or be reduced to a thin
compatible wrapper; the implementation must not leave two divergent global
stylesheets.

## Shared surface hierarchy

| Surface | Consumers | Treatment |
| --- | --- | --- |
| Canvas | `#gaia_canvas` | dark texture, low-contrast vignette |
| Shell | expert/minimal shell, chrome, rails, drawers | smoked glass, top rim |
| Section | module shell, cards, lists | raised 14px card, two depth edges |
| Inset | text fields, results, editors, preview panes | recessed dark well |
| Control | buttons, chips, toggles, selectors | contained specular reflection |
| Critical | Trust=0 confirmations/errors | copper/red outline without changing confirmation logic |

## Integration boundaries

Shared first-class consumers are `ui/themes.py`, `ui/theme.py`,
`ui/card_styles.py`, `ui/minimal_qss.py`, `ui/ambient_paint.py`,
`ui/amber_glass.py`, `ui/controls.py`, and
`ui/widgets/wasteland_textures.py`. The changes must then replace theme-bypassing
inline colors in the active chat, media, calendar, network, status, and
application-panel paths.

The five `core/ui_skin.py` layout concepts remain layout-only. They must not
inject an accent that conflicts with the active Copper Console palette.
Archived/legacy screens are not in scope.

## Behavior and accessibility

This is a visual-only change: no tool, app routing, confirmation-token, or
Autopilot behavior changes. Theme switching continues to work. Disabled,
hover, checked, focus, and error states remain semantically distinct and meet
the existing contrast/focus rules.

## Verification

1. Unit tests assert shared QSS contains the shell/section/inset two-edge
   hierarchy and painters produce contained non-null custom controls.
2. Existing theme, skin, texture, rail, and smoke suites pass offscreen.
3. Capture scripts regenerate every module, the five layout concepts, and
   minimal UI.
4. Manual GUI review verifies expert shell, Imagegen, Network/Trust=0, Agenda,
   chat, status rail, and theme switching. No visual artifact is accepted if it
   shows clipped reflections, teal/slate bypasses, double borders, or controls
   inconsistent with the reference.
