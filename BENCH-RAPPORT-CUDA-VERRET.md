# Rapport bench — Fonctionnalités, perf, CUDA/image, objets, Verret

*Run total : 11 PASS / 0 FAIL / 2 SKIP — 297 ms*

## Cible Verret / écran

- Wi‑Fi SSID : `Verret`
- Bluetooth : `Verret-TV-65`
- Écran : **65-pouces**

## État génération d'image (CUDA)

```json
{
  "ok": false,
  "torch": false,
  "diffusers": false,
  "cuda": false,
  "device": "none",
  "gpu_name": null,
  "model_default": "stabilityai/sd-turbo",
  "error_torch": "No module named 'torch'",
  "error_diffusers": "No module named 'diffusers'"
}
```

## État génération d'objets 3D (STL)

```json
{
  "ok": false,
  "cadquery": false,
  "trimesh": false,
  "ollama": false,
  "models_dir": "/tmp/gaia-bench2-151453/models",
  "error_cadquery": "No module named 'cadquery'",
  "error_trimesh": "No module named 'trimesh'"
}
```

## Lignes de bench

| Section | Check | Status | ms | Détail |
|---------|-------|--------|----|--------|
| features | apps.registry | PASS | 7.06 | n=14 |
| features | ToolRegistry | PASS | 166.73 | tools=127 noise=0 |
| perf | build_all_panels | PASS | 34.67 | 14/14 |
| perf | GaiaOpalWindow | PASS | 70.1 | panels=14 |
| features | mail_draft+token_gate | PASS | 0.58 | draft=draft_1785793695165 block=needs_confirm_token |
| cuda | image_cuda_status | PASS | 0.14 | torch=False diffusers=False cuda=False device=none gpu=None |
| cuda | image_illustrate | SKIP | 0.0 | SKIP deps manquantes — installer torch+diffusers CUDA sur PC (No module named 'torch') |
| object3d | object_status | PASS | 17.32 | cadquery=False trimesh=False ollama=False |
| object3d | generate_from_spec STL | SKIP | 0.0 | SKIP cadquery/trimesh absents — pip install cadquery trimesh sur PC |
| verret | wifi_scan_find_ssid | PASS | 0.02 | backend=sim found=True ssids=['GaiaHome', 'Verret', 'Freebox-4A04', 'Guest-Open', 'Voisin-WPA2'] |
| verret | wifi_connect_validate | PASS | 0.31 | backend=sim ok=True status_ssid=Verret screen=65-pouces |
| verret | bt_scan_find_tv65 | PASS | 0.03 | backend=sim target=Verret-TV-65 addr=65:65:00:AA:BB:CC |
| verret | bt_pair_connect_validate | PASS | 0.36 | blocked=needs_confirm_token paired_ok=True connected=True screen=65-pouces |

## Validation PC réelle (Verret + 65")

1. Allumer l'écran 65" / TV Verret, activer Wi‑Fi + Bluetooth.
2. `Lancer-GaiaOpal-Avec-Ollama.bat`
3. Dans PowerShell (repo) :

```powershell
$env:GAIA_NET_BACKEND='windows'
$env:GAIA_BT_BACKEND='windows'
$env:GAIA_VERRET_WIFI='Verret'          # adapter si SSID différent
$env:GAIA_VERRET_BT='Verret-TV-65'      # ou nom BT affiché
$env:GAIA_VERRET_WIFI_PASS='********'   # si WPA
python scripts\bench_gaia_full.py --json bench_verret.json
```

4. Ou double-clic `Bench-Verret-Connections.bat`

## Notes cloud

- Cloud sans GPU → image CUDA = SKIP (deps) ; code prêt pour RTX (`float16` + `cuda`).
- Cloud sans cadquery → objet STL = SKIP ; `generate_from_spec` prêt sur PC.
- SIM inclut SSID `Verret` + BT `Verret-TV-65` pour valider le flux Trust=0.

