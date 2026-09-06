"""Tests de modules/image_perf.py — politique torch.compile + attention slicing.

Aucun GPU ni modèle requis : on utilise un faux pipe. Vérifie surtout le
contrat "jamais bloquant" (aucune exception ne remonte au pipe image).
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for _p in (REPO, REPO / "core", REPO / "modules"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import image_perf  # noqa: E402
import pytest


def _fake_unet():
    """Un vrai nn.Module : `torch.compile` refuse un objet quelconque."""
    try:
        import torch
        return torch.nn.Conv2d(4, 4, 1)
    except Exception:
        return object()


class FakePipe:
    """Pipe minimal : enregistre les appels slicing, expose un faux unet."""

    def __init__(self, with_unet=True):
        self.unet = _fake_unet() if with_unet else None
        self.slicing = None

    def enable_attention_slicing(self):
        self.slicing = True

    def disable_attention_slicing(self):
        self.slicing = False


class BrokenPipe:
    """Pipe hostile : tout lève. Le module ne doit JAMAIS propager."""

    unet = None

    def enable_attention_slicing(self):
        raise RuntimeError("boom")

    def disable_attention_slicing(self):
        raise RuntimeError("boom")


class ImagePerfTest(unittest.TestCase):
    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in ("GAIA_IMAGE_COMPILE", "GAIA_IMAGE_SLICING")}

    def tearDown(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @pytest.mark.slow
    def test_compile_off_ne_compile_pas(self):
        os.environ["GAIA_IMAGE_COMPILE"] = "off"
        res = image_perf.compile_pipe(FakePipe())
        self.assertFalse(res["active"])
        self.assertIsNone(res["backend"])

    @pytest.mark.slow
    def test_backend_inconnu_refuse_proprement(self):
        os.environ["GAIA_IMAGE_COMPILE"] = "n-importe-quoi"
        res = image_perf.compile_pipe(FakePipe())
        self.assertFalse(res["active"])
        self.assertIn("inconnu", res["reason"])

    @pytest.mark.slow
    def test_pipe_sans_unet(self):
        os.environ["GAIA_IMAGE_COMPILE"] = "auto"
        res = image_perf.compile_pipe(FakePipe(with_unet=False))
        self.assertFalse(res["active"])

    @pytest.mark.slow
    def test_slicing_force_on_et_off(self):
        os.environ["GAIA_IMAGE_SLICING"] = "on"
        p = FakePipe()
        self.assertTrue(image_perf.apply_slicing(p)["enabled"])
        self.assertTrue(p.slicing)

        os.environ["GAIA_IMAGE_SLICING"] = "off"
        p2 = FakePipe()
        self.assertFalse(image_perf.apply_slicing(p2)["enabled"])
        self.assertFalse(p2.slicing)

    @pytest.mark.slow
    def test_apply_perf_jamais_bloquant(self):
        os.environ["GAIA_IMAGE_COMPILE"] = "auto"
        os.environ["GAIA_IMAGE_SLICING"] = "auto"
        info = image_perf.apply_perf(BrokenPipe())   # ne doit pas lever
        self.assertIn("compile", info)
        self.assertIn("slicing", info)
        self.assertEqual(image_perf.status()["compile"], info["compile"])

    @pytest.mark.slow
    def test_auto_exclut_cudagraphs(self):
        """En mode auto on ne doit jamais retenir cudagraphs (mesuré plus lent)."""
        self.assertNotIn("cudagraphs", image_perf.AUTO_BACKENDS)
        os.environ["GAIA_IMAGE_COMPILE"] = "auto"
        res = image_perf.compile_pipe(FakePipe())
        self.assertNotEqual(res.get("backend"), "cudagraphs")

    @pytest.mark.slow
    def test_backend_force_s_applique_si_sonde_ok(self):
        """Forcer un backend qui passe la sonde doit réellement compiler l'UNet."""
        ok, detail = image_perf.probe_backend("cudagraphs")
        if not ok:
            self.skipTest("cudagraphs indisponible ici: %s" % detail)
        os.environ["GAIA_IMAGE_COMPILE"] = "cudagraphs"
        pipe = FakePipe()
        res = image_perf.compile_pipe(pipe)
        self.assertTrue(res["active"], res["reason"])
        self.assertEqual(res["backend"], "cudagraphs")


if __name__ == "__main__":
    unittest.main()
