# 📖 Gaia-Opal — Guide Utilisateur


_Sommaire : demarrage, securite, multilingue, mobile, sauvegarde, depannage_


## Démarrage

1. Lancer Gaia-Opal (`.exe` ou `python -m gaia`).
2. Au premier lancement, l'onboarding (V189) demande langue/nom/rôle.
3. Le tableau de bord affiche l'état santé (V168/V186).


---

## Sécurité (Trust=0)

- Aucune action réseau mutante sans confirmation.
- 2FA disponible (V192) : activez-le dans les paramètres.
- Chiffrement at-rest (V196) pour les données sensibles.
- Audit continu (V198) trace toute action sensible.


---

## Langues

Gaia-Opal supporte FR/EN/ES/DE/AR/ZH (V158/V187/V195).
Changez la langue dans le profil (V147) ou via `set_lang`.


---

## Application mobile

Une PWA installable (V188) parle à l'API locale (V172/V194).
Ajoutez l'icône sur l'écran d'accueil depuis le navigateur.


---

## Sauvegarde & RGPD

- Backups automatiques (V146).
- Export portable des données (V178).
- Droit à l'oubli : `gdpr.erase_user_data(user, confirm=True)` (V185).


---

## Dépannage

- Mode dégradé (V193) : Gaia répond en local si Ollama tombe.
- Diagnostic (V168) : `auto_diag.run()` donne un score santé.
- Monitoring web (V186) : `web_monitor.start()` sur localhost.


---
