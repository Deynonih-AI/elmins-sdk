"""Elmins instrument DLL demo application.

The GUI implementation is in gui/main_window.py.
DLL constants and ctypes function declarations are in dll_api.py and can be
reused independently in another Python project.
"""
import sys

from PySide6.QtWidgets import QApplication

from gui.main_window import MainWindow


def main():
    # Create the Qt application and display the instrument-control demo.
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
