"""
apply_review.py - Application SUPERVISEE des corrections Nemotron Ultra.

Usage :
    python apply_review.py --file apps/registry.py          # montre le diff (dry-run)
    python apply_review.py --file apps/registry.py --apply   # applique APRES validation

Norme : AUCUN apply automatique. Le script extrait le fixed_code propose par
Ultra depuis REVIEW-REPORT.md, affiche le diff, et n'ecrase que si --apply
(et encore : pense a valider le diff a l'ecran).
"""
import sys, os, re, argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE / "REVIEW-REPORT.md"


def extract_section(report: str, target: str) -> str | None:
    """Extrait la section du rapport (accepte '/' ou '\\' comme separateur)."""
    target_norm = target.replace("\\", "/")
    lines = report.splitlines()
    for i, l in enumerate(lines):
        if l.strip().startswith("## "):
            sec = l.strip()[3:].strip().replace("\\", "/")
            if sec == target_norm:
                start = i
                break
    else:
        return None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## ") and j > start:
            end = j
            break
    return "\n".join(lines[start:end])


def extract_fixed_code(section: str) -> str | None:
    """Recupere le bloc de code propose (dernier bloc python de la section)."""
    blocks = re.findall(r"```python\n(.*?)```", section, re.DOTALL)
    if blocks:
        return blocks[-1].strip()
    # fallback : <<FIXED>>...<<END>>
    m = re.findall(r"<<FIXED>>\n(.*?)<<END>>", section, re.DOTALL)
    if m:
        return m[-1].strip()
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--apply", action="store_true", help="applique APRES avoir lu le diff")
    args = ap.parse_args()

    if not REPORT.exists():
        print("REVIEW-REPORT.md introuvable"); sys.exit(1)
    section = extract_section(REPORT.read_text(encoding="utf-8"), args.file)
    if not section:
        print(f"Section '{args.file}' introuvable dans le rapport"); sys.exit(1)

    fixed = extract_fixed_code(section)
    if not fixed:
        print(f"Aucun fixed_code extrait pour {args.file} (Ultra a peut-etre juste decrit).")
        print("--- Resume Ultra ---")
        print(section[:1500])
        sys.exit(0)

    src = HERE / args.file
    current = src.read_text(encoding="utf-8") if src.exists() else ""
    print(f"=== DIFF (dry-run) : {args.file} ===")
    print(f"--- actuel ({len(current)} car) | propose ({len(fixed)} car) ---")
    # affiche les premieres lignes du propose pour validation
    print(fixed[:2000])
    print("..." if len(fixed) > 2000 else "")

    if args.apply:
        # SAUVEGARDE + ECRITURE (validation humaine supposee faite)
        bak = src.with_suffix(src.suffix + ".bak")
        bak.write_text(current, encoding="utf-8")
        src.write_text(fixed, encoding="utf-8")
        print(f"[APPLY] {args.file} ecrase. Sauvegarde : {bak.name}")
    else:
        print("[DRY-RUN] Rien n'est ecrit. Relance avec --apply pour appliquer (apres validation).")


if __name__ == "__main__":
    main()
