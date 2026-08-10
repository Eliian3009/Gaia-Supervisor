# Centre d'intelligence — Savoir Gaia

**Version :** v1.2.0-opal · Code : `core/knowledge.py` · UI : `ui/gaia_minimal.py` (panneau 🧠) + `apps/knowledge/panel.py` (expert)

Le **centre d'intelligence** unifie toute la mémoire locale de Gaia : faits mémorisés, documents indexés (RAG), vault et fichiers importés. **100 % offline**, **Trust=0** pour les écritures.

---

## À quoi ça sert ?

| Besoin | Solution Gaia |
|--------|---------------|
| Retenir un fait (« le PIN est… ») | Ajout au savoir → mémoire + fichier ingest |
| Poser une question sur vos notes | Recherche unifiée |
| Interroger vos PDF / Markdown indexés | RAG (`rag_docs`) + vault |
| Donner du contexte à Ga-ia dans le chat | Injection automatique `context_for_llm()` |

---

## Surfaces utilisateur

### Mode simple — panneau 🧠

Cliquez **🧠** dans l'en-tête. Panneau latéral :

| Zone | Action |
|------|--------|
| **Statistiques** | Docs indexés, faits, chunks vault, fichiers ingest |
| **Ajouter au savoir** | Texte libre + titre optionnel → bouton **Ajouter** |
| **Indexer tout** | Réindexe corpus + synchronise ingest |
| **Rechercher** | Question en langage naturel |
| **Faits récents** | Derniers faits mémorisés |

### Mode expert — module Savoir

Sidebar → **Quotidien** → **Savoir** (`apps/knowledge/panel.py`)

Mêmes actions avec sections repliables et zone **Résultat** structurée (`present_result`).

### Chat — langage naturel

Sans ouvrir de panneau :

```
Ajoute au savoir que la réunion équipe est chaque lundi 9h
Retiens que le numéro du plombier est 06 12 34 56 78
Cherche dans le savoir : procédure onboarding
Indexe le savoir
État du savoir
```

Traitement : `gaia_chat.py` → `_try_knowledge_nl()` → `core/knowledge.py`

---

## Couches de données

```
┌─────────────────────────────────────────┐
│           Centre d'intelligence          │
├─────────────┬─────────────┬─────────────┤
│ memory_store│  rag_docs   │   vault     │
│  (faits)    │  (docs RAG) │  (chunks)   │
├─────────────┴─────────────┴─────────────┤
│         knowledge_ingest/ (fichiers)     │
│         docs/knowledge/ (sync index)     │
└─────────────────────────────────────────┘
```

| Couche | Emplacement (`GAIA_BASE`) | Rôle |
|--------|---------------------------|------|
| **Faits** | `memory/` | Mémoire légère — phrases courtes |
| **Ingest** | `knowledge_ingest/` | Fichiers `.md` ajoutés manuellement |
| **Docs RAG** | index `rag_docs` | PDF, Markdown, texte indexé |
| **Vault** | chunks vault | Corpus étendu chunké |

> Le dossier `knowledge_ingest/` est **local** et **non versionné** (gitignore).

---

## Fonctions principales (API)

| Fonction | Description |
|----------|-------------|
| `status()` | Compteurs : facts, docs_indexed, vault_chunks, ingest_files |
| `add_knowledge(text, title?)` | Écrit un fichier ingest + option remember |
| `remember_fact(text)` | Mémorise un fait court |
| `chunk_and_index()` | Réindexe tout le corpus |
| `search_all(query)` | Recherche mémoire + vault + RAG |
| `format_hits_for_chat(res)` | Formate pour bulle chat |
| `context_for_llm(query, top_k)` | Bloc contexte pour Ollama |
| `list_recent_facts(n)` | Faits récents pour l'UI |

---

## Workflow recommandé (novice)

### 1. Alimenter le savoir

```
Ajoute au savoir que le code Wi-Fi invité est affiché sur le réfrigérateur
```

Ou via le panneau 🧠 : tapez le texte → **Ajouter**.

### 2. Indexer

Après plusieurs ajouts ou import de documents :

- Cliquez **Indexer tout** dans 🧠
- Ou dites : « Indexe le savoir »

### 3. Interroger

```
Cherche dans le savoir : code wifi
```

Ga-ia affiche les passages pertinents (bulle **Savoir** en mode simple).

### 4. Enrichir les réponses chat

Quand Ollama est actif, Ga-ia injecte automatiquement jusqu'à 3 extraits pertinents du savoir dans le contexte de chaque réponse.

---

## Différence Fichiers vs Savoir

| | **Fichiers** (`files`) | **Savoir** (`knowledge`) |
|--|------------------------|--------------------------|
| **Focus** | Documents existants (PDF, MD…) | Mémoire + notes + tout corpus |
| **Action clé** | Indexer un dossier docs | Ajouter un fait, indexer tout |
| **Chat** | « Cherche budget dans mes docs » | « Ajoute au savoir que… » |
| **Agent** | 🧠 Savoir (partagé) | 🧠 Savoir |

Les deux sont complémentaires : **Fichiers** pour vos archives ; **Savoir** pour la mémoire active de Gaia.

---

## Agent Savoir

En mode simple, sélectionnez le chip **🧠** pour forcer le persona Savoir. Voir [`AGENTS-SPECIALISES.md`](AGENTS-SPECIALISES.md).

---

## Sécurité

- Aucune donnée n'est envoyée au cloud par le centre d'intelligence
- Les écritures sont locales (`knowledge_ingest/`, `memory/`)
- Pas de suppression automatique — vous contrôlez vos fichiers sous `GAIA_BASE`

---

## Dépannage

| Symptôme | Action |
|----------|--------|
| Recherche vide | Lancez **Indexer tout** |
| Fait ajouté mais pas trouvé | Vérifiez l'orthographe ; réindexez |
| Stats à zéro | Normal au premier lancement — ajoutez du contenu |
| Panneau 🧠 ne s'ouvre pas | Élargissez la fenêtre (min. ~1100 px recommandé) |

---

## Voir aussi

- [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) — section centre d'intelligence
- [APPS.md](APPS.md) — modules Fichiers et Savoir
- [AGENT-MEMORY-LAYERS.md](AGENT-MEMORY-LAYERS.md) — architecture mémoire agent
