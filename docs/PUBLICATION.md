# Guide de publication publique

> **⏸ EN ATTENTE** — Ne pas rendre le dépôt public ni publier de release tant que :
> - validation Windows terrain (EXE, Ollama, RTX 4070) terminée ;
> - README et captures alignés sur l'UI réelle *(fait le 2026-08-14)* ;
> - feu vert explicite du mainteneur.

Ce document décrit la structure du dépôt **Gaia-Supervisor** pour une future diffusion open source sur GitHub.

## Fichiers essentiels (racine)

| Fichier | Rôle |
|---------|------|
| [README.md](../README.md) | Présentation principale (français) |
| [README.en.md](../README.en.md) | Résumé anglais + quick start |
| [LICENSE](../LICENSE) | Licence MIT du projet |
| [THIRD_PARTY_LICENSES.md](../THIRD_PARTY_LICENSES.md) | Attributions (Projet-JARVIS, etc.) |
| [SECURITY.md](../SECURITY.md) | Politique de sécurité et signalement |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Guide contributeur |
| [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) | Code de conduite |
| [CHANGELOG.md](../CHANGELOG.md) | Historique des versions |
| [VERSION](../VERSION) | Version canonique (`1.0_Final`) |
| [VERSION_MANIFEST.json](../VERSION_MANIFEST.json) | Manifeste build + métadonnées artefacts |
| [requirements.txt](../requirements.txt) | Dépendances Python |
| [pyproject.toml](../pyproject.toml) | Métadonnées paquet (pip / outils) |

## Configuration utilisateur (non versionnée)

| Fichier | Action |
|---------|--------|
| `config/gaia.json` | Copier depuis `config/gaia.json.example` |
| `gaia.json` (racine) | Optionnel — voir `gaia.json.example` |
| `.env` | Copier depuis `.env.gaia-real.example` si besoin |

Ces fichiers sont **gitignorés** ; ne jamais y committer de clés API.

## Arborescence documentée

```
docs/
├── README.md              # Index documentation
├── GETTING-STARTED.md     # Installation
├── ARCHITECTURE.md        # Architecture technique
├── tuto/                  # Tutoriels + captures
├── presentation/exports/  # PDF publics
├── formation/             # Parcours développeur
└── PUBLICATION.md         # Ce fichier
```

Les fichiers JSON persistés (ex. `memory.json`, `config/gaia.json`) incluent un bloc `_gaia_meta` avec `gaia_version` — voir `core/version_meta.py`.

## Releases GitHub

1. Tag : `v1.0_Final`
2. CI : `.github/workflows/build.yml` (build Windows EXE)
3. Artefacts : publier via **GitHub Releases** (pas dans le dépôt git)

## Checklist avant annonce publique

- [ ] Aucun chemin personnel (`C:\Users\...`) dans les fichiers suivis
- [ ] Aucune clé API réelle dans l'historique git
- [ ] `LICENSE` et `SECURITY.md` présents
- [ ] README avec lien clone + installation
- [ ] Version alignée : `VERSION`, README, `installer/`, `CHANGELOG.md`
- [ ] Modèles Ollama documentés (`ollama pull qwen3:14b`)

## Liens

- Dépôt : https://github.com/Eliian3009/Gaia-Supervisor
- Branche principale : https://github.com/Eliian3009/Gaia-Supervisor/tree/main
- Releases : https://github.com/Eliian3009/Gaia-Supervisor/releases
