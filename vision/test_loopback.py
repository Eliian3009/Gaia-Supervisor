# -*- coding: utf-8 -*-
"""Test loopback vision : PNG local (PIL) -> gaia.vision.request -> réponse JSON."""
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bus.client import GaiaBus  # noqa: E402

from PIL import Image, ImageDraw  # noqa: E402

IMG = os.path.join(os.environ.get("TEMP", "."), "gaia_vision_test.png")
img = Image.new("RGB", (320, 180), (30, 30, 60))
d = ImageDraw.Draw(img)
d.rectangle([40, 40, 280, 140], fill=(220, 60, 60))
d.ellipse([120, 20, 200, 100], fill=(250, 210, 60))
img.save(IMG)
print("image:", IMG)


async def main():
    bus = GaiaBus()
    await bus.connect()
    ok = []
    t0 = time.time()
    r1 = await bus.request("gaia.vision.request",
                           {"image_path": IMG,
                            "prompt": "Décris cette image en une phrase.",
                            "action_mode": "describe"}, timeout=170)
    print("describe (%.1fs):" % (time.time() - t0),
          json.dumps(r1, ensure_ascii=False)[:600])
    ok.append(bool(r1 and r1.get("ok")))

    t0 = time.time()
    r2 = await bus.request("gaia.vision.request",
                           {"image_path": IMG,
                            "prompt": "Clique sur le cercle jaune.",
                            "action_mode": "tools"}, timeout=170)
    print("tools (%.1fs):" % (time.time() - t0),
          json.dumps(r2, ensure_ascii=False)[:600])
    ok.append(bool(r2 and r2.get("ok") and r2.get("actions") is not None))

    print("RESULT:", "PASS" if all(ok) else f"FAIL {ok}")
    await bus.close()
    sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    asyncio.run(main())
