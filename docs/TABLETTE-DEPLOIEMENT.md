# Déploiement tablette Gaia

La tablette est conservée comme client/capteur Gaia. Elle n’est pas inscrite dans
le `NodeRegistry`, qui reste limité aux deux nœuds physiques canoniques.

## Choix selon le matériel

| Matériel / OS | Interface | Contrôle |
|---|---|---|
| iPadOS ou Android | PWA Gaia | Tailscale + passerelle Gaia |
| Linux x86_64 | PWA, ou PyQt6/QML si validé | SSH facultatif + passerelle |
| Linux ARM | PWA privilégiée | SSH facultatif + passerelle |
| OS propriétaire inconnu | navigateur compatible | passerelle uniquement |

## Configuration

Copier `installer/config/gaia.tablet.json` vers la source de configuration de
l’installation puis définir les adresses réelles. Le fichier fourni :

- applique le profil `tablet` ;
- fixe `register_as_node=false` ;
- lie le serveur local à la boucle locale par défaut ;
- laisse MQTT désactivé jusqu’à configuration d’un broker privé ;
- ne contient aucun secret.

## Validation matérielle avant installation native

1. identifier le fabricant, le modèle, le processeur et l’architecture ;
2. confirmer le déverrouillage officiel du démarrage ;
3. vérifier caméra, micro, tactile et audio avec les outils de l’OS réel ;
4. choisir ensuite une image officiellement compatible.

Aucune commande `eflash`, image `marchy-tablette.img` ou procédure de flash n’est
prescrite sans cette identification. Cette restriction conserve l’objectif tablette
tout en évitant de rendre l’appareil inutilisable.
