"""
main.py — Entry point for PassVault Password Manager.
"""

import sys
from PyQt6.QtWidgets import QApplication
from gui import PasswordManagerApp


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # consistent cross-platform base

    window = PasswordManagerApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
