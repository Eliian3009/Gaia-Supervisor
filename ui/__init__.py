"""ui/ — Frontend desktop natif Gaia-Opal (PyQt6, offline, Trust=0).

Structure :
  ui/themes.py        -> THEMES (source unique) + get_t/set_theme/apply_theme_opal
  ui/widgets/         -> widgets réutilisables (crt, bars, status)
  ui/panels/          -> 1 fichier = 1 panneau (dashboard, chat, cube, ...)
  ui/main_window.py   -> GaiaOpalWindow (layout ActivityBar|Side|Splitter)
  ui/activity_bar.py   -> ActivityBar + ClusterDots
  ui/sidebar.py        -> SidePanel + SidebarList
  ui/preview.py        -> PreviewPane

Norme : aucun import circulaire. Chaque panneau importe ui.themes + ui.panels.base.
"""
