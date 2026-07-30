"""
auto_eval.py - Auto-évaluation multi-agents M14 : Juge + Avocat du Diable + Évaluateur
Inspiré du pattern chelmooz/rag-multi-agent-cluster + skill gaia-multi-agent-evaluation.
"""
import json
import gaia_common as gc
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class Decision(Enum):
    ACCEPT = "accept"
    REVISE = "revise"
    REJECT = "reject"
    ESCALATE = "escalate"


@dataclass
class JudgeResult:
    score: float  # 0.0 - 1.0
    justification: str
    criteria_scores: Dict[str, float] = field(default_factory=dict)  # relevance, completeness, coherence, factuality


@dataclass
class DevilResult:
    flaws: List[Dict[str, Any]]  # [{"type": "hallucination|contradiction|omission|overconfidence", "severity": "critical|major|minor", "location": "...", "suggestion": "..."}]
    summary: str


@dataclass
class EvaluationResult:
    decision: Decision
    judge: JudgeResult
    devil: DevilResult
    action_plan: str  # Ce qu'il faut faire : "accept", "retry with focus on X", "escalate to human"


class AutoEvaluator:
    """
    Orchestre les 3 agents d'évaluation en parallèle (Juge + Avocat) puis synthétise (Évaluateur).
    Utilise des prompts contractuels (schemas JSON stricts) via gaia_common.ollama_chat(format='json').
    """
    
    def __init__(self):
        self.judge_model = gc.cfg("auto_eval_judge_model", "qwen2.5:3b")
        self.devil_model = gc.cfg("auto_eval_devil_model", "qwen2.5:3b")
        self.synth_model = gc.cfg("auto_eval_synth_model", "qwen2.5:3b")
        self.threshold_accept = gc.cfg("auto_eval_threshold_accept", 0.75)
        self.threshold_revise = gc.cfg("auto_eval_threshold_revise", 0.50)
        self.max_iterations = gc.cfg("auto_eval_max_iterations", 3)
    
    def evaluate(self, question: str, answer: str, context: Dict[str, Any] = None) -> EvaluationResult:
        """Pipeline complet : Juge + Avocat (parallèle) → Évaluateur."""
        ctx = context or {}
        rag_chunks = ctx.get("rag_chunks", [])
        
        # 1. JUGE : Évalue la qualité
        judge = self._judge_quality(question, answer, rag_chunks, ctx.get("criteria"))
        
        # 2. AVOCAT DU DIABLE : Cherche failles
        devil = self._devil_advocate(question, answer, rag_chunks)
        
        # 3. ÉVALUATEUR : Synthétise → décision
        result = self._synthesize(judge, devil, question, answer)
        
        # Log pour apprentissage continu (M19)
        gc.log_event("auto_eval", f"decision={result.decision.value} score={judge.score:.2f} flaws={len(devil.flaws)}", "info")
        
        return result
    
    def _judge_quality(self, question: str, answer: str, rag_chunks: List, criteria: List[str] = None) -> JudgeResult:
        """Agent JUGE : score qualité + justification structurée."""
        criteria = criteria or ["relevance", "completeness", "coherence", "factuality"]
        rag_text = "\n".join([f"- {c.get('text', '')[:200]}" for c in rag_chunks[:3]]) if rag_chunks else "Aucun contexte RAG"
        
        prompt = f"""Tu es un JUGE impartial. Réponds UNIQUEMENT en JSON valide.

QUESTION: {question}
REPONSE: {answer}
CONTEXTE RAG:
{rag_text}
CRITERES: {", ".join(criteria)}

JSON STRICTE:
{{"score": 0.0-1.0, "justification": "analyse...", "criteria_scores": {{"relevance": 0.8, "completeness": 0.7, "coherence": 0.9, "factuality": 0.8}}}}"""
        
        response = gc.ollama_chat([{'role': 'user', 'content': prompt}], model=self.judge_model, format="json", temperature=0.1, num_predict=1024)
        data = gc.parse_json(response)
        
        return JudgeResult(
            score=float(data.get("score", 0.0)),
            justification=data.get("justification", ""),
            criteria_scores=data.get("criteria_scores", {})
        )
    
    def _devil_advocate(self, question: str, answer: str, rag_chunks: List) -> DevilResult:
        """Agent AVOCAT DU DIABLE : cherche activement failles, hallucinations, biais."""
        rag_text = "\n".join([f"- {c.get('text', '')[:300]}" for c in rag_chunks[:5]]) if rag_chunks else "Aucun contexte RAG"
        
        prompt = f"""Tu es l'AVOCAT DU DIABLE. Ta mission : trouver TOUTES les failles de cette réponse.

QUESTION: {question}
REPONSE: {answer}
CONTEXTE RAG (source de vérité):
{rag_text}

Analyse systématique :
1. Vérification faits vs RAG : contradictions ? hallucinations ?
2. Contradictions internes dans la réponse
3. Omissions critiques (info dans RAG mais pas dans réponse)
4. Confiance excessive / généralisations abusives
5. Biais, stéréotypes, non-sequiturs

Sortie JSON STRICTE:
{{
  "flaws": [
    {{"type": "hallucination|contradiction|omission|overconfidence|bias", "severity": "critical|major|minor", "location": "phrase ou section concernée", "suggestion": "correction précise"}},
    ...
  ],
  "summary": "résumé exécutif des failles trouvées"
}}"""
        
        response = gc.ollama_chat([{'role': 'user', 'content': prompt}], model=self.devil_model, format="json", temperature=0.2, num_predict=1024)
        data = gc.parse_json(response)
        
        return DevilResult(
            flaws=data.get("flaws", []),
            summary=data.get("summary", "")
        )
    
    def _synthesize(self, judge: JudgeResult, devil: DevilResult, question: str, answer: str) -> EvaluationResult:
        """Agent ÉVALUATEUR : synthétise Juge + Avocat → décision finale."""
        critical_flaws = [f for f in devil.flaws if f.get("severity") == "critical"]
        major_flaws = [f for f in devil.flaws if f.get("severity") == "major"]
        
        prompt = f"""Tu es l'ÉVALUATEUR final. Synthétise l'avis du Juge et de l'Avocab du Diable.

QUESTION: {question}
REPONSE: {answer}

AVIS JUGE:
- Score global: {judge.score:.2f}/1.0
- Justification: {judge.justification}
- Scores par critère: {judge.criteria_scores}

AVIS AVOCAT DU DIABLE:
- Failles critiques: {len(critical_flaws)}
- Failles majeures: {len(major_flaws)}
- Détail: {devil.flaws}
- Résumé: {devil.summary}

SEUILS CONFIGURÉS:
- Accepter si score ≥ {self.threshold_accept} ET pas de faille critique
- Réviser si score ≥ {self.threshold_revise} OU failles mineures seulement
- Rejeter si score < {self.threshold_revise} OU faille critique

Décision : ACCEPTER / RÉVISER / REJETER / ESCALADER

Sortie JSON STRICTE:
{{
  "decision": "accept|revise|reject|escalate",
  "action_plan": "instruction précise pour la suite (ex: 'accepter', 'réviser en corrigent X', 'rejeter et relancer avec prompt Y', 'escalader vers humain')
}}"""
        
        response = gc.ollama_chat([{'role': 'user', 'content': prompt}], model=self.synth_model, format="json", temperature=0.1, num_predict=512)
        data = gc.parse_json(response)
        
        decision_str = data.get("decision", "revise").lower()
        decision_map = {
            "accept": Decision.ACCEPT,
            "revise": Decision.REVISE,
            "reject": Decision.REJECT,
            "escalate": Decision.ESCALATE
        }
        
        return EvaluationResult(
            decision=decision_map.get(decision_str, Decision.REVISE),
            judge=judge,
            devil=devil,
            action_plan=data.get("action_plan", "réviser")
        )


# Instance globale
_auto_evaluator = None


def get_auto_evaluator() -> AutoEvaluator:
    global _auto_evaluator
    if _auto_evaluator is None:
        _auto_evaluator = AutoEvaluator()
    return _auto_evaluator


# Test ad-hoc
if __name__ == "__main__":
    ev = get_auto_evaluator()
    result = ev.evaluate(
        question="Quelle est la capitale de la France ?",
        answer="Paris est la capitale de la France. C'est une ville de 2 millions d'habitants.",
        context={"rag_chunks": [{"text": "Paris est la capitale et la plus grande ville de France."}]}
    )
    gc.log_event("auto", f"Décision: {result.decision.value}", "info")
    gc.log_event("auto", f"Score Juge: {result.judge.score:.2f}", "info")
    gc.log_event("auto", f"Failles: {len(result.devil.flaws)}", "info")
    gc.log_event("auto", f"Plan: {result.action_plan}", "info")