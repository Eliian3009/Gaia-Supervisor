"""gaia_bus — client NATS minimal pour le mesh Gaia (publish/subscribe + request/reply)."""
import asyncio
import inspect
import json
import os
import uuid
from contextlib import asynccontextmanager

NATS_URL = os.environ.get("NATS_URL", "nats://127.0.0.1:4222")


class GaiaBus:
    """Client léger autour de nats-py.

    Usage:
        async with GaiaBus() as bus:
            await bus.publish("gaia.ping", {"msg": "hi"})
            reply = await bus.request("gaia.ping", {"msg": "hi"})
    """

    def __init__(self, url: str | None = None):
        self.url = url or NATS_URL
        self.nc = None
        self._subs = []

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *exc):
        await self.close()

    async def connect(self):
        import nats
        self.nc = await nats.connect(self.url, connect_timeout=5)

    async def close(self):
        for sub in self._subs:
            try:
                await sub.unsubscribe()
            except Exception:
                pass
        self._subs.clear()
        if self.nc is not None:
            try:
                await self.nc.drain()
            except Exception:
                pass
            self.nc = None

    @staticmethod
    def _encode(payload) -> bytes:
        if isinstance(payload, (bytes, bytearray)):
            return bytes(payload)
        if isinstance(payload, str):
            return payload.encode()
        return json.dumps(payload).encode()

    @staticmethod
    def _decode(data: bytes):
        try:
            return json.loads(data.decode())
        except Exception:
            return data.decode(errors="replace")

    async def publish(self, subject: str, payload) -> None:
        await self.nc.publish(subject, self._encode(payload))

    async def subscribe(self, subject: str, handler, queue: str = "") -> None:
        """handler(subject, payload_decoded) -> réponse (encodée automatiquement).

        Les handlers synchrones tournent dans un executor pour ne pas bloquer
        la boucle NATS (PING / autres messages). `queue` = groupe de files NATS
        (un seul consommateur par message).
        """

        async def _cb(msg):
            payload = self._decode(msg.data)
            try:
                if inspect.iscoroutinefunction(handler):
                    result = await handler(msg.subject, payload)
                else:
                    loop = asyncio.get_running_loop()
                    result = await loop.run_in_executor(
                        None, handler, msg.subject, payload
                    )
                    if inspect.iscoroutine(result):
                        result = await result
            except Exception as e:
                result = {"ok": False, "error": str(e)}
            if msg.reply and result is not None:
                await self.nc.publish(msg.reply, self._encode(result))

        sub = await self.nc.subscribe(subject, cb=_cb, queue=queue)
        self._subs.append(sub)
        return sub

    async def request(self, subject: str, payload, timeout: float = 5.0):
        """Request/reply : renvoie la réponse décodée ou None si timeout."""
        try:
            reply = await self.nc.request(
                subject, self._encode(payload), timeout=timeout
            )
        except TimeoutError:
            return None
        return self._decode(reply.data)

    @property
    def inbox(self) -> str:
        return f"_INBOX.{uuid.uuid4().hex}"


@asynccontextmanager
async def gaia_bus(url: str | None = None):
    bus = GaiaBus(url)
    await bus.connect()
    try:
        yield bus
    finally:
        await bus.close()
