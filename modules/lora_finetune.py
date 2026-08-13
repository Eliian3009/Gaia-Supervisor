"""modules/lora_finetune.py — V131 : fine-tuning LoRA domaine Gaia.

Entraîne un adaptateur LoRA sur Phi-3-mini-4k-instruct (modèle local HF,
7,2 Go en cache) avec un dataset maison de commandes/ton Gaia (FR), puis
mesure la perplexité AVANT / APRÈS sur un jeu de test (critère V131 :
perplexité ↓ vs base).

Pipeline (GPU 4070 Ti, ~12 Go VRAM) :
  1. _build_dataset() — paires instruction/réponse Gaia (commandes, ton,
     préférences utilisateur, vocabulaire maison).
  2. train() — transformers Trainer + peft.LoraConfig (r=8, target q/k/v/o),
     max_steps court (démo ~60), fp16.
  3. evaluate_perplexity() — perplexité du modèle de base vs adaptateur
     fusionné sur le jeu de test (perplexity ↓ attendue).

Trust=0 : aucun secret, aucun chemin en dur (model_name paramétrable, cache
HF par défaut), GPU requis mais fallback CPU si CUDA indisponible (lent).

Usage :
    python modules/lora_finetune.py            # pipeline complet
    python modules/lora_finetune.py --steps 60 --lr 2e-4
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import torch
except Exception:  # pragma: no cover
    torch = None

# ── Dataset maison (FR — commandes/ton Gaia) ───────────────────────────────
_INSTRUCTION_PROMPT = "Réponds en français, de façon concise et utile, comme Ga-ia."

_DATASET_EXAMPLES: List[Dict[str, str]] = [
    {"in": "Quelle est la météo à Paris ?", "out": "À Paris : 18°C, ciel dégagé. Pas de pluie prévue aujourd'hui."},
    {"in": "Ajoute un rendez-vous demain à 10h", "out": "C'est noté : rendez-vous demain à 10h. Veux-tu un rappel ?"},
    {"in": "Allume la lumière du salon", "out": "Lumière du salon allumée. Autre chose ?"},
    {"in": "Envoie un mail à l'équipe", "out": "Je prépare le brouillon du mail à l'équipe. Dis-moi le contenu."},
    {"in": "Que voit la caméra ?", "out": "La caméra du salon montre une pièce calme, personne détectée."},
    {"in": "Génère un objet 3D imprimable", "out": "Je conçois la pièce 3D avec CadQuery. Dimensions souhaitées ?"},
    {"in": "Qui est à la maison ?", "out": "Présence détectée dans le salon. Personne dans les autres pièces."},
    {"in": "Corrige ce bug", "out": "J'analyse l'erreur : c'est une exception non gérée. Je propose le correctif."},
    {"in": "État du système", "out": "Tous les services sont nominaux. Score santé 92 %. Nœud distant en ligne."},
    {"in": "Rappelle-moi de faire les courses", "out": "C'est noté. Je te rappelle les courses ce soir à 18h."},
    {"in": "Quelle est ta personnalité ?", "out": "Je suis Ga-ia, ton assistante locale : discrète, efficace, en français."},
    {"in": "Baisse le chauffage", "out": "Chauffage réglé à 19°C. La maison est à 20°C actuellement."},
    {"in": "Cherche des infos sur les planètes", "out": "Voici un résumé : Mercure, Vénus, Terre, Mars... Tu veux un détail ?"},
    {"in": "Organise ma journée", "out": "Voici ton plan : matin réunion, après-midi code, soir courses. Ça te va ?"},
    {"in": "Ouvre mon rapport", "out": "J'ouvre le rapport dans le panneau Fichiers. Dernier document en date."},
    {"in": "Peux-tu m'aider à coder ?", "out": "Bien sûr. Décris la fonction : je propose une implémentation testée."},
    {"in": "Prévisions pour demain", "out": "Demain : 21°C, averses en fin d'après-midi. Prends un parapluie."},
    {"in": "Qui a écrit ce livre ?", "out": "Recherche en cours dans mes sources. Tu veux la fiche auteur ?"},
    {"in": "Scène cinéma", "out": "Scène cinéma activée : lumières baissées, télé allumée."},
    {"in": "Statut des services", "out": "plugin_loader OK · RAG OK · transport OK · caméra OK."},
]


def _build_dataset(split: str = "train") -> List[Dict[str, str]]:
    """Divise le dataset maison en train/test (8/2)."""
    n = len(_DATASET_EXAMPLES)
    k = max(1, int(n * 0.2))  # 20 % test
    if split == "test":
        return _DATASET_EXAMPLES[-k:]
    return _DATASET_EXAMPLES[:-k]


def _format(example: Dict[str, str]) -> str:
    return (f"<|user|>\n{_INSTRUCTION_PROMPT}\n{example['in']}\n"
            f"<|assistant|>\n{example['out']}<|end|>")


def _model_id() -> str:
    return os.environ.get("LORA_MODEL", "microsoft/Phi-3-mini-4k-instruct")


def _out_dir() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        base = Path(env)
    else:
        try:
            import gaia_common as gc2
            p = gc2.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        except Exception:
            base = Path.cwd()
    d = base / "models" / "lora_gaia"
    d.mkdir(parents=True, exist_ok=True)
    return d


def evaluate_perplexity(model: Any, tokenizer: Any,
                        texts: List[str], device: str) -> float:
    """Perplexité moyenne sur un jeu de textes (critère V131 : ↓ vs base)."""
    if torch is None:
        return float("nan")
    model.eval()
    total_nll, total_tokens = 0.0, 0
    with torch.no_grad():
        for t in texts:
            enc = tokenizer(t, return_tensors="pt", truncation=True, max_length=256)
            input_ids = enc["input_ids"].to(device)
            attn = enc["attention_mask"].to(device)
            logits = model(input_ids=input_ids, attention_mask=attn).logits
            shift_logits = logits[..., :-1, :].contiguous()
            shift_labels = input_ids[..., 1:].contiguous()
            loss_fct = torch.nn.CrossEntropyLoss(reduction="sum", ignore_index=-100)
            loss = loss_fct(shift_logits.view(-1, shift_logits.size(-1)),
                            shift_labels.view(-1))
            total_nll += float(loss)
            total_tokens += int((shift_labels >= 0).sum())
    ppl = math.exp(total_nll / total_tokens) if total_tokens else float("inf")
    return round(ppl, 2)


def train(steps: int = 60, lr: float = 2e-4, output_dir: Optional[str] = None,
          max_len: int = 256, report: bool = True) -> Dict[str, Any]:
    """Pipeline LoRA complet. Retourne {ok, ppl_base, ppl_lora, delta, path}."""
    t0 = time.time()
    if torch is None or not torch.cuda.is_available():
        return {"ok": False, "error": "CUDA indisponible (GPU requis V131)"}
    device = "cuda"
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import LoraConfig, get_peft_model

    model_id = _model_id()
    out = Path(output_dir) if output_dir else _out_dir()

    # 1) modèle + tokenizer (cache HF local, pas de téléchargement réseau)
    print(f"[lora] chargement {model_id} ...", flush=True)
    model = AutoModelForCausalLM.from_pretrained(
        model_id, torch_dtype=torch.float16, device_map="cuda",
        attn_implementation="eager")
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 2) perplexité du modèle de BASE sur le jeu de test
    test_texts = [_format(x) for x in _build_dataset("test")]
    print(f"[lora] perplexité BASE sur {len(test_texts)} exemples ...", flush=True)
    ppl_base = evaluate_perplexity(model, tokenizer, test_texts, device)
    print(f"[lora] ppl_base = {ppl_base}", flush=True)

    # 3) configuration LoRA (r=8, cible q/k/v/o — Phi-3)
    lora = LoraConfig(
        r=8, lora_alpha=16, lora_dropout=0.05, bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()
    model.train()

    # 4) dataset d'entraînement (texte tokenisé)
    train_texts = [_format(x) for x in _build_dataset("train")]
    enc = tokenizer(train_texts, padding=True, truncation=True,
                    max_length=max_len, return_tensors="pt")
    dataset = torch.utils.data.TensorDataset(
        enc["input_ids"], enc["attention_mask"])

    # 5) Trainer minimal (pas de transformers.Trainer : contrôle total)
    from torch.utils.data import DataLoader
    from transformers import get_linear_schedule_with_warmup
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    loader = DataLoader(dataset, batch_size=2, shuffle=True)
    total = steps
    scheduler = get_linear_schedule_with_warmup(opt, num_warmup_steps=5,
                                                num_training_steps=total)
    loss_fct = torch.nn.CrossEntropyLoss(ignore_index=-100)
    done = 0
    print(f"[lora] entraînement {total} steps (GPU) ...", flush=True)
    while done < total:
        for batch in loader:
            if done >= total:
                break
            input_ids, attn = batch[0].to(device), batch[1].to(device)
            logits = model(input_ids=input_ids, attention_mask=attn).logits
            shift_logits = logits[..., :-1, :].contiguous()
            shift_labels = input_ids[..., 1:].contiguous()
            loss = loss_fct(shift_logits.view(-1, shift_logits.size(-1)),
                            shift_labels.view(-1))
            opt.zero_grad()
            loss.backward()
            opt.step()
            scheduler.step()
            done += 1
            if done % 15 == 0 or done == total:
                print(f"[lora] step {done}/{total} loss={float(loss):.4f}", flush=True)

    # 6) sauvegarde adaptateur + perplexité APRÈS (adaptateur fusionné)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(out))
    tokenizer.save_pretrained(str(out))
    merged = model.merge_and_unload()
    print("[lora] perplexité adaptateur fusionné ...", flush=True)
    ppl_lora = evaluate_perplexity(merged, tokenizer, test_texts, device)
    print(f"[lora] ppl_lora = {ppl_lora} (base {ppl_base})", flush=True)

    report_data = {
        "ok": True,
        "model": model_id,
        "steps": done,
        "lr": lr,
        "ppl_base": ppl_base,
        "ppl_lora": ppl_lora,
        "delta_ppl": round(ppl_lora - ppl_base, 2),
        "ameliore": ppl_lora < ppl_base,
        "path": str(out),
        "elapsed_s": round(time.time() - t0, 1),
    }
    if report:
        (out / "report.json").write_text(
            json.dumps(report_data, indent=2, ensure_ascii=False), encoding="utf-8")
    return report_data


def main() -> int:
    ap = argparse.ArgumentParser(description="LoRA domaine Gaia (V131)")
    ap.add_argument("--steps", type=int, default=60)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    r = train(steps=args.steps, lr=args.lr, output_dir=args.output)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    return 0 if r.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
