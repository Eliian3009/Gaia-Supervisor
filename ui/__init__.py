"""ui/ — Frontend desktop natif Gaia-Opal (PyQt6, offline, Trust=0).

Entry point : ``gaia_opal.py`` (pas ui.main_window — voir ui/DEPRECATED.md).

Structure :
  ui/themes.py        -> THEMES (source unique) + get_t/set_theme/apply_theme_opal
  ui/widgets/         -> widgets réutilisables (crt, bars, status)
  ui/panels/          -> 1 fichier = 1 panneau (dashboard, chat, cube, …)
  ui/status_column.py -> colonne droite permanente (état système)
  ui/main_window.py   -> [DÉPRÉCIÉ] ancien GaiaOpalWindow (6 panneaux)
  ui/activity_bar.py  -> ActivityBar + ClusterDots
  ui/sidebar.py       -> SidePanel + SidebarList
  ui/preview.py       -> PreviewPane (legacy main_window)

Norme : aucun import circulaire. Chaque panneau importe ui.themes + ui.panels.base.
"""
