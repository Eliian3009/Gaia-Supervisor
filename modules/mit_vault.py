"""modules/mit_vault.py — MIT Public Knowledge Vault pour Gaia-OS.

Indexation, interrogation et synthèse des cours ouverts du MIT (OpenCourseWare).
Disciplines : Algorithmique (6.006), Machine Learning (6.036), Architecture (6.004),
Mathématiques & Algèbre Linéaire (18.06).
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

VAULT_DIR = Path(__file__).resolve().parent.parent / "data" / "mit_vault"
VAULT_DIR.mkdir(parents=True, exist_ok=True)

# Corpus de référence intégré des cours phares du MIT
MIT_COURSES = {
    "6.006": {
        "title": "Introduction to Algorithms",
        "dept": "EECS (Informatique)",
        "instructor": "Prof. Erik Demaine & Dr. Srini Devadas",
        "description": "Structures de données fondamentales, tri binaire, arbres AVL, graphes BFS/DFS, Dijkstra, et programmation dynamique (Bellman-Ford).",
        "topics": ["Arbres AVL", "Programmation Dynamique", "Dijkstra", "Hachage", "Tri Rapide"],
        "sample_excerpt": "Theorem: AVL Tree insert and delete operations take O(log n) time. Proof: The height difference (balance factor) between left and right subtrees is at most 1 at every node. Rotations restore balance in O(1) time per level.",
        "code_example": "def avl_balance_factor(node):\n    return height(node.left) - height(node.right)"
    },
    "6.036": {
        "title": "Introduction to Machine Learning",
        "dept": "EECS (Intelligence Artificielle)",
        "instructor": "Prof. Leslie Kaelbling & Prof. Tomás Lozano-Pérez",
        "description": "Apprentissage supervisé et non-supervisé, descente de gradient stochastique, réseaux de neurones profonds, rétropropagation et fonctions de coût.",
        "topics": ["Perceptron", "Descente de Gradient (SGD)", "Réseaux Convolutifs (CNN)", "Régularisation L2"],
        "sample_excerpt": "Definition: Stochastic Gradient Descent (SGD) updates parameters theta at step t using a single training example: theta_{t+1} = theta_t - eta * grad(Loss(x_i, y_i; theta_t)).",
        "code_example": "def sgd_step(theta, x, y, lr):\n    grad = compute_gradient(theta, x, y)\n    return theta - lr * grad"
    },
    "18.06": {
        "title": "Linear Algebra",
        "dept": "Mathematics (Mathématiques appliquées)",
        "instructor": "Prof. Gilbert Strang",
        "description": "Espaces vectoriels, projection orthogonale, décomposition en valeurs singulières (SVD), diagonalisation et valeurs propres.",
        "topics": ["Quatre Sous-Espaces Fondamentaux", "Décomposition SVD", "Gram-Schmidt", "Valeurs Propres"],
        "sample_excerpt": "The Fundamental Theorem of Linear Algebra: The row space and nullspace of matrix A are orthogonal complements in R^n. Dimension of row space equals rank(A).",
        "code_example": "import numpy as np\ndef svd_decompose(A):\n    U, S, Vt = np.linalg.svd(A)\n    return U, S, Vt"
    },
    "6.004": {
        "title": "Computation Structures",
        "dept": "EECS (Architecture & Systèmes)",
        "instructor": "Prof. Chris Terman",
        "description": "Portes logiques CMOS, architecture processeur RISC-V, hiérarchie de mémoire cache et pipeline d'instructions.",
        "topics": ["Logique Combinatoire", "Architecture RISC-V", "Mémoire Cache L1/L2", "Pipeline 5 Étages"],
        "sample_excerpt": "Cache Miss Penalty: Average Memory Access Time (AMAT) = Hit Time + (Miss Rate * Miss Penalty). Multi-level caches bridge the CPU-DRAM speed gap.",
        "code_example": "def amat(hit_time, miss_rate, miss_penalty):\n    return hit_time + (miss_rate * miss_penalty)"
    }
}


class MITVaultEngine:
    """Moteur de recherche sémantique et académique sur le corpus MIT."""

    def __init__(self):
        self._corpus = MIT_COURSES

    def list_courses(self) -> List[Dict[str, Any]]:
        """Retourne la liste des cours disponibles."""
        return [
            {
                "id": cid,
                "title": data["title"],
                "dept": data["dept"],
                "instructor": data["instructor"],
                "description": data["description"],
                "topics_count": len(data["topics"])
            }
            for cid, data in self._corpus.items()
        ]

    def get_course_details(self, course_id: str) -> Dict[str, Any]:
        """Retourne les détails complets d'un cours."""
        return self._corpus.get(course_id, {})

    def search(self, query: str) -> List[Dict[str, Any]]:
        """Recherche hybride lexicale (mots-clés/concepts) dans le savoir MIT."""
        q = query.lower()
        results = []
        for cid, data in self._corpus.items():
            relevance = 0
            match_snippets = []
            
            # Match dans le titre ou l'identifiant
            if q in cid.lower() or q in data["title"].lower():
                relevance += 40
                match_snippets.append(f"Titre : {data['title']}")
                
            # Match dans la description
            if q in data["description"].lower():
                relevance += 20
                match_snippets.append(data["description"])
                
            # Match dans les thèmes
            for t in data["topics"]:
                if q in t.lower() or t.lower() in q:
                    relevance += 30
                    match_snippets.append(f"Thème exact : {t}")
                    
            # Match dans l'extrait scientifique
            if q in data["sample_excerpt"].lower():
                relevance += 35
                match_snippets.append(f"Preuve formelle : {data['sample_excerpt']}")

            if relevance > 0:
                results.append({
                    "course_id": cid,
                    "title": data["title"],
                    "dept": data["dept"],
                    "relevance": min(100, relevance),
                    "snippet": match_snippets[0] if match_snippets else data["description"],
                    "excerpt": data["sample_excerpt"],
                    "code": data["code_example"]
                })
                
        # Tri par pertinence
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return results

    def generate_quiz(self, course_id: str) -> List[Dict[str, str]]:
        """Génère un quiz de révision certifié MIT sur le cours choisi."""
        course = self._corpus.get(course_id, self._corpus["6.006"])
        if course_id == "6.006":
            return [
                {
                    "q": "Quelle est la complexité temporelle pire cas de la recherche dans un arbre AVL de n nœuds ?",
                    "choices": ["A) O(1)", "B) O(log n)", "C) O(n)", "D) O(n log n)"],
                    "answer": "B",
                    "explanation": "L'arbre AVL maintient un facteur d'équilibrage de |h_L - h_R| <= 1, garantissant une hauteur maximale strictement en O(log n)."
                },
                {
                    "q": "Quel algorithme de plus court chemin gère nativement les poids d'arêtes négatifs sans cycle absorbant ?",
                    "choices": ["A) Dijkstra", "B) Bellman-Ford", "C) BFS", "D) Prim"],
                    "answer": "B",
                    "explanation": "Bellman-Ford relaxe toutes les arêtes V-1 fois et détecte les cycles absorbants, là où Dijkstra échoue."
                }
            ]
        elif course_id == "18.06":
            return [
                {
                    "q": "Quel est le produit des valeurs singulières non nulles d'une matrice A inversible ?",
                    "choices": ["A) La trace de A", "B) La valeur absolue du déterminant |det(A)|", "C) Zéro", "D) Le rang de A"],
                    "answer": "B",
                    "explanation": "Le produit des valeurs singulières est égal au déterminant de la matrice pour toute matrice carrée inversible."
                }
            ]
        else:
            return [
                {
                    "q": "Dans la descente de gradient stochastique (SGD), quelle quantité détermine la taille du pas d'ajustement ?",
                    "choices": ["A) Le taux d'apprentissage (learning rate)", "B) Le batch size", "C) La fonction de perte", "D) Le nombre d'époques"],
                    "answer": "A",
                    "explanation": "Le taux d'apprentissage (eta) pondère directement le gradient de la perte."
                }
            ]


# Instance singleton
mit_vault = MITVaultEngine()
