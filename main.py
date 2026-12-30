import sys
import os

"""PROfolio - Portfolio Profesional"""

# ── Make sure the project root is on the path ──────────────
if getattr(sys, "frozen", False):
    app_dir = os.path.dirname(sys.executable)
else:
    app_dir = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, app_dir)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QFontDatabase

from core.database import initialize_database
from ui.main_window import MainWindow
from config import FONTS
from utils.helpers import resource_path


def _load_custom_fonts():
    loaded = []
    for family, filename in FONTS.items():
        path = resource_path(os.path.join("assets/fonts", filename))
        if not os.path.exists(path):
            print(f"  [fonts] {filename} no encontrado — se usará la fuente del sistema")
            continue
        font_id = QFontDatabase.addApplicationFont(path)
        if font_id == -1:
            print(f"  [fonts] Error cargando {filename}")
            continue
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            print(f"  [fonts] {families[0]} cargada desde {filename}")
            loaded.extend(families)
    return loaded


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PROfolio - Portfolio Profesional")
    app.setOrganizationName("German Ochoa")

    _load_custom_fonts()

    font = QFont("Manrope", 10)
    app.setFont(font)

    initialize_database()

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
