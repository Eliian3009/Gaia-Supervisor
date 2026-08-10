# Compagnon vivant — Gaia-Opal en local

> **Note v1.2 (interface minimaliste) :** l'écran d'accueil actuel (`GaiaMinimalShell`) utilise des **7 agents spécialisés** et des **suggestions** fixes à la place de la barre d'ambiances. Les ambiances ci-dessous restent disponibles dans `ui/novice_home.py` (legacy) et via `core/companion_vibes.py`. Voir [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) et [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md).

Gaia-Opal regroupe les usages que l'on trouve dans les assistants IA populaires — **voix, images, mémoire, scénarios, personnages** — mais **sur votre PC**, en français, avec **Trust=0** par défaut.

## Dans l'application (legacy NoviceHome)

En **mode simple** (ancienne interface `NoviceHome`), une rangée d'**ambiances** apparaît sous l'en-tête :

| Ambiance | Équivalent marché (inspiration) | Modules Gaia |
|----------|----------------------------------|--------------|
| ✨ Découverte | — | Cube · Chat |
| 🎙️ Voix & images | Kalon AI | Chat · Voix · Rêves |
| 🖼️ Photos & style | Candy AI · JOI AI | Rêves · 3D · Vision |
| 📷 Images HD | DreamGF | Rêves · Vision · Chat |
| 🎬 Vidéo & mouvement | OurDream AI | Vision · Voix · Rêves |
| 📞 Appels & mémoire | Kindroid | Voix · Chat · Agenda |
| 🔒 Mémoire privée | Nomi AI | Fichiers · Chat · Agenda |
| 🎭 Scénarios & rôles | Nectar AI | Rêves · Chat · Skills |
| 💬 Chat libre | CrushOn · SpicyChat | Chat (Ollama local) |
| ⚡ Session rapide | Chai AI | Chat · Agenda |
| 👥 Personnages | Character.AI | Skills · Rêves · Chat |

Cliquez une ambiance → les **suggestions** sous le chat changent. Aucun service externe n'est appelé.

## Limites honnêtes (v1.2)

| Usage marché | Gaia aujourd'hui |
|--------------|------------------|
| Vidéo IA générative | Caméra live ✓ · vidéo générée ✗ |
| App mobile rapide | Bureau PyQt6 ✓ · app mobile ✗ |
| Mémoire infinie cloud | RAG + agenda locaux ✓ |
| Chat « sans filtre » | Modèle Ollama **de votre choix** — local |
| Envoi mail / Wi-Fi auto | Confirmation obligatoire (Trust=0) |

## Fichiers

| Fichier | Rôle |
|---------|------|
| `core/companion_vibes.py` | Profils, suggestions, mapping modules |
| `core/module_ergonomics.py` | Comparaison ergonomique 21 modules |
| `ui/novice_home.py` | Sélecteur d'ambiances + chips + accès rapide |
| `docs/presentation/presentation-ergonomie.html` | PDF ergonomie (source) |
| `docs/COMPAGNON-VIVANT.md` | Tableau usages marché → Gaia local |

## Régénérer les PDF

```bat
Creer-Presentation-Ergonomie.bat     REM matrice ergonomie 21 modules
Creer-Tuto-Fonctionnement.bat        REM tutoriel illustré complet
scripts\Build-Audience-Presentations.bat   REM famille + entreprise
```

| PDF | Contenu |
|-----|---------|
| `Gaia-Opal-Presentation-Ergonomie.pdf` | Matrice + fiches tier + screenshots |
| `Gaia-Opal-Tuto-Fonctionnement.pdf` | Mode simple, ambiances, 21 modules |
| `Gaia-Opal-Presentation-Famille.pdf` | Slide compagnon vivant + modules famille |
