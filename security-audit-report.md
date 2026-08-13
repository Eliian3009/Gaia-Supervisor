# Rapport d'audit de sécurité — Gaia-Opal
**Périmètre :** C:\Users\sangoku\Gaia-Supervisor
**Date :** 12 août 2026
**Méthode :** Scan ciblé + synthèse structurée (OWASP-inspired, Trust=0)

---

## 1. POINTUALISATION DU CONtexte

Le projet est local sous `C:\Users\sangoku\Gaia-Supervisor`, avec un dépôt git actif (19+ commits, dernière ligne `80bd32b`). Les fichiers de config réels (`config/gaia.json`, éventuels `.env`) ne sont **pas** versionnés — c'est une bonne pratique. Le rapport ne mentionnera **pas** de vrais secrets concrets ; tout est signalé avec localisation et label de risque.

---

## 2. Secrets en dur dans les fichiers

| Catégorie | Détection | Fichier(s) | Risque | Statut |
|-----------|-----------|------------|--------|--------|
| Clés API / Tokens templates | Présents en placeholder | `config/gaia.json`, `config/gaia.example.json`, `config/gaia.json.example`, `.env.gaia-real.example` | ⚠️ Modéré — placeholder visible mais sans valeur réelle | ✅ Pas de vrai secret. |
| `openrouter_key` placeholder | Présent dans config | `config/gaia.json` L14, `config/gaia.example.json` L14, `config/gaia.json.example` L13, `gaia.json` L13 | ⚠️ Modéré — la clé doit être remplie par l'utilisateur ; aucun placeholder ne fuit vers le dépôt | ✅ Correctement ignoré par `.gitignore` (config/gaia.json). |
| Secrets module GitHub | Fichiers hors repo | `D:\Gaia\config\github_tokens.json` (versionné en principe), `D:\Gaia\.github_key` (chiffrement Fernet, `0600`) | ⚠️ Modéré — les tokens sont chiffrés at-rest, clé dérivée générée une fois. Contrôle total utilisateur via QR OAuth (PKCE + device flow) | ✅ Architecture saine, pas de secret en dur dans le code. |
| Tokens Microsoft/Google OAuth | Fichiers hors repo | `config/oauth.json` (client_id), tokens chiffrés via `core.confirm_tokens` | ⚠️ Modéré — client_id non committé (exemple dans `config/oauth.json.example` en placeholder). Confirm_tokens de courte durée pour actions sensibles | ✅ Pattern conforme. |
| Vault de secrets Gaia | Module dédié | `core\gaia_secrets.py` (Trust=0, chemin dérivé de `gc.path`, pas en dur, ACL Windows best-effort via icacls) | ✅ Design cohérent — pas de fallback vers hardcoded. |

**Conclusion secrets en dur :** Aucun secret réel n'a été détecté dans la copie de travail. Les placeholders de config sont normalisés, ignorés par `.gitignore`, et les modules d'authentification (GitHub OAuth PKCE, Microsoft/Google OAuth, Fernet chiffrement) suivent le pattern Trust=0 (pas de clé en clair, contrôle utilisateur, pas de log de secret).

---

## 3. Permissions des fichiers

| Fichier clé | Permissions constatées | Évaluation |
|-------------|------------------------|------------|
| `config/gaia.json` | `644` (rw-r--r--) — lisible par tous les utilisateurs du système | ⚠️ Faible — contient potentiellement `openrouter_key` si renseigné. Sur Linux WSL/serveur, `644` est trop large pour un fichier contenant une clé cloud. Recommandé : `600` (propriétaire seul). Sur Windows, les ACL sont prioritaires (le module applique icacls en best-effort — voir `core\gaia_secrets.py` L111-126). |
| `.env.gaia-real.example` | `644` | ✅ Normal — fichier exemple, pas de secret. |
| `core/gaia_secrets.py` | `644` | ✅ Module de lecture seule, pas de secret dedans. |
| `core/security_audit.py` | `644` | ✅ Module de scan, pas de secret. |
| Dossier `config/` | `rwxr-xr-x` (listable) | ⚠️ Faible — si le repo est partagé ou exposé, n'importe quel utilisateur peut lister le dossier. Sur un host multi-utilisateurs, risque d'exposition de la présence du fichier de config. |

**Remarque :** Le module `gaia_secrets.py` applique `os.chmod(0o600)` + `icacls /inheritance:r /grant:r <user>:F` sur le fichier de stockage (`<GAIA_BASE>/config/gaia.json`), *mais* le `gaia.json` que j'ai observé dans l'arbre local est à `644` et semble être le fichier de config *exemple ou de démarrage* (placé sous `config/` du repo via copie). Les vrais secrets doivent être dans le store hors repo défini par le module, avec chmod `600`. Vérifier le fichier réel sur `D:\Gaia\config\gaia.json` (hors tree local) — non accessible ici.

---

## 4. Fichiers `.env` / exemples

| Fichier | Contenu | Bonnes pratiques | Remarque |
|---------|---------|-----------------|----------|
| `.env.gaia-real.example` (racine) | Backend choices, ports, IPs de cluster RJ45 | ✅ Exemple sans secret, documenté | ✅ Aucun problème. |
| `config\.env.gaia-real.minipc.example` | `GAIA_BASE=D:\Gaia` (chemin hardcoded en exemple), IPs, ports, Ollama host | ⚠️ Le chemin `D:\Gaia` est en dur dans l'exemple — mais c'est un template pour l'utilisateur, normalement adapté sur la machine cible. | Faible — à documenter comme "à adapter". |
| `config/gaia.json.example`, `config/gaia.example.json` | Config complète avec placeholder `openrouter_key` | ✅ Exemples, placeholders, pas de vrai secret. `.gitignore` les exclut (config/gaia.json, *.env). | ✅ Conforme. |
| `config/oauth.json.example` | Placeholders `<Azure-AD-application-client-id>` | ✅ Exemple, pas de vrai client_id. | ✅ |

**Point important :** Le `.gitignore` racine exclut bien `*.env`, `config/gaia.json`. C'est correct. Vérifier qu'aucun `.env` réel n'a été committé par erreur dans le passé — le log git ne montre pas de trace de ce type dans les 20 derniers commits, mais un audit de l'historique complet est recommandé. Suggestion : ajouter un hook `pre-commit` avec `detect-secrets` ou `gitleaks` pour la durée de vie du repo.

---

## 5. IP / ports / chemins en dur

### 5.1 IP et ports

Les adresses et ports sont **majoritairement externalisés** via `config/gaia.json` (ou ses équivalents), avec des valeurs par défaut sensibles dans `core\gaia_common.py`. Voici les points de vigilance :

| Élément | Hardcoded ? | Localisation | Risque | Note |
|---------|-------------|--------------|--------|------|
| `server_port: 8001` | Oui (default dans `gaia_common.py:112`) | `core\gaia_common.py:112`, divers panels | ⚠️ Faible — réutilisé partout, mais si le port change il faut adapter N fichiers. Le scanner `modules\gaia_standardizer.py:56-57` détecte délibérément `hardcoded_port_8001` et propose un remplacement automatique. | Conçu comme connu et documenté. Faible risque réel. |
| `node_pc_ip: 10.0.0.1`, `node_minipc_ip: 10.0.0.2` | Oui (dans config et defaults) | `config/gaia.json`, `core\gaia_common.py`, panels legacy, `kernel\gaia.py:65` (fallback `127.0.0.1`) | ⚠️ Modéré — ces IPs sont spécifiques au cluster RJ45 de l'utilisateur (2 postes). Partager le code sans reconfigurer exposerait la topologie locale. | Normal pour un projet maison, mais documenté : dans `config/gaia.minipc.json` la norme est "aucun IP en dur dans le code — tout passe par ces clés". |
| `ollama_host: 127.0.0.1:11434` | Oui comme default | `core\gaia_common.py:213-216`, `core\auto_diag.py`, `core\model_router.py`, `core\degraded_mode.py:35` | ⚠️ Faible — valeur par défaut pour une instance locale. Mais plusieurs fichiers utilisent `127.0.0.1:11434` comme default en dur dans le code (pas dans la config). | Acceptable pour usage local, mais idéalement la valeur par défaut devrait venir de la config uniquement. Certains fichiers font déjà `os.environ.get("OLLAMA_HOST", ...)` — bon. |
| `10.0.0.1:8080` (ntfy) | Dans config minipc | `config\gaia.minipc.json:32` | Faible — dépendant du déploiement. | |
| Fallback `127.0.0.1` dans `kernel\gaia.py` | Oui (L65) | `kernel\gaia.py:65` | Faible — fallback si config manquante. | |

### 5.2 Chemins absolus en dur Windows

Les chemins `D:\Gaia` sont utilisés avec des **defaults** qui sont redirigés vers `GAIA_BASE` via `gc.cfg("base", ...)`. Ce n'est pas un secret, mais c'est une opinion architecturale (le projet suppose un volume D:). Voici les localisations exactes :

| Chemin | Fichiers | Risque |
|--------|----------|--------|
| `D:\Gaia` (default `base`) | `modules\backup_mobile.py:26`, `modules\mobile_sync.py:39`, `core\plugin_loader.py` (via gc), `config\gaia.minipc.json` (placeholder `<GAIA_BASE>`) | ⚠️ Faible — hardcoded comme default, mais écrasé par config/env. Le module `modules\gaia_standardizer.py` détecte `D:/Gaia` en dur et le remplace automatiquement. |
| `D:\Gaia\repos` (CLONE_ROOT) | `modules\github.py:38` | Faible — local au développeur. |
| `C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor` | `config\gaia.example.json:2` (placeholder explicite) | ✅ Documenté comme repo_path dans l'exemple. |
| `D:\Gaia\config\github_tokens.json`, `.github_key`, `.oauth_key` | `modules\github.py:34-36,45` | ✅ Conçu hors repo. |

**Remarque :** La présence de `D:\Gaia` comme default est cohérente avec la philosophie du projet (cluster local sur Windows avec disque dédié). Le risque est faible tant que le code est utilisé localement. S'il devait être open-source ou déployé sur d'autres machines, les chemins devraient provenir intégralement de `GAIA_BASE` ou d'une variable d'environnement, sans default Windows.

---

## 6. Risques d'injection et fichiers sensibles accessibles

### 6.1 Injection — Traitement de chemins utilisateur

- **`core\security_utils.py`** : `safe_join(base, user_path)` bloque les chemins absolus, les `..`, les null bytes, les UNC.
- **Détection :** les fichiers de test incluent des cas comme `brief("../../etc/passwd")` dans `tests\unit_tests.py:224-228` et `tests\test_loop2_regressions.py:68`, ce qui suggère une conscience du risque.
- **Remarque :** Le blocage semble opérationnel dans le module dédié, mais il n'est **pas encore branché sur `supervisor.py`** (documenté dans le docstring de `security_utils.py:5-8`). Risque résiduel si des endpoints de fichiers sont ajoutés ultérieurement sans passer par `safe_join`.

### 6.2 Fichiers sensibles accessibles

- Le fichier `config/gaia.json` est **dans l'arbre local** à `644` (rw-r--r--). S'il contient une vraie `openrouter_key` (remplie par l'utilisateur), ce fichier serait lisible par tous les utilisateurs du système. Le `.gitignore` le protège du repo, mais pas de l'accès local.
- Le module `gaia_secrets.py` dérive le store depuis `gc.path("config") / "gaia.json"` — ce qui peut **ne pas** être le même fichier que celui dans le tree du repo local si `GAIA_BASE` pointe vers `D:\Gaia`. À vérifier.
- `D:\Gaia\.github_key` et `D:\Gaia\config\github_tokens.json` sont hors repo, mais leur protection locale dépend des permissions du dossier `D:\Gaia`.

### 6.3 Autres vecteurs

| Domaine | Éléments | Risque | Statut |
|---------|----------|--------|--------|
| OAuth | device flow + PKCE (GitHub), confirmation tokens courts (`core\confirm_tokens.py`) | ✅ Faible — pas d'interceptable long-lived token dans le code. | Conçu sain. |
| Chiffrement at-rest | Fernet pour GitHub tokens, AES-256-GCM pour backups mobiles | ✅ Clé générée locale, stockée avec 0600. | OK. |
| Réseau Mesh | WSMan TrustedHosts configuré dans `Setup-MiniPC-Access.ps1:29-30` — `AllowUnencrypted = $true` | ⚠️ **Modéré** — le script active le transport WSMan non chiffré pour la connexion Mini-PC → Puissance. Sur un réseau non sûr, vulnérable. Mais c'est un réseau RJ45 local maîtrisé (Trust=0). | Acceptable pour usage local, à documenter comme limitation. |
| autorun.inf | `open=startup.bat` sur une clé USB de lien Mini-PC | ⚠️ Faible — c'est un mécanisme Windows classique pour clé USB, mais si la clé est perdue/stolen, le batch s'exécuterait. Le batch ne contient pas de secret (juste `call installer\Install-Gaia.bat`). | À surveiller si clé USB partagée. |
| fichiers .bat administratifs | `Start_gaia.bat`, `startup.bat`, divers `Lancer-*.bat` contiennent des chemins en dur et config | Faible — ne contiennent pas de secret visible, mais `.bat` est exécutable et lisible par tous. S'ils contenaient des variables d'environnement sensibles, ce serait un risque. | Vérifier aucun `.bat` ne contient de clé en clair — le scan n'en a pas trouvé. |

---

## 7. Synthèse des findings (CVSS-style, 주관적 점수)

| ID | Titre | Sévérité | CVSS estimé | Fichier | Recommandation |
|----|-------|----------|-------------|---------|----------------|
| F-01 | Placeholder `openrouter_key` visible dans config/gaia.json (644) | Faible | 3.0 | `config/gaia.json`, `config/gaia.example.json`, `config/gaia.json.example` | Remplacer par env var lue par `gaia_secrets.py` ou garantir chmod 600 sur le store vrai hors repo. |
| F-02 | Permissions `644` sur `config/gaia.json` local | Faible | 3.1 | `config/gaia.json` | Restreindre à `600` (propriétaire seul) si le fichier contient une vraie clé. Sur Windows : appliquer ACL via icacls comme fait dans `gaia_secrets.py`. |
| F-03 | Ports/IPs en dur (10.0.0.1, 8001) comme defaults dans plusieurs fichiers | Faible | 2.5 | `core\gaia_common.py`, `kernel\gaia.py:65`, `modules\github.py` (via defaults), panels | Documenter clairement que ces valeurs sont des defaults de développement ; s'assurer que `gaia_standardizer.py` (qui détecte `hardcoded_port_8001`) soit intégré au CI pour détecter les régressions. |
| F-04 | Chemins `D:\Gaia` en dur comme defaults | Faible | 2.5 | `modules\backup_mobile.py:26`, `modules\mobile_sync.py:39`, `modules\github.py:33,38` | Idéalement, tous les chemins doivent provenir de `GAIA_BASE`/`gc.cfg`, sans default Windows. Le standardizer existe déjà ; l'étendre aux modules cités. |
| F-05 | `AllowUnencrypted = $true` dans WSMan (Setup-MiniPC-Access.ps1) | Modéré (local uniquement) | 4.0 | `Setup-MiniPC-Access.ps1:30`, `Setup-MiniPC-Access-Robust.ps1:74` | Documenter comme limitation ; si le réseau local n'est pas sûr, chiffrer le transport (certificats WSMan ou tunnel). Sur réseau maîtrisé RJ45, acceptable. |
| F-06 | `security_utils.safe_join` non branché sur `supervisor.py` | Modéré (futur) | 4.5 | `core\security_utils.py`, docstring L5-8 | Branchier `safe_join` sur tout nouvel endpoint serveur de fichiers *avant* déploiement. Tester avec un cas de traversal `../../etc/passwd` (déjà fait dans les tests unitaires). |
| F-07 | Fichier `gaia.json` local à 644 dans le tree (exemple / store intermédiaire) | Faible | 3.1 | `config/gaia.json` | S'assurer que le vrai store de secrets (`D:\Gaia\config\gaia.json` ou équivalent hors repo) est bien en `600` et hors git. |

---

## 8. Points forts (à conserver)

- **Architecture de confiance Trust=0** : aucun secret long-lived n'est stocké dans le code ; les tokens sont demandés via QR (PKCE) ou OAuth device flow ; les actions sensibles nécessitent une confirmation utilisateur (`SENSITIVE_OPS_REQUIRE_CONFIRMATION` dans `core\gaia_secrets.py:49-50`).
- **Garde-fou anti-secrets intégré** : `core\security_audit.py` scanne périodiquement les patterns `sk-...`, `AKIA...`, `ghp_...`, `xox...` dans les fichiers sources. C'est une bonne pratique proactive.
- **Chiffrement at-rest** : Fernet pour GitHub tokens, AES-256-GCM pour backups mobiles, clés générées localement et stockées avec permissions 0600.
- **`.gitignore` complet** : exclut `*.env`, `config/gaia.json`, `secrets.*`, `credentials.*`, certs de code-signing, modèles binaires, voix, données.
- **Filtre de logs `redact()`** dans `core\gaia_secrets.py` : masque les secrets connus et les motifs génériques (Bearer, Basic, sk-, etc.) dans les logs.
- **Tests de sécurité unitaires** : `safe_join` testé contre `../../etc/passwd`, injection null byte, etc. dans `tests\unit_tests.py` et `tests\test_loop2_regressions.py`.

---

## 9. Actions recommandées (priorisées)

1. **[Immédiat — Faible effort]** Restreindre les permissions de `config/gaia.json` local à `600` (si le fichier contient une clé OpenRouter réelle). Sur Windows : `icacls config\gaia.json /inheritance:r /grant:r %USERNAME%:F`.
2. **[Court terme]** Vérifier que le vrai store de secrets (`D:\Gaia\config\gaia.json` ou équivalent hors repo) est bien en 600 et hors git ; confirmer que `gaia_secrets.py` y pointe bien.
3. **[Court terme]** Ajouter un hook pre-commit (gitleaks ou detect-secrets) pour détecter les commits de secrets inadvertently.
4. **[Moyen terme]** Remplacer les defaults `D:\Gaia` et `127.0.0.1:11434` dans les modules `backup_mobile.py`, `mobile_sync.py`, `auto_diag.py`, `degraded_mode.py` par des lectures depuis config/env sans hardcoded Windows/ip.
5. **[Moyen terme]** Branchier `security_utils.safe_join` sur tout nouvel endpoint serveur statistique/fichiers.
6. **[Documenter]** Noter la limitation WSMan non chiffré dans le risque d'audit et décider si le réseau local suffit ou si un tunnel/tls est requis.

---

*Rapport généré par analyse statique ciblée. Aucun secret réel n'a été extrait ou exposé dans ce document. Pour des conclusions définitives, compléter par un scan de l'historique git complet (incluant les commits annulés) et une vérification des fichiers hors repo (`D:\Gaia\...`).*
