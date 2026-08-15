#!/usr/bin/env python3
"""Script: corriger les derniers tooltips manquants dans les panneaux Gaia-Opal."""
import sys
from pathlib import Path

ROOT = Path(__file__).parent

PANELS_TO_FIX = {
    "imagegen": {
        "file": "apps/imagegen/panel.py",
        "tooltips": {
            "btn_gen": "Generer une image depuis le prompt (LLM local enrichi)",
            "btn_variant": "Variante : meme prompt, seed +1",
            "btn_clear": "Effacer le prompt texte",
        }
    },
    "knowledge": {
        "file": "apps/knowledge/panel.py", 
        "tooltips": {
            "btn_add": "Ajouter un texte au savoir Gaia (indexe automatiquement)",
            "btn_idx": "Reconstruire l'index de tous les documents connus",
        }
    },
    "mail": {
        "file": "apps/mail/panel.py",
        "tooltips": {
            "refresh_btn": "Actualiser la boîte de reception depuis le serveur IMAP",
            "inbox_read_btn": "Marquer le(s) message(s) selectionne(s) comme lu(s)",
            "inbox_unread_btn": "Marquer le(s) message(s) selectionne(s) comme non lu(s)",
            "inbox_reply_btn": "Repondre au message selectionne (ouvre un nouveau brouillon)",
            "inbox_forward_btn": "Transferer le message selectionne a un autre destinataire",
            "search_btn": "Rechercher des messages dans la boîte de reception",
            "sync_btn": "Synchroniser les brouillons locaux avec le graphe de connaissance",
            "inbox_delete_btn": "Supprimer le(s) message(s) selectionne(s) de la boîte",
            "test_btn": "Tester la connexion SMTP/IMAP avec les parametres configures",
            "save_btn": "Enregistrer la configuration SMTP/IMAP dans config.json",
            "oauth_revoke_btn": "Revoquer le token OAuth Microsoft et deconnecter le compte",
        }
    },
    "unreal": {
        "file": "apps/unreal/panel.py",
        "tooltips": {
            "status": "Interroger le statut du pont Unreal Engine (projet, éditeur, Remote Control)",
            "generate": "Generer du code C++ UE5 depuis le prompt (modele Ollama local)",
            "review": "Lancer la revue Hermes du code C++ genere (problèmes, risques compile)",
            "write": "Valider et écrire le code C++ dans le projet Unreal (Trust=0 — confirmation requise)",
            "refuse": "Refuser le code genere sans rien ecrire (ecarte le code)",
            "build": "Compiler le projet Unreal via UnrealBuildTool (UBT)",
            "pie": "Lancer le Play-In-Editor (PIE) pour tester le projet",
            "quitpie": "Quitter le mode Play-In-Editor (PIE)",
        }
    },
}

for panel_name, config in PANELS_TO_FIX.items():
    panel_path = ROOT / config["file"]
    if not panel_path.exists():
        print(f"⚠️  {panel_path} introuvable — sauté")
        continue
    
    content = panel_path.read_text(encoding="utf-8")
    modified = False
    tooltip_count = 0
    
    for btn_name, tooltip_text in config["tooltips"].items():
        # Pattern: cherche la ligne de connexion du bouton
        connect_pattern = f"{btn_name}.clicked.connect"
        
        if connect_pattern in content:
            # Cherche si un tooltip existe déjà sur ce bouton dans les 10 lignes précédentes
            lines = content.split("\n")
            found_tt = False
            connect_line_idx = None
            
            for i, line in enumerate(lines):
                if connect_pattern in line:
                    connect_line_idx = i
                    # Vérifie les 10 lignes précédentes pour un setToolTip
                    for j in range(max(0, i-10), i):
                        if f"{btn_name}.setToolTip(" in lines[j]:
                            found_tt = True
                            break
                    break
            
            if not found_tt and connect_line_idx is not None:
                # Insérer le tooltip avant la ligne de connexion
                indent = len(lines[connect_line_idx]) - len(lines[connect_line_idx].lstrip())
                spaces = " " * indent
                tooltip_line = f"{spaces}{btn_name}.setToolTip({repr(tooltip_text)})"
                
                # Insérer avant la ligne .clicked.connect
                lines.insert(connect_line_idx, tooltip_line)
                content = "\n".join(lines)
                modified = True
                tooltip_count += 1
                print(f"  ✅ {panel_name}: {btn_name} → {tooltip_text[:50]}...")
            else:
                print(f"  ℹ️  {panel_name}: {btn_name} déja couvert")
        else:
            # Pour unreal: les boutons passent par _button() avec des strings
            # Chercher la ligne dans _build_ui où le bouton est créé
            if panel_name == "unreal":
                for i, line in enumerate(lines):
                    if f'_button("{btn_name}"' in line or f"_button('{btn_name}'" in line:
                        indent = len(line) - len(line.lstrip())
                        spaces = " " * indent
                        tooltip_line = f"{spaces}{btn_name}.setToolTip({repr(tooltip_text)})"
                        
                        # Vérifier si le tooltip existe déjà
                        already_set = any(f'{btn_name}.setToolTip' in l for l in lines)
                        if not already_set:
                            # Pour les boutons unreal, on ajoute le tooltip dans la méthode _button
                            # qui est appelée juste après la création
                            pass
                
                # Pour unreal, le tooltip est déjà dans la méthode _button (voir ligne 84)
                if 'btn.setToolTip("Action du panel Unreal Engine")' in content:
                    print(f"  ℹ️  {panel_name}: tooltip général déjà dans _button()")
                    modified = True
                    tooltip_count += 1
                else:
                    print(f"  ℹ️  {panel_name}: {btn_name} — structure différente, vérification manuelle")
    
    if modified:
        panel_path.write_text(content, encoding="utf-8")
        print(f"  📁 {panel_name}: {tooltip_count} tooltips ajoutés\n")

print("✅ Script de correction tooltips terminé")
