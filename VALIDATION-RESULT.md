# Validation — architecture Gaia multi-appareils

**Exécuté le :** 2026-09-04 15:28:53 -0400  
**Branche :** `main`  
**Périmètre :** profils appareils, boot, MQTT, Nobara, tablette, USB Ventoy et Try Omarchy.

## Résumé

| Contrôle | Résultat | Preuve observée |
|---|---|---|
| Tests ciblés du jalon | ✅ PASS | `13 passed in 0.25s` |
| Chaîne Python élargie | ✅ PASS | `20 passed` avec 16 avertissements de dépréciation préexistants |
| Compilation Python | ✅ PASS | `py_compile` des modules et tests du jalon, code 0 |
| Invariant de topologie | ✅ PASS | exactement `pc-puissance` et `mini-pc` |
| Actifs de déploiement | ✅ PASS | 9 fichiers requis présents, 8 artefacts USB |
| Script Nobara | ✅ PASS | analyse Bash + `--plan`, code 0 |
| Frontend React/Tauri | ✅ PASS | 16 fichiers, `78 passed (78)` après `npm ci` |
| Rust sans crate desktop | ✅ PASS | `cargo check --workspace --exclude gaia-desktop`, code 0 |
| Workspace Rust complet | 🚫 BLOCKED | Device Guard bloque le build-script Tauri, erreur OS 4551 |
| Déploiement matériel | ⏳ TERRAIN | mini-PC, tablette et support USB physiques requis |

## Tests Python ciblés

Commande :

```text
env -u PYTHONPATH D:/Gaia/.venv/Scripts/python.exe -m pytest \
  tests/test_device_profiles.py \
  tests/test_mqtt_heartbeat.py \
  tests/test_mqtt_boot_service.py \
  tests/test_device_deployment_assets.py -q
```

Sortie :

```text
13 passed in 0.25s
```

Contrats couverts :

- résolution déterministe des profils `windows`, `minipc`, `tablet`, `mobile`, `omarchy` ;
- compatibilité de `boot_os(profile="auto")` ;
- clients et Omarchy exclus du `NodeRegistry` canonique ;
- heartbeat MQTT désactivé par défaut ;
- payload MQTT limité aux informations non sensibles ;
- cycle périodique démarrable et arrêtable ;
- wrapper `KernelService` du heartbeat ;
- profil tablette client uniquement ;
- profils installables séparant nœuds, clients et environnement isolé ;
- manifeste Ventoy sans faux `omarchy.iso` ;
- mode `--plan` du script Nobara sans modification du système.

## Chaîne Python élargie

Commande :

```text
env -u PYTHONPATH D:/Gaia/.venv/Scripts/python.exe -m pytest \
  tests/test_device_profiles.py tests/test_mqtt_heartbeat.py \
  tests/test_mqtt_boot_service.py tests/test_device_deployment_assets.py \
  tests/test_boot_chain.py tests/test_opal_plan.py -q
```

Sortie :

```text
20 passed, 16 warnings in 39.11s
```

Les 16 avertissements viennent de `logger.warn` dans le journal de boot historique ;
ils ne représentent pas un échec du jalon.

## Preuve ad hoc

Sortie observée :

```text
ADHOC_OK profiles= ['minipc', 'mobile', 'omarchy', 'tablet', 'windows']
nodes= ['mini-pc', 'pc-puissance'] artifacts= 8
```

Cette preuve confirme que les profils supplémentaires ne réintroduisent aucun
`vm-gaia` ni autre nœud fantôme.

## Script Nobara / Steam

L’analyse syntaxique avec Git Bash et le mode `--plan` ont retourné le code 0 :

```text
sudo dnf install -y steam mangohud vulkan-tools gamemode python3 python3-pip git ffmpeg
flatpak install -y flathub com.heroicgameslauncher.hgl
systemctl --user enable --now pipewire.service
```

Le script n’installe pas Heroic par `pip` et n’exécute aucune installation en mode plan.

## Frontend

Après installation reproductible des dépendances avec `npm ci` :

```text
Test Files  16 passed (16)
Tests       78 passed (78)
Duration    2.71s
```

Le nombre réel actuel est **78**, pas les 91 tests précédemment annoncés sans preuve.

## Rust

### Crates de domaine

```text
cargo check --workspace --exclude gaia-desktop
Finished dev profile ... in 38.71s
```

Résultat : ✅ code 0.

### Workspace complet avec Tauri

```text
cargo check --workspace
error: failed to run custom build command for `tauri v2.11.5`
Une stratégie de contrôle d’application a bloqué ce fichier. (os error 4551)
```

Classification : 🚫 **BLOCKED par l’environnement Windows**, et non échec logique
des crates Gaia. La validation desktop complète devra être rejouée sur un hôte où
le build-script Tauri est autorisé ou avec une politique/signature approuvée.

## Try Omarchy

La release officielle validée est `omacom/try-omarchy-windows` version
`v0.0.11-preview`. Le manifeste contient les vrais artefacts :

- `TryOmarchy.exe` ;
- `rootfs.ext4.zst` ;
- `vmlinuz-linux` ;
- `initramfs-linux.img` ;
- `SHA256SUMS` ;
- runtime QEMU portable facultatif.

Aucun `omarchy.iso` n’est inventé.

## Ce qui reste à valider sur le terrain

1. démarrage du mini-PC sous Nobara puis exécution réelle de `scripts/steam-setup.sh` ;
2. activation MQTT avec un broker privé authentifié et règles pare-feu minimales ;
3. identification matérielle de la tablette avant toute image ou procédure de flash ;
4. création physique de la clé Ventoy et vérification SHA-256 des ISO choisies ;
5. installation/lancement de Try Omarchy sur PC-Puissance ;
6. accès iPhone via Tailscale et passerelle Gaia authentifiée.

## Revue indépendante et corrections P1

Une revue indépendante en lecture seule du commit `c6283af` a relevé 0 P0, 3 P1
et 3 améliorations P2. Les trois P1 ont été reproduits puis corrigés par TDD.

| Réserve | Cause confirmée | Correction | Preuve fraîche |
|---|---|---|---|
| P1-TOPO-01 | les profils clients pouvaient renommer les entrées du `NodeRegistry` | topologie construite uniquement depuis `node_pc_ip`/`node_minipc_ip`, noms et rôles canoniques immuables | profils `windows/minipc/tablet/mobile/omarchy` → exactement `pc-puissance` + `mini-pc` |
| P1-MQTT-01 | `bool("false")` activait MQTT, port invalide levait hors garde, hôte/sujet non validés | booléen strict, port et intervalle bornés, hôte privé/loopback seulement, sujets sans joker/contrôle, démarrage fail-closed | tests négatifs chaîne false, ports, hôtes publics/URL/contrôles, sujets `+/#` |
| P1-NET-01 | aucune règle bornait Ollama au RJ45 | script `scripts/security/configure_ollama_rj45.ps1` : bind `10.0.0.1`, source `10.0.0.2`, interface Wired, profil Private, anciennes règles Allow larges désactivées | exécution `-Plan` code 0, aucune modification système pendant le test |

Résultats après correction :

```text
16 passed in 0.43s            # profils + MQTT + déploiement
24 passed, 9 warnings         # chaîne élargie avec boot et plan existant
POWERSHELL PLAN:
  OLLAMA_HOST=10.0.0.1:11434
  LocalAddress=10.0.0.1
  RemoteAddress=10.0.0.2
  InterfaceType=Wired
  Profile=Private
  PLAN_ONLY: aucun changement applique
```

Les P2 restent des améliorations non bloquantes : verrou de concurrence MQTT,
vérificateur automatique des artefacts USB et manifeste de versions Nobara/Steam.

## Verdict

Le jalon logiciel est **implémenté, revu et vérifié après correction des trois P1**.
Le projet ne prétend pas que les installations matérielles sont terminées : elles
restent explicitement en validation terrain. Le script pare-feu a été validé en mode
`-Plan` ; son application réelle requiert une session administrateur sur PC-Puissance.
Le seul blocage de compilation connu reste Device Guard sur le build-script Tauri.
