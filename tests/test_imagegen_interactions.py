"""Interaction contracts for the simplified Image generator panel."""
from __future__ import annotations

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("GAIA_SIMPLE_UI", "1")

from PyQt6.QtWidgets import QApplication, QPushButton


class TestImageGenInteractions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from apps.imagegen.panel import ImageGenPanel

        self.panel = ImageGenPanel()
        self.panel.show()
        self.app.processEvents()

    def tearDown(self):
        self.panel.close()
        self.panel.deleteLater()
        self.app.processEvents()

    def _visible_buttons(self, text: str) -> list[QPushButton]:
        return [
            button
            for button in self.panel.findChildren(QPushButton)
            if button.text() == text and button.isVisible()
        ]

    def test_simple_view_exposes_prompt_and_single_action_set(self):
        self.assertTrue(self.panel.prompt.isVisible())
        self.assertEqual(len(self._visible_buttons("Générer")), 1)
        self.assertEqual(len(self._visible_buttons("Variante")), 1)
        self.assertEqual(len(self._visible_buttons("Effacer prompt")), 1)

    def test_create_toggle_reveals_options_without_duplicating_actions(self):
        options = self._visible_buttons("＋ Options de génération")
        self.assertEqual(len(options), 1)
        options[0].click()
        self.app.processEvents()

        self.assertTrue(self.panel.enrich.isVisible())
        self.assertEqual(len(self._visible_buttons("Générer")), 1)
        self.assertEqual(len(self._visible_buttons("Variante")), 1)
        self.assertEqual(len(self._visible_buttons("Effacer prompt")), 1)

    def test_visible_buttons_have_expected_safe_state_transitions(self):
        self.panel.status.setText("Occupation")
        self._visible_buttons("↻")[0].click()
        self.assertEqual(self.panel.status.text(), "Prêt")

        self._visible_buttons("Générer")[0].click()
        self.assertEqual(self.panel.status.text(), "⚠ Prompt vide")
        self._visible_buttons("Variante")[0].click()
        self.assertEqual(self.panel.status.text(), "⚠ Prompt vide")

        self.panel.prompt.setPlainText("une scène ambre")
        self._visible_buttons("Effacer prompt")[0].click()
        self.assertEqual(self.panel.prompt.toPlainText(), "")

        details = self._visible_buttons("▸ Détails techniques")
        self.assertEqual(len(details), 1)
        details[0].click()
        self.app.processEvents()
        self.assertTrue(self.panel.detail_output.isVisible())
        self.assertEqual(details[0].text(), "▾ Détails techniques")


class TestCenterStageChrome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_module_header_does_not_repeat_agent_as_badge(self):
        from apps.registry import panel_index
        from ui.center_stage import CenterStage

        stage = CenterStage()
        stage.show()
        self.app.processEvents()
        try:
            stage._update_chrome(panel_index("imagegen"))
            self.assertIn("Création", stage._crumb.text())
            self.assertEqual(stage._agent_badge.text(), "")
            self.assertFalse(stage._agent_badge.isVisible())
        finally:
            stage.close()
            stage.deleteLater()
            self.app.processEvents()
