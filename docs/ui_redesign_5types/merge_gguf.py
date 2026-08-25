"""Fusion propre de 2 shards GGUF split (llama.cpp pattern) en un seul fichier.
Lit l'en-tete du shard1 via gguf.GGUFReader -> data_offset = fin d'en-tete.
Copie shard1 entier, puis append shard2 en skippant son en-tete (meme taille).
"""
import shutil, sys
from gguf import GGUFReader

S1 = "models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
S2 = "models/qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf"
OUT = "models/Qwen2.5-7B-Instruct-Q4_K_M.gguf"

r = GGUFReader(S1)
header_len = r.tensors[0].data_offset
print(f"header_len = {header_len} bytes")

with open(OUT, "wb") as o, open(S1, "rb") as s1:
    shutil.copyfileobj(s1, o)
print(f"shard1 copie ({header_len} header + data)")

with open(OUT, "ab") as o, open(S2, "rb") as s2:
    s2.seek(header_len)
    shutil.copyfileobj(s2, o)
print(f"shard2 data appended (skip {header_len} header)")

import os
print(f"fichier fusionne: {os.path.getsize(OUT)} bytes")
