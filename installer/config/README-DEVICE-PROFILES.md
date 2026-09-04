# Profils d’appareil Gaia

Les profils sont des configurations de déploiement, pas des nœuds supplémentaires.

| Profil | Appareil | Fonction |
|---|---|---|
| `windows` | PC-Puissance | compute, Ollama CUDA, UI complète |
| `minipc` | mini-PC Nobara | head, perception, délégation IA |
| `tablet` | tablette | PWA/tactile, capteurs selon matériel |
| `mobile` | iPhone | client distant Tailscale |
| `omarchy` | Try Omarchy | environnement Linux isolé |
| `auto` | tous | résolution par config, environnement puis OS |

Les adresses et ports viennent de `gaia.json`. Les exemples doivent être copiés puis
adaptés au matériel ; aucun secret ne doit être placé dans ces fichiers.
