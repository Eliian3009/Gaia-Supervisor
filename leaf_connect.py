#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
leaf_connect.py — Le mini-PC (10.0.0.2) se connecte en tant que leaf/node
au NATS du PC Puissance (10.0.0.1:4222).

Avantage : pas besoin d'ouvrir le firewall 4222 sur le mini-PC.
Le mini-PC initie la connexion SORTANTE vers 10.0.0.1:4222 (généralement autonome).

Dépendances : pip install nats-py
Usage : python leaf_connect.py
"""
import asyncio
import json
import os
import sys

NATS_URL = os.getenv("NATS_URL", "nats://10.0.0.1:4222")
NODE_ID = os.getenv("GAIA_NODE", "mini-pc-relais")


async def publish_reply(nc, reply, payload) -> None:
    """Publie une réponse request/reply ; no-op si le sujet reply est vide."""
    if not reply:
        return
    body = payload if isinstance(payload, (bytes, bytearray)) else json.dumps(payload).encode()
    await nc.publish(reply, body)


async def main():
    try:
        from nats.aio.client import Client as NATS
    except ImportError:
        print("[leaf] ❌ nats-py non installé. Lancez : pip install nats-py")
        return 1

    print(f"[leaf] Connexion au NATS du PC Puissance: {NATS_URL}")
    nc = NATS()
    try:
        await nc.connect(NATS_URL)
    except Exception as e:
        print(f"[leaf] ❌ Connexion échouée: {e}")
        return 1

    print("[leaf] CONNECTÉ au mesh Gaia !")

    async def handle_ping(msg):
        print(f"[leaf] ping reçu: {msg.data}")
        await publish_reply(nc, msg.reply, {
            "pong": True, "node": NODE_ID, "ip": "10.0.0.2"
        })

    await nc.subscribe("gaia.ping", cb=handle_ping)

    print("[leaf] Abonné à gaia.ping")
    print("[leaf] Ctrl+C pour quitter")
    try:
        while True:
            await asyncio.sleep(3600)
    except KeyboardInterrupt:
        pass
    finally:
        await nc.close()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
