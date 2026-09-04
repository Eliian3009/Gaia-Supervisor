# Plan de configuration corrigé — PC, mini-PC, tablette

Ce plan conserve l’objectif complet initial sans revendiquer de composant absent.
Toute tâche ne devient `✅` qu’après preuve d’exécution réelle.

## Décisions

| Sujet | Décision |
|---|---|
| Topologie | deux nœuds physiques canoniques + clients tablette/iPhone + Omarchy isolé |
| Configuration | une source `gaia_common`, profils runtime par appareil |
| IA lourde | PC-Puissance / Ollama CUDA |
| Mini-PC | Nobara cible, perception et délégation de l’inférence |
| Tablette | profil client ; OS choisi après identification du matériel |
| Mobile | passerelle Gaia + Tailscale, jamais Ollama brut |
| Heartbeat | MQTT optionnel et désactivé par défaut |
| Mémoire | RAG local obligatoire ; Qdrant optionnel |
| Multiboot | Windows + Nobara en ISO ; Try Omarchy comme bundle officiel non-ISO |

## Étapes d’implémentation

### P1 — Profils d’appareil

- Ajouter `core/device_profiles.py` avec `auto`, `windows`, `minipc`, `tablet`, `mobile`,
  `omarchy`.
- Étendre `boot_os(..., profile="auto")` sans casser les appels existants.
- Appliquer uniquement des overrides runtime via `gaia_common.update_runtime_config`.
- Ajouter `device_profile`, `tablet_ip`, `mqtt_*` au modèle de configuration.

### P2 — Heartbeat interappareils

- Créer `core/mqtt_heartbeat.py`.
- Désactivé par défaut (`mqtt_enabled=false`).
- Import MQTT paresseux ; panne ou dépendance absente = état dégradé explicite, jamais crash.
- Publier uniquement identité, rôle, état, horodatage et capacités non sensibles.
- Intervalle configurable, arrêt propre et aucun secret dans le payload.

### P3 — Mini-PC Nobara / Steam

- Créer `scripts/steam-setup.sh` idempotent.
- Refuser silencieusement toute distribution autre que Fedora/Nobara sans option explicite.
- Installer les paquets par leurs noms réellement disponibles ; ne pas utiliser `pip`
  pour Heroic Games Launcher.
- Conserver l’inférence principale sur PC-Puissance.

### P4 — Tablette

- Fournir `installer/config/gaia.tablet.json` et un guide d’amorçage.
- PWA par défaut ; PyQt6 seulement si l’OS Linux et le matériel sont compatibles.
- Ne pas créer de commande fictive `eflash` ni d’image `marchy-tablette.img`.

### P5 — USB Ventoy

- Créer un manifeste de structure vérifiable, sans générer de fausses ISO.
- Windows et Nobara restent des ISO officielles contrôlées par SHA-256.
- Try Omarchy reste un bundle Windows avec les artefacts signés de sa release.

### P6 — Validation

- Python : imports et tests ciblés des profils + heartbeat.
- Rust : `cargo check --workspace`, classé `BLOCKED` si Device Guard 4551 intervient.
- Frontend : `npm test`, classé `BLOCKED` si les dépendances ne sont pas installées.
- Scripts : analyse syntaxique et tests statiques sans installer de paquets sur l’hôte.
- Rapport final : `VALIDATION-RESULT.md` avec sorties réelles.

## Critères d’acceptation

- Les six profils existent et l’auto-détection est déterministe.
- `boot_os()` garde sa compatibilité et retourne le profil résolu.
- `NodeRegistry` contient toujours exactement `pc-puissance` et `mini-pc`.
- MQTT ne démarre pas sans activation explicite.
- Aucun secret, chemin utilisateur ni endpoint Internet n’est codé en dur.
- Le script Nobara est idempotent et contrôlé syntaxiquement.
- La tablette reste présente dans l’architecture sans faux OS.
- Le manifeste USB ne mentionne aucune `omarchy.iso`.
