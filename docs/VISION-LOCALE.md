# Vision Locale — Qwen2.5-VL-7B

**Date :** 2026-09-06  
**Modèle :** Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M (6 GB)

---

## État

| Aspect | Statut |
|--------|--------|
| Modèle installé | ✅ 6 GB |
| Capacité vision | ✅ (CLIP projector intégré) |
| CLI Ollama | ❌ Pas d'input images en CLI |
| API Ollama | ✅ Support via base64 |

---

## Intégration Gaia-Opal

La vision nécessite l'API Ollama (pas la CLI). Le module `vision_engine.py` dans `modules/` doit :

1. Charger une image (fichier ou capture caméra)
2. Encoder en base64
3. Appeler `http://localhost:11434/api/generate` avec le modèle Qwen2.5-VL-7B
4. Retourner la description/texte

---

## API Endpoint

```python
import requests
import base64

def describe_image(image_path: str, prompt: str = "Décris cette image en français") -> str:
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()
    
    resp = requests.post("http://localhost:11434/api/generate", json={
        "model": "hf.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M",
        "prompt": prompt,
        "images": [img_b64],
        "stream": False,
    })
    return resp.json()["response"]
```

---

## Prochaines étapes

1. Implémenter `modules/vision_engine.py` avec l'API Ollama
2. Intégrer avec la caméra USB (`UVC HD Camera`)
3. Ajouter un panneau UI "Vision" dans les 32 panneaux Gaia-Opal
4. Temps de réponse estimé : ~10s par image

---

*Document créé le 2026-09-06*
