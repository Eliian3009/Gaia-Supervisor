# Open Notebook — sidecar Documents (Gaia-Opal)

Couche de gestion documentaire [lfnovo/open-notebook](https://github.com/lfnovo/open-notebook),
branchée dans Opal **Documents** (onglet *Open Notebook*). Le RAG local
(`modules/rag_docs.py`) reste en place.

| Service | URL (loopback) |
|---------|----------------|
| UI | http://127.0.0.1:8502 |
| API | http://127.0.0.1:5055 |
| SurrealDB (debug hôte) | `127.0.0.1:8008` → conteneur `:8000` |

Ollama n’est **pas** lancé dans ce compose : on utilise l’Ollama hôte via
`http://host.docker.internal:11434`.

## Démarrage

Depuis ce dossier (`deploy/open-notebook`) :

```bash
cp .env.example .env
# Éditer .env : OPEN_NOTEBOOK_ENCRYPTION_KEY (obligatoire en prod locale)
docker compose up -d
```

Vérifier :

```bash
curl http://127.0.0.1:5055/health
# {"status":"healthy"}
```

Puis ouvrir http://127.0.0.1:8502 — ou le bouton **Ouvrir l’interface** dans Opal.

Arrêt : `docker compose down` (les volumes `surreal_data/` et `notebook_data/` restent).

## Windows et Linux

- **Windows / Docker Desktop** : `host.docker.internal` pointe déjà vers l’hôte.
  Lancer Ollama sur `127.0.0.1:11434` avant le compose.
- **Linux** : le compose pose `extra_hosts: host.docker.internal:host-gateway`.
  Vérifier qu’Ollama écoute bien sur `0.0.0.0:11434` ou au moins sur l’IP du pont Docker
  (pas seulement un bind exclusif IPv6).
- Aucun chemin `D:\` : volumes relatifs `./surreal_data` et `./notebook_data`.

## Modèles (stack Gaia)

Dans l’UI Open Notebook → **Manage → Models** :

- Chat / raisonnement : `Gaia-Qwen3.8-Uncen-Q4KM` (alias `chat_fast`)
- Embeddings : `nomic-embed-text`
- Vision : `qwen3-vl:8b`

Ajouter une credential **Ollama** avec l’URL `http://host.docker.internal:11434`,
puis Discover / Register.

## Config Gaia

Clé `open_notebook` dans `config/gaia.json` (voir `config/gaia.json.example`) :

```json
{
  "enabled": true,
  "api_base": "http://127.0.0.1:5055",
  "ui_url": "http://127.0.0.1:8502",
  "password": "",
  "compose_dir": "deploy/open-notebook",
  "ollama_via": "http://host.docker.internal:11434",
  "default_notebook": "Gaia"
}
```

Si Docker / l’API sont down, Opal Documents reste ouvert (onglets RAG locaux).
Ne commitez jamais `.env` (secrets). Seulement `.env.example`.
