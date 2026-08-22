# PR #50 — Ga-ia-OS : Réseau & Connexion Trust=0, Diagnostics, Studios Créatifs, Orchestration

## Résumé

Cette PR livre la continuité complète de Gaia-OS sur la branche `cursor/tauri-rust-chat-f932` :
finalisation de l'État machine (Réseau/Connexion Windows+Linux), diagnostics lecture seule,
studios créatifs branchés sur services locaux réels, orchestration sécurisée et intégrations.
**Aucune capacité simulée : chaque écran affiche des données réelles ou `NON DISPONIBLE` avec son motif.**

## Contenu livré (17 commits)

### État machine
- **Adaptateur Windows réel (netsh)** : Wi-Fi connect/disconnect conditionné à la sonde WLAN
  AutoConfig ; Ethernet enable/disable conditionné à la sonde d'élévation (`net session`) ;
  Bluetooth véridiquement NON DISPONIBLE (pas de CLI d'appairage fiable) avec motif affiché.
  (`914095f`)
- **Diagnostic profond lecture seule** : routes IPv4, DNS, disques, posture permissions,
  noms de services — collecteurs Windows (`route print`, `ipconfig /all`) et Linux
  (`ip route`, resolv.conf, systemctl list). Vue dédiée dans le cockpit Réseau. (`076fbe6`)

### Déchiffrement autorisé (clé-coffre uniquement)
- Pipeline aperçu (fichier·algo·destination) → jeton Trust=0 usage unique lié → exécution
  via age/openssl (clé par stdin, jamais argv). Clé cherchée sous préfixe `gaia-decrypt:`
  du coffre OS. Refus : clé absente, format inconnu, destination existante, clé retirée
  entre draft et confirm. **Zéro cracking/contournement.** (`5e3eefc`)

### Studios créatifs
- **Images ComfyUI** : sonde `/system_stats`, workflow txt2img API-format avec checkpoint
  auto-découvert, `prompt_id` retourné. NON DISPONIBLE si service éteint. (`33685c3`)
- **Rêves** : variations oniriques déterministes hors-ligne (motifs nature/cuivre).
  **Voix** : sonde Piper (:5000) / whisper.cpp (:8080) véridique. (`19823c7`)

### Orchestration & intégrations
- **Terminal sécurisé** : allowlist figée de commandes lecture seule, spawn direct sans
  shell (injection impossible), refus avant exécution. (`0d71831`)
- **Skills registry** : scan SKILL.md (frontmatter name/description/category). (`7c72303`)
- **GitHub/Mail** : état git local (branche/ahead/behind) + détection config himalaya
  (hôtes seulement, secrets jamais lus). Route INTÉGRATIONS. (`60b8412`, `fd0e330`)
- **Deploy/Fleet** : inventaire artefacts + cibles déclarées ; déploiement effectif
  signalé NON DISPONIBLE (incrément Trust=0 futur). (`d560f85`)
- **Sensors** Vision/Sense/World : caméras PnP//dev/video, entrées, batterie, DNS monde —
  aucune capture, aucune donnée envoyée. (`887b3c9`)
- **Autopilot propose-only** : plan typé LocalSearch/TelemetryRead/NeedsConfirmation ;
  n'exécute rien, les étapes externes exigent un jeton séparé. (`54902b6`)
- **Code Graph** : scan symboles Rust fn/struct/enum/trait + TS function/interface. (`0562b48`)
- **3D/Unreal pont fichiers** : .uproject + exports mesh locaux ; pont éditeur assumé absent. (`588da6c`)
- **Plugins registry** : manifests read-only, exécution Python = non implémenté affiché. (`f15c06f`)
- Route OPS unifiée (5 vues) + INTÉGRATIONS + IMAGES + SKILLS dans le Hub. (`3f26e3f`)

## Validation

| Suite | Résultat | Où |
|---|---|---|
| Vitest frontend | **16 fichiers, 78/78 PASS** | local ✅ |
| TypeScript strict | 0 erreur | local ✅ |
| Rust (~50 tests hostiles nouveaux) | code livré | ⏳ cloud (Smart App Control bloque les builds locaux — voir TEST_LOG) |

Commandes de validation :
```
cargo test --manifest-path rust/Cargo.toml
cd desktop && npm test && npm run build
npx tauri build --no-bundle
```

## Garanties transversales
Trust=0 (jetons liés cible+action) · secrets au coffre système uniquement · audit en
métadonnées · UI française Copper Console · un seul exécutable (`gaia-desktop-bin`).

## Documentation
- `docs/blueprints/gaia-reality/reseau-connexion.html`
- `docs/blueprints/gaia-reality/ensemble.html`
- `TEST_LOG.md` : une entrée factuelle par run réel
