# Audit core/ — Superviseur Ga-ia (framework)

Repo `C:\Users\sangoku\Gaia-Supervisor` @ `a353fec`. Mode **AUDIT** : aucun des 8 fichiers `core/` n'a été modifié. 1 défaut majeur (P0/P1) par module + bloc de correction prêt.

---

## 1. audit_log.py
**Diagnostic** : journal append-only à hash chaîné correct en usage mono-thread ; intègre en concurrence.

**Défauts majeurs**
- `[audit_log → log() L83-94 → _load() hors du _lock avant de seeder prev : course critique → deux log() concurrents partagent le même prev et cassent la chaîne (verify_chain signale broken_at) → sévérité P1]`
- (mineur P2) `hmac_compare` (L110) double-hashe et n'est pas en temps constant ; mal nommé.

**Code refactorisé**
```python
def log(action: str, user: str = "system", detail: str = "",
        level: str = "info") -> Dict[str, Any]:
    ts = datetime.now().isoformat()
    with _lock:                       # lecture + écriture atomiques
        chain = _load()
        prev = chain[-1].get("hash", "0" * 64) if chain else "0" * 64
        entry = {"ts": ts, "action": action, "user": user,
                 "detail": detail, "level": level}
        h = _hash(entry, prev)
        entry["hash"] = h
        entry["prev"] = prev
        _append(entry)
    return {"ok": True, "hash": h}
```

**Diff**
```diff
 def log(...):
-    prev = "0" * 64
-    chain = _load()            # HORS LOCK : race
-    if chain:
-        prev = chain[-1].get("hash", prev)
-    ts = datetime.now().isoformat()
-    entry = {...}
-    h = _hash(entry, prev)
-    entry["hash"] = h
-    entry["prev"] = prev
-    with _lock:
-        _append(entry)
+    ts = datetime.now().isoformat()
+    with _lock:
+        chain = _load()
+        prev = chain[-1].get("hash", "0"*64) if chain else "0"*64
+        entry = {...}
+        h = _hash(entry, prev)
+        entry["hash"] = h
+        entry["prev"] = prev
+        _append(entry)
```

**Explication** : la lecture de `chain[-1].hash` doit être sous le même verrou que l'append, sinon 2 threads seedent le même `prev` → le 2e hash ne correspond plus à la chaîne recomputée par `verify_chain`.

**Tests**
```python
def test_concurrent_log_integrity():
    import threading
    for _ in range(50):
        threading.Thread(target=log, args=("x",)).start()
    assert verify_chain()["integrity"] is True
```

---

## 2. auto_diag.py
**Diagnostic** : checkers robustes (jamais d'exception). Un seul défaut de portabilité.

**Défauts majeurs**
- `[auto_diag → check_disk() L102 → shutil.disk_usage("/") : racine en dur, ignore GAIA_BASE / lecteur de données (Windows) → seuil d'espace faux → sévérité P2]`

**Code refactorisé**
```python
def check_disk(min_free_gb: float = 5.0, path: str = None) -> Dict[str, Any]:
    root = path or os.environ.get("GAIA_BASE") or "/"
    try:
        total, used, free = shutil.disk_usage(root)
        free_gb = free / 1e9
        ok = free_gb >= min_free_gb
        return {"ok": ok, "status": "ok" if ok else "warn",
                "detail": f"{free_gb:.1f} Go libres sur {root} (seuil {min_free_gb} Go)",
                "fix": None if ok else "Libérer de l'espace (backups, logs)"}
    except Exception as exc:
        return {"ok": False, "status": "ko", "detail": f"disk: {exc}", "fix": None}
```

**Diff**
```diff
-def check_disk(min_free_gb: float = 5.0) -> Dict[str, Any]:
-    try:
-        total, used, free = shutil.disk_usage("/")
+def check_disk(min_free_gb: float = 5.0, path: str = None) -> Dict[str, Any]:
+    root = path or os.environ.get("GAIA_BASE") or "/"
+    try:
+        total, used, free = shutil.disk_usage(root)
```

**Explication** : `"/"` sur Windows = racine du lecteur courant, pas forcément le volume de données. Passer le chemin via `GAIA_BASE`.

**Tests**
```python
def test_check_disk_uses_gaia_base(monkeypatch):
    monkeypatch.setenv("GAIA_BASE", "D:/Gaia")
    r = check_disk(path="D:/Gaia")
    assert r["detail"].startswith(...)  # utilise bien le chemin
```

---

## 3. automation_rules.py
**Diagnostic** : moteur sûr, mais une action `notify_log` est **silencieusement inactive**.

**Défauts majeurs**
- `[automation_rules → _ACTION_FNS L180 → lambda p: _do_log(p) or _do_notify(p) : _do_log renvoie TOUJOURS {"ok": True} (truthy, même en best-effort) → court-circuit → _do_notify JAMAIS appelé → l'action "notify_log" ne notifie jamais → sévérité P1 (bug silencieux)]`

**Code refactorisé**
```python
def _do_notify_log(params: Dict[str, Any]) -> Dict[str, Any]:
    _do_log(params)            # log best-effort, on ignore le retour
    return _do_notify(params)  # la notif est toujours exécutée

_ACTION_FNS: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
    "notify": _do_notify,
    "log": _do_log,
    "notify_log": _do_notify_log,
}
```

**Diff**
```diff
-    "notify_log": lambda p: _do_log(p) or _do_notify(p),
+    "notify_log": _do_notify_log,
+# (ajouter la fonction _do_notify_log ci-dessus)
```

**Explication** : `_do_log` étant toujours truthy, l'opérateur `or` court-circuite et `_do_notify` est ignoré. La règle "notify_log" ne fait que logger. (`evaluate` ne tient pas non plus le verrou pendant le notify réseau — P2, à extraire du `_lock` si latence.)

**Tests**
```python
def test_notify_log_runs_both(monkeypatch):
    calls = []
    monkeypatch.setattr(automation_rules, "_do_notify", lambda p: calls.append("n") or {"ok": True})
    monkeypatch.setattr(automation_rules, "_do_log", lambda p: calls.append("l") or {"ok": True})
    automation_rules._ACTION_FNS["notify_log"]({})
    assert calls == ["l", "n"]
```

---

## 4. benchmark.py
**Diagnostic** : bonne structure bornée (200 runs). Effet de bord indésirable.

**Défauts majeurs**
- `[benchmark → bench_memoire() L100-104 → um.remember("episodic", evt="benchmark", ...) écrit un événement dans la mémoire épisodique à CHAQUE record() → pollue les souvenirs réels de l'utilisateur → sévérité P1]`

**Code refactorisé**
```python
def bench_memoire() -> Dict[str, Any]:
    from core import unified_memory as um
    ms, _ = _t(lambda: um.recall("benchmark", limit=3))  # lecture seule
    return {"ms": ms, "ok": True}
```

**Diff**
```diff
 def bench_memoire() -> Dict[str, Any]:
     from core import unified_memory as um
-    um.remember("episodic", evt="benchmark", detail="run")
     ms, _ = _t(lambda: um.recall("benchmark", limit=3))
     return {"ms": ms, "ok": True}
```

**Explication** : un benchmark ne doit pas muter l'état métier. Mesurer le recall en lecture seule suffit.

**Tests**
```python
def test_bench_memoire_no_write(monkeypatch):
    written = []
    monkeypatch.setattr(unified_memory, "remember", lambda *a, **k: written.append(1))
    bench_memoire()
    assert written == []
```

---

## 5. behavioral.py
**Diagnostic** : analyse locale utile, mais persistance fragile (pas de fallback, lecture non gardée).

**Défauts majeurs**
- `[behavioral → _load() L58-63 / _save() L66-68 → aucun fallback fichier si state_store indispo + read_json() appelé SANS try/except → lève une exception (casse la garantie Trust=0 "never crash") et perte silencieuse de toutes les données → sévérité P1]`

**Code refactorisé**
```python
def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            r = read_json(str(_events_path()), default=None)
            if isinstance(r, dict):
                return r
        except Exception:
            pass
    if _events_path().is_file():
        import json
        try:
            d = json.loads(_events_path().read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {"events": []}
        except Exception:
            pass
    return {"events": []}

def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(str(_events_path()), data)
            return
        except Exception:
            pass
    _events_path().parent.mkdir(parents=True, exist_ok=True)
    import json
    _events_path().write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
```

**Diff**
```diff
 def _load() -> Dict[str, Any]:
     if read_json:
-        r = read_json(str(_events_path()))
-        if isinstance(r, dict):
-            return r
+        try:
+            r = read_json(str(_events_path()), default=None)
+            if isinstance(r, dict):
+                return r
+        except Exception:
+            pass
+    if _events_path().is_file():
+        import json
+        try:
+            d = json.loads(_events_path().read_text(encoding="utf-8"))
+            return d if isinstance(d, dict) else {"events": []}
+        except Exception:
+            pass
     return {"events": []}
```

**Explication** : tous les autres modules `core/` ont un fallback fichier + garde try/except. `behavioral` diverge → perte de données et crash possible. (Note : `user` est stocké en clair — cohérent avec le doc "anonymisé" seulement si filtré à l'export.)

**Tests**
```python
def test_load_fallback_when_state_store_none(tmp_path, monkeypatch):
    monkeypatch.setattr(behavioral, "read_json", None)
    p = tmp_path / "state" / "behavior_events.json"
    p.parent.mkdir(); p.write_text('{"events": [{"user":"a","action":"x"}]}')
    monkeypatch.setattr(behavioral, "_events_path", lambda: p)
    assert behavioral._load()["events"][0]["action"] == "x"
```

---

## 6. encryption_at_rest.py
**Diagnostic** : chemin GCM correct, mais sel statique → KDF compromise.

**Défauts majeurs**
- `[encryption_at_rest → _salt() L49-54 → sel = base.encode()[:16].ljust(16,b"0") dérivé du CHEMIN GAIA_BASE → sel STATIQUE et prévisible → même (passphrase, texte) donne toujours le même chiffré, clé recalculable par qui connaît le chemin → PBKDF2 neutralisé → sévérité P1 (sécurité)]`

**Code refactorisé**
```python
def _salt() -> bytes:
    env = os.environ.get(_SALT_ENV)
    if env:
        try:
            return base64.b64decode(env)
        except Exception:
            pass
    return os.urandom(16)   # sel aléatoire unique par chiffrement
```

**Diff**
```diff
-    raw = base.encode("utf-8")[:16]
-    return raw.ljust(16, b"0")  # 16 bytes bruts (pas base64)
+    return os.urandom(16)  # sel aléatoire, unique par chiffrement
```

**Explication** : `encrypt_bytes` préfixe déjà `salt` au blob et `decrypt_bytes` le relit (L83) — donc un sel aléatoire round-trip correctement. Le fallback AES-CTR inclut le sel dans le keystream, cohérent. (Le fallback reste sans intégrité — accepté comme tel.)

**Tests**
```python
def test_salt_is_random_per_call():
    s1, s2 = encryption_at_rest._salt(), encryption_at_rest._salt()
    assert s1 != s2 and len(s1) == 16
```

---

## 7. episodic_memory.py
**Diagnostic** : sain. Ring buffer borné (`_MAX_EVENTS`), `_load`/`_save` avec fallback fichier + garde try/except, similarité et fraîcheur correctes, `consolidate` borné.

**Défauts majeurs**
- Aucun défaut P0/P1. (Mineur P3 : `consolidate` applique `[-keep:]` sur `fresh+merged` — si `fresh` > `keep`, des événements frais récents peuvent être tronqués ; acceptable.)

**Code refactorisé** : aucun requis.

**Diff** : aucun.

**Explication** : module conforme au cadre (Trust=0, borné, atomique).

**Tests**
```python
def test_ring_buffer_and_recall():
    record("salon", "personne détectée", tags=["camera"])
    r = recall("personne salon")
    assert r["count"] >= 1
```

---

## 8. degraded_mode.py
**Diagnostic** : fallback offline robuste (jamais d'exception). Dépendance externe en dur.

**Défauts majeurs**
- `[degraded_mode → _net_up() L44-51 → socket vers "8.8.8.8":53 en dur + socket.setdefaulttimeout(1.5) modifie le timeout GLOBAL du process → sévérité P2 (dépendance Google, effet de bord global)]`

**Code refactorisé**
```python
def _net_up(host: str = "8.8.8.8", port: int = 53) -> bool:
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.5)          # timeout LOCAL au socket, pas global
        try:
            s.connect((host, port))
            return True
        finally:
            s.close()
    except Exception:
        return False
```

**Diff**
```diff
 def _net_up() -> bool:
     try:
         import socket
-        socket.setdefaulttimeout(1.5)
-        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
+        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
+        s.settimeout(1.5)
+        try:
+            s.connect((host, port))
+            return True
+        finally:
+            s.close()
         return True
     except Exception:
         return False
```

**Explication** : `setdefaulttimeout` pollue l'état global du process ; utiliser un timeout par socket. L'hôte de test réseau peut être paramétré (DNS local) pour éviter la dépendance Google.

**Tests**
```python
def test_net_up_timeout_scoped():
    assert degraded_mode._net_up("127.0.0.1", 1) in (True, False)  # ne plante pas
```

---

## Synthèse
| Module | Sévérité max | Défaut |
|---|---|---|
| audit_log | P1 | race sur `_load()` hors lock casse la chaîne |
| auto_diag | P2 | `disk_usage("/")` en dur |
| automation_rules | P1 | `notify_log` never notifies (`or` short-circuit) |
| benchmark | P1 | `bench_memoire` pollue la mémoire épisodique |
| behavioral | P1 | `_load` sans fallback + `read_json` non gardé → perte/crash |
| encryption_at_rest | P1 | sel statique dérivé du chemin → KDF neutre |
| episodic_memory | — | sain, aucun défaut majeur |
| degraded_mode | P2 | `8.8.8.8` en dur + `setdefaulttimeout` global |

**Garde-fou respecté** : 0 fichier `core/` modifié (lecture seule + rapport externe).
