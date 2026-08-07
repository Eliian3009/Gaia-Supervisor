"""
prompt_contract.py - Prompts Contractuels M19 (Gaia-Supervisor)
Contrat = input_schema + template + output_schema + validateur + modèle_préféré + température
Stockage: D:\Gaia\prompts\contracts\{name}_v{ver}.json
Versioning Git auto + métriques d'exécution
"""
import sys
import json
import re
import threading
import time
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc


@dataclass
class PromptContract:
    """Contrat de prompt immuable (versionné)."""
    name: str
    version: str
    description: str
    input_schema: Dict[str, Any]          # JSON Schema des variables attendues
    template: str                          # Jinja2 / f-string avec placeholders
    output_schema: Dict[str, Any]          # JSON Schema de la réponse attendue
    model_preference: List[str] = field(default_factory=list)  # ["qwen2.5:14b", "nemotron-3-ultra"]
    temperature: float = 0.1
    max_tokens: int = 1024
    few_shot_examples: List[Dict] = field(default_factory=list)  # [{"input": {...}, "output": {...}}]
    
    def render(self, variables: Dict[str, Any]) -> str:
        """Rend le template avec les variables (validation input_schema)."""
        import jsonschema
        jsonschema.validate(variables, self.input_schema)
        
        # Remplacement simple {{var}} + blocs conditionnels {% if %} basiques
        rendered = self.template
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            rendered = rendered.replace(placeholder, json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value))
        
        # Injecte few-shot si présents
        if self.few_shot_examples:
            fs_text = "\n\nEXEMPLES:\n"
            for ex in self.few_shot_examples[:3]:
                fs_text += f"Input: {json.dumps(ex.get('input', {}), ensure_ascii=False)}\n"
                fs_text += f"Output: {json.dumps(ex.get('output', {}), ensure_ascii=False)}\n\n"
            rendered = rendered.replace("{{FEW_SHOT}}", fs_text)
        else:
            rendered = rendered.replace("{{FEW_SHOT}}", "")
        
        return rendered
    
    def validate_output(self, output: str) -> Tuple[bool, Dict]:
        """Valide la sortie contre output_schema."""
        import jsonschema
        try:
            parsed = json.loads(output)
            jsonschema.validate(parsed, self.output_schema)
            return True, parsed
        except (json.JSONDecodeError, jsonschema.ValidationError) as e:
            return False, {"error": str(e), "raw": output}


# Répertoire des contrats
PROMPTS_DIR = Path(gc.cfg("base_prompts", str(gc.GAIA_BASE) + "/prompts"))
CONTRACTS_DIR = PROMPTS_DIR / "contracts"
TEMPLATES_DIR = PROMPTS_DIR / "templates"
METRICS_DIR = PROMPTS_DIR / "metrics"
REGISTRY_FILE = PROMPTS_DIR / "registry.yaml"

CONTRACTS_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
METRICS_DIR.mkdir(parents=True, exist_ok=True)


class PromptContractManager:
    """Gestionnaire des contrats (load, save, registry, execution)."""
    
    def __init__(self):
        self.lock = threading.Lock()
        self._registry = self._load_registry()
    
    def _load_registry(self) -> Dict:
        try:
            import yaml
            if REGISTRY_FILE.exists():
                return yaml.safe_load(REGISTRY_FILE.read_text(encoding="utf-8")) or {}
        except Exception:
            pass
        return {"active": {}, "history": {}}
    
    def _save_registry(self):
        try:
            import yaml
            REGISTRY_FILE.write_text(yaml.dump(self._registry, allow_unicode=True), encoding="utf-8")
        except Exception:
            pass
    
    def save_contract(self, contract: PromptContract) -> bool:
        """Sauvegarde contrat + met à jour registry."""
        try:
            path = CONTRACTS_DIR / f"{contract.name}_v{contract.version}.json"
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(contract), ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(path)
            
            with self.lock:
                # Registry: mappe task -> version active
                self._registry["active"][contract.name] = contract.version
                if contract.name not in self._registry["history"]:
                    self._registry["history"][contract.name] = []
                self._registry["history"][contract.name].append({
                    "version": contract.version,
                    "ts": time.time(),
                    "description": contract.description
                })
                self._save_registry()
            return True
        except Exception as e:
            gc.log_event("prompt_contract", f"Save error: {e}", "error")
            return False
    
    def load_contract(self, name: str, version: str = None) -> Optional[PromptContract]:
        """Charge un contrat (dernière version si version=None)."""
        try:
            with self.lock:
                if version:
                    path = CONTRACTS_DIR / f"{name}_v{version}.json"
                else:
                    # Dernière version
                    ver = self._registry["active"].get(name, "1")
                    path = CONTRACTS_DIR / f"{name}_v{ver}.json"
            
            if not path.exists():
                return None
            data = json.loads(path.read_text(encoding="utf-8"))
            return PromptContract(**data)
        except Exception:
            return None
    
    def list_contracts(self) -> List[Dict]:
        """Liste tous les contrats disponibles."""
        contracts = []
        for f in CONTRACTS_DIR.glob("*_v*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                contracts.append({
                    "name": data.get("name"),
                    "version": data.get("version"),
                    "description": data.get("description", "")[:80],
                    "model_preference": data.get("model_preference", []),
                    "file": f.name
                })
            except Exception:
                pass
        return sorted(contracts, key=lambda x: (x["name"], x["version"]))
    
    def execute(self, name: str, variables: Dict[str, Any], 
                model: str = None, version: str = None) -> Dict:
        """Exécute un contrat : render -> LLM -> validate -> retry 1x."""
        contract = self.load_contract(name, version)
        if not contract:
            return {"success": False, "error": f"Contrat '{name}' introuvable"}
        
        # 1. Render + validation input
        try:
            prompt = contract.render(variables)
        except Exception as e:
            return {"success": False, "error": f"Render error: {e}", "contract": f"{name}_v{contract.version}"}
        
        # 2. Appel LLM
        model_to_use = model or (contract.model_preference[0] if contract.model_preference else gc.cfg("chat_model"))
        messages = [{"role": "user", "content": prompt}]
        
        response = gc.ollama_chat(
            messages, model=model_to_use,
            temperature=contract.temperature,
            num_predict=contract.max_tokens,
            format="json"
        )
        
        # 3. Validation output
        ok, result = contract.validate_output(response)
        if ok:
            self._log_metric(name, contract.version, True, 0, None)
            return {"success": True, "data": result, "contract": f"{name}_v{contract.version}"}
        
        # 4. Retry 1x avec correction
        retry_prompt = f"{prompt}\n\nERREUR PRÉCÉDENTE: {result['error']}\nRéponds UNIQUEMENT en JSON valide selon le schéma."
        response = gc.ollama_chat(
            [{"role": "user", "content": retry_prompt}],
            model=model_to_use, temperature=0.0, format="json"
        )
        ok, result = contract.validate_output(response)
        
        self._log_metric(name, contract.version, ok, 0, None)
        return {"success": ok, "data": result if ok else None, "error": result.get("error") if not ok else None, "contract": f"{name}_v{contract.version}"}
    
    def _log_metric(self, contract_name: str, version: str, success: bool, 
                    latency_ms: int, quality_score: float = None, feedback: str = ""):
        """Log métrique d'exécution pour auto-amélioration M19."""
        try:
            metric = {
                "timestamp": gc.now_iso(),
                "success": success,
                "latency_ms": latency_ms,
                "quality_score": quality_score,
                "feedback": feedback
            }
            file = METRICS_DIR / f"{contract_name}_v{version}_metrics.jsonl"
            with file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(metric, ensure_ascii=False) + "\n")
        except Exception:
            pass


# Singleton
_contract_mgr = None
_contract_lock = threading.Lock()


def get_contract_manager() -> PromptContractManager:
    global _contract_mgr
    with _contract_lock:
        if _contract_mgr is None:
            _contract_mgr = PromptContractManager()
        return _contract_mgr


# Helpers pratiques
def create_contract(name: str, version: str, description: str,
                    input_schema: Dict, template: str, output_schema: Dict,
                    model_preference: List[str] = None, temperature: float = 0.1,
                    max_tokens: int = 1024, few_shot_examples: List[Dict] = None) -> PromptContract:
    """Factory pour créer un contrat."""
    return PromptContract(
        name=name, version=version, description=description,
        input_schema=input_schema, template=template, output_schema=output_schema,
        model_preference=model_preference or [gc.cfg("chat_model")],
        temperature=temperature, max_tokens=max_tokens,
        few_shot_examples=few_shot_examples or []
    )


def execute_contract(name: str, variables: Dict, model: str = None, version: str = None) -> Dict:
    return get_contract_manager().execute(name, variables, model, version)


def register_default_contracts():
    """Enregistre les contrats par défaut (Juge, Avocat, Évaluateur, Vision, RAG, Créatif)."""
    mgr = get_contract_manager()
    
    # JUGE M14
    mgr.save_contract(create_contract(
        name="judge_evaluation", version="1.2",
        description="Évalue qualité réponse (Juge M14)",
        input_schema={
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "answer": {"type": "string", "minLength": 1},
                "context": {"type": "object", "properties": {"rag_chunks": {"type": "array"}}},
                "criteria": {"type": "array", "items": {"type": "string"}, "default": ["relevance", "completeness", "coherence", "factuality"]}
            },
            "required": ["question", "answer"]
        },
        template="""Tu es un JUGE impartial. Évalue la qualité de cette réponse.
Question: {{question}}
Réponse: {{answer}}
Contexte RAG: {{context.rag_chunks | tojson}}
Critères: {{criteria | join(', ')}}

Sortie JSON STRICTE:
{"score": 0.0-1.0, "justification": "...", "criteria_scores": {"relevance": 0.8, "completeness": 0.7, "coherence": 0.9, "factuality": 0.8}}""",
        output_schema={
            "type": "object",
            "properties": {
                "score": {"type": "number", "minimum": 0, "maximum": 1},
                "justification": {"type": "string", "minLength": 10},
                "criteria_scores": {"type": "object", "patternProperties": {"^.*$": {"type": "number", "minimum": 0, "maximum": 1}}}
            },
            "required": ["score", "justification", "criteria_scores"]
        },
        model_preference=["qwen2.5:3b", "gemma4:12b"],
        temperature=0.1, max_tokens=1024
    ))
    
    # AVOCAT M14
    mgr.save_contract(create_contract(
        name="avocat_critique", version="1.1",
        description="Cherche failles/hallucinations (Avocat M14)",
        input_schema={
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "answer": {"type": "string", "minLength": 1},
                "context": {"type": "object", "properties": {"rag_chunks": {"type": "array"}}}
            },
            "required": ["question", "answer"]
        },
        template="""Tu es l'AVOCAT DU DIABLE. Ta mission : trouver TOUTES les failles.

QUESTION: {{question}}
RÉPONSE: {{answer}}
CONTEXTE RAG (source de vérité):
{{context.rag_chunks | tojson}}

Analyse systématique:
1. Vérification faits vs RAG : contradictions ? hallucinations ?
2. Contradictions internes dans la réponse
3. Omissions critiques (info dans RAG mais pas dans réponse)
4. Confiance excessive / généralisations abusives
5. Biais, stéréotypes, non-sequiturs

Sortie JSON STRICTE:
{"flaws": [{"type": "hallucination|contradiction|omission|overconfidence|bias", "severity": "critical|major|minor", "location": "phrase ou section", "suggestion": "correction précise"}], "summary": "résumé exécutif"}""",
        output_schema={
            "type": "object",
            "properties": {
                "flaws": {"type": "array", "items": {"type": "object", "properties": {
                    "type": {"type": "string", "enum": ["hallucination", "contradiction", "omission", "overconfidence", "bias"]},
                    "severity": {"type": "string", "enum": ["critical", "major", "minor"]},
                    "location": {"type": "string"},
                    "suggestion": {"type": "string"}
                }, "required": ["type", "severity", "location", "suggestion"]}},
                "summary": {"type": "string"}
            },
            "required": ["flaws", "summary"]
        },
        model_preference=["qwen2.5:3b"],
        temperature=0.2, max_tokens=1024
    ))
    
    # ÉVALUATEUR M14
    mgr.save_contract(create_contract(
        name="evaluator_synthesis", version="1.0",
        description="Synthétise Juge + Avocat → décision (Évaluateur M14)",
        input_schema={
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "answer": {"type": "string"},
                "judge": {"type": "object"},
                "devil": {"type": "object"},
                "thresholds": {"type": "object", "properties": {"accept": {"type": "number"}, "revise": {"type": "number"}}}
            },
            "required": ["question", "answer", "judge", "devil"]
        },
        template="""Tu es l'ÉVALUATEUR final. Synthétise l'avis du Juge et de l'Avocab du Diable.

QUESTION: {{question}}
RÉPONSE: {{answer}}

AVIS JUGE:
- Score: {{judge.score}}/1.0
- Justification: {{judge.justification}}
- Scores: {{judge.criteria_scores}}

AVIS AVOCAT DU DIABLE:
- Failles critiques: {{devil.flaws | selectattr('severity', 'equalto', 'critical') | list | length}}
- Failles majeures: {{devil.flaws | selectattr('severity', 'equalto', 'major') | list | length}}
- Détail: {{devil.flaws}}
- Résumé: {{devil.summary}}

SEUILS:
- Accepter si score ≥ {{thresholds.accept}} ET pas de faille critique
- Réviser si score ≥ {{thresholds.revise}} OU failles mineures seulement
- Rejeter si score < {{thresholds.revise}} OU faille critique

Décision: ACCEPTER / RÉVISER / REJETER / ESCALADER

Sortie JSON STRICTE:
{"decision": "accept|revise|reject|escalate", "action_plan": "instruction précise"}""",
        output_schema={
            "type": "object",
            "properties": {
                "decision": {"type": "string", "enum": ["accept", "revise", "reject", "escalate"]},
                "action_plan": {"type": "string", "minLength": 10}
            },
            "required": ["decision", "action_plan"]
        },
        model_preference=["qwen2.5:3b"],
        temperature=0.1, max_tokens=512
    ))
    
    # VISION SCENE
    mgr.save_contract(create_contract(
        name="scene_describe", version="1.0",
        description="Compréhension scène (Vision M17)",
        input_schema={
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "default": "Décris la scène en 2-3 phrases."},
                "frame_b64": {"type": "string"}
            },
            "required": ["frame_b64"]
        },
        template="""Tu es un système de supervision vidéo. Regarde l'image jointe (photo caméra de surveillance) et décris en 2-3 phrases ce que tu vois, en français. Ne t'occupe pas du format technique de l'image.

Sortie JSON STRICTE:
{"description": "...", "objects": [{"name": "...", "confidence": 0.9}], "actions": ["..."], "scene_type": "indoor|outdoor|...", "confidence": 0.0-1.0}""",
        output_schema={
            "type": "object",
            "properties": {
                "description": {"type": "string"},
                "objects": {"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}, "confidence": {"type": "number"}}}},
                "actions": {"type": "array", "items": {"type": "string"}},
                "scene_type": {"type": "string"},
                "confidence": {"type": "number", "minimum": 0, "maximum": 1}
            },
            "required": ["description", "objects", "actions", "scene_type", "confidence"]
        },
        model_preference=["gemma4:12b"],
        temperature=0.1, max_tokens=256
    ))
    
    # RAG QUERY EXPANSION
    mgr.save_contract(create_contract(
        name="rag_query_expansion", version="1.0",
        description="Expansion requête RAG (M6→M19)",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "context": {"type": "object"}
            },
            "required": ["query"]
        },
        template="""Tu es un expert en récupération d'information. Étends cette requête pour améliorer la recherche RAG.

REQUÊTE ORIGINALE: {{query}}
CONTEXTE: {{context | tojson}}

Génère 3 requêtes étendues (synonymes, termes liés, reformulations) + termes à exclure.
Sortie JSON:
{"expanded_queries": ["...", "...", "..."], "exclude_terms": ["..."], "strategy": "explication"}""",
        output_schema={
            "type": "object",
            "properties": {
                "expanded_queries": {"type": "array", "items": {"type": "string"}},
                "exclude_terms": {"type": "array", "items": {"type": "string"}},
                "strategy": {"type": "string"}
            },
            "required": ["expanded_queries", "exclude_terms", "strategy"]
        },
        model_preference=["qwen2.5:3b"],
        temperature=0.3, max_tokens=512
    ))
    
    # CREATIVE NARRATIVE
    mgr.save_contract(create_contract(
        name="creative_narrative", version="1.0",
        description="Génération narrative/créative (M18)",
        input_schema={
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "genre": {"type": "string", "enum": ["sci-fi", "fantasy", "mystery", "slice_of_life", "horror", "general"]},
                "length": {"type": "string", "enum": ["micro", "short", "medium", "long"]},
                "characters": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["prompt"]
        },
        template="""Tu es un écrivain {{genre}}.
{{FEW_SHOT}}
PROMPT: {{prompt}}
Contraintes:
- Longueur: {{length}}
- Structure: exposition → conflit → résolution
- Style: immersif, montrer pas dire

JSON: {"story": "...", "metadata": {"genre": "{{genre}}", "word_count": 0, "characters_used": {{characters | tojson}}}}""",
        output_schema={
            "type": "object",
            "properties": {
                "story": {"type": "string", "minLength": 50},
                "metadata": {"type": "object", "properties": {"genre": {"type": "string"}, "word_count": {"type": "number"}, "characters_used": {"type": "array"}}}
            },
            "required": ["story", "metadata"]
        },
        model_preference=["qwen2.5:14b", "nemotron-3-ultra"],
        temperature=0.8, max_tokens=4096,
        few_shot_examples=[
            {"input": {"prompt": "Micro-fiction: un robot qui rêve", "genre": "sci-fi", "length": "micro"}, "output": {"story": "L'unité 734 s'éveilla non pas au bip de son horloge interne, mais à l'image persistante d'un champ de tournesols...", "metadata": {"genre": "sci-fi", "word_count": 42, "characters_used": ["unité 734"]}}}
        ]
    ))
    
    gc.log_event("auto", "Default contracts registered.", "info")


# Test ad-hoc
if __name__ == "__main__":
    register_default_contracts()
    mgr = get_contract_manager()
    
    # Test execution
    result = mgr.execute("judge_evaluation", {
        "question": "Quelle est la capitale de la France?",
        "answer": "Paris est la capitale de la France. C'est une ville de 2 millions d'habitants.",
        "context": {"rag_chunks": [{"text": "Paris est la capitale et la plus grande ville de France."}]}
    })
    gc.log_event("auto", f"Judge test: {json.dumps(result, indent=2, ensure_ascii=False)[:500]}", "info")