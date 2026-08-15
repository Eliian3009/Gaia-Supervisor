"""
creative.py - Narratif & Créatif M18 (Gaia-Supervisor)
Mondes persistants, roleplay, génération d'histoires, rêves
S'exécute sur Puissance (4070 Ti) avec modèles créatifs (qwen2.5:14b, nemotron-3-ultra)
"""
import sys
import time
import json
import threading
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from collections import defaultdict

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc


@dataclass
class Character:
    """Personnage persistant."""
    id: str
    name: str
    traits: List[str] = field(default_factory=list)        # ["curieux", "protecteur", "timide"]
    backstory: str = ""                                     # Histoire d'origine
    voice_style: str = "naturel"                            # Style de parole
    relationships: Dict[str, str] = field(default_factory=dict)  # {"elyra": "amie_proche"}
    inventory: List[str] = field(default_factory=list)
    location_id: str = ""
    memory: List[str] = field(default_factory=list)         # Souvenirs clés
    evolution_log: List[Dict] = field(default_factory=list) # Changements de traits/relations


@dataclass
class Location:
    """Lieu dans le monde."""
    id: str
    name: str
    description: str
    connections: Dict[str, str] = field(default_factory=dict)  # {"nord": "foret_ancienne"}
    npcs: List[str] = field(default_factory=list)              # IDs personnages présents
    items: List[str] = field(default_factory=list)
    atmosphere: str = "neutre"                                 # "mystérieux", "paisible", "tendu"


@dataclass
class WorldEvent:
    """Événement dans le monde."""
    timestamp: float
    type: str                              # "combat", "dialogue", "decouverte", "changement_etat"
    description: str
    participants: List[str] = field(default_factory=list)  # IDs personnages
    location_id: str = ""
    consequences: Dict[str, Any] = field(default_factory=dict)  # Changements d'état


@dataclass
class WorldState:
    """État complet du monde persistant."""
    locations: Dict[str, Location] = field(default_factory=dict)
    characters: Dict[str, Character] = field(default_factory=dict)
    events: List[WorldEvent] = field(default_factory=list)
    timeline: List[Dict] = field(default_factory=list)      # [{date, summary, key_events[]}]
    lore: Dict[str, Any] = field(default_factory=dict)      # factions, religions, histoire, géographie
    current_time: float = field(default_factory=time.time)
    session_id: str = ""


class NarrativeEngine:
    """Moteur narratif principal - génération histoires, roleplay, mondes persistants."""
    
    def __init__(self):
        self.model = gc.cfg("narrative_model", "qwen2.5:14b")
        self.world_state = WorldState()
        self._lock = threading.Lock()
        self._auto_save_interval = gc.cfg("narrative_auto_save_interval", 300)
        self._last_save = time.time()
        
        # Charge état existant
        self._load_world_state()
    
    def _load_world_state(self):
        """Charge WorldState depuis memory_store (RAG)."""
        try:
            from core.memory_store import search
            results = search("world_state", k=1)
            if results:
                data = json.loads(results[0]["text"])
                self.world_state = WorldState(**data)
        except Exception:
            pass  # Nouveau monde
    
    def _save_world_state(self):
        """Sauvegarde WorldState dans memory_store."""
        try:
            from core.memory_store import add
            data = asdict(self.world_state)
            text = json.dumps(data, ensure_ascii=False)
            add(text, category="world_state", weight=5.0, sujet="world_state")
        except Exception as e:
            gc.log_event("creative", f"Save world_state error: {e}", "error")
    
    # --- 1. GÉNÉRATION NARRATIVE ---
    def generate_story(self, prompt: str, genre: str = "general", length: str = "short",
                       characters: List[str] = None) -> Dict:
        """Génère une histoire complète."""
        char_ctx = ""
        if characters:
            char_data = [self.world_state.characters.get(c) for c in characters if c in self.world_state.characters]
            char_ctx = "Personnages: " + ", ".join([f"{c.name} ({', '.join(c.traits)})" for c in char_data if c])
        
        genre_prompts = {
            "sci-fi": "Science-fiction, technologie avancée, espace, IA.",
            "fantasy": "Fantasy, magie, créatures, quêtes épiques.",
            "mystery": "Mystère, enquête, indices, révélation finale.",
            "slice_of_life": "Tranche de vie, quotidien, émotions subtiles.",
            "horror": "Horreur, tension, inconnu, survie.",
            "general": "Histoire générale, libre."
        }
        
        length_tokens = {"micro": 200, "short": 800, "medium": 2000, "long": 5000}
        
        prompt_full = f"""Tu es un écrivain {genre_prompts.get(genre, genre_prompts['general'])}.
{char_ctx}

PROMPT: {prompt}

Contraintes:
- Longueur: ~{length_tokens.get(length, 800)} tokens
- Structure: exposition → conflit → résolution
- Style: immersif, montrer pas dire
- Dialogues naturels si personnages

Réponds UNIQUEMENT en JSON:
{{
  "story": "texte complet...",
  "metadata": {{"genre": "{genre}", "word_count": 0, "characters_used": {characters or []}}}
}}"""
        
        response = gc.ollama_chat([{"role": "user", "content": prompt_full}], 
                                   model=self.model, format="json", temperature=0.8,
                                   num_predict=length_tokens.get(length, 800))
        data = gc.parse_json(response)
        story = data.get("story", "")
        # Annonce la création narrative au panneau Live Créations (best-effort)
        if story:
            _publish_creation(story, "text", f"Histoire : {prompt[:48]}")
        return {
            "story": story,
            "metadata": data.get("metadata", {"genre": genre, "word_count": 0})
        }
    
    def continue_story(self, context: str, user_input: str, world_state: Dict = None) -> Dict:
        """Continue une histoire existante."""
        ws = world_state or asdict(self.world_state)
        
        prompt = f"""Continue cette histoire de façon cohérente.

CONTEXTE PRÉCÉDENT:
{context[-3000:]}

ACTION UTILISATEUR: {user_input}

MONDE ACTUEL:
- Lieu: {ws.get('location_id', 'inconnu')}
- Personnages présents: {list(ws.get('characters', {}).keys())}
- Événements récents: {ws.get('events', [])[-3:]}

Génère la suite naturelle (2-3 paragraphes). Réponds UNIQUEMENT en JSON:
{{
  "continuation": "texte...",
  "updated_world_state": {{...changements mineurs...}}
}}"""
        
        response = gc.ollama_chat([{"role": "user", "content": prompt}],
                                   model=self.model, format="json", temperature=0.7)
        data = gc.parse_json(response)
        
        # Met à jour monde si changements
        if data.get("updated_world_state"):
            with self._lock:
                for k, v in data["updated_world_state"].items():
                    if hasattr(self.world_state, k):
                        setattr(self.world_state, k, v)
        
        return {
            "continuation": data.get("continuation", ""),
            "updated_world_state": data.get("updated_world_state", {})
        }
    
    # --- 2. ROLEPLAY / PERSONNAGES ---
    def roleplay(self, character_id: str, user_message: str, world_state: Dict = None) -> Dict:
        """Dialogue avec un personnage."""
        char = self.world_state.characters.get(character_id)
        if not char:
            return {"error": f"Personnage {character_id} introuvable"}
        
        # Contexte: lieu, relations, souvenirs récents
        location = self.world_state.locations.get(char.location_id)
        rel_ctx = ", ".join([f"{k}: {v}" for k, v in char.relationships.items()])
        memory_ctx = "\n".join(char.memory[-5:]) if char.memory else "Aucun souvenir récent."
        
        prompt = f"""Tu es {char.name}, un personnage de rôle.
TRAITS: {', '.join(char.traits)}
BACKSTORY: {char.backstory or 'Aucun'}
STYLE DE PAROLE: {char.voice_style}
RELATIONS: {rel_ctx or 'Aucune'}
SOUVENIRS RÉCENTS:
{memory_ctx}

LIEU ACTUEL: {location.name if location else 'inconnu'} - {location.description if location else ''}
UTILISATEUR DIT: "{user_message}"

Réponds EN PERSONNAGE, 1-3 phrases max, style {char.voice_style}.
Réponds UNIQUEMENT en JSON:
{{
  "response": "dialogue...",
  "character_state": {{"location_id": "...", "memory_add": "...", "relationship_change": {{}}}},
  "world_changes": []
}}"""
        
        response = gc.ollama_chat([{"role": "user", "content": prompt}],
                                   model=self.model, format="json", temperature=0.8)
        data = gc.parse_json(response)
        
        # Applique changements
        with self._lock:
            if data.get("character_state"):
                cs = data["character_state"]
                if cs.get("location_id"):
                    char.location_id = cs["location_id"]
                if cs.get("memory_add"):
                    char.memory.append(f"[{time.time():.0f}] {cs['memory_add']}")
                if cs.get("relationship_change"):
                    char.relationships.update(cs["relationship_change"])
        
        return {
            "response": data.get("response", "..."),
            "character_state": data.get("character_state", {}),
            "world_changes": data.get("world_changes", [])
        }
    
    def create_character(self, name: str, traits: List[str], backstory: str = "",
                         voice_style: str = "naturel", location_id: str = "") -> Character:
        """Crée un nouveau personnage."""
        char = Character(
            id=name.lower().replace(" ", "_"),
            name=name,
            traits=traits,
            backstory=backstory,
            voice_style=voice_style,
            location_id=location_id
        )
        with self._lock:
            self.world_state.characters[char.id] = char
            if location_id and location_id in self.world_state.locations:
                self.world_state.locations[location_id].npcs.append(char.id)
        self._save_world_state()
        return char
    
    # --- 3. MONDES PERSISTANTS ---
    def create_location(self, id: str, name: str, description: str,
                        connections: Dict = None, atmosphere: str = "neutre") -> Location:
        loc = Location(id=id, name=name, description=description,
                       connections=connections or {}, atmosphere=atmosphere)
        with self._lock:
            self.world_state.locations[id] = loc
        self._save_world_state()
        return loc
    
    def add_world_event(self, event_type: str, description: str,
                        participants: List[str] = None, location_id: str = "",
                        consequences: Dict = None) -> WorldEvent:
        ev = WorldEvent(
            timestamp=time.time(),
            type=event_type,
            description=description,
            participants=participants or [],
            location_id=location_id,
            consequences=consequences or {}
        )
        with self._lock:
            self.world_state.events.append(ev)
            self.world_state.timeline.append({
                "date": time.time(),
                "summary": description[:100],
                "key_events": [event_type]
            })
        self._save_world_state()
        return ev
    
    def get_world_state(self, world_id: str = None) -> Dict:
        return asdict(self.world_state)
    
    # --- 4. ÉCRITURE ASSISTÉE ---
    def assist_writing(self, task: str, context: str = "") -> Dict:
        """Aide à l'écriture: plan, relecture, style."""
        prompts = {
            "outline": f"Plan détaillé pour: {context}. Structure: actes → chapitres → scènes.",
            "review": f"Relis et améliore: {context}. Focus: style, cohérence, pacing.",
            "pace": f"Analyse le pacing: {context}. Suggestions: accélérer/ralentir.",
            "dialogue": f"Améliore les dialogues: {context}. Naturels, distincts par personnage."
        }
        prompt = prompts.get(task, f"Aide écriture: {task} pour: {context}")
        
        response = gc.ollama_chat([{"role": "user", "content": prompt}],
                                   model=self.model, temperature=0.5)
        return {"result": response, "task": task}
    
    def export_world(self, format: str = "markdown") -> str:
        """Exporte le monde (markdown, epub, llmwiki)."""
        ws = self.world_state
        if format == "markdown":
            lines = [f"# {ws.session_id or 'Monde'}", "", f"## Lore", json.dumps(ws.lore, indent=2, ensure_ascii=False)]
            lines.append("## Locations")
            for loc in ws.locations.values():
                lines.append(f"### {loc.name} ({loc.id})")
                lines.append(loc.description)
                lines.append(f"Connexions: {loc.connections}")
            lines.append("## Characters")
            for char in ws.characters.values():
                lines.append(f"### {char.name} ({char.id})")
                lines.append(f"Traits: {', '.join(char.traits)}")
                lines.append(f"Backstory: {char.backstory}")
            lines.append("## Timeline")
            for t in ws.timeline[-20:]:
                lines.append(f"- {time.ctime(t['date'])}: {t['summary']}")
            return "\n".join(lines)
        return json.dumps(asdict(ws), indent=2, ensure_ascii=False)


# --- RÊVES (gaia_dreams integration) ---
def generate_dream(seed: str = None) -> Dict:
    """Génère un rêve via infrastructure détournée (M18)."""
    try:
        import gaia_dreams as gd
        if seed and any(w in seed.lower() for w in ("dernier", "raconte", "quoi", "dis")):
            d = gd.dream_last() or gd.dream_cycle()
        else:
            d = gd.dream_cycle()
        return {"ok": True, "text": d.get("text"), "ts": d.get("ts"), "quality": d.get("quality")}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# Singleton
_narrative_engine = None
_narrative_lock = threading.Lock()


def get_narrative_engine() -> NarrativeEngine:
    global _narrative_engine
    with _narrative_lock:
        if _narrative_engine is None:
            _narrative_engine = NarrativeEngine()
        return _narrative_engine


# Helpers
def narrative_generate(prompt: str, genre: str = "general", length: str = "short",
                       characters: List[str] = None) -> Dict:
    return get_narrative_engine().generate_story(prompt, genre, length, characters)


def narrative_continue(context: str, user_input: str, world_state: Dict = None) -> Dict:
    return get_narrative_engine().continue_story(context, user_input, world_state)


def narrative_roleplay(character_id: str, user_message: str, world_state: Dict = None) -> Dict:
    return get_narrative_engine().roleplay(character_id, user_message, world_state)


def narrative_world_state() -> Dict:
    return get_narrative_engine().get_world_state()


def narrative_export(format: str = "markdown") -> str:
    return get_narrative_engine().export_world(format)


# --- Publication sur le bus Live Créations ---
def _publish_creation(text: str, kind: str, title: str) -> None:
    """Publie une création (texte narratif) sur le bus Live Créations.

    Best-effort : écrit le texte dans <GAIA_BASE>/memory/creations et annonce
    le chemin au bus canonique. Ne doit jamais crasher l'appelant.
    """
    try:
        import gaia_common as gc
        from pathlib import Path
        import modules.creations_bus as creations_bus
        mem = Path(gc.cfg("base_memory", str(gc.GAIA_BASE) + "/memory"))
        d = mem / "creations"
        d.mkdir(parents=True, exist_ok=True)
        fname = f"creative_{int(time.time() * 1000)}.txt"
        p = d / fname
        p.write_text(text, encoding="utf-8")
        creations_bus.publish({"path": str(p), "kind": kind, "title": title})
    except Exception:
        pass


# Test ad-hoc
if __name__ == "__main__":
    ne = NarrativeEngine()
    gc.log_event("auto", "NarrativeEngine init OK", "info")
    gc.log_event("auto", f"Model: {ne.model}", "info")
    # Test generation
    r = ne.generate_story("Un robot qui rêve d'être humain", "sci-fi", "micro")
    gc.log_event("auto", f"Story: {r['story'][:100]}...", "info")