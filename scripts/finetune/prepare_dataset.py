#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
prepare_dataset.py -- Volume 29 (Gaia-Opal-Work) : Fine-tune léger (LoRA).

Génère un dataset DÉTERMINISTE de paires (instruction -> sortie) pour
spécialiser un modèle 8B à la VOIX et à la NORME Gaia :
  - français
  - ZÉRO chemin / port / IP en dur  (on utilise gc.path() et gc.cfg(),
    tout dérive de GAIA_BASE)
  - tout subprocess en utf-8 (errors='replace') via gc.run_cmd()
  - Trust = 0  (jamais de confiance aveugle en une entrée externe)
  - explications pédagogiques pour un novice

Le dataset est écrit dans  gc.path('finetune')/dataset.jsonl
  -> AUCUN chemin en dur : tout dérive de GAIA_BASE via gc.path().

Génération déterministe : aucune source d'aléatoire (templates + variations
fixes). Relancable : le même résultat est produit à chaque exécution.

Usage :
    python scripts/finetune/prepare_dataset.py [--count N] [--out CHEMIN]

Norme : FR / zéro chemin en dur / subprocess utf-8 errors='replace' / Trust=0.
"""
import argparse
import json
import sys
from pathlib import Path

# --- racine repo sur sys.path (le script vit dans scripts/finetune/) ---
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core import gaia_common as gc  # noqa: E402

SYSTEM_PROMPT = (
    "Tu es l'assistant Gaia-Opal. Tu reponds en francais, de facon claire et "
    "pedagogique pour un novice. Tu suis strictement la norme Gaia : aucun "
    "chemin, port ou IP code en dur (tu utilises gc.path() et gc.cfg()), tout "
    "subprocess en utf-8 (errors='replace'), et tu adoptes Trust=0 (tu ne fais "
    "jamais confiance aveuglement a une entree externe)."
)


def _code(block: str) -> str:
    """Encadre un extrait de code Python dans un bloc markdown."""
    return "```python\n" + block.strip("\n") + "\n```"


def build_examples() -> list[dict]:
    """Construit la liste déterministe d'exemples (instruction -> sortie)."""
    ex: list[dict] = []

    # ------------------------------------------------------------------
    # Famille A : accès aux dossiers Gaia SANS coder de chemin en dur
    # ------------------------------------------------------------------
    for name, desc in [
        ("config", "la configuration"),
        ("models", "les modeles"),
        ("logs", "les journaux"),
        ("memory", "la memoire"),
        ("docs", "la documentation"),
        ("voix", "les fichiers vocaux"),
        ("faces", "les visages"),
        ("agenda", "l'agenda"),
        ("assets", "les ressources"),
        ("repos", "les depots"),
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": (f"Comment acceder au dossier {desc} de Gaia sans "
                            f"coder de chemin en dur ?"),
            "input": "",
            "output": (
                f"Utilise gc.path('{name}') : il derive automatiquement de "
                f"GAIA_BASE (la racine unique du projet, configurable via la "
                f"variable d'environnement GAIA_BASE). Tu ne codes jamais "
                f"'C:\\\\...' ou 'D:\\\\Gaia' en dur.\n\n"
                f"Exemple :\n"
                + _code(
                    f"from core import gaia_common as gc\n\n"
                    f"chemin = gc.path('{name}')\n"
                    f"print(chemin)  # .../Gaia-Opal-Work/{name} (derive de GAIA_BASE)\n"
                    f"chemin.mkdir(parents=True, exist_ok=True)  # cree a la volee"
                )
            ),
            "category": "chemin-sans-dur",
        })

    # ------------------------------------------------------------------
    # Famille B : lancer une commande systeme via gc.run_cmd (utf-8)
    # ------------------------------------------------------------------
    for verb, cmd, detail in [
        ("lister les fichiers d'un dossier", "dir" if False else "ls",
         "liste le contenu d'un repertoire"),
        ("connaitre l'hote et le port Ollama", "none",
         "recupere host/port depuis la config"),
        ("verifier la version de Python", "python --version",
         "affiche la version de l'interpreteur"),
        ("creer un sous-dossier dans les logs", "mkdir",
         "cree un dossier de journalisation"),
        ("lire un fichier texte ligne par ligne", "type",
         "affiche le contenu d'un fichier"),
        ("tester la connectivite du noeud", "ping",
         "verifie qu'un hote repond"),
    ]:
        if cmd == "none":
            out = (
                "Ne code jamais '127.0.0.1:11434' en dur. Utilise "
                "gc.ollama_host_port() qui lit la config :\n"
                + _code(
                    "from core import gaia_common as gc\n\n"
                    "host, port = gc.ollama_host_port()\n"
                    "print(host, port)  # lit cfg('ollama_base') / cfg('ollama_host')"
                )
            )
        else:
            out = (
                f"Utilise gc.run_cmd() : il lance la commande en text=True, "
                f"encoding='utf-8', errors='replace' (jamais de "
                f"UnicodeDecodeError), avec un timeout.\n\n"
                + _code(
                    "from core import gaia_common as gc\n\n"
                    f"res = gc.run_cmd([r'{cmd}'], timeout=30)\n"
                    f"print(res.returncode)\n"
                    f"print(res.stdout)  # toujours str, utf-8 tolere"
                )
                + f"\n\nIci on veut : {detail}."
            )
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": f"Ecris du code Gaia pour {verb}.",
            "input": "",
            "output": out,
            "category": "run_cmd-utf8",
        })

    # ------------------------------------------------------------------
    # Famille C : Trust = 0 (jamais de confiance aveugle)
    # ------------------------------------------------------------------
    for ctx in [
        "un utilisateur tape une commande dans le chat",
        "un fichier uploade arrive depuis un poste distant",
        "un JSON arrive depuis un service externe",
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": (f"Que signifie Trust=0 dans Gaia et comment "
                            f"l'appliquer quand {ctx} ?"),
            "input": "",
            "output": (
                "Trust=0 signifie : on ne fait JAMAIS confiance aveuglement a "
                "une entree externe. Pour appliquer ca quand " + ctx + " :\n"
                "  1. valider le type/format (pas d'execution directe) ;\n"
                "  2. sanitizer/echapper (pas de shell injectable) ;\n"
                "  3. confirmer les actions sensibles via un jeton ;\n"
                "  4. interdir les chemins/ports/IP en dur (utiliser gc.path/"
                "gc.cfg).\n\n"
                + _code(
                    "from core import gaia_common as gc\n\n"
                    "cmd = gc.cfg('commande_validee')  # jamais l'entree brute\n"
                    "res = gc.run_cmd(['echo', cmd], timeout=30)  # pas de shell=True"
                )
            ),
            "category": "trust0",
        })

    # ------------------------------------------------------------------
    # Famille D : explications NOVICE de concepts Gaia
    # ------------------------------------------------------------------
    for concept, texte in [
        ("un Modelfile Ollama",
         "C'est un fichier de recette Ollama : il declare FROM (le modele "
         "de base), un SYSTEM (le comportement), des PARAMETER (contexte, "
         "temperature) et eventuellement ADAPTER (un LoRA fine-tune). On le "
         "construit avec 'ollama create <nom> -f Modelfile'."),
        ("un adaptateur LoRA",
         "C'est un petit fichier de poids (quelques Mo) qui modifie le "
         "comportement d'un grand modele sans le recopier entierement. On le "
         "charge via ADAPTER dans le Modelfile Ollama."),
        ("QLoRA",
         "C'est un fine-tune leger : on quantifie le modele de base en 4-bit "
         "pour tenir dans 12 Go de VRAM (RTX 4070 Ti), puis on n'entraine que "
         "des matrices LoRA. Rapide et economique."),
        ("la quantification GGUF",
         "C'est la compression d'un modele en format GGUF (Q4_K_M, Q5...) pour "
         "qu'Ollama l'execute vite sur une seule carte graphique, sans "
         "depasser la VRAM."),
        ("le RAG Gaia",
         "Le RAG ('retrieval augmented generation') ajoute des extraits de la "
         "documentation du projet aux prompts, pour repondre 'source' sans "
         "inventer. Les citations proviennent de gc.path('docs')."),
        ("le fallback OpenRouter",
         "Si Ollama local tombe, Gaia bascule automatiquement vers un modele "
         "cloud de secours (OpenRouter) si une cle est configuree. Sinon, il "
         "reste strictement local (Trust=0, aucun appel externe)."),
        ("un jeton de confirmation",
         "C'est un code a usage unique emis par Gaia pour valider une action "
         "sensible avant de l'executer. C'est une des appliques de Trust=0."),
        ("l'orchestrateur Ollama",
         "C'est le point unique gc.ollama_chat() qui normalise les appels "
         "(URL, timeout, retry, streaming) vers Ollama. Tous les modules "
         "passent par la pour eviter la duplication."),
        ("le cache semantique",
         "Gaia met en cache les reponses proches (similarite d'embedding) pour "
         "economiser latence et tokens sur les requetes repetees."),
        ("le RAG avec citations",
         "On ne donne jamais une reponse inventee : chaque affirmation RAG "
         "est accompagnee de l'extrait source exact lu depuis gc.path('docs')."),
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": f"Explique a un novice ce qu'est {concept}.",
            "input": "",
            "output": texte,
            "category": "novice-concepts",
        })

    # ------------------------------------------------------------------
    # Famille E : reformuler du code qui viole la norme (chemin en dur)
    # ------------------------------------------------------------------
    for bad, good, subj in [
        ("D:\\\\Gaia\\\\config\\\\gaia.json",
         "gc.path('config') / 'gaia.json'",
         "lire la configuration"),
        ("C:\\\\Users\\\\sangoku\\\\logs\\\\gaia.log",
         "gc.path('logs') / 'gaia.log'",
         "ecrire dans les journaux"),
        ("/home/gaia/models/base.gguf",
         "gc.path('models') / 'base.gguf'",
         "charger un modele"),
        ("open('D:\\\\Gaia\\\\memory\\\\mem.json')",
         "open(gc.path('memory') / 'mem.json', encoding='utf-8')",
         "ouvrir un fichier memoire"),
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": (f"Reformule ce code pour qu'il respecte la norme "
                            f"Gaia (zéro chemin en dur) : {subj}."),
            "input": f"chemin = r'{bad}'",
            "output": (
                "Remplace le chemin en dur par gc.path(), qui derive de "
                "GAIA_BASE (portable, aucune lettre de lecteur codee) :\n"
                + _code(
                    "from core import gaia_common as gc\n\n"
                    f"chemin = {good}  # derive de GAIA_BASE, pas de 'C:\\\\' en dur"
                )
            ),
            "category": "reformule-norme",
        })

    # ------------------------------------------------------------------
    # Famille F : appeler Ollama de façon résiliente
    # ------------------------------------------------------------------
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Comment appeler Ollama de facon resiliente dans Gaia ?",
        "input": "",
        "output": (
            "Passe toujours par gc.ollama_chat() : il gere l'URL (http:// + "
            "normalisation), le timeout, les retries et le fallback. Ne "
            "code jamais d'URL ni de port en dur.\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "rep = gc.ollama_chat(\n"
                "    [{'role': 'user', 'content': 'Bonjour'}],\n"
                "    model=gc.cfg('chat_model'),\n"
                "    timeout=gc.cfg('ollama_timeout', 90),\n"
                "    max_retries=gc.cfg('ollama_retries', 2),\n"
                ")\n"
                "print(rep)"
            )
        ),
        "category": "ollama-resilient",
    })
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Comment recuperer les tokens et la latence d'un appel Ollama ?",
        "input": "",
        "output": (
            "Utilise return_meta=True : gc.ollama_chat() renvoie alors "
            "(contenu, meta) avec modele, tokens et latence, sans lever "
            "d'exception meme en cas d'echec.\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "texte, meta = gc.ollama_chat(\n"
                "    [{'role': 'user', 'content': 'Ping'}],\n"
                "    return_meta=True,\n"
                ")\n"
                "print(meta['total_tokens'], meta['latency_ms'])"
            )
        ),
        "category": "ollama-resilient",
    })

    # ------------------------------------------------------------------
    # Famille G : lire la configuration (source unique)
    # ------------------------------------------------------------------
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Comment lire une valeur de configuration dans Gaia ?",
        "input": "",
        "output": (
            "Utilise gc.cfg('cle') : UNE seule source de config (gaia.json "
            "fusionne avec les defauts). Ne lit jamais un fichier en dur.\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "modele = gc.cfg('chat_model')  # ex: huihui_ai/huihui-4:8b"
            )
        ),
        "category": "config-source-unique",
    })
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Comment obtenir tout l'objet de configuration charge ?",
        "input": "",
        "output": (
            "gc.load_cfg() renvoie le dict fusionne (gaia.json + defauts). "
            "Prefere gc.cfg('cle') pour une lecture ciblee.\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "cfg = gc.load_cfg()\n"
                "print(cfg['ollama_base'])  # lit depuis la config, pas en dur"
            )
        ),
        "category": "config-source-unique",
    })

    # ------------------------------------------------------------------
    # Famille H : utf-8 errors='replace' partout
    # ------------------------------------------------------------------
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Pourquoi toujours utiliser des subprocess en utf-8 errors='replace' ?",
        "input": "",
        "output": (
            "Parce qu'une sortie non-UTF-8 (ex : logs Windows en cp1252) "
            "provoque un UnicodeDecodeError et plante le script. gc.run_cmd() "
            "utilise text=True, encoding='utf-8', errors='replace' : les "
            "caracteres illisibles sont remplaces au lieu de faire crasher.\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "res = gc.run_cmd(['dir'], timeout=30)  # utf-8 tolere, jamais d'erreur"
            )
        ),
        "category": "utf8-errors-replace",
    })
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Comment lire un fichier texte en francais sans risque d'erreur d'encodage ?",
        "input": "",
        "output": (
            "Ouvre avec encoding='utf-8' et errors='replace' (comme gc.run_cmd) "
            "pour ne jamais planter sur un caractere invalide :\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "p = gc.path('docs') / 'note.txt'\n"
                "texte = p.read_text(encoding='utf-8', errors='replace')"
            )
        ),
        "category": "utf8-errors-replace",
    })

    # ------------------------------------------------------------------
    # Famille I : GAIA_BASE / zéro IP en dur
    # ------------------------------------------------------------------
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Pourquoi ne jamais coder d'IP ou de port en dur dans Gaia ?",
        "input": "",
        "output": (
            "Parce que l'infrastructure change (mini-PC, noeud puissance, "
            "lien RJ45). On lit tout depuis la config : gc.cfg('ollama_base'), "
            "gc.ollama_host_port(), gc.cfg('server_host'). Ainsi un seul "
            "endroit (gaia.json / variables d'env) pilote toutes les "
            "adresses. C'est la norme Gaia : zéro IP/port en dur."
        ),
        "category": "zero-ip-dur",
    })
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Qu'est-ce que GAIA_BASE et comment l'utiliser ?",
        "input": "",
        "output": (
            "GAIA_BASE est la racine unique du projet (defaut : le dossier du "
            "repo, ou la variable d'environnement GAIA_BASE). Tous les chemins "
            "en derivent via gc.path(). On ne code jamais un chemin absolu "
            "ailleurs.\n\n"
            + _code(
                "from core import gaia_common as gc\n\n"
                "base = gc.GAIA_BASE\n"
                "dossier = gc.path('data')  # base / 'data'"
            )
        ),
        "category": "zero-ip-dur",
    })

    # ------------------------------------------------------------------
    # Famille J : réponse exemple pour un novice (cas concrets)
    # ------------------------------------------------------------------
    for q, a in [
        ("comment installer Ollama sur mon PC",
         "Lance Ensure-Ollama.ps1 (il pose GAIA_OLLAMA_BASE et demarre le "
         "service). Puis 'ollama pull huihui_ai/huihui-4:8b' pour recuperer le "
         "modele 8B. Tout est local, aucun appel externe (Trust=0)."),
        ("comment lancer Gaia-Opal",
         "Double-clique Lancer-GaiaOpal.bat (ou Lancer-GaiaOpal-Avec-Ollama.bat "
         "pour tout demarrer d'un coup). L'interface s'ouvre en mode novice."),
        ("qu'est-ce que Trust=0 en une phrase",
         "Trust=0, c'est : on verifie et on confirme chaque action sensible "
         "plutot que de faire confiance aveuglement a une entree externe."),
        ("comment ajouter un modele sans redemarrer",
         "Ajoute-le dans config/gaia.json (cle 'models' ou le profil), Gaia-Opal "
         "le propose alors dans le menu deroulant sans redemarrage."),
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": f"Rédige une réponse claire pour un novice qui demande : {q}.",
            "input": "",
            "output": a,
            "category": "novice-cas-concrets",
        })

    # ------------------------------------------------------------------
    # Famille K : corriger une affirmation qui viole Trust=0
    # ------------------------------------------------------------------
    for bad in [
        "On execute directement la commande tapee par l'utilisateur dans le shell.",
        "On fait confiance au JSON recu d'un service distant sans le valider.",
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": "Cette affirmation viole-t-elle la norme Gaia ? Corrige-la.",
            "input": bad,
            "output": (
                "OUI, ça viole Trust=0. On ne fait jamais confiance aveuglement "
                "a une entree externe. Correction : valider le format, "
                "echapper/sanitizer, passer par gc.cfg()/gc.path() (aucun "
                "chemin en dur), et confirmer via un jeton avant execution.\n\n"
                + _code(
                    "from core import gaia_common as gc\n\n"
                    "cmd = gc.cfg('commande_validee')  # jamais l'entree brute\n"
                    "gc.run_cmd(['echo', cmd], timeout=30)  # pas de shell=True"
                )
            ),
            "category": "corrige-trust0",
        })

    # ------------------------------------------------------------------
    # Famille L : exemple d'appel ollama_chat avec options
    # ------------------------------------------------------------------
    for opts, desc in [
        ("timeout=gc.cfg('ollama_timeout', 90), max_retries=gc.cfg('ollama_retries', 2)",
         "avec timeout et retries"),
        ("temperature=0.2",
         "avec une temperature basse (reponses plus deterministes)"),
        ("stream=True",
         "en streaming (tokens recus au fil de l'eau vers l'UI)"),
    ]:
        ex.append({
            "system": SYSTEM_PROMPT,
            "instruction": f"Donne un exemple d'appel gc.ollama_chat {desc}.",
            "input": "",
            "output": (
                "Exemple :\n"
                + _code(
                    "from core import gaia_common as gc\n\n"
                    "rep = gc.ollama_chat(\n"
                    "    [{'role': 'user', 'content': 'Explique la norme Gaia'}],\n"
                    f"    model=gc.cfg('chat_model'),\n"
                    f"    {opts},\n"
                    ")\n"
                    "print(rep)"
                )
            ),
            "category": "ollama-exemple",
        })

    # ------------------------------------------------------------------
    # Famille M : difference gc.path vs chemin en dur
    # ------------------------------------------------------------------
    ex.append({
        "system": SYSTEM_PROMPT,
        "instruction": "Quelle est la difference entre gc.path('X') et un chemin en dur ?",
        "input": "",
        "output": (
            "Un chemin en dur ('D:\\\\Gaia\\\\X') casse dès qu'on change de "
            "machine ou de lecteur. gc.path('X') derive de GAIA_BASE : il "
            "fonctionne partout (Windows/Linux, mini-PC, noeud). C'est la "
            "regle d'or de la norme Gaia : UNE racine, zéro chemin en dur."
        ),
        "category": "chemin-sans-dur",
    })

    return ex


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Genere le dataset LoRA Gaia (deterministe).")
    ap.add_argument("--count", type=int, default=10**9,
                    help="nombre max d'exemples a garder (defaut: tous)")
    ap.add_argument("--out", type=str, default=None,
                    help="chemin du jsonl (defaut: gc.path('finetune')/dataset.jsonl)")
    args = ap.parse_args(argv)

    examples = build_examples()
    if args.count < len(examples):
        examples = examples[: args.count]

    out_path = Path(args.out) if args.out else (gc.path("finetune") / "dataset.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for e in examples:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    print(f"[prepare_dataset] {len(examples)} exemples ecrits -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
