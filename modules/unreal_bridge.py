"""
unreal_bridge.py — Pont Gaia / Hermes ↔ Unreal Engine 5.

Workflow « coder avec Unreal au travers de Hermes » :
  1. Hermes (cloud superviseur ou agent_loop) planifie la modification
  2. unreal_generate_cpp() génère du C++ UE via Ollama local
  3. hermes_review_unreal() relit via portail Hermes (optionnel)
  4. unreal_write_source() écrit sous Trust=0 (confirm=True requis)
  5. unreal_remote_call() / unreal_editor_command() pilote l'éditeur ouvert
  6. unreal_build() compile via UBT

Prérequis Unreal :
  - Projet .uproject configuré (unreal_project_path)
  - Plugin « Remote Control API » activé dans l'éditeur
  - Éditeur lancé avec -RCWebInterfaceEnable (défaut UE 5.1+)

Config gaia.json :
  unreal_project_path, unreal_remote_control_host/port,
  unreal_editor_path, unreal_engine_root
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_UNREAL_BACKEND", "real").lower()
_UE_SYS = (
    "Tu es un expert Unreal Engine 5 C++. "
    "Réponds UNIQUEMENT avec du code C++ valide (.h ou .cpp selon la demande). "
    "Pas de markdown, pas de ```. "
    "Utilise les macros UE (UCLASS, UPROPERTY, GENERATED_BODY). "
    "Inclus les #include nécessaires."
)


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None, **extra: Any) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code, **extra)
    out: dict[str, Any] = {"ok": False, "error": msg}
    if code:
        out["code"] = code
    out.update(extra)
    return out


def _cfg(key: str, default: Any = "") -> Any:
    if gc and hasattr(gc, "cfg"):
        return gc.cfg(key, default)
    return default


def _base() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        return Path(gc.GAIA_BASE)
    return Path(os.environ.get("GAIA_BASE", ".")).resolve()


def _sim_mode() -> bool:
    return _BACKEND == "sim" or not _cfg("unreal_project_path", "")


def _project_path() -> Path | None:
    raw = str(_cfg("unreal_project_path", "") or "").strip()
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = (_base() / p).resolve()
    if p.suffix.lower() == ".uproject" and p.exists():
        return p
    if p.is_dir():
        hits = list(p.glob("*.uproject"))
        if hits:
            return hits[0].resolve()
    return None


def _project_root() -> Path | None:
    up = _project_path()
    return up.parent if up else None


def _remote_base() -> str:
    host = str(_cfg("unreal_remote_control_host", "127.0.0.1") or "127.0.0.1")
    port = int(_cfg("unreal_remote_control_port", 30010) or 30010)
    return f"http://{host}:{port}"


def _safe_source_path(relative: str) -> Path | None:
    root = _project_root()
    if not root:
        return None
    rel = relative.replace("\\", "/").lstrip("/")
    if ".." in rel.split("/"):
        return None
    cand = (root / rel).resolve()
    src = (root / "Source").resolve()
    try:
        if str(cand).startswith(str(src)) and cand.suffix.lower() in (".h", ".cpp", ".cs"):
            return cand
    except Exception:
        return None
    return None


def _http_get(url: str, timeout: float = 3.0) -> tuple[int, str]:
    import urllib.request

    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return 0, str(e)


def _http_put_json(url: str, body: dict, timeout: float = 30.0) -> tuple[int, str]:
    import urllib.request

    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method="PUT",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return 0, str(e)


def _http_post_json(url: str, body: dict, timeout: float = 10.0) -> tuple[int, str]:
    """POST JSON vers l'API Remote Control (ex: import d'asset, longue opération)."""
    import urllib.request

    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return 0, str(e)


# ── API publique ──────────────────────────────────────────────────────────────


def unreal_status() -> dict:
    """État du pont Unreal (projet, Remote Control, moteur)."""
    if _sim_mode():
        return _ok(
            backend="sim",
            project=None,
            remote_control=False,
            note="Configure unreal_project_path dans gaia.json ou GAIA_UNREAL_BACKEND=real",
            hermes="via hermes_base (models_config) pour revue cloud",
        )
    proj = _project_path()
    rc_url = _remote_base()
    code, body = _http_get(f"{rc_url}/remote/info", timeout=2.0)
    rc_ok = code == 200
    return _ok(
        backend="real",
        project=str(proj) if proj else None,
        project_name=proj.stem if proj else None,
        remote_control=rc_ok,
        remote_control_url=rc_url,
        engine_root=_cfg("unreal_engine_root", "") or None,
        editor_path=_cfg("unreal_editor_path", "") or None,
        hermes_configured=bool(_hermes_base()),
        setup_hint=(
            "Lance l'éditeur UE avec le plugin Remote Control activé. "
            "Menu Édition → Paramètres projet → Plugins → Remote Control API."
            if not rc_ok else None
        ),
    )


def unreal_project_info() -> dict:
    """Lit le .uproject (modules, version moteur)."""
    if _sim_mode():
        return _ok(
            backend="sim",
            name="GaiaDemo",
            modules=[{"Name": "GaiaDemo", "Type": "Runtime"}],
            engine_association="5.4",
        )
    proj = _project_path()
    if not proj:
        return _err("unreal_project_path non configuré", code="no_project")
    try:
        data = json.loads(proj.read_text(encoding="utf-8"))
        return _ok(
            path=str(proj),
            name=data.get("FriendlyName") or proj.stem,
            modules=data.get("Modules", []),
            engine_association=data.get("EngineAssociation", ""),
            plugins=list((data.get("Plugins") or []))[:20],
        )
    except Exception as e:
        return _err(f"lecture .uproject: {e}", code="parse_error")


def unreal_list_source(subdir: str = "") -> dict:
    """Liste les sources C++ du module (Source/)."""
    if _sim_mode():
        return _ok(
            backend="sim",
            files=["Source/GaiaDemo/GaiaDemoCharacter.h", "Source/GaiaDemo/GaiaDemoCharacter.cpp"],
            count=2,
        )
    root = _project_root()
    if not root:
        return _err("projet introuvable", code="no_project")
    src = root / "Source"
    if subdir:
        src = src / subdir.replace("\\", "/").strip("/")
    if not src.exists():
        return _err(f"dossier absent: {src}", code="not_found")
    files = sorted(
        str(p.relative_to(root)).replace("\\", "/")
        for p in src.rglob("*")
        if p.suffix.lower() in (".h", ".cpp", ".cs") and "Intermediate" not in p.parts
    )[:500]
    return _ok(root=str(root), count=len(files), files=files)


def unreal_read_source(relative_path: str) -> dict:
    """Lit un fichier source sous Source/ (lecture seule, Trust=0 safe)."""
    if _sim_mode():
        return _ok(
            backend="sim",
            path=relative_path,
            content="// SIM — contenu exemple\n#pragma once\n#include \"CoreMinimal.h\"\n",
            lines=3,
        )
    p = _safe_source_path(relative_path)
    if not p or not p.exists():
        return _err("chemin source invalide ou hors Source/", code="path_denied")
    text = p.read_text(encoding="utf-8", errors="replace")
    return _ok(path=str(p), relative=relative_path, content=text, lines=text.count("\n") + 1)


def unreal_write_source(relative_path: str, content: str, *, confirm: bool = False) -> dict:
    """Écrit un fichier source — mutatif, confirm=True requis (Trust=0)."""
    if not confirm:
        return _err(
            "Écriture refusée — passe confirm=True après validation Hermes",
            code="trust_required",
            preview=content[:400],
        )
    if _sim_mode():
        return _ok(
            backend="sim",
            path=relative_path,
            bytes=len(content.encode("utf-8")),
            mutated=True,
            note="SIM — aucun fichier écrit",
        )
    p = _safe_source_path(relative_path)
    if not p:
        return _err("chemin source invalide", code="path_denied")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return _ok(path=str(p), relative=relative_path, bytes=len(content.encode("utf-8")), mutated=True)


def unreal_remote_call(
    object_path: str,
    function_name: str,
    parameters: dict | None = None,
    *,
    generate_transaction: bool = True,
) -> dict:
    """Appelle une fonction UObject via Remote Control Web API (éditeur ouvert)."""
    if _sim_mode():
        return _ok(
            backend="sim",
            object_path=object_path,
            function_name=function_name,
            result={"simulated": True},
        )
    url = f"{_remote_base()}/remote/object/call"
    body = {
        "objectPath": object_path,
        "functionName": function_name,
        "parameters": parameters or {},
        "generateTransaction": generate_transaction,
    }
    code, raw = _http_put_json(url, body)
    if code != 200:
        return _err(
            f"Remote Control échec ({code})",
            code="remote_failed",
            detail=raw[:300],
            hint="L'éditeur Unreal est-il ouvert avec Remote Control API ?",
        )
    try:
        parsed = json.loads(raw) if raw.strip().startswith("{") else {"raw": raw}
    except Exception:
        parsed = {"raw": raw}
    return _ok(remote_control=True, response=parsed)


def unreal_editor_command(command: str) -> dict:
    """Exécute une commande console UE via Remote Control."""
    return unreal_remote_call(
        "/Script/Engine.Default__KismetSystemLibrary",
        "ExecuteConsoleCommand",
        {
            "WorldContextObject": None,
            "Command": command,
            "SpecificPlayer": None,
        },
    )


def unreal_build(
    target: str | None = None,
    platform: str = "Win64",
    configuration: str = "Development Editor",
) -> dict:
    """Compile le projet via UnrealBuildTool (UBT)."""
    if _sim_mode():
        return _ok(
            backend="sim",
            target=target or "GaiaDemoEditor",
            platform=platform,
            configuration=configuration,
            note="SIM — pas de compilation réelle",
        )
    proj = _project_path()
    if not proj:
        return _err("projet introuvable", code="no_project")
    proj_name = proj.stem
    build_target = target or f"{proj_name}Editor"
    engine = str(_cfg("unreal_engine_root", "") or "").strip()
    if not engine:
        assoc = unreal_project_info().get("engine_association", "5.4")
        for base in (
            Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Epic Games",
            Path("C:/Program Files/Epic Games"),
        ):
            candidate = base / f"UE_{assoc}"
            if (candidate / "Engine" / "Build" / "BatchFiles" / "Build.bat").exists():
                engine = str(candidate)
                break
    if not engine:
        return _err(
            "unreal_engine_root non configuré et moteur non détecté",
            code="no_engine",
            hint="Ajoute unreal_engine_root dans gaia.json (ex: C:\\Program Files\\Epic Games\\UE_5.4)",
        )
    build_bat = Path(engine) / "Engine" / "Build" / "BatchFiles" / "Build.bat"
    if not build_bat.exists():
        return _err(f"Build.bat introuvable: {build_bat}", code="no_ubt")
    cmd = [
        str(build_bat),
        build_target,
        platform,
        configuration,
        f'-Project="{proj}"',
        "-WaitMutex",
    ]
    try:
        r = subprocess.run(
            cmd,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=3600,
            cwd=str(build_bat.parent),
        )
        return _ok(
            target=build_target,
            platform=platform,
            configuration=configuration,
            exit_code=r.returncode,
            stdout_tail=r.stdout[-2000:] if r.stdout else "",
            stderr_tail=r.stderr[-2000:] if r.stderr else "",
            success=r.returncode == 0,
        )
    except subprocess.TimeoutExpired:
        return _err("compilation timeout (>1h)", code="build_timeout")
    except Exception as e:
        return _err(str(e), code="build_failed")


def _hermes_base() -> str:
    try:
        from core.models_config import hermes_base
        return hermes_base() or str(_cfg("hermes_base", "") or "")
    except Exception:
        return str(_cfg("hermes_base", "") or "")


def _ollama_chat(prompt: str, system: str, model: str | None = None, timeout: int = 120) -> str:
    import urllib.request

    base = str(_cfg("ollama_base", "http://127.0.0.1:11434") or "http://127.0.0.1:11434").rstrip("/")
    mdl = model or str(_cfg("chat_model", "nemotron-nano:9b"))
    payload = json.dumps({
        "model": mdl,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {"num_ctx": 8192},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base}/api/chat",
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return (data.get("message") or {}).get("content", "")


def _strip_code_fences(raw: str) -> str:
    code = raw.strip()
    if code.startswith("```"):
        parts = code.split("```")
        if len(parts) >= 2:
            code = parts[1]
            if code.startswith("cpp") or code.startswith("c++"):
                code = code.split("\n", 1)[-1]
    return code.strip()


def unreal_generate_cpp(
    prompt: str,
    *,
    class_name: str = "",
    file_kind: str = "header",
    model: str | None = None,
) -> dict:
    """Génère du C++ UE via Ollama (étape locale du workflow Hermes)."""
    if not prompt.strip():
        return _err("prompt vide", code="bad_args")
    kind_hint = ".h avec UCLASS" if file_kind == "header" else ".cpp avec implémentation"
    user = f"{prompt.strip()}\n\nClasse: {class_name or 'auto'}\nFichier: {kind_hint}"
    try:
        raw = _ollama_chat(user, _UE_SYS, model=model)
        code = _strip_code_fences(raw)
        return _ok(code=code, model=model or _cfg("chat_model"), lines=code.count("\n") + 1, backend="ollama")
    except Exception as e:
        return _err(f"génération Ollama: {e}", code="gen_failed")


def hermes_review_unreal(code: str, context: str = "") -> dict:
    """Revue C++ UE via portail Hermes (cloud superviseur)."""
    hb = _hermes_base()
    if not hb:
        # Fallback revue locale via code_reviewer si dispo
        try:
            from modules.code_reviewer import review_snippet
            return review_snippet(code, context=context or "Unreal Engine 5 C++")
        except Exception:
            return _err(
                "hermes_base non configuré — ajoute l'URL du portail Hermes dans gaia.json",
                code="hermes_unconfigured",
            )
    import urllib.request

    review_prompt = (
        f"Revue code Unreal Engine 5 C++ (Trust=0, pas d'apply automatique).\n"
        f"Contexte: {context or 'Actor/Component gameplay'}\n\n"
        f"```{code[:12000]}```\n\n"
        "Réponds en français : problèmes, risques compile, bonnes pratiques UE5, diff suggéré."
    )
    url = hb.rstrip("/")
    if not url.endswith("/chat/completions"):
        url = url.rstrip("/") + "/v1/chat/completions"
    payload = json.dumps({
        "model": "hermes-online",
        "messages": [{"role": "user", "content": review_prompt}],
        "stream": False,
    }).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload, method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        review = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
        return _ok(review=review, backend="hermes", hermes_base=hb)
    except Exception as e:
        return _err(f"revue Hermes: {e}", code="hermes_failed")


def hermes_unreal_workflow(
    prompt: str,
    *,
    relative_path: str = "",
    class_name: str = "",
    auto_write: bool = False,
) -> dict:
    """Pipeline complet : génère → revue Hermes → (optionnel) écriture source."""
    gen = unreal_generate_cpp(prompt, class_name=class_name)
    if not gen.get("ok"):
        return gen
    code = gen.get("code", "")
    review = hermes_review_unreal(code, context=prompt)
    out = _ok(
        generated=code,
        review=review.get("review") if review.get("ok") else review.get("error"),
        review_ok=bool(review.get("ok")),
        write=None,
    )
    if auto_write and relative_path:
        wr = unreal_write_source(relative_path, code, confirm=True)
        out["write"] = wr
    return out


def unreal_remote_status() -> dict:
    """Healthcheck du Remote Control Web API (V56).

    GET /remote/info — timeout 2s. Vérifie que l'éditeur UE est lancé
    avec le plugin Remote Control API activé.
    """
    if _sim_mode():
        return _ok(
            backend="sim",
            connected=False,
            remote_control_url=_remote_base(),
            note="SIM — éditeur Unreal non connecté (configure unreal_project_path)",
        )
    rc_url = _remote_base()
    code, body = _http_get(f"{rc_url}/remote/info", timeout=2.0)
    connected = code == 200
    out: dict[str, Any] = {
        "remote_control": connected,
        "remote_control_url": rc_url,
        "connected": connected,
    }
    if connected:
        try:
            out["info"] = json.loads(body) if body.strip().startswith("{") else {"raw": body}
            out["engine_version"] = out["info"].get("engineVersion") or out["info"].get("engineVersionName")
            out["plugins"] = list(out["info"].get("plugins", {}).keys())
        except Exception:
            out["info"] = {"raw": body[:300]}
    else:
        out["hint"] = "Lancez l'éditeur UE avec -RCWebInterfaceEnable et le plugin Remote Control API activé."
    return out


def unreal_spawn_actor(actor_class: str, x: float = 0.0, y: float = 0.0, z: float = 0.0) -> dict:
    """Fait apparaître un actor C++ existant via Remote Control (V54).

    POST {rc}/remote/function → /actor/spawn.
    Trust=0 safe : l'actor existe dans /Content — aucune mutation de source.
    """
    if _sim_mode():
        return _ok(
            backend="sim",
            spawned_actor=f"{actor_class}_0",
            actor_class=actor_class,
            location={"x": x, "y": y, "z": z},
            note="SIM — aucun acteur spawné réellement",
        )
    if not _project_path():
        return _err("unreal_project_path non configuré", code="no_project")
    url = f"{_remote_base()}/remote/function"
    body = {
        "functionName": "SpawnActor",
        "parameters": {
            "actorClass": actor_class,
            "location": {"x": float(x), "y": float(y), "z": float(z)},
        },
        "objectPath": "/Script/Engine.Default__ActorFactory",
    }
    code, raw = _http_put_json(url, body, timeout=5.0)
    if code != 200:
        return _err(
            f"Spawn actor échec Remote Control ({code})",
            code="spawn_failed",
            detail=raw[:300],
            hint="L'éditeur Unreal est-il ouvert avec Remote Control API ?",
        )
    try:
        parsed = json.loads(raw) if raw.strip().startswith("{") else {"raw": raw}
    except Exception:
        parsed = {"raw": raw}
    spawned = parsed.get("spawnedName") or parsed.get("actorLabel") or f"{actor_class}_0"
    return _ok(
        remote_control=True,
        spawned_actor=spawned,
        actor_class=actor_class,
        location={"x": x, "y": y, "z": z},
        response=parsed,
    )


def unreal_import_asset(
    local_path: str,
    destination_path: str | None = None,
    *,
    replace_identical: bool = True,
) -> dict:
    """Importe un asset (FBX/GLTF/texture) via Remote Control Web API.

    POST {rc}/asset/import — longue opération → timeout=10s.
    Trust=0 safe : aucune mutation locale, tout passe par l'API RC de l'éditeur.
    """
    if destination_path is None:
        destination_path = _cfg("unreal_import_destination", "/Game/GaiaAssets")
    if _sim_mode():
        return _ok(
            backend="sim",
            asset_path=f"{destination_path}/{Path(local_path).stem}",
            imported=True,
            source=local_path,
            destination=destination_path,
            note="SIM — aucun asset importé réellement",
        )
    if not _project_path():
        return _err("unreal_project_path non configuré", code="no_project")
    url = f"{_remote_base()}/asset/import"
    body = {
        "importPath": str(local_path),
        "destinationPath": destination_path,
        "replaceIdentical": replace_identical,
    }
    code, raw = _http_post_json(url, body, timeout=10.0)
    if code != 200:
        return _err(
            f"import asset échec Remote Control ({code})",
            code="import_failed",
            detail=raw[:300],
            hint="L'éditeur Unreal est-il ouvert avec Remote Control API (-RCWebInterfaceEnable) ?",
        )
    try:
        parsed = json.loads(raw) if raw.strip().startswith("{") else {"raw": raw}
    except Exception:
        parsed = {"raw": raw}
    asset_path = parsed.get("assetPath") or f"{destination_path}/{Path(local_path).stem}"
    return _ok(
        remote_control=True,
        asset_path=asset_path,
        imported=True,
        source=local_path,
        destination=destination_path,
        response=parsed,
    )


def unreal_list_assets(project_path: str | None = None) -> dict:
    """Liste les assets d'un dossier blueprint (/Game/...).

    GET {rc}/remote/content/assetinfo?path=… — timeout=10s.
    """
    if project_path is None:
        project_path = _cfg("unreal_assets_path", "/Game/GaiaAssets")
    if _sim_mode():
        return _ok(
            backend="sim",
            assets=[
                {"name": "SimMesh", "path": f"{project_path}/SimMesh", "asset_type": "StaticMesh"},
                {"name": "SimTexture", "path": f"{project_path}/SimTexture", "asset_type": "Texture2D"},
            ],
            count=2,
            project_path=project_path,
        )
    if not _project_path():
        return _err("unreal_project_path non configuré", code="no_project")
    url = f"{_remote_base()}/remote/content/assetinfo?path={project_path}"
    code, raw = _http_get(url, timeout=10.0)
    if code != 200:
        return _err(
            f"list assets échec Remote Control ({code})",
            code="list_failed",
            detail=raw[:300],
            hint="L'éditeur Unreal est-il ouvert avec Remote Control API ?",
        )
    try:
        parsed = json.loads(raw) if raw.strip().startswith("{") else {"raw": raw}
    except Exception:
        parsed = {"raw": raw}
    items = parsed.get("assets") or parsed.get("AssetList") or []
    assets = [
        {
            "name": (it.get("name") or it.get("assetName") or ""),
            "path": (it.get("path") or it.get("assetPath") or ""),
            "asset_type": (it.get("asset_type") or it.get("assetType") or it.get("type") or ""),
        }
        for it in items
    ]
    return _ok(
        remote_control=True,
        assets=assets,
        count=len(assets),
        project_path=project_path,
    )


def info() -> dict:
    return unreal_status()


def status() -> dict:
    return unreal_status()
