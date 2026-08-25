"""Merge des 2 shards GGUF via GGUFReader+GGUFWriter (exclut split.* metadata).
Produit un fichier unique valide pour Ollama."""
from gguf import GGUFReader, GGUFWriter
import os

S1 = "models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
OUT = "models/Qwen2.5-7B-Instruct-Q4_K_M.gguf"

reader = GGUFReader(S1)
arch = reader.fields.get("general.architecture")
arch_name = getattr(arch, "contents", None) or getattr(arch, "value", None) or "qwen2"
print("arch:", arch_name)

writer = GGUFWriter(OUT, str(arch_name))

# copy metadata (skip split.*)
for key in reader.fields:
    k = str(key)
    if k.startswith("split.") or k == "GGUF.split" :
        continue
    field = reader.fields[key]
    val = getattr(field, "contents", None)
    if val is None:
        val = getattr(field, "value", None)
    try:
        writer.add_metadata(k, val)
    except Exception as e:
        print(f"  skip meta {k}: {e}")

# add tensors (copie des data depuis les shards)
n = len(reader.tensors)
for i, info in enumerate(reader.tensors):
    data = reader.tensor_data[info.data_offset:info.data_offset + info.data_length]
    writer.add_tensor(info.name, data, info.tensor_type, list(info.shape))
    if i % 40 == 0:
        print(f"  tensor {i}/{n}")

writer.write_header_to_file()
writer.write_tensor_data_to_file()
print(f"FICHIER UNIQUE: {os.path.getsize(OUT)} bytes")
