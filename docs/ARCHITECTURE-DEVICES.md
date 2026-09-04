# Architecture des appareils — Gaia-OS

**Statut :** architecture cible corrigée · **Langue :** français · **Politique :** TRUST=0

## Principe structurant

Gaia distingue les **nœuds de calcul physiques** des **surfaces clientes ou isolées**.
Le `NodeRegistry` conserve exactement deux nœuds canoniques :

1. `pc-puissance` — rôle `compute`, adresse RJ45 `10.0.0.1` ;
2. `mini-pc` — rôle `head`, adresse RJ45 `10.0.0.2`.

La tablette, l’iPhone et Omarchy ne sont pas supprimés : ils sont conservés comme
clients ou environnement isolé, mais ne deviennent pas des nœuds fantômes du cluster.

## Arborescence

```text
ÉCOSYSTÈME GAIA
│
├── NŒUD 1 — pc-puissance (Windows 11 Pro)
│   ├── Gaia-OS / Gaia-Supervisor
│   ├── Gaia-Opal PyQt6
│   ├── Copper Console Tauri 2 + Rust
│   ├── Ollama CUDA — RTX 4070 Ti
│   ├── Qwen3.8-27B GGUF et modèles locaux
│   ├── RAG local
│   │   ├── JSON/SQLite — repli obligatoire
│   │   └── Qdrant — optionnel, non exposé
│   ├── Passerelle mobile Gaia
│   └── VM/instance Try Omarchy
│       ├── environnement Linux isolé
│       ├── orchestrateur et outils Linux
│       ├── dossier partagé contrôlé
│       └── accès à Ollama via la passerelle de l’hôte
│
├── NŒUD 2 — mini-pc (Nobara Linux cible)
│   ├── agent Gaia léger
│   ├── caméra / présence / reconnaissance faciale
│   ├── microphone / audio / FFmpeg
│   ├── Steam / Proton / MangoHud — usage local
│   ├── heartbeat MQTT optionnel
│   └── inférence déléguée à pc-puissance
│
├── CLIENT — tablette
│   ├── profil `tablet`
│   ├── PWA Gaia par défaut
│   ├── PyQt6/QML seulement sur tablette Linux compatible
│   ├── caméra / micro / tactile si le matériel les expose
│   └── aucune image `marchy-OS` inventée
│
├── CLIENT — iPhone
│   ├── PWA Gaia
│   ├── Tailscale
│   ├── notifications ntfy
│   └── confirmations TRUST=0
│
└── SUPPORT — USB Ventoy
    ├── ISO officielle Windows 11
    ├── ISO officielle Nobara
    ├── TryOmarchy.exe
    ├── rootfs.ext4.zst + vmlinuz + initramfs
    ├── installateurs Gaia
    └── profils de configuration par appareil
```

## Flux réseau autorisés

```text
iPhone / tablette
        │ HTTPS privé via Tailscale
        ▼
Passerelle mobile Gaia (authentifiée)
        │
        ├── orchestrateur Gaia
        └── actions sensibles → confirmation TRUST=0

mini-pc (10.0.0.2)
        │ RJ45 direct /24, sans passerelle
        ▼
pc-puissance (10.0.0.1)
        ├── inférence Ollama
        ├── événements / heartbeat
        └── retour des décisions

Try Omarchy
        │ loopback / redirection de port explicite
        ▼
Passerelle Gaia de l’hôte
```

## Rôles et statut

| Appareil | Type Gaia | Profil | Rôle | État de déploiement |
|---|---|---|---|---|
| PC-Puissance | nœud canonique | `windows` | compute / orchestration | actif |
| Mini-PC | nœud canonique | `minipc` | head / perception | cible terrain |
| Tablette | client/capteur | `tablet` | tactile / média | cible, matériel à préciser |
| iPhone | client distant | `mobile` | conversation / contrôle | passerelle existante |
| Try Omarchy | environnement isolé | `omarchy` | Linux / expérimentation | cible sur PC-Puissance |
| USB Ventoy | support | aucun | installation / récupération | manifeste à générer |

## Frontières TRUST=0

- Ollama et Qdrant ne sont jamais exposés directement à Internet.
- MQTT est désactivé par défaut, limité au réseau privé et ne transporte aucun secret.
- Les clients passent par la passerelle Gaia authentifiée.
- Try Omarchy utilise son dossier partagé et ses redirections explicites ; il ne reçoit
  pas une confiance implicite sur les fichiers, secrets ou commandes de l’hôte.
- Une action sortante ou destructive exige une confirmation conforme à
  `core/confirm_tokens.py`.

## Try Omarchy — artefacts réels

La release officielle `v0.0.11-preview` ne fournit pas `omarchy.iso`. Elle fournit
`TryOmarchy.exe`, `rootfs.ext4.zst`, `vmlinuz-linux`, `initramfs-linux.img`, un runtime
QEMU portable et `SHA256SUMS`. Ventoy conserve ces artefacts dans un dossier distinct ;
il ne présente pas un faux ISO Omarchy dans son menu.
