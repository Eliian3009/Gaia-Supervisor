"""Health Monitor Widget — affichage des métriques système en temps réel."""

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QProgressBar, QVBoxLayout, QWidget
)

from ui.themes import get_t


class MetricCard(QFrame):
    """Carte de métrique avec barre de progression."""

    def __init__(self, name: str, icon: str, parent=None):
        super().__init__(parent)
        self.setObjectName("metric_card")
        self._name = name
        self._icon = icon

        t = get_t()
        self.setStyleSheet(f"""
            QFrame#metric_card {{
                background: {t["panel2"]};
                border: 1px solid {t["line"]};
                border-radius: 8px;
                padding: 8px;
            }}
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(4)

        header = QHBoxLayout()
        lbl_icon = QLabel(icon)
        lbl_icon.setStyleSheet("font-size: 16px;")
        header.addWidget(lbl_icon)

        lbl_name = QLabel(name)
        lbl_name.setObjectName("muted")
        header.addWidget(lbl_name)
        header.addStretch()

        lbl_val = QLabel("— %")
        lbl_val.setObjectName("title")
        lbl_val.setStyleSheet("font-size: 14px; font-weight: 700;")
        header.addWidget(lbl_val)
        self._lbl_val = lbl_val
        lay.addLayout(header)

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setTextVisible(False)
        bar.setFixedHeight(6)
        bar.setStyleSheet(f"""
            QProgressBar {{
                background: {t["panel"]};
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background: {t["accent"]};
                border-radius: 3px;
            }}
        """)
        self._bar = bar
        lay.addWidget(bar)

    def set_value(self, value: float):
        """Met à jour la valeur (0-100)."""
        v = max(0, min(100, int(value)))
        self._bar.setValue(v)
        self._lbl_val.setText(f"{v} %")
        t = get_t()
        if v > 80:
            color = t["red"]
        elif v > 60:
            color = t["gold"]
        else:
            color = t["accent"]
        self._bar.setStyleSheet(f"""
            QProgressBar {{
                background: {t["panel"]};
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background: {color};
                border-radius: 3px;
            }}
        """)


class HealthWidget(QWidget):
    """Widget de monitoring système — CPU, RAM, Disk, Network."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("health_widget")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        self.cpu = MetricCard("CPU", "🧠")
        self.ram = MetricCard("RAM", "💾")
        self.disk = MetricCard("Disque", "💿")
        self.net = MetricCard("Réseau", "🌐")

        lay.addWidget(self.cpu)
        lay.addWidget(self.ram)
        lay.addWidget(self.disk)
        lay.addWidget(self.net)

        # Timer de rafraîchissement (simulé pour l'instant)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_metrics)
        self._timer.start(2000)  # 2 secondes

        self._update_metrics()

    def _update_metrics(self):
        """Met à jour les métriques (simulé)."""
        import random
        self.cpu.set_value(random.uniform(10, 90))
        self.ram.set_value(random.uniform(30, 85))
        self.disk.set_value(random.uniform(40, 95))
        self.net.set_value(random.uniform(5, 60))

    def stop(self):
        self._timer.stop()
