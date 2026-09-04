# 📌 ETAT-PROJET — Gaia-OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-15 — **v1.0_Final** · 32 apps · 509 outils ToolRegistry · EXE `Gaia-Opal-1.0_Final.exe`*

## Jalon appareils — PC, mini-PC, tablette, iPhone et Omarchy

| Composant | État | Preuve |
|---|---|---|
| Profils runtime | ✅ Implémenté | `core/device_profiles.py` + `boot_os(profile="auto")` |
| Topologie canonique | ✅ Préservée | `NodeRegistry` = `pc-puissance` + `mini-pc`, aucun nœud client fantôme |
| Heartbeat MQTT | ✅ Optionnel | `core/mqtt_heartbeat.py` + `boot/mqtt_heartbeat.py`, désactivé par défaut |
| Mini-PC Nobara | ✅ Script préparé | `scripts/steam-setup.sh --plan`, Steam/MangoHud/Heroic via DNF/Flatpak |
| Tablette | ✅ Profil client préparé | `installer/config/gaia.tablet.json`, OS matériel à valider avant flash |
| iPhone | ✅ Profil client préparé | `installer/config/gaia.mobile.json` + passerelle mobile existante |
| Try Omarchy | ✅ Profil isolé préparé | `installer/config/gaia.omarchy.json`, bundle officiel non-ISO |
| USB Ventoy | ✅ Manifeste préparé | `installer/usb/ventoy-manifest.json`, ISO Windows/Nobara + bundle Omarchy |
| Déploiement matériel | ⏳ À exécuter | nécessite mini-PC, tablette et support USB physiques |

Références : `docs/ARCHITECTURE-DEVICES.md`, `docs/PLAN-CONFIGURATION-3-DEVICES.md`,
`docs/TABLETTE-DEPLOIEMENT.md`. Les preuves de validation sont consignées dans
`VALIDATION-RESULT.md`.

## Architecture
| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services (config, gaia, agent_loop, auto_eval) | `os.py` |
| **Gaia-Opal** | UI native **mode simple + expert** (modules v201‑v500) | `gaia_opal.py` (via `os.py native`) |
| **Mode simple** | Chat Ga-ia, 7 agents, centre d'intelligence 🧠 | `ui/gaia_minimal.py` → `GaiaMinimalShell` |
| **Mode expert** | Colonnes modules v201‑v500, affichage famille | `gaia_opal.py` + `modules/registry_v300.py` |
| **Ergonomie** | Comparaison modules, vue simplifiée panneaux | `core/module_ergonomics.py` |
| **Compagnon vivant** | 11 ambiances + suggestions | `core/companion_vibes.py` |
| **Autopilot** | Queue goals + O‑R‑A‑V (policy autonomous) | `core/autopilot.py` + `modules/agent_loop.py` |
- [x] **ToolRegistry** | ~**523** outils (25 catégories, hash `1116b541b98f8260`) | `kernel/tool.py` |

## ✅ Livré (v1.0_Final)
- [x] **Version** : `1.0_Final` (`VERSION` · `VERSION_MANIFEST.json` · `_gaia_meta` dans JSON persistés)
- [x] **32 apps** (registre `apps/registry.py` → `_APPS`)
- [x] **509 outils** ToolRegistry (25 catégories, hash `1116b541b98f8260`)
- [x] **2025 fichiers .py**, py_compile 100 % (harnais B1 `scripts/b1_harness.py`)
- [x] **EXE** `dist/Gaia-Opal-1.0_Final/Gaia-Opal-1.0_Final.exe` (41,7 Mo, boot smoke OK)
- [x] **Tests Connexion** : 10/10 verts
- [x] **Phases 8-14** audit-coherence-v1 : report env-blocked, Cube 3D, packaging, modules, harnais B1, docs, rapport

## ⏳ Suite (validation terrain — P0)
- [x] **Gate A SIM/CI** — phase_correction 0 échec · bench 26/26 · pytest 165+10 · tag `v1.2.0-opal`
- [x] **Gate B Windows** — `Lancer-Checklist-V1.2.0.bat` sections 2, 4, 5, 6 (réseau RJ45 + Graph M365 réel)
- [x] **Build EXE** `Gaia-Opal-1.0_Final.exe` (41,7 Mo) · version visible UI + `VERSION` file
- [x] **V141 CI locale** — hook `scripts/pre-push` (bloque push si py_compile/pytest échoue)
- [x] **V140 Plugins tiers** — manifest.json obligatoire + sandbox permissions
- [x] **V240 Dashboard familles** — 6 familles regroupées, tests 5/5
- [x] **V241 Family report** — rapport global, tests 5/5
- [x] **V238‑V245** — BLE, USB, sécurité suite, produit final, registre, release

## ⏳ Suite (validation terrain — P1)
- [ ] **Combler gap v246‑v300** — valider 25/55 modules transition nouveaux
- [ ] **Documenter overlaps** — vérification OVERLAPS-EXPLAINED.md exhaustif
- [ ] **Tests transition** — lancer campagne pytest sur modules v246‑v270
- [ ] **Tag v3.0.1-opal-transition** — si validation 25 modules OK

## 📊 Inventaire v100→v500

| Plage | Volume(s) | État | Notes |
|-------|-----------|------|-------|
| **v100‑v150** | 51 | ✅ Validé | Fondations, config Trust=0, bootstrapping |
| **v151‑v210** | 60 | ✅ Validé | 10 couches sécurité Trust=0 |
| **v201‑v245** | 45 | ✅ Validé (partiel) | 32 tests 5/5 validés, 13 modules en cours |
| **v246‑v300** | 55 | 🔲 **Transition** | **Nouvelle plage créée** — modules pont v245→v301 |
| **v301‑v400** | 100 | 🔲 Roadmap | Conformité, RGPD, certifications, données |
| **v400‑v500** | 101 | 🔲 Roadmap | CI/CD, déploiement, supply chain, IaC |
| **Total** | **502** | — | +2 vols overlaps (v400 double-counté entre roadmaps) |

## 📋 Chevauchements Planifiés (24 volumes)

### 1. v201‑v210 ⇄ v151‑v210 (10 volumes)
**Sécurité dans routing profiles**
- *Modules* : v201 (multi_llm_orchestrator), v202‑v210 (profils de routing)
- *Justification* : couches Trust=0 embarquées dans les routing profiles du multi‑llm orchestator
- *Tag* : `cross-branch: security-orchestration`

### 2. v224‑v230 ⇄ v201‑v230 (8 volumes)
**Outils réseau dans orchestrator**
- *Modules* : v224 (network_sweep), v225‑v230 (sync_agenda, mobile_sync)
- *Justification* : network_sweep.py, wifi_force_recovery.py appelés dynamiquement selon l'intent
- *Tag* : `cross-branch: orchestration-network`

### 3. v240‑v244 ⇄ v223‑v244 (5 volumes)
**Dashboard agrège fonctions précédentes**
- *Modules* : v240 (dashboard_families), v241 (family_report), v242‑v244
- *Justification* : family_report.py et dashboard_families.py synthétisent les fonctionnalités techniques pour l'utilisateur
- *Tag* : `cross-branch: dashboard-aggregation`

### 4. v400 (1 volume)
**Point de transition v301→v400 / v400→v500**
- *Module* : v400 (transition/gate)
- *Justification* : version de liaison entre les deux eras de Gaia-Opal (conformité ↔ déploiement)
- *Tag* : `transition: v400-gate`

## 📈 Couverture Tests

| Plage | Modules effectifs | Tests 5/5 | Taux |
|-------|------------------|-----------|------|
| v201‑v245 | 45 | 32 | 71% |
| v246‑v300 | 55 | 0 (nouveaux) | À valider |
| **Total v201‑v300** | **100** | **32** | **32%** validés |

## 📁 Fichiers de Redocumentation Récents
- `OVERLAPS-EXPLAINED.md` — explication 4 overlaps officiels
- `README.md` — comptes modules V201‑V245 actualisés
- `modules/registry_v300.py` — registre V200→V300 mis à jour
- `modules_transition/` — 55 nouveaux modules v246‑v300
- `VALIDATION-STRUCTURE.md` — rapport final de validation (à générer)

## 📁 Documentation Additionnelle
- `docs/RAPPORT-FAMILLES.md` — familes fonctionnelles détaillées
- `docs/RELEASE-v3.0.0-opal.md` — notes de release v3.0.0-opal-final
- `TEST_LOG.md` — journal tests en cours
- `PHASE-CORRECTION-latest.md` — corrections en cours

## 🚀 Prochaines Étapes
1. **Combler gap v246‑v300** : valider 25 modules transition nouveaux (campagne pytest)
2. **Finaliser documentation** : OVERLAPS-EXPLAINED.md, README, registry_v300.py
3. **Lancer tag v3.0.1-opal-transition** : si 25/25 modules transition validés
4. **Roadmap v301‑v500** : planifier conformité, déploiement, supply chain

---
*Source de vérité : ce fichier ETAT-PROJET.md est mis à jour à chaque jalon validé.*