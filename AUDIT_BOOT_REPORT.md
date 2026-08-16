# AUDIT BOOT / APPS — Superviseur Ga-ia (4 agents)
**Repo:** `C:\Users\sangoku\Gaia-Supervisor` @ `a353fec`
**Mode:** AUDIT (aucun fichier source modifié)
**Cible:** `boot/supervisor.py`, `boot/agent_loop.py`, `boot/gaia.py`, `boot/config.py`, `apps/base.py`, `apps/registry.py`
**Références lues:** `AGENTS.md`, `CONVENTIONS.md`, `AUDIT-CORE.md` (v1.1.1-opal)
**Vérifié sur l'arbre de travail** (kernel/__init__.py, absence de `AppRegistry`, présence de `ui/ui_cube.py` mais pas `ui_cube.py` à la racine, `core/` sur sys.path mais pas `ui/`).

---

## Légende sévérité
- **P0** = bloquant / crash boot / fuite / Trust=0 violé / chemin dur
- **P1** = défaut majeur, silent ou dégradant, à corriger avant release

---

## 1. boot/supervisor.py  (SupervisorBootService)
**Diagnostic:** Service de boot du superviseur multi-agents. Imports au niveau module + `on_start` non protégé. Philosophie du fichier (« IPC optionnel, ne doit jamais faire échouer le boot ») n'est pas appliquée à l'init du SupervisorAgent.

**Défauts majeurs**
- `[Agent 2 → ligne 15-17 → import au niveau module de `kernel.supervisor_agent` (lourd: cv2/numpy/LLM) non isolé → si une dépendance lève à l'import, `boot/supervisor.py` entier échoue et le kernel ne charge pas le service → crash boot silencieux] → **P1**`
- `[Agent 2 → lignes 36-38 → `self._sup.init(); self._sup.start()` sans try/except → si `SupervisorAgent.start()` lève, tout le boot du kernel échoue (contraste avec `boot/agent_loop.py` qui protège par try/except)] → **P1**`

**Code refactorisé**
```python
def on_init(self):
    reset_supervisor_agent()  # OK tel quel
    self._sup = get_supervisor_agent()

def on_start(self):
    try:
        # import paresseux + isolé (cohérent avec agent_loop)
        from kernel.supervisor_agent import SupervisorAgent  # déjà importé en tête
        self._sup.init()
        self._sup.start()
    except Exception as exc:  # ne jamais faire échouer le boot
        self.bus.emit("supervisor.boot.error", {"error": str(exc)})
        return
    try:
        get_ipc().register_api("supervisor", {...})
    except Exception:
        pass
    self.bus.emit("supervisor.boot.ready", {})
```

**Diff** — `boot/supervisor.py` `on_start`: envelopper `init()/start()` dans `try/except` + `return` sur échec (émet un event d'erreur au lieu de propager).

**Explication:** L'import en tête est valide (vérifié: `kernel.supervisor_agent` exporte `SupervisorAgent/get_supervisor_agent/reset_supervisor_agent`), mais il n'est pas isolé: une défaillance de dépendance transitive casse le boot. `on_start` doit tolérer l'échec de démarrage de l'agent comme il tolère déjà l'échec IPC.

**Tests**
```python
def test_supervisor_start_tolerates_agent_failure(monkeypatch):
    svc = SupervisorBootService()
    svc._sup = type("X",(),{"init":lambda s:None,"start":lambda s:(_ for _ in ()).throw(RuntimeError("boom"))})()
    svc.bus = type("B",(),{"emit":lambda *a,**k:None})()
    svc.on_start()  # ne doit pas propager
```

---

## 2. boot/agent_loop.py  (AgentLoopService)
**Diagnostic:** Wrapper du cycle O-R-A-V. Dépendances de cycle de vie fragiles (`on_mount` fixe `_get`/`_cls`, utilisés dans `on_start`).

**Défauts majeurs**
- `[Agent 2 → lignes 11-14 → bloc `sys.path` redondant (ROOT + ROOT/modules) déjà fait par `bootstrap.py` (importé en premier) → pollution/doublons si l'ordre d'import change → viole CONVENTIONS.md §2 « bootstrap premier import »] → **P0** (cf. AUDIT-CORE.md §2.6)`
- `[Agent 2 → ligne 36 → `self._get("head") if callable(getattr(self,"_get",None)) else None` : dépend de `on_mount` ayant déjà exécuté; si lifecycle inverse, `_get`/`_cls` absents → boucle None, `on_start` émet `has_loop=False` sans aucun avertissement → dégradation silencieuse de l'autonomie] → **P1**`

**Code refactorisé** (lignes 11-14 à supprimer)
```python
# SUPPRIMER (bootstrap.py s'en charge):
# HERE = Path(__file__).resolve().parent
# ROOT = HERE.parent
# if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
# if str(ROOT/"modules") not in sys.path: sys.path.insert(0, str(ROOT/"modules"))
```
Et `on_start` émettre un warning explicite si `_loop is None`:
```python
if self._loop is None:
    self.bus.emit("agent_loop.warning", {"reason": "loop non construit"})
```

**Diff:** retirer le bloc sys.path (P0) ; ajouter émission d'event d'avertissement quand `_loop is None` (P1).

**Explication:** Le `getattr(self,"_get",None)` guard évite le crash mais masque une vraie défaillance d'init. Mieux vaut échouer bruyamment (event + log) que de laisser l'autonomie « idle » sans diagnostic.

---

## 3. boot/gaia.py  (GaiaBootService)
**Diagnostic:** Boot de Ga-ia. Même profil que supervisor.py: import en tête + `on_start` non protégé.

**Défauts majeurs**
- `[Agent 2 → lignes 11-12 → bloc `sys.path` redondant (ROOT) → P0 (cf. AUDIT-CORE §2.6)]`
- `[Agent 2 → lignes 33-34 → `self._gaia.init(); self._gaia.start()` sans try/except → un échec d'init/start de Ga-ia fait échouer tout le boot kernel] → **P1** (même cause que supervisor.py)`

**Code refactorisé**
```python
def on_start(self):
    try:
        self._gaia.init()
        self._gaia.start()
    except Exception as exc:
        self.bus.emit("gaia.boot.error", {"error": str(exc)})
        return
    try:
        get_ipc().register_api("gaia", {...})
    except Exception:
        pass
    self.bus.emit("gaia.boot.ready", {})
    self.bus.emit("gaia.ready", {"name": self._gaia.name})
```

**Diff:** `try/except` autour de `init()/start()` + `return` sur échec.

**Explication:** `_gaia` est un `KernelService` (kernel/gaia.py:86). Son `start()` peut initier des threads/loops; un échec ne doit pas empêcher le reste du boot (pattern déjà présent pour `config`/`agent_loop`).

---

## 4. boot/config.py  (ConfigService)
**Diagnostic:** Service de config minimal. Charge `load_cfg()` dans `on_init`, swallow l'erreur dans un dict `{"error": ...}` mais `on_start` enregistre l'API quand même.

**Défauts majeurs**
- `[Agent 2 → lignes 11-12 → bloc `sys.path` redondant (ROOT) → **P0** (cf. AUDIT-CORE §2.6)]`
- `[Agent 1 → lignes 30-31 + 37 → `on_init` capture l'erreur de `load_cfg()` dans `self._cfg={"error": str(exc)}`, puis `on_start` enregistre `status` = `{"ok":True,"keys":[...]}` avec la clé `"error"` → le service apparaît « ready » alors que la config est cassée → **fausse config saine** (silent misconfig)] → **P1**`

**Code refactorisé**
```python
def on_init(self):
    self._cfg = {}
    self._cfg_error = None
    try:
        from core.gaia_common import load_cfg
        self._cfg = load_cfg()
    except Exception as exc:
        self._cfg_error = str(exc)

def on_start(self):
    get_ipc().register_api("config", {
        "get": self.get, "all": self.all,
        "status": lambda: {"ok": self._cfg_error is None,
                           "keys": list(self._cfg.keys()),
                           **({"error": self._cfg_error} if self._cfg_error else {})},
    })
    self.bus.emit("config.ready", {"keys": len(self._cfg), "error": self._cfg_error})
```

**Diff:** séparer `self._cfg_error` de `self._cfg` ; `status` reflète `ok=False` + message en cas d'échec de chargement.

**Explication:** CONVENTIONS.md §5 impose une config centralisée unique. Masquer l'échec derrière `ok:True` casse la détection de config manquante (lié au P0 AUDIT-CORE §2.3 `gaia_common.cfg` absent).

---

## 5. apps/base.py  (BaseAppPanel)
**Diagnostic:** Cadre partagé des panneaux + dispatch d'outils. Deux défauts clairs: duplication de log, et navigation clavier morte par import inexistant.

**Défauts majeurs**
- `[Agent 3 → lignes 616-627 → `set_status()` exécute DEUX fois le même bloc `try: from core.action_log import log_action; log_action(...) except: pass` (lignes 616-621 puis 622-627 identiques) → log en double, double import, double I/O] → **P1** (bug copier-coller)`
- `[Agent 3 → lignes 413-414 → `_handle_key` (Ctrl+1..9) fait `from apps.registry import AppRegistry` puis `AppRegistry.get().apps_by_id.keys()` → **`AppRegistry` n'existe pas** (vérifié: aucune classe de ce nom dans `apps/`, `kernel/`, `core/`, `modules/`) → `ImportError` capturée par le `except Exception: pass` englobant → **navigation clavier Ctrl+1..9 totalement morte et silencieuse**] → **P1**`

**Code refactorisé**
```python
# set_status(): supprimer le bloc dupliqué (ne garder qu'UN appel)
def set_status(self, text, ok=None):
    prefix = "✓" if ok is True else "✗" if ok is False else "·"
    self.status_label.setText(f"{prefix} {text}")
    # ... style dot ...
    try:
        from core.action_log import log_action
        log_action(self.APP_ID, "set_status", ok=ok, detail=text)
    except Exception:
        pass

# _handle_key (Ctrl+1..9): utiliser l'API réelle du registre
if mods & Qt.KeyboardModifier.ControlModifier and 1 <= key <= 9:
    idx = key - 1
    try:
        from apps.registry import list_apps
        apps = [a.app_id for a in list_apps()]
        if idx < len(apps):
            self.open_app_requested.emit(apps[idx])
            self.set_status(f"Ouverture: {apps[idx]} (Ctrl+{key})", True)
            return True
    except Exception:
        pass
```

**Diff:** `set_status` → un seul bloc log (P1) ; `_handle_key` → `list_apps()` à la place de `AppRegistry.get().apps_by_id` (P1).

**Explication:** `registry.py` expose `list_apps()`/`get_app()`/`panel_index()` — pas de `AppRegistry`. Le code mort est protégé par `except pass` donc aucune alerte au runtime ; la raccourcis Ctrl reste inopérant.

---

## 6. apps/registry.py  (AppSpec / registry)
**Diagnostic:** Registre de 32 `AppSpec`. `build_panel()` importe le `factory_path` tel quel via `import_module`. Un `factory_path` pointe vers un module non importable → crash à la construction du panneau.

**Défauts majeurs**
- `[Agent 4 → ligne 32 → `AppSpec("cube", ..., "ui_cube", "CubeHome")` : `factory_path="ui_cube"` mais `ui_cube.py` existe uniquement dans `ui/ui_cube.py` (vérifié), jamais comme module top-level `ui_cube.py`. `ui/` n'est ajouté à `sys.path` nulle part (vérifié: uniquement ROOT/core/modules). → `import_module("ui_cube")` lève `ImportError` → **le panneau d'accueil Cube (écran d'accueil) ne peut pas être construit**] → **P1** (impact écran principal)`
- `[Agent 4 → ligne 240 → `build_panel()` appelle `_lazy(...)` sans try/except → un seul `factory_path` invalide fait crasher toute la boucle de construction de panneaux dans l'UI (pas de résilience)] → **P1**`

**Code refactorisé**
```python
# Ligne 32 : corriger le factory_path pour qu'il soit résoluble
AppSpec("cube", "Cube", "Accueil Ga-ia — interface minimaliste", "🧊",
        "ui.ui_cube", "CubeHome", []),   # "ui.ui_cube" (package ui/ présent)

# build_panel : isoler l'échec d'un panneau
def build_panel(app_id):
    app = get_app(app_id)
    if app is None:
        raise KeyError(f"app inconnue: {app_id}")
    try:
        return _lazy(app.factory_path, app.class_name)()
    except Exception as exc:
        raise RuntimeError(f"build_panel échoue pour {app_id} ({app.factory_path})") from exc
```

**Diff:** `factory_path` `"ui_cube"` → `"ui.ui_cube"` (P1) ; `build_panel` propage une erreur explicite (P1).

**Explication:** Les autres specs utilisent des chemins pointés valides (`apps.*.panel`, ou `gaia_chat` qui vit dans `core/` → sur path). Seul `cube` utilise un nom bare pointant vers `ui/` non référencé. À confirmer: si `gaia_opal.py` ajoute `ui/` au path, seul le nom doit devenir `ui.ui_cube` (package). Sans correction, l'écran d'accueil est HS.

---

## Récap P0 / P1
| Fichier | P0 | P1 |
|---|---|---|
| boot/supervisor.py | — | import non isolé (L15-17) ; on_start non protégé (L36-38) |
| boot/agent_loop.py | sys.path redondant (L11-14) | init silencieuse si `_loop is None` (L36) |
| boot/gaia.py | sys.path redondant (L11-12) | on_start non protégé (L33-34) |
| boot/config.py | sys.path redondant (L11-12) | fausse config saine `ok:True` (L30-37) |
| apps/base.py | — | `log_action` en double (L616-627) ; Ctrl+1..9 mort `AppRegistry` (L413-414) |
| apps/registry.py | — | `ui_cube` non importable (L32) ; `build_panel` non résilient (L240) |

**Non reproductibles ici (hors scope mais liés):** `bootstrap.py` cité par CONVENTIONS/AUDIT-CORE à la racine n'existe qu'en `core/bootstrap.py` — à vérifier que `gaia_opal.py` l'importe bien en premier (sinon tous les `sys.path` redondants des boot/* deviennent nécessaires, inversant le diagnostic P0).

**Aucun fichier source modifié.** Corrections proposées sous forme de blocs prêts à appliquer.
