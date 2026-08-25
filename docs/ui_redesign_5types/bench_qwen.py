"""Benchmark comparatif Qwen via Ollama API locale.
Mesure: temps, tokens/s, VRAM (nvidia-smi) pour chaque modele sur prompts identiques.
Usage leger: 3 modeles x 3 prompts, stream des tokens pour mesurer le debit.
"""
import json, time, urllib.request, subprocess, sys

MODELS = ["qwen38-27b:q2kxl", "qwen3:14b", "qwen3.6"]
PROMPTS = [
    ("raisonnement", "Explique en 5 etapes logiques comment fonctionne un systeme de cache distribue avec invalidation TTL."),
    ("creation", "Ecris un court paragraphe poetique (3 phrases) sur l'automne en bretagne."),
    ("code", "En Python, ecris une fonction qui calcule la mediane d'une liste sans utiliser de bibliotheque externe."),
]
URL = "http://127.0.0.1:11434/api/generate"

def vram_used():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True)
        return int(out.strip().split("\n")[0])
    except Exception as e:
        return -1

def gen(model, prompt):
    payload = json.dumps({
        "model": model, "prompt": prompt, "stream": True,
        "options": {"temperature": 0.4, "num_ctx": 4096}
    }).encode()
    t0 = time.time()
    first_tok = None
    n_tok = 0
    req = urllib.request.Request(URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        for line in r:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if "response" in obj and obj["response"]:
                if first_tok is None:
                    first_tok = time.time() - t0
                n_tok += 1
            if obj.get("done"):
                tt = time.time() - t0
                return {
                    "tokens": n_tok,
                    "total_s": round(tt, 2),
                    "first_tok_s": round(first_tok, 2) if first_tok else None,
                    "tok_s": round(n_tok / tt, 1) if tt > 0 else 0,
                }
    return {"tokens": n_tok, "total_s": round(time.time()-t0, 2), "first_tok_s": None, "tok_s": 0}

print("=== BENCHMARK COMPARATIF QWEN ===")
results = {}
for m in MODELS:
    print(f"\n--- Modele: {m} ---")
    v0 = vram_used()
    agg = {"tokens": 0, "total_s": 0.0, "first_sum": 0.0, "first_n": 0, "tok_s_list": []}
    for tag, p in PROMPTS:
        r = gen(m, p)
        agg["tokens"] += r["tokens"]
        agg["total_s"] += r["total_s"]
        if r["first_tok_s"]:
            agg["first_sum"] += r["first_tok_s"]; agg["first_n"] += 1
        agg["tok_s_list"].append(r["tok_s"])
        print(f"  [{tag}] tokens={r['tokens']:>4}  temps={r['total_s']:>6}s  premier_tok={r['first_tok_s']}s  debit={r['tok_s']} tok/s")
    v1 = vram_used()
    results[m] = {
        "vram_avant": v0, "vram_apres": v1, "vram_pic": max(v0, v1),
        "total_tokens": agg["tokens"], "total_s": round(agg["total_s"], 2),
        "avg_first_tok": round(agg["first_sum"]/agg["first_n"], 2) if agg["first_n"] else None,
        "avg_tok_s": round(agg["tokens"]/agg["total_s"], 1),
        "min_tok_s": min(agg["tok_s_list"]), "max_tok_s": max(agg["tok_s_list"]),
    }
    print(f"  >> VRAM: {v0} -> {v1} MiB | debit moyen: {results[m]['avg_tok_s']} tok/s | 1er tok: {results[m]['avg_first_tok']}s")

print("\n=== TABLEAU COMPARATIF ===")
hdr = f"{'Modele':<18} {'VRAM(MiB)':>10} {'Tokens':>8} {'Temps(s)':>9} {'1er tok(s)':>10} {'tok/s':>7}"
print(hdr); print("-"*len(hdr))
for m, r in results.items():
    print(f"{m:<18} {r['vram_pic']:>10} {r['total_tokens']:>8} {r['total_s']:>9} {str(r['avg_first_tok']):>10} {r['avg_tok_s']:>7}")

with open("ui_redesign_5types/bench_qwen_results.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nResultats sauves: ui_redesign_5types/bench_qwen_results.json")
