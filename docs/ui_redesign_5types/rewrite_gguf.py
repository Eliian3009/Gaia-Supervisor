"""Reecrit un GGUF unique depuis les 2 shards via GGUFReader+GGUFWriter.
Skip les metadata split.* (qui declarent le split). Resultat = fichier unique valide."""
from gguf import GGUFReader, GGUFWriter
import numpy as np

S1 = "models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
OUT = "models/Qwen2.5-7B-Instruct-Q4_K_M.gguf"

reader = GGUFReader(S1)
arch = reader.get_field("general.architecture").contents
writer = GGUFWriter(OUT, str(arch))

# Metadata : mappage type GGUF -> methode writer
TYPE_MAP = {
    0: "add_uint8", 1: "add_int8", 2: "add_uint16", 3: "add_int16",
    4: "add_uint32", 5: "add_int32", 6: "add_float32", 7: "add_bool",
    8: "add_string", 10: "add_uint64", 11: "add_int64", 12: "add_float64",
}
n_meta = 0
for key in reader.fields:
    k = str(key)
    if k.startswith("split."):
        continue
    field = reader.get_field(k)
    t = field.types[0] if isinstance(field.types, list) else field.types
    val = field.contents()
    if t in TYPE_MAP:
        getattr(writer, TYPE_MAP[t])(k, val)
        n_meta += 1
    elif t == 9:  # ARRAY
        try:
            # val = (subtype, values) ou values direct
            if isinstance(val, tuple) and len(val) == 2:
                subtype, values = val
            else:
                subtype, values = field.types[1], val
            values = list(values)
            if k == "tokenizer.ggml.tokens":
                writer.add_token_list(values)
            elif k == "tokenizer.ggml.merges":
                writer.add_token_merges(values)
            elif k == "tokenizer.ggml.token_type":
                writer.add_token_types(values)
            else:
                writer.add_array(k, subtype, values)
            n_meta += 1
        except Exception as e:
            print(f"  skip array {k}: {e}")
    else:
        print(f"  skip type {t} {k}")

print(f"metadata copiees: {n_meta}")

# Tensors
n_t = len(reader.tensors)
for i, info in enumerate(reader.tensors):
    data = reader.get_tensor(i)
    arr = np.frombuffer(data.data, dtype=np.uint8)
    writer.add_tensor_info(info.name, list(info.shape), arr.dtype, arr.nbytes, raw_dtype=info.tensor_type)
    writer.tensors[-1][info.name].tensor = arr
    if i % 40 == 0:
        print(f"  tensor {i}/{n_t}")

writer.write_header_to_file()
writer.write_kv_data_to_file()
writer.write_tensors_to_file()
print(f"FICHIER UNIQUE ECRIT: {OUT}")
