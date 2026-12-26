import sys
from PySide6.QtWidgets import QApplication
from desktop.main_window import UniversalConverter


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = UniversalConverter()
    window.show()

    sys.exit(app.exec())