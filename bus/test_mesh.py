"""Test réel gaia_bus en mode loopback : publie gaia.ping et attend la réponse.

Usage:
    python bus/test_mesh.py          # exit 0 si le round-trip réussit
"""
import asyncio
import sys

sys.path.insert(0, ".")

from bus.client import GaiaBus  # noqa: E402

PING_SUBJECT = "gaia.ping"


async def main() -> int:
    async with GaiaBus() as bus:
        received = {}

        def handler(subject, payload):
            received["payload"] = payload
            return {"ok": True, "pong": payload.get("msg", ""), "node": "loopback"}

        await bus.subscribe(PING_SUBJECT, handler)

        reply = await bus.request(PING_SUBJECT, {"msg": "mesh-check"}, timeout=5.0)
        if reply is None:
            print("ÉCHEC : pas de réponse sur", PING_SUBJECT)
            return 1
        print("Réponse reçue :", reply)
        assert reply.get("ok") is True, f"réponse inattendue: {reply}"
        assert reply.get("pong") == "mesh-check"
        print("TEST MESH LOOPBACK : OK")
        return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
