"""
face_config.py - Configuration centralisee du moteur facial (offline).

Permet de fixer le seuil de similarite COS_MATCH SANS toucher a face_engine.py
(en cours de verification). Valeur validee empiriquement par le test T12
(run elargi 24/24) : 0.60 separe proprement bruit (0.5424) et miroir/pose (0.8781).

On garde 0.55 par defaut pour ne pas changer le comportement en cours de
verif ; la valeur RECOMMANDEE (0.60) est documentee et testable via T13.
"""
# Seuil ACTUEL dans face_engine.py (a ne pas devancer tant que 'unverified')
COS_MATCH_CURRENT = 0.55
# Seuil RECOMMANDE (valide par T12) : a appliquer quand face_engine.py sera 'vert'
COS_MATCH_RECOMMENDED = 0.60


def recommended_threshold():
    """Retourne le seuil de similarite recommande (0.60, valide par T12)."""
    return COS_MATCH_RECOMMENDED


def is_recommended_applied(engine_cos_match: float) -> bool:
    """True si le seuil utilise dans face_engine correspond a la recommandation."""
    return abs(engine_cos_match - COS_MATCH_RECOMMENDED) < 1e-6
