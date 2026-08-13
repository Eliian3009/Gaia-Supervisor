#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
finetune_lora.py -- Volume 29 (Gaia-Opal-Work) : Fine-tune léger (QLoRA, 8B).

Adapte un modèle 8B (base huihui_ai/huihui-4:8b) à la VOIX et à la NORME Gaia :
  - français, zéro chemin/port/IP en dur (gc.path / gc.cfg / GAIA_BASE)
  - subprocess utf-8 errors='replace' (gc.run_cmd)
  - Trust = 0

Deux modes, sélectionnés automatiquement :

  1) MODE PEFT (si torch/transformers/peft/datasets sont installés)
     Entraîne un adaptateur LoRA QLoRA (4-bit) sur le dataset généré par
     prepare_dataset.py. Le dataset est lu depuis gc.path('finetune')/dataset.jsonl
     -> AUCUN chemin en dur.

  2) MODE CLI (fallback, ou flag --cli)
     Si les libs ne sont pas disponibles, on DOCUMENTE et on lance la procédure
     CLI (llama.cpp QLoRA -> adaptateur GGUF -> Ollama ADAPTER) via un wrapper
     qui appelle gc.run_cmd(...) (utf-8, errors='replace').
     Aucune dépendance GPU requise pour l'import : le script ne plante JAMAIS
     à l'import. Sans prérequis, il affiche 'prerequis manquants' et sort 0.

NORME : FR / zéro chemin en dur / subprocess utf-8 errors='replace' / Trust=0.

Usage :
    python scripts/finetune/finetune_lora.py            # auto (peft si dispo, sinon cli doc)
    python scripts/finetune/finetune_lora.py --cli      # force la procédure CLI
    python scripts/finetune/finetune_lora.py --dry      # vérifie prérequis + affiche plan
"""
import argparse
import sys
from pathlib import Path

# --- racine repo sur sys.path (le script vit dans scripts/finetune/) ---
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# IMPORT SEUL de gaia_common (stdlib + ce module). PAS de torch/peft ici :
# l'import du module doit réussir même sans GPU/librairie.
from core import gaia_common as gc  # noqa: E402

# Modèle de base : configurable via la config (NORME : rien en dur).
BASE_MODEL_DEFAULT = gc.cfg("finetune_base_model", "huihui_ai/huihui-4:8b")


def check_prerequisites() -> bool:
    """Retourne True si torch/transformers/peft/datasets sont importables."""
    try:
        import torch  # noqa: F401
        import transformers  # noqa: F401
        import peft  # noqa: F401
        import datasets  # noqa: F401
        return True
    except Exception:
        return False


# ======================================================================
# MODE 1 — PEFT / QLoRA (que si les librairies sont installées)
# ======================================================================
def train_qlora_peft(dataset_path: Path, base_model: str, output_dir: Path,
                     max_steps: int = 200, lora_r: int = 16, lora_alpha: int = 32,
                     micro_batch: int = 1, grad_accum: int = 8) -> int:
    """Fine-tune QLoRA (4-bit) d'un modèle 8B sur le dataset Gaia.

    Les imports lourds sont faits ICI (jamais au niveau module) pour garantir
    qu'importer finetune_lora.py ne plante pas sans GPU/librairie.
    """
    import torch
    from transformers import (
        AutoModelForCausalLM, AutoTokenizer,
        Trainer, TrainingArguments,
        DataCollatorForLanguageModeling,
    )
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from datasets import load_dataset

    print(f"[qlora] chargement du tokenizer {base_model} ...")
    tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=False)
    tokenizer.pad_token = tokenizer.eos_token

    # Quantification 4-bit (QLoRA) : tient dans 12 Go (RTX 4070 Ti).
    from transformers import BitsAndBytesConfig
    quant = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )

    print(f"[qlora] chargement du modele {base_model} (4-bit) ...")
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        quantization_config=quant,
        device_map="auto",
        trust_remote_code=False,  # Trust=0 : pas de code distant aveugle
    )
    model = prepare_model_for_kbit_training(model)
    model = get_peft_model(model, LoraConfig(
        r=lora_r, lora_alpha=lora_alpha, lora_dropout=0.05,
        bias="none", task_type="CAUSAL_LM",
    ))
    model.print_trainable_parameters()

    # Dataset depuis gc.path('finetune')/dataset.jsonl (zéro chemin en dur).
    data = load_dataset("json", data_files=str(dataset_path))["train"]

    def _fmt(ex):
        prompt = (
            f"### Instruction :\n{ex.get('instruction','')}\n"
            + (f"### Entrée :\n{ex.get('input','')}\n" if ex.get("input") else "")
            + f"### Réponse :\n{ex.get('output','')}"
        )
        toks = tokenizer(prompt, truncation=True, max_length=1024,
                         padding="max_length")
        toks["labels"] = toks["input_ids"].copy()
        return toks

    data = data.map(_fmt, remove_columns=data.column_names)

    args = TrainingArguments(
        output_dir=str(output_dir),
        per_device_train_batch_size=micro_batch,
        gradient_accumulation_steps=grad_accum,
        max_steps=max_steps,
        learning_rate=2e-4,
        fp16=True,
        logging_steps=10,
        save_strategy="steps",
        save_steps=50,
        optim="paged_adamw_8bit",
        report_to=[],
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=data,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )
    print("[qlora] entraînement...")
    trainer.train()
    trainer.save_model(str(output_dir / "adapter"))
    print(f"[qlora] adaptateur sauvegardé -> {output_dir / 'adapter'}")
    return 0


# ======================================================================
# MODE 2 — CLI (llama.cpp QLoRA -> GGUF -> Ollama ADAPTER) via gc.run_cmd
# ======================================================================
def build_cli_command(base_model: str, dataset_path: Path,
                      adapter_dir: Path) -> list[str]:
    """Construit la commande llama.cpp QLoRA (procédure documentée).

    La commande utilise des chemins RELATIFS dérivés de gc.path('finetune')
    (jamais d'IP/port/chemin absolu en dur). L'exécutable llama.cpp
    (llama-finetune) doit être sur PATH ou dans gc.path('models').
    """
    cmd = [
        "llama-finetune",
        "--model", base_model,
        "--train-data", str(dataset_path),
        "--lora-out", str(adapter_dir / "gaia-lora.bin"),
        "--lora-r", "16",
        "--threads", "8",
        "--batch", "8",
        "--ctx", "1024",
        "--epochs", "3",
    ]
    return cmd


def train_via_cli(dataset_path: Path, base_model: str, adapter_dir: Path) -> int:
    """Lance la procédure CLI QLoRA via gc.run_cmd (utf-8 errors='replace')."""
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = build_cli_command(base_model, dataset_path, adapter_dir)
    print("[cli] lancement QLoRA llama.cpp via gc.run_cmd :")
    print("      " + " ".join(cmd))
    res = gc.run_cmd(cmd, timeout=gc.cfg("finetune_cli_timeout", 3600),
                     cwd=str(REPO_ROOT))
    print(f"[cli] returncode={res.returncode}")
    if res.stdout:
        print(res.stdout[-3000:])
    if res.stderr:
        print("ERR:\n" + res.stderr[-2000:])
    return res.returncode


def print_cli_procedure(base_model: str, dataset_path: Path,
                        adapter_dir: Path, modelfile: Path) -> None:
    """Affiche la procédure CLI documentée (sans l'exécuter)."""
    print("=" * 70)
    print("PROCÉDURE CLI (fallback QLoRA sans torch/peft) — NORME Gaia")
    print("=" * 70)
    print("Le dataset est généré par prepare_dataset.py (gc.path('finetune')/dataset.jsonl).")
    print()
    print("Étape 1 — Entraîner l'adaptateur LoRA QLoRA (llama.cpp) :")
    print("   " + " ".join(build_cli_command(base_model, dataset_path, adapter_dir)))
    print()
    print("Étape 2 — Publier dans Ollama via le Modelfile généré :")
    print(f"   ollama create gaia-hermes -f {modelfile}")
    print("   ollama run gaia-hermes")
    print()
    print("Tous les chemins dérivent de GAIA_BASE (gc.path) : zéro chemin en dur.")
    print("Toute sortie est lue en utf-8 errors='replace' (gc.run_cmd).")
    print("=" * 70)


# ======================================================================
# ENTRÉE
# ======================================================================
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Fine-tune LoRA 8B (Gaia, Volume 29).")
    ap.add_argument("--cli", action="store_true",
                    help="force la procédure CLI (llama.cpp) même si PEFT dispo")
    ap.add_argument("--dry", action="store_true",
                    help="vérifie prérequis + affiche le plan, n'entraîne pas")
    ap.add_argument("--base-model", type=str, default=BASE_MODEL_DEFAULT,
                    help="modèle de base (défaut: gc.cfg('finetune_base_model'))")
    ap.add_argument("--dataset", type=str, default=None,
                    help="dataset jsonl (défaut: gc.path('finetune')/dataset.jsonl)")
    ap.add_argument("--max-steps", type=int, default=200,
                    help="(PEFT) nombre de steps d'entraînement")
    args = ap.parse_args(argv)

    base_model = args.base_model
    dataset_path = Path(args.dataset) if args.dataset else \
        (gc.path("finetune") / "dataset.jsonl")
    adapter_dir = gc.path("finetune") / "adapters"
    modelfile = HERE / "Modelfile.hermes"

    print(f"[finetune] modele de base : {base_model}")
    print(f"[finetune] dataset         : {dataset_path}")
    print(f"[finetune] adaptateur      : {adapter_dir}")

    have_libs = check_prerequisites()
    if not have_libs:
        print("\nprerequis manquants : torch/transformers/peft/datasets indisponibles.")
        print("(Aucun GPU/librairie requis pour l'import — fallback gracieux.)\n")
        print_cli_procedure(base_model, dataset_path, adapter_dir, modelfile)
        return 0

    if args.dry:
        print("\nprerequis OK. Plan d'entraînement PEFT :")
        print(f"  dataset={dataset_path}  out={adapter_dir}  steps={args.max_steps}")
        return 0

    if args.cli:
        return train_via_cli(dataset_path, base_model, adapter_dir)

    # Mode PEFT automatique
    if not dataset_path.exists():
        print(f"[ERREUR] dataset introuvable : {dataset_path}\n"
              f"         Lance d'abord : python scripts/finetune/prepare_dataset.py")
        return 1
    adapter_dir.mkdir(parents=True, exist_ok=True)
    return train_qlora_peft(dataset_path, base_model, adapter_dir,
                            max_steps=args.max_steps)


if __name__ == "__main__":
    sys.exit(main())
