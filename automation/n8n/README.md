# Automatisation n8n (Gaia, hors kernel)

n8n en local (Docker) pour nos tâches dev/automatisation perso. **En marge de Gaia**
(pas dans le kernel) — cela reste 100% offline sauf si on branche un SaaS.

## Démarrer

1. **Démarrer Docker Desktop** (clic sur l'icône, attendre que le daemon soit UP).
   Vérif : `docker info` renvoie sans erreur.
2. Lancer n8n :
   ```bash
   cd automation/n8n
   docker compose -f docker-compose.n8n.yml up -d
   ```
3. Ouvrir http://localhost:5678
4. Importer les workflows (`workflow-*.json`) via menu → Import from File.
5. Activer les workflows (bouton Active).

## Workflows fournis

- **`workflow-watch-tests.json`** — Schedule 30 min : `git fetch` + si changements →
  lance un test ad-hoc (import `supervisor` + syntaxe) → poste le résultat sur ntfy.
  ⚠️ Le topic ntfy `gaia-tests` est un placeholder : **à remplacer par ton topic iPhone**
  (celui que tu utilises dans l'app ntfy). Sinon le push échouera (ntfy.sh inaccessible
  depuis ce réseau actuellement).
- **`workflow-webhook-review.json`** — Webhook `POST /review-code` (port 5678) qui
  relaie vers `Gaia :8001/api/code_review` (correcteur Nemotron Ultra). Le conteneur
  atteint Gaia via `host.docker.internal` (extra_hosts dans le compose).

## Notes norme

- n8n = stack Node.js **en plus** de Gaia (Python). Accepté car hors kernel, usage perso.
- Aucune clé/secret dans ces fichiers. Le topic ntfy et les credentials sont à fournir
  côté n8n UI (Credential store), jamais en clair dans le repo.
- `automation/` est volontairement hors de la relecture du correcteur Nemotron
  (pas du code source Gaia).
