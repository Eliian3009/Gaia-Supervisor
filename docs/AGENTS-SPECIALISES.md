# Agents spécialisés Ga-ia

**Version :** v1.2.0-opal · Code : `core/specialist_agents.py`

En **mode simple**, sept agents sont accessibles via des **chips** (icônes) dans l'en-tête. Ils orientent le comportement de Ga-ia et le routage vers les bons modules.

---

## Vue d'ensemble

| # | ID | Icône | Nom | Domaine | Apps liées |
|---|-----|-------|-----|---------|------------|
| 0 | `auto` | ✨ | Ga-ia | Routage automatique | Toutes (détection auto) |
| 1 | `knowledge` | 🧠 | Savoir | Mémoire, RAG, documents | Fichiers, Savoir |
| 2 | `creative` | 🎨 | Création | Chat, images, 3D, voix, rêves | Chat, Images, 3D, Voix, Rêves |
| 3 | `life` | 📅 | Quotidien | Agenda, mail, domotique | Agenda, Courriel, Maison |
| 4 | `vision` | 👁 | Vision | Caméras, présence, monde | Vision, Sense, World |
| 5 | `system` | ⚙ | Système | Réseau, santé, cluster | Réseau, Santé |
| 6 | `ops` | 🚀 | Ops | Autopilot, deploy, dev | Autopilot, Deploy, GitHub, Fleet, Code Graph, Terminal, Skills, Unreal |

Matrice complète et alignement sidebar : [`EQUIPE-AGENTS.md`](EQUIPE-AGENTS.md)

---

## Mode auto (✨ Ga-ia)

**Recommandé pour les débutants.**

Ga-ia analyse chaque message et sélectionne l'agent le plus pertinent via des **mots-clés**. Une bulle grise « → Agent … » peut apparaître avant la réponse.

Exemple : « Scanne le wifi » → routage **Système** sans clic manuel.

---

## Agent Savoir (🧠)

**Rôle :** centraliser ce que Gaia doit **retenir** et **retrouver**.

### Mots-clés détectés

`souviens`, `mémorise`, `retiens`, `savoir`, `document`, `indexe`, `cherche dans`, `apprends`, `vault`, `corpus`

### Phrases types

```
Ajoute au savoir que la procédure backup est dans le dossier Archives
Retiens que le code Wi-Fi invité est sur le frigo
Cherche dans le savoir : mot de passe VPN
Indexe le savoir
État du savoir
```

### Panneau associé

- Mode simple : **🧠 Centre d'intelligence** (latéral)
- Mode expert : module **Savoir**

Voir [`KNOWLEDGE.md`](KNOWLEDGE.md)

---

## Agent Création (🎨)

**Rôle :** conversation, génération visuelle, voix et créative.

### Mots-clés

`image`, `dessine`, `génère`, `illustr`, `3d`, `stl`, `rêve`, `photo`, `rendu`, `voix`, `parle`, `chat`, `tts`

### Phrases types

```
Génère une image d'une forêt brumeuse au lever du soleil
Fais un rêve sur les océans
Illustre le dernier rêve
Objet 3D : une tasse en céramique
```

### Modules ouverts

| Demande | Module expert |
|---------|---------------|
| Conversation | **Chat** |
| Synthèse vocale | **Voix** |
| Image haute qualité | **Images** (`imagegen`) |
| Rêve texte + illustration | **Rêves** |
| Fichier STL | **3D** |

---

## Agent Quotidien (📅)

**Rôle :** organisation personnelle et maison connectée.

### Mots-clés

`agenda`, `rappel`, `mail`, `email`, `courriel`, `domotique`, `maison`, `lumière`, `thermostat`

### Phrases types

```
Mon agenda
Ajoute rendez-vous dentiste mardi 10h
Rédige un mail à Jean pour le projet
Liste la domotique
Allume le salon
```

### Modules

**Agenda**, **Courriel** (Trust=0), **Maison**

---

## Agent Vision (👁)

**Rôle :** perception — caméras, reconnaissance faciale, présence, briefs monde.

### Mots-clés

`caméra`, `visage`, `reconnais`, `présence`, `vision`, `regarde`, `monde`, `brief`, `géopolit`

### Phrases types

```
Liste les caméras
Montre ma caméra
Reconnais mon visage
Y a-t-il quelqu'un dans le salon ?
Brief géopolitique du jour
```

### Modules

**Vision** (caméras), **Sense** (présence RuView SIM), **World** (briefs WorldMonitor SIM)

La barre **média** en bas du mode simple donne un aperçu caméra/micro rapide.

---

## Agent Système (⚙)

**Rôle :** infrastructure locale — réseau, diagnostic, cluster.

### Mots-clés

`wifi`, `réseau`, `bluetooth`, `cluster`, `diagnostic`, `santé`, `health`, `ollama`

### Phrases types

```
Scanne le wifi
Statut bluetooth
Diagnostic système
État du cluster
status
```

### Modules

**Réseau**, **Santé**, outils `wifi_scan`, `diagnose`, `health_snapshot`

---

## Agent Ops (🚀)

**Rôle :** automatisation avancée et outils développeur.

### Mots-clés

`autopilot`, `deploy`, `github`, `repo`, `code`, `fleet`, `orca`, `objectif`, `goal`

### Phrases types

```
autopilot on
goal Vérifier l'état du cluster et résumer
Cherche repo github fastapi
Statut deploy
Lance une flotte
```

### Modules

**Autopilot**, **Deploy**, **Fleet**, **GitHub**, **Code Graph**, **Terminal**, **Skills**, **Unreal**

> **Attention :** ces modules sont réservés aux utilisateurs avancés. Gardez **Auto OFF** tant que vous n'êtes pas à l'aise avec Trust=0 et Autopilot.

---

## Forcer un agent

1. Cliquez sur l'icône de l'agent **avant** d'envoyer votre message
2. La barre affiche « Agent : Savoir » (par exemple)
3. Ga-ia utilise le **persona** de cet agent dans ses réponses Ollama

En mode **auto**, le chip ✨ reste sélectionné ; la détection est automatique à chaque message.

---

## Intégration technique

- Détection : `detect_agent(text, forced_id)` dans `core/specialist_agents.py`
- Couverture apps : `APP_AGENT_MAP`, `agent_for_app()`, `uncovered_app_ids()`
- Injection LLM : `system_prefix(agent)` dans `gaia_chat.py`
- Routage module : `_APP_HINTS` + `last_app_id` après exécution d'intention
- UI : combo dans `ui/gaia_minimal.py` → `GaiaAgent.set_specialist()`

---

## Voir aussi

- [EQUIPE-AGENTS.md](EQUIPE-AGENTS.md) — matrice équipe × apps × sidebar
- [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) — tutoriel complet
- [APPS.md](APPS.md) — les 34 modules
- [KNOWLEDGE.md](KNOWLEDGE.md) — centre d'intelligence
