# Automatisation n8n (Gaia, hors kernel)

n8n en local (Docker) pour nos tâches dev/automatisation perso. **En marge de Gaia**
(pas dans le kernel) — cela reste 100% offline (ntfy local inclus, pas de cloud).

## Démarrer

1. **Démarrer Docker Desktop** (clic sur l'icône, attendre que le daemon soit UP).
2. Lancer la stack (n8n + ntfy) :
   ```bash
   cd automation/n8n
   docker compose -f docker-compose.n8n.yml up -d
   ```
3. Vérifier :
   - n8n  → http://localhost:5678 (HTTP 200)
   - ntfy → http://localhost:8080 (HTTP 200)
4. Les workflows sont **déjà importés** (via CLI au setup). S'ils manquent :
   ```bash
   docker exec gaia-n8n n8n import:workflow --input=/data/gaia-project/n8n/workflow-watch-tests.json
   docker exec gaia-n8n n8n import:workflow --input=/data/gaia-project/n8n/workflow-webhook-review.json
   ```
   (le montage `ro` expose `automation/n8n/` dans le conteneur sous `/data/gaia-project/n8n/`)
5. **Activer les workflows** (toggle UI, 2 clics chacun) :
   - Ouvrir http://localhost:5678 → menu → Workflows
   - Ouvrir `Gaia-Watch-Tests-ntfy` → bouton **Active** (haut droite)
   - Ouvrir `Gaia-Webhook-ReviewCode` → bouton **Active**
   ⚠️ L'activation ne peut pas être faite headless (l'API n8n exige une session
   user que l'on n'obtient pas en mode owner-unique sans UI). C'est un acte manuel
   ponctuel ; une fois actif, le workflow reste actif après redémarrage.

## Workflows fournis

- **`workflow-watch-tests.json`** — Schedule 30 min : `git fetch` + si changements →
  lance un test ad-hoc (import `supervisor` + syntaxe) → poste le résultat sur ntfy local.
  Topic : `http://host.docker.internal:8080/gaia-tests` (ntfy local, pas de cloud).
- **`workflow-webhook-review.json`** — Webhook `POST /review-code` (port 5678) qui
  relaie vers `Gaia :8001/api/code_review` (correcteur Nemotron Ultra). Le conteneur
  atteint Gaia via `host.docker.internal` (extra_hosts dans le compose).

## ntfy (push iPhone)

- Serveur ntfy local : http://localhost:8080 (ou `http://10.0.0.1:8080` depuis le LAN).
- Sur iPhone (app ntfy) : **+** → URL `http://10.0.0.1:8080/gaia-tests` → Subscribe.
- Test manuel : `curl -X POST -H "Title: Test" -d "hello" http://localhost:8080/gaia-tests`

## Notes norme

- n8n = stack Node.js **en plus** de Gaia (Python). Accepté car hors kernel, usage perso.
- Aucune clé/secret dans ces fichiers. Le topic ntfy et les credentials sont à fournir
  côté n8n UI (Credential store), jamais en clair dans le repo.
- `automation/` est volontairement hors de la relecture du correcteur Nemotron
  (pas du code source Gaia).
