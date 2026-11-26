from PySide6.QtWidgets import QApplication
import sys
import os

from src import __version__
from src.ui.main_window import MainWindow

if __name__ == "__main__":

    app = QApplication(sys.argv)
    PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print(f"Voices of KRL v{__version__}", flush=True)

    window = MainWindow(PROJECT_ROOT)
    window.showFullScreen()

    sys.exit(app.exec())
