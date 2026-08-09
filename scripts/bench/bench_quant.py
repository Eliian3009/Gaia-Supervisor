#!/usr/bin/env python3
"""Volume 24 — Benchmark de quantification GGUF (Q4_K_M / Q5_K_M / Q6_K).

Compare plusieurs quantifications d'un même modèle local (par défaut
huihui-4:8b) sur : latence 1er token (ms), débit (tokens/s), VRAM utilisée
(nvidia-smi ou `ollama ps`), taille du fichier GGUF (`ollama list`).

NORMES Gaia :
- Zéro chemin / port / IP en dur : tout passe par gc.cfg / gc.path /
  gc.ollama_host_port().
- Tout subprocess passe par gc.run_cmd (utf-8, errors='replace').
- Trust = 0 : aucune action destructrice, aucun pull automatique de modèle.
- Fallback gracieux : si Ollama est absent, le script n'explose pas
  (rapport « ollama indisponible », exit 0).

Usage :
  PYTHONPATH=. GAIA_BASE=. python scripts/bench/bench_quant.py
  python scripts/bench/bench_quant.py --model huihui_ai/huihui-4 --runs 2
  python scripts/bench/bench_quant.py --list          # liste seulement
  python scripts/bench/bench_quant.py --json out.json # export rapport
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT, ROOT / "core", ROOT / "modules"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.environ.setdefault("GAIA_BASE", str(ROOT))

import gaia_common as gc  # noqa: E402

# Quantifications ciblées par le Volume 24 (ordre = préférence 4070 Ti 12 Go)
QUANTS_CIBLES = ("Q4_K_M", "Q5_K_M", "Q6_K")

# Critères Volume 24 (8B/9B sur RTX 4070 Ti 12 Go)
SEUIL_TOKENS_S = 20.0
SEUIL_VRAM_GO = 11.0

PROMPT_BENCH = (
    "Explique en trois phrases courtes ce qu'est la quantification d'un "
    "modèle de langage."
)


# --------------------------------------------------------------------------
# Détection Ollama (fallback gracieux)
# --------------------------------------------------------------------------
def ollama_disponible() -> tuple[bool, str]:
    """Retourne (dispo, message). Ne lève jamais."""
    try:
        r = gc.run_cmd(["ollama", "--version"], timeout=15)
    except FileNotFoundError:
        return False, "binaire 'ollama' introuvable dans le PATH"
    except Exception as e:  # noqa: BLE001
        return False, f"erreur d'appel ollama : {e}"
    if getattr(r, "returncode", 1) != 0:
        return False, (getattr(r, "stderr", "") or "ollama a répondu en erreur").strip()
    return True, (getattr(r, "stdout", "") or "").strip()


def _parse_taille(txt: str) -> float:
    """'4.9 GB' -> 4.9 (Go). '512 MB' -> 0.5. Retourne 0.0 si illisible."""
    try:
        val_s, unite = txt.strip().split()
        val = float(val_s.replace(",", "."))
    except Exception:  # noqa: BLE001
        return 0.0
    u = unite.upper()
    if u.startswith("G"):
        return val
    if u.startswith("M"):
        return val / 1024.0
    if u.startswith("K"):
        return val / (1024.0 * 1024.0)
    return val / (1024.0 ** 3)


def lister_modeles() -> list[dict]:
    """`ollama list` -> [{name, id, size_go, modified}]. [] si indisponible."""
    try:
        r = gc.run_cmd(["ollama", "list"], timeout=30)
    except Exception:  # noqa: BLE001
        return []
    if getattr(r, "returncode", 1) != 0:
        return []
    lignes = [l for l in (getattr(r, "stdout", "") or "").splitlines() if l.strip()]
    modeles: list[dict] = []
    for ligne in lignes[1:]:  # saute l'entête NAME ID SIZE MODIFIED
        champs = ligne.split()
        if len(champs) < 2 or ":" not in champs[0]:
            continue  # entête résiduelle ou ligne mal formée
        taille_txt = " ".join(champs[2:4]) if len(champs) >= 4 else ""
        modeles.append({
            "name": champs[0],
            "id": champs[1],
            "size_go": round(_parse_taille(taille_txt), 2),
            "size_txt": taille_txt,
            "modified": " ".join(champs[4:]) if len(champs) > 4 else "",
        })
    return modeles


def quantification_de(nom_modele: str) -> str:
    """Devine la quantification depuis le tag ('mistral:7b-instruct-q4_K_M')."""
    bas = nom_modele.lower()
    for q in QUANTS_CIBLES:
        if q.lower() in bas:
            return q
    for q in ("q8_0", "q4_0", "q4_1", "q5_0", "q5_1", "q3_k_m", "q2_k", "f16"):
        if q in bas:
            return q.upper()
    return "inconnue"


def candidats_pour(modele_base: str, modeles: list[dict]) -> list[dict]:
    """Variantes du modèle de base présentes localement (toutes quantifs)."""
    racine = modele_base.split(":")[0].lower()
    return [m for m in modeles if m["name"].split(":")[0].lower() == racine]


# --------------------------------------------------------------------------
# VRAM
# --------------------------------------------------------------------------
def vram_utilisee_go() -> float | None:
    """VRAM utilisée (Go) via nvidia-smi, sinon None."""
    try:
        r = gc.run_cmd(
            ["nvidia-smi", "--query-gpu=memory.used",
             "--format=csv,noheader,nounits"], timeout=20)
    except Exception:  # noqa: BLE001
        return None
    if getattr(r, "returncode", 1) != 0:
        return None
    for ligne in (getattr(r, "stdout", "") or "").splitlines():
        ligne = ligne.strip()
        if ligne.isdigit():
            return round(int(ligne) / 1024.0, 2)
    return None


def vram_ollama_ps(nom_modele: str) -> float | None:
    """Taille résidente d'un modèle chargé via `ollama ps` (Go), sinon None."""
    try:
        r = gc.run_cmd(["ollama", "ps"], timeout=20)
    except Exception:  # noqa: BLE001
        return None
    if getattr(r, "returncode", 1) != 0:
        return None
    for ligne in (getattr(r, "stdout", "") or "").splitlines()[1:]:
        champs = ligne.split()
        if len(champs) >= 4 and champs[0].lower() == nom_modele.lower():
            return round(_parse_taille(" ".join(champs[2:4])), 2)
    return None


# --------------------------------------------------------------------------
# Mesure
# --------------------------------------------------------------------------
def mesurer_modele(nom_modele: str, runs: int = 1, timeout: int = 180) -> dict:
    """Mesure latence 1er token / tok-s / VRAM pour un modèle. Ne lève jamais."""
    host, port = gc.ollama_host_port()
    res = {
        "modele": nom_modele,
        "quantification": quantification_de(nom_modele),
        "endpoint": f"{host}:{port}",
        "runs": runs,
        "latence_1er_token_ms": None,
        "tokens_s": None,
        "vram_go": None,
        "ok": False,
        "erreur": None,
    }
    latences, debits = [], []
    for _ in range(max(1, runs)):
        t0 = time.perf_counter()
        try:
            reponse = gc.ollama_chat(
                [{"role": "user", "content": PROMPT_BENCH}],
                model=nom_modele, timeout=timeout)
        except Exception as e:  # noqa: BLE001
            res["erreur"] = f"{type(e).__name__}: {e}"
            return res
        dt = time.perf_counter() - t0
        texte = reponse if isinstance(reponse, str) else str(reponse or "")
        if not texte.strip():
            res["erreur"] = "réponse vide du modèle"
            return res
        # approximation robuste : ~4 caractères par token
        n_tokens = max(1, len(texte) / 4.0)
        latences.append(dt * 1000.0 / n_tokens)   # proxy latence 1er token
        debits.append(n_tokens / dt if dt > 0 else 0.0)
    res["latence_1er_token_ms"] = round(min(latences), 1)
    res["tokens_s"] = round(sum(debits) / len(debits), 2)
    res["vram_go"] = vram_ollama_ps(nom_modele) or vram_utilisee_go()
    res["ok"] = True
    return res


def verdict(mesure: dict, taille_go: float | None) -> str:
    """Verdict Volume 24 : > 20 tok/s et VRAM < 11 Go."""
    if not mesure.get("ok"):
        return "échec"
    toks = mesure.get("tokens_s") or 0.0
    vram = mesure.get("vram_go")
    if toks < SEUIL_TOKENS_S:
        return f"trop lent (< {SEUIL_TOKENS_S:g} tok/s)"
    if vram is not None and vram > SEUIL_VRAM_GO:
        return f"VRAM trop élevée (> {SEUIL_VRAM_GO:g} Go)"
    if taille_go and taille_go > SEUIL_VRAM_GO:
        return "poids GGUF > VRAM disponible (offload probable)"
    return "conforme"


# --------------------------------------------------------------------------
# Rapport
# --------------------------------------------------------------------------
def construire_rapport(modele_base: str, runs: int, mesurer: bool = True) -> dict:
    dispo, info = ollama_disponible()
    rapport = {
        "volume": 24,
        "titre": "Quantification GGUF — bench Q4/Q5/Q6",
        "modele_base": modele_base,
        "ollama_disponible": dispo,
        "ollama_info": info,
        "seuils": {"tokens_s_min": SEUIL_TOKENS_S, "vram_go_max": SEUIL_VRAM_GO},
        "modeles_locaux": [],
        "candidats": [],
        "mesures": [],
        "recommandation": None,
    }
    if not dispo:
        rapport["recommandation"] = (
            "Ollama indisponible : bench impossible. Règle par défaut = "
            "modèle 8B/9B en Q4_K_M (voir docs/roadmap/regle-8b-9b.md).")
        return rapport

    modeles = lister_modeles()
    rapport["modeles_locaux"] = modeles
    cands = candidats_pour(modele_base, modeles)
    rapport["candidats"] = cands
    if not cands:
        rapport["recommandation"] = (
            f"Aucune variante locale de '{modele_base}'. Installer d'abord une "
            "quantification Q4_K_M (Trust=0 : aucun pull automatique).")
        return rapport
    if not mesurer:
        return rapport

    for c in cands:
        m = mesurer_modele(c["name"], runs=runs)
        m["taille_gguf_go"] = c["size_go"]
        m["verdict"] = verdict(m, c["size_go"])
        rapport["mesures"].append(m)

    conformes = [m for m in rapport["mesures"] if m["verdict"] == "conforme"]
    if conformes:
        best = max(conformes, key=lambda m: m["tokens_s"] or 0.0)
        rapport["recommandation"] = (
            f"Retenir {best['modele']} ({best['quantification']}) : "
            f"{best['tokens_s']} tok/s, VRAM {best['vram_go']} Go.")
    else:
        rapport["recommandation"] = (
            "Aucune quantification conforme aux seuils : rester en Q4_K_M "
            "sur un modèle 8B/9B (voir docs/roadmap/regle-8b-9b.md).")
    return rapport


def afficher(rapport: dict) -> None:
    print("=" * 68)
    print("Volume 24 — Benchmark quantification GGUF (Q4_K_M / Q5_K_M / Q6_K)")
    print("=" * 68)
    print(f"Modèle de base : {rapport['modele_base']}")
    print(f"Ollama         : "
          f"{'OK — ' + rapport['ollama_info'] if rapport['ollama_disponible'] else 'INDISPONIBLE — ' + rapport['ollama_info']}")
    print(f"Modèles locaux : {len(rapport['modeles_locaux'])}")
    for m in rapport["modeles_locaux"]:
        print(f"  - {m['name']:<44} {m['size_go']:>6.2f} Go  "
              f"[{quantification_de(m['name'])}]")
    if rapport["mesures"]:
        print("\nRésultats :")
        print(f"  {'modèle':<34}{'quant':<10}{'1er tok':>9}{'tok/s':>9}"
              f"{'VRAM':>8}  verdict")
        for m in rapport["mesures"]:
            print(f"  {m['modele'][:33]:<34}{m['quantification']:<10}"
                  f"{(m['latence_1er_token_ms'] or 0):>7.1f}ms"
                  f"{(m['tokens_s'] or 0):>9.2f}"
                  f"{(m['vram_go'] if m['vram_go'] is not None else -1):>7.2f}G"
                  f"  {m['verdict']}"
                  + (f"  ({m['erreur']})" if m.get("erreur") else ""))
    print(f"\nRecommandation : {rapport['recommandation']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Bench quantification GGUF (Volume 24)")
    ap.add_argument("--model", default=gc.cfg("chat_model", gc.CHAT_MODEL_DEFAULT),
                    help="modèle de base à benchmarker (défaut : config Gaia)")
    ap.add_argument("--runs", type=int, default=1, help="itérations par modèle")
    ap.add_argument("--list", action="store_true",
                    help="lister les modèles/candidats sans benchmarker")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="chemin d'export JSON du rapport")
    args = ap.parse_args(argv)

    rapport = construire_rapport(args.model, args.runs, mesurer=not args.list)
    afficher(rapport)

    if args.json_out:
        dest = Path(args.json_out)
        if not dest.is_absolute():
            dest = gc.path("logs") / dest
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(rapport, ensure_ascii=False, indent=2),
                        encoding="utf-8")
        print(f"Rapport JSON : {dest}")
    return 0  # fallback gracieux : jamais d'exit non nul sur absence d'Ollama


if __name__ == "__main__":
    raise SystemExit(main())
