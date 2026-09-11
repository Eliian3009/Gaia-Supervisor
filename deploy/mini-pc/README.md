# Déploiement mini-PC (Omarchy) — Gaia-Opal Rust Core

**Binaire prêt (claim de ce dossier) :** `target/x86_64-unknown-linux-gnu/release/gaia-rust-core`  
**Audit cloud 2026-09-11 :** `cd rust_core && cargo test` = 52 passed ; `cargo build --release` produit `rust_core/target/release/gaia-rust-core` (bind documenté `0.0.0.0:8080`). `--offline` OK **après** fetch crates.io. Traiter ce README comme un **runbook Omarchy** (systemd/deploy.sh **non** joués ici).  
**Service :** `gaia-rust.service` (systemd)  
**Script :** `deploy.sh`

---

## Prérequis (à faire UNE FOIS sur le mini-PC)

```bash
# 1. Activer SSH
sudo systemctl enable sshd
sudo systemctl start sshd

# 2. Créer l'utilisateur gaia
sudo useradd -m -s /bin/bash gaia
sudo passwd gaia
sudo usermod -aG wheel gaia  # ou sudo selon la distro

# 3. Ouvrir le port 8080 dans le firewall
sudo ufw allow 8080/tcp
# ou
sudo iptables -A INPUT -p tcp --dport 8080 -j ACCEPT
```

## Déploiement

Depuis WSL (PC-Puissance) :
```bash
cd deploy/mini-pc
bash deploy.sh
```

Manuellement (si pas de SSH automatisé) :

```bash
# Copier le binaire
scp rust_core/target/x86_64-unknown-linux-gnu/release/gaia-rust-core gaia@10.0.0.2:/tmp/

# Sur le mini-PC
sudo mkdir -p /opt/gaia-rust-core
sudo mv /tmp/gaia-rust-core /opt/gaia-rust-core/
sudo chmod +x /opt/gaia-rust-core/gaia-rust-core

# Installer le service
sudo cp gaia-rust.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable gaia-rust
sudo systemctl start gaia-rust

# Vérifier
curl http://10.0.0.2:8080/health
```

## Vérification post-déploiement

```bash
# Statut service
sudo systemctl status gaia-rust

# Logs
sudo journalctl -u gaia-rust -f

# Test depuis PC-Puissance
curl http://10.0.0.2:8080/health
curl http://10.0.0.2:8080/mesh/devices
```

## Dépannage

| Problème | Solution |
|----------|----------|
| SSH timeout | Vérifier `sshd` actif + firewall |
| Permission denied | Vérifier `chmod +x` + propriétaire |
| Port 8080 fermé | `sudo ufw allow 8080` |
| Service crash | `journalctl -u gaia-rust -n 50` |