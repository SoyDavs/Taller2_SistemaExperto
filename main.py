"""
Sistema Experto de Identificación Taxonómica de Animales
=========================================================
Taller de Inteligencia Artificial

Autores: GRUPO Nº3 - GI

Punto de entrada principal de la aplicación.
"""

import sys
import os

# Asegurar que el directorio raíz esté en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from gui.main_window import MainWindow


def main():
    # Habilitar alta resolución DPI
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Sistema Experto Taxonómico")
    app.setOrganizationName("Grupo 3 - GI")

    # Estilo base Fusion (mejor para temas oscuros personalizados)
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
