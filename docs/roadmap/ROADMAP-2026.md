# 🗺️ ROADMAP GAIA-OPAL — Plan de Match Complet

**Dépôt :** `C:\Users\sangoku\Gaia-Supervisor`  
**Branche principale :** `main` (`ddf732d`)  
**Date :** septembre 2026  
**Modèle actif :** meituan/longcat-2.0:free via nous  

---

## 📊 État des lieux

| Composant | Fichiers | Statut | Progression |
|-----------|----------|--------|-------------|
| **Python Core** | 671 `.py` | ✅ Fonctionnel | 100% |
| **Rust Core** | 25 `.rs` | ✅ Compilé + En ligne | 40% |
| **UI PyQt6** | 32 panneaux | ✅ Cohérent | 100% |
| **EXE** | 96.2 Mo | ✅ Testé | 100% |
| **Tests** | 148 tests | ✅ 122 passed | 82% |
| **Docs** | 15+ fichiers | ✅ Complet | 100% |
| **Sécurité** | TRUST=0 | ✅ Appliqué | 100% |

---

## 🕰️ PASSÉ — Accomplis (100%)

| Phase | Livrable | Commit | Date |
|-------|----------|--------|------|
| **P0** Stabilisation | Nettoyage, restauration, SKELETTE.md | `d6dbc2a` | Août 2026 |
| **P1** Fondations | 10 packages, 889 fichiers, imports OK | `d6dbc2a` | Août 2026 |
| **P2** UI PyQt6 | 2 modes, 5 skins, 32 panneaux | `d6dbc2a` | Août 2026 |
| **P3** Infra distribuée | NodeRegistry 2 nœuds, NATS, TRUST=0 | `6dac2dc` | Août 2026 |
| **P4** Build EXE | PyInstaller 6.21, 96.2 Mo, boot OK | `b5c1fc8` | Août 2026 |
| **P5** Docs & Sécu | SECURITY.md, IMPORT-MAP, dashboards | `a5cf576` | Août 2026 |
| **P6** Architecture V3 | 4 devices, IP fixes, RJ45/WiFi | `6dac2dc` | Août 2026 |
| **P7** Déploiement | Préconfigs pc/mini-pc/tablette/iphone | `52e90dd` | Août 2026 |
| **P8** Tests | 34 tests + optimisation + réseau | `c70c5cb` | Août 2026 |
| **P9** Rust Phase 1 | Squelette Axum + Mesh + Vector | `d709a66` | Sept 2026 |
| **P10** Rust Phase 2 | **Compilation réussie + Serveur en ligne** | `ddf732d` | Sept 2026 |

---

## 📍 PRÉSENT — En cours

### 🔴 J1 : Tests unitaires Rust (PRIORITÉ 0)

| Tâche | Détail | Critère |
|-------|--------|---------|
| `cargo test` | Tests unitaires pour chaque module | ✅ Tous passent |
| `mesh::discovery` | Test scan 4 devices | ✅ 4 devices détectés |
| `security::auth` | Test JWT generate/verify | ✅ Token valide |
| `persistence::foundation_db` | Test set/get | ✅ Round-trip OK |
| `vector::cache` | Test LRU put/get/eviction | ✅ 100% hit rate |
| `network::ping` | Test ping localhost | ✅ <1ms |

### 🟡 J2 : Intégration Python ↔ Rust

| Tâche | Détail | Critère |
|-------|--------|---------|
| REST Bridge | Python appelle Rust via `http://localhost:8080` | ✅ `/health` OK |
| Mesh Discovery | Python lit `/mesh/devices` | ✅ 4 devices |
| Vector Search | Python poste vers `/vector/search` | ✅ Résultats JWT |
| Auth | Python génère token via `/security/token` | ✅ Token valide |

### 🟡 J3 : Déploiement WSL → Mini-PC

| Tâche | Détail | Critère |
|-------|--------|---------|
| Cross-compile | `cargo build --target x86_64-unknown-linux-gnu` | ✅ Binaire Linux |
| Copie binaire | `scp` vers mini-pc (10.0.0.2) | ✅ Exécutable |
| Service systemd | Auto-start du Rust Core | ✅ `systemctl status gaia-rust` |
| Test accès | `curl http://10.0.0.2:8080/health` | ✅ `{"status":"ok"}` |

---

## 🚀 FUTUR — Roadmap détaillée

### Phase A — Consolidation (Semaine 1-2)

| Jalon | Tâches | Livrable | Priorité |
|-------|--------|----------|----------|
| **A1** | Tests unitaires Rust (`cargo test`) | 30+ tests passent | 🔴 P0 |
| **A2** | Intégration Python↔Rust (REST) | Bridge fonctionnel | 🔴 P0 |
| **A3** | Documentation Rust (`cargo doc`) | Docs HTML générées | 🟡 P1 |
| **A4** | Nettoyage branches (`feat/gaia-bus` behind 40) | Branche synchronisée | 🟡 P1 |
| **A5** | Audit sécurité Rust (clippy + audit) | 0 vulnérabilité | 🟡 P1 |

### Phase B — Déploiement (Semaine 3-4)

| Jalon | Tâches | Livrable | Priorité |
|-------|--------|----------|----------|
| **B1** | Cross-compile Rust pour Omarchy | Binaire Linux x86_64 | 🔴 P0 |
| **B2** | Déploiement sur mini-PC (10.0.0.2) | Rust Core en ligne | 🔴 P0 |
| **B3** | Service systemd auto-start | `gaia-rust.service` | 🟡 P1 |
| **B4** | Test accès LAN (10.0.0.1 → 10.0.0.2) | Ping + Health OK | 🟡 P1 |
| **B5** | Firewall rules (ufw/iptables) | Port 8080 ouvert | 🟢 P2 |

### Phase C — Enrichissement (Mois 2)

| Jalon | Tâches | Livrable | Priorité |
|-------|--------|----------|----------|
| **C1** | WebSocket temps réel | Chat bidirectionnel | 🟡 P1 |
| **C2** | gRPC Python↔Rust | Communication haute perf | 🟡 P1 |
| **C3** | Métriques Prometheus | Dashboard monitoring | 🟢 P2 |
| **C4** | Logs structurés (tracing) | Fichier de log rotatif | 🟢 P2 |
| **C5** | Health checks avancés | `/health/detailed` | 🟢 P2 |

### Phase D — Scalabilité (Mois 3)

| Jalon | Tâches | Livrable | Priorité |
|-------|--------|----------|----------|
| **D1** | Authentification mutuelle (mTLS) | Certificats auto-signés | 🟡 P1 |
| **D2** | Chiffrement de bout en bout | AES-256-GCM | 🟡 P1 |
| **D3** | Load balancing (2 instances Rust) | Reverse proxy nginx | 🟢 P2 |
| **D4** | Backup automatique Foundation DB | Cron quotidien | 🟢 P2 |
| **D5** | Monitoring uptime | Alertes Telegram | 🟢 P2 |

### Phase E — Production (Mois 4-6)

| Jalon | Tâches | Livrable | Priorité |
|-------|--------|----------|----------|
| **E1** | Application tablette (Omarchy) | Interface tactile | 🟡 P1 |
| **E2** | Application iPhone (iOS 26) | App Swift/Flutter | 🟡 P1 |
| **E3** | Mode hors-ligne complet | 0 dépendance internet | 🔴 P0 |
| **E4** | Mise à jour OTA | Auto-update | 🟢 P2 |
| **E5** | Documentation utilisateur final | Guide d'installation | 🟢 P2 |

---

## 📅 Calendrier visuel

```
SEPT 2026          OCT 2026          NOV 2026          DÉC 2026          JAN 2027          FÉV 2027
   │                  │                  │                  │                  │                  │
   ├──── Phase A ────┤                  │                  │                  │                  │
   │   Tests Rust     │                  │                  │                  │                  │
   │   Intégration    │                  │                  │                  │                  │
   │                  ├──── Phase B ────┤                  │                  │                  │
   │                  │   Déploiement   │                  │                  │                  │
   │                  │   Mini-PC       │                  │                  │                  │
   │                  │                  ├──── Phase C ────┤                  │                  │
   │                  │                  │   Enrichissement│                  │                  │
   │                  │                  │   WebSocket     │                  │                  │
   │                  │                  │   gRPC          │                  │                  │
   │                  │                  │                  ├──── Phase D ────┤                  │
   │                  │                  │                  │   Scalabilité   │                  │
   │                  │                  │                  │   mTLS           │                  │
   │                  │                  │                  │   Prometheus     │                  │
   │                  │                  │                  │                  ├──── Phase E ────┤
   │                  │                  │                  │                  │   Production    │
   │                  │                  │                  │                  │   Tablette      │
   │                  │                  │                  │                  │   iPhone        │
   │                  │                  │                  │                  │                  │
   ▼                  ▼                  ▼                  ▼                  ▼                  ▼
```

---

## 🎯 Critères de réussite par phase

| Phase | Critère KPI | Cible |
|-------|-------------|-------|
| **A** | Tests Rust passent | 100% |
| **A** | Bridge Python↔Rust | <10ms latence |
| **B** | Rust Core sur mini-PC | Uptime 99% |
| **B** | Accès LAN | <5ms ping |
| **C** | WebSocket | 1000 msg/s |
| **C** | Métriques | 100% visibles |
| **D** | mTLS | 0 faille |
| **D** | Backup | 0 perte de données |
| **E** | Offline | 0 dépendance |
| **E** | Installations | 4 devices actifs |

---

## ⚠️ Risques et mitigations

| Risque | Probabilité | Impact | Mitigation |
|--------|-------------|--------|------------|
| Smart App Control bloque Rust | Haute | Critique | WSL Ubuntu (contournement actif) |
| Mini-PC Omarchy instable | Moyenne | Élevé | Backup Python natif |
| Branche `feat/gaia-bus` divergente | Haute | Moyenne | Rebase immédiat (40 commits) |
| Tests GUI PyQt6 sans display | Moyenne | Faible | Xvfb ou skip |
| Dépendances Rust obsolètes | Faible | Moyenne | `cargo audit` mensuel |
| Sécurité réseau (mTLS) | Moyenne | Critique | Audit externe |

---

## 📋 Prochaines actions immédiates

| # | Action | Durée estimée | Commande |
|---|--------|---------------|----------|
| 1 | Lancer `cargo test` | 5 min | `wsl -d Ubuntu -- bash -c "cd /mnt/c/.../rust_core && source ~/.cargo/env && cargo test"` |
| 2 | Créer tests unitaires Rust | 30 min | Éditer `src/mesh/discovery.rs`, `src/security/auth.rs` |
| 3 | Tester bridge Python→Rust | 10 min | `curl http://localhost:8080/health` |
| 4 | Documenter API Rust | 20 min | `cargo doc --no-deps` |
| 5 | Commit + push | 5 min | `git add -A && git commit && git push` |

---

## 🏁 Objectif final (Février 2027)

| Device | OS | Rôle | Interface |
|--------|-----|------|-----------|
| **PC-Puissance** | Windows 11 | Compute + Interface | PyQt6 + Rust Core |
| **Mini-PC** | Omarchy | IA Centrale (Gaia-OS + Qdrant + RAG) | Rust Core + API REST |
| **Tablette** | Omarchy | Calendrier/Météo/Nouvelles | Web App (Tauri) |
| **iPhone** | iOS 26 | Accès distant IA | App Swift/Flutter |

---

*Roadmap générée le 07 septembre 2026 — Gaia-Opal v1.0_Final*  
*Prochaine mise à jour : après Phase A (tests Rust)*
