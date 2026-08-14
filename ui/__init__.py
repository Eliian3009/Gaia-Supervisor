"""ui/ — Frontend desktop natif Gaia-Opal (PyQt6, offline, Trust=0).

Entry point : ``gaia_opal.py`` (voir ui/DEPRECATED.md pour l'ancien shell).

Structure active :
  ui/themes.py         -> THEMES (source unique) + apply_theme_opal
  ui/card_styles.py    -> cartes verre + pile de surfaces Wasteland
  ui/expert_sidebar.py -> navigation expert (groupes repliables)
  ui/status_column.py  -> colonne droite (état système, tiroir)
  ui/insight_rail.py   -> rail droit persistant (modèles + métriques)
  ui/insight_mount.py  -> montage partagé du rail (tous shells)
  ui/novice_home.py    -> mode simple (chat + média)
  ui/controls.py       -> switch mode, toggles
  ui/widgets/          -> wasteland_textures (procédural)
"""
