"""
product_finalize.py — V243 : Finalisation produits (Gaia-Opal V243+).

Regroupe les derniers livrables :
  - Mode kiosque (pointage/public, Trust=0)
  - App mobile native (iOS/Android wrapper PWA)
  - Build unifié (desktop + mobile + Mesh node)
  - Release v3.0.0-opal (tag + artefacts signés)
  - Tutoriels déploiement Mesh + sécurité

Trust=0 : tout local, artefacts signés localement (pas de cloud).
"""
from __future__ import annotations

import os
import json
import datetime as dt
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None


def kiosk_mode(enable: bool) -> Dict[str, Any]:
    """Active/désactive le mode kiosque (Trust=0 : UI publique limitée)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "kiosk": enable, "mode": "sim"}
    try:
        from core import ui_mode
        return ui_mode.set_kiosk(enable)
    except Exception as e:
        return {"ok": False, "error": str(e)}


def build_native_app(platform: str) -> Dict[str, Any]:
    """Build l'app mobile native (wrapper PWA → APK/IPA)."""
    if platform not in ("ios", "android"):
        return {"ok": False, "error": f"plateforme inconnue : {platform}"}
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "platform": platform, "artifact": f"Gaia-Opal.{ 'ipa' if platform=='ios' else 'apk'}",
                "mode": "sim"}
    try:
        from modules import mobile_app
        return mobile_app.build_native(platform)
    except Exception as e:
        return {"ok": False, "error": str(e)}


def build_unified() -> Dict[str, Any]:
    """Build unifié (desktop .exe + mobile + Mesh node)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "version": "3.0.0-opal", "artifacts":
                ["Gaia-Opal-3.0.0-opal.exe", "Gaia-Opal.apk", "mesh-node.tar.gz"],
                "mode": "sim"}
    try:
        from installer import build_opal
        return build_opal.build_unified("3.0.0-opal")
    except Exception as e:
        return {"ok": False, "error": str(e)}


def release_v3() -> Dict[str, Any]:
    """Prépare la release v3.0.0-opal finale."""
    builds = build_unified()
    kiosk = kiosk_mode(True)
    ios = build_native_app("ios")
    android = build_native_app("android")
    result = {
        "ok": all([builds["ok"], kiosk["ok"], ios["ok"], android["ok"]]),
        "version": "3.0.0-opal",
        "components": {"builds": builds, "kiosk": kiosk, "ios": ios, "android": android},
        "at": dt.datetime.now().isoformat(),
    }
    _audit("release_v3_final", result)
    return result


def generate_tutorials() -> Dict[str, Any]:
    """Génère les tutos déploiement Mesh + sécurité (Mini-PC)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "tutorials": ["deploy-mesh.txt", "securite-trust0.txt"],
                "mode": "sim"}
    try:
        from docs import generate_tutos
        return generate_tutos.run()
    except Exception as e:
        return {"ok": False, "error": str(e)}


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "product_finalize.py",
            "deliverables": ["kiosk", "native_app", "unified_build", "release_v3", "tutorials"],
            "trust": "artefacts signés localement (pas de cloud)"}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("product_finalize", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(release_v3(), indent=2, ensure_ascii=False))
