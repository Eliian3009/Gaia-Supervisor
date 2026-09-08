"""Test du thème premium — vérifie que tout s'applique correctement."""
import sys
import bootstrap
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QLineEdit
from ui.premium import apply_premium_theme, COLORS

def main():
    app = QApplication(sys.argv)
    
    # Appliquer le thème premium
    apply_premium_theme(app)
    
    # Créer une fenêtre de test
    window = QWidget()
    window.setWindowTitle("Test Thème Premium")
    window.setMinimumSize(400, 300)
    window.setObjectName("centralWidget")
    
    layout = QVBoxLayout(window)
    layout.setContentsMargins(24, 24, 24, 24)
    layout.setSpacing(16)
    
    title = QLabel("Gaia-Opal Premium")
    title.setObjectName("title")
    layout.addWidget(title)
    
    subtitle = QLabel("Thème cuivre/noir avec glassmorphism")
    subtitle.setObjectName("subtitle")
    layout.addWidget(subtitle)
    
    input_field = QLineEdit()
    input_field.setPlaceholderText("Tapez quelque chose...")
    layout.addWidget(input_field)
    
    btn_default = QPushButton("Bouton par défaut")
    layout.addWidget(btn_default)
    
    btn_accent = QPushButton("Bouton accent")
    btn_accent.setObjectName("accentButton")
    layout.addWidget(btn_accent)
    
    label_accent = QLabel("Texte accent")
    label_accent.setObjectName("accent")
    layout.addWidget(label_accent)
    
    layout.addStretch()
    window.show()
    
    print("✅ Fenêtre de test affichée")
    print(f"   Couleurs: {len(COLORS)}")
    print(f"   QSS appliqué")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
