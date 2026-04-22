import sys

from PyQt6.QtWidgets import QApplication

from app.storage.shape import ShapeStorage
from app.ui.windows.main import MainWindow


def main() -> int:
    """Точка входа в приложение."""
    app = QApplication(sys.argv)

    storage = ShapeStorage()

    window = MainWindow(storage=storage)
    window.show()

    return app.exec()


if __name__ == "__main__":
    main()
