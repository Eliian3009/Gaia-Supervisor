---
name: code_review
description: Revue de code automatique : securite, performance, maintenabilite
category: developpement
---

# 📋 Code Review

Revue de code automatique : securite, performance, maintenabilite

## Regles de revue de code
1. **Securite** : cherche les injections SQL, XSS, path traversal, hardcoded secrets
2. **Performance** : boucles inutiles, N+1 queries, allocations excessives
3. **Maintenabilite** : duplication, complexite cyclomatique, nommage
4. **Testing** : verifie que le code est testable et qu'il existe des tests
5. Rend un rapport structure avec criticite par finding
