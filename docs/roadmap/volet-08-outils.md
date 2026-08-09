# VOLET VIII — OUTILS & INTÉGRATIONS (Volumes 71–80)

> Roadmap développement Gaia-Supervisor — palier 8/10
> Objectif : ToolRegistry (~133 outils) professionnel, MCP standard, intégrations sécurisées.

---

## Volume 71 — ToolRegistry robuste
**Objectif :** enregistrement, découverte et exécution fiables des outils.

**Actions :**
- Registry : enregistrement déclaratif (nom, schéma, permission, nœud cible)
- Validation des arguments au call (schéma JSON)
- Timeout + retry par outil, erreurs normalisées (`gc.err`)
- Liste dynamique : 133 outils actuels → catalogue versionné

**Fichiers :** `registry/`, `core/tool_registry.py`
**Test :** 133 outils enregistrés → 100 % appelables
**Critère :** découverte < 10 ms, 0 outil fantôme

---

## Volume 72 — Serveur MCP (Model Context Protocol)
**Objectif :** standard 2026 pour exposer les capacités Gaia.

**Actions :**
- Implémenter un serveur MCP (stdio/HTTP) exposant les outils Gaia
- Schéma outil MCP : name, description, inputSchema
- Auth : token ou OAuth selon le transport
- Interop : clients Hermes/OpenCode/Cursor peuvent appeler Gaia

**Fichiers :** `core/mcp_server.py`, `integrations/`
**Test :** client MCP de test → appelle un outil Gaia
**Critère :** conformité spec MCP, main d'œuvre < 1 j

---

## Volume 73 — Intégrations externes (integrations/)
**Objectif :** connecteurs propres et désactivables.

**Actions :**
- Architecture : un module par intégration (Notion, Airtable, Google…)
- Feature flags : activer/désactiver sans toucher au code
- Credentials : via `gc.cfg` + secrets (jamais en dur)
- État : connecté / erreur / config requis (visible dans l'UI)

**Fichiers :** `integrations/`, `config/gaia.json`
**Test :** activer une intégration → statut cohérent
**Critère :** 0 intégration cassée n'impacte les autres

---

## Volume 74 — Skills réutilisables (Hermes)
**Objectif :** savoir-faire capitalisé, pas de re-découverte.

**Actions :**
- Rédiger des SKILL.md pour les workflows répétitifs (build, audit, 3D)
- Tests : les skills sont exécutables (pas seulement documentés)
- Versionnage + mise à jour après chaque découverte de piège
- Catalogue : catégorie, déclencheur, commandes exactes

**Fichiers :** `skills/`, `docs/`
**Test :** suivre un skill de bout en bout → succès
**Critère :** 100 % des workflows critiques ont un skill à jour

---

## Volume 75 — API internes (FastAPI/uvicorn)
**Objectif :** surface HTTP propre et documentée.

**Actions :**
- Endpoints : /api/3d/*, /api/chat, /api/system, /api/vision (NORME gc.ok/err)
- Validation pydantic, erreurs JSON uniformes
- OpenAPI généré + doc interactive
- Versionnage d'API (/api/v1)

**Fichiers :** `supervisor.py`, `core/api.py`
**Test :** `/docs` Swagger → chaque endpoint testable
**Critère :** 100 % des endpoints documentés, erreurs normalisées

---

## Volume 76 — Notifications (ntfy + Tailscale)
**Objectif :** alertes où que tu sois (iPhone).

**Actions :**
- Intégrer ntfy : topic par événement (system, presence, security)
- Priorités : critique (push immédiat) / info (groupé)
- Transport : Tailscale (iPhone) + LAN
- Test de bout en bout : événement → notification reçue < 5 s

**Fichiers :** `core/notify.py`, `config/gaia.json`
**Test :** déclencher une alerte → push reçu sur iPhone
**Critère :** livraison < 5 s, 0 perte sur 50 envois

---

## Volume 77 — OAuth applications (Google/Microsoft)
**Objectif :** accès tiers sans saisir d'identifiants.

**Actions :**
- OAuth QR (PKCE) : scan → token délivré, jamais stocké en clair
- Tokens chiffrés (DPAPI/local), rotation automatique
- Contrôle total : notification + confirmation avant envoi/suppression
- Cas traités : Gmail, Live (MS OAuth abandonné → app-password)

**Fichiers :** `core/oauth.py`, `integrations/`
**Test :** flux QR complet → token valide sans saisie
**Critère :** 0 identifiant saisi, 0 token en clair

---

## Volume 78 — Calendrier & mail
**Objectif :** interop quotidienne.

**Actions :**
- Agenda : créer/lire/modifier (Google Calendar, module agenda daily_agent)
- Mail : lire/rechercher/envoyer (Himalaya ou API, avec confirmation)
- Résumé quotidien automatisé (cron)
- Règles : jamais d'envoi sans validation (Trust=0)

**Fichiers :** `modules/agenda.py`, `modules/mail.py`
**Test :** « résume mon agenda de demain » → réponse exacte
**Critère :** 0 envoi non validé, 100 % des résumés sourcés

---

## Volume 79 — Stockage & vault
**Objectif :** données organisées et accessibles.

**Actions :**
- Vault : `D:\Gaia\vault` (notes, données, exports)
- Indexation + recherche plein texte
- Sauvegarde automatique chiffrée (hebdomadaire)
- Nettoyage : rétention configurée par type

**Fichiers :** `vault/`, `core/vault.py`
**Test :** sauvegarde → restauration → intégrité
**Critère :** restauration < 10 min, 0 perte

---

## Volume 80 — Documentation automatique
**Objectif :** docs toujours à jour.

**Actions :**
- Générateur : API → docs (OpenAPI → markdown)
- Docs de modules : docstrings → page par module
- Journal de changements auto (CHANGELOG)
- Vérification : liens internes valides, exemples exécutables

**Fichiers :** `docs/`, `scripts/gen_docs.py`
**Test :** regen complète → diff propre
**Critère :** docs à jour < 5 min après chaque merge

---

**Validation palier VIII :** ToolRegistry 133 outils stables + MCP actif + 5 intégrations testées.
