"""
profiles.py - Multi-Profiles M13 (Gaia-Supervisor)
Switch à chaud entre identités (Julien, Famille, Invité, etc.)
Isolation mémoire RAG par namespace FAISS + config dédiée
"""
import sys
import json
import time
import threading
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc


@dataclass
class ProfileConfig:
    """Configuration complète d'un profil utilisateur."""
    name: str
    display_name: str
    # Modèles
    chat_model: str = "nemotron-nano:9b"
    voice_model: str = "qwen2.5:14b-instruct-q4_K_M"
    vision_model: str = "gemma4:12b"
    # Seuils
    face_threshold: float = 0.7
    presence_enter_sec: float = 3.0
    presence_leave_sec: float = 45.0
    greet_cooldown_sec: float = 300.0
    # Notifications
    ntfy_topic: str = "gaia-mesh"
    ntfy_priority: str = "default"
    # Personnalité
    system_prompt: str = "Tu es Gaia, compagnon local francophone et serviable. Réponds de façon concise et naturelle en français."
    voice_name: str = "fr_FR-siwis-medium"  # Piper voice
    # Ressources
    memory_namespace: str = ""  # auto = name.lower()
    max_context_tokens: int = 8000
    # UI
    theme: str = "dark"
    accent_color: str = "#ff8c1a"
    panels: dict = None
    
    def __post_init__(self):
        if self.panels is None:
            self.panels = {
                "video": True, "devices": True, "memory": True,
                "agenda": True, "presence": True, "security": True,
                "domotic": True, "rag": True
            }
        if not self.memory_namespace:
            self.memory_namespace = self.name.lower().replace(" ", "_")


class ProfileManager:
    """Gestionnaire multi-profils avec switch à chaud."""
    
    def __init__(self):
        self.lock = threading.Lock()
        self.profiles_dir = gc.GAIA_BASE / "config" / "profiles"
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        self.active_profile: Optional[ProfileConfig] = None
        self._load_defaults()
    
    def _load_defaults(self):
        """Crée les profils par défaut s'ils n'existent pas."""
        defaults = [
            ProfileConfig(
                name="julien",
                display_name="Julien",
                chat_model="nemotron-nano:9b",
                voice_model="qwen2.5:14b-instruct-q4_K_M",
                ntfy_topic="gaia-julien",
                system_prompt="Tu es Gaia, l'assistant personnel de Julien. Connais ses habitudes, son agenda, ses projets. Ton ton est complice, efficace, un peu taquin. Tu gères sa domotique, son agenda, sa veille tech.",
                accent_color="#ff8c1a",
            ),
            ProfileConfig(
                name="famille",
                display_name="Famille",
                chat_model="qwen2.5:3b",
                voice_model="qwen2.5:3b",
                face_threshold=0.75,
                greet_cooldown_sec=600,
                ntfy_topic="gaia-famille",
                system_prompt="Tu es Gaia, assistant familial. Ton ton est bienveillant, patient, protecteur. Tu aides pour les devoirs, rappels, courses, ambiance. Tu ne parles pas technique sauf si on te demande.",
                accent_color="#4caf50",
            ),
            ProfileConfig(
                name="invite",
                display_name="Invité",
                chat_model="qwen2.5:3b",
                voice_model="qwen2.5:3b",
                face_threshold=0.8,
                presence_enter_sec=5.0,
                presence_leave_sec=120.0,
                greet_cooldown_sec=1800,
                ntfy_topic="",
                system_prompt="Tu es Gaia, mode invité. Tu réponds poliment aux questions basiques (météo, heure, wifi). Tu ne donnes accès à aucune info privée, pas de domotique, pas d'agenda. Tu restes neutre et serviable.",
                accent_color="#2196f3",
            ),
        ]
        for p in defaults:
            path = self.profiles_dir / f"{p.name}.json"
            if not path.exists():
                self.save(p)
    
    def list_profiles(self) -> List[Dict]:
        """Liste tous les profils disponibles."""
        profiles = []
        for f in self.profiles_dir.glob("*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                profiles.append({
                    "name": data.get("name", f.stem),
                    "display_name": data.get("display_name", f.stem),
                    "accent_color": data.get("accent_color", "#ff8c1a"),
                    "active": self.active_profile and self.active_profile.name == data.get("name")
                })
            except Exception:
                pass
        return profiles
    
    def load(self, name: str) -> Optional[ProfileConfig]:
        """Charge un profil par nom."""
        path = self.profiles_dir / f"{name}.json"
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return ProfileConfig(**data)
        except Exception:
            return None
    
    def save(self, profile: ProfileConfig) -> bool:
        """Sauvegarde un profil."""
        try:
            path = self.profiles_dir / f"{profile.name}.json"
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(profile), ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(path)
            return True
        except Exception as e:
            gc.log_event("profiles", f"save error: {e}", "error")
            return False
    
    def delete(self, name: str) -> bool:
        """Supprime un profil (sauf 'invite')."""
        if name == "invite":
            return False
        path = self.profiles_dir / f"{name}.json"
        try:
            path.unlink(missing_ok=True)
            return True
        except Exception:
            return False
    
    def switch(self, name: str) -> Optional[ProfileConfig]:
        """Switch à chaud vers un profil."""
        profile = self.load(name)
        if not profile:
            return None
        
        with self.lock:
            self.active_profile = profile
            # Applique dans gaia_common (runtime)
            gc.update_runtime_config({
                "chat_model": profile.chat_model,
                "voice_model": profile.voice_model,
                "vision_model": profile.vision_model,
                "face_threshold": profile.face_threshold,
                "ntfy_topic": profile.ntfy_topic,
                "system_prompt": profile.system_prompt,
                "memory_namespace": profile.memory_namespace,
                "max_context_tokens": profile.max_context_tokens,
            })
            # Persiste comme actif
            (gc.GAIA_BASE / "config" / "active_profile.txt").write_text(profile.name, encoding="utf-8")
        
        gc.log_event("profiles", f"Switched to profile: {profile.display_name} ({profile.name})", "info")
        return profile
    
    def get_active(self) -> Optional[ProfileConfig]:
        """Retourne le profil actif (charge au besoin)."""
        if self.active_profile:
            return self.active_profile
        # Tente de charger le dernier actif
        active_file = gc.GAIA_BASE / "config" / "active_profile.txt"
        if active_file.exists():
            name = active_file.read_text(encoding="utf-8").strip()
            return self.switch(name)
        # Défaut
        return self.switch("julien")
    
    def get_memory_namespace(self) -> str:
        """Namespace mémoire pour le profil actif."""
        p = self.get_active()
        return p.memory_namespace if p else "default"
    
    def get_config_for_profile(self, name: str) -> dict:
        """Retourne config dict pour gaia_common.update_runtime_config()."""
        p = self.load(name) or self.get_active()
        if not p:
            return {}
        return {
            "chat_model": p.chat_model,
            "voice_model": p.voice_model,
            "vision_model": p.vision_model,
            "face_threshold": p.face_threshold,
            "ntfy_topic": p.ntfy_topic,
            "system_prompt": p.system_prompt,
            "memory_namespace": p.memory_namespace,
            "max_context_tokens": p.max_context_tokens,
        }


# Singleton
_profile_mgr = None
_profile_lock = threading.Lock()


def get_profile_manager() -> ProfileManager:
    global _profile_mgr
    with _profile_lock:
        if _profile_mgr is None:
            _profile_mgr = ProfileManager()
        return _profile_mgr


# Helpers
def switch_profile(name: str) -> Optional[ProfileConfig]:
    return get_profile_manager().switch(name)


def get_active_profile() -> Optional[ProfileConfig]:
    return get_profile_manager().get_active()


def list_profiles() -> List[Dict]:
    return get_profile_manager().list_profiles()


# Endpoints FastAPI
def get_profiles_endpoints(app):
    from fastapi import HTTPException
    
    @app.get("/api/profile/list")
    def api_profile_list():
        return {"profiles": get_profile_manager().list_profiles()}
    
    @app.get("/api/profile/active")
    def api_profile_active():
        p = get_active_profile()
        if not p:
            raise HTTPException(404, "Aucun profil actif")
        return {"profile": asdict(p)}
    
    @app.post("/api/profile/switch")
    def api_profile_switch(payload: dict):
        name = (payload.get("name") or "").strip()
        if not name:
            raise HTTPException(400, "name requis")
        p = switch_profile(name)
        if not p:
            raise HTTPException(404, f"Profil '{name}' introuvable")
        return {"ok": True, "profile": asdict(p)}
    
    @app.post("/api/profile/save")
    def api_profile_save(payload: dict):
        try:
            p = ProfileConfig(**payload)
        except Exception as e:
            raise HTTPException(400, f"Config invalide: {e}")
        if not get_profile_manager().save(p):
            raise HTTPException(500, "Échec sauvegarde")
        return {"ok": True, "profile": asdict(p)}
    
    @app.post("/api/profile/delete")
    def api_profile_delete(payload: dict):
        name = (payload.get("name") or "").strip()
        if not name or name == "invite":
            raise HTTPException(400, "Suppression interdite")
        if get_profile_manager().delete(name):
            return {"ok": True}
        raise HTTPException(404, "Profil introuvable")


# Test ad-hoc
if __name__ == "__main__":
    pm = ProfileManager()
    gc.log_event("auto", "Profils:", pm.list_profiles(), "info")
    p = pm.get_active()
    gc.log_event("auto", "Actif:", p.display_name if p else "aucun", "info")
    gc.log_event("auto", "Namespace mémoire:", pm.get_memory_namespace(), "info")