"""Entry point — launch the Registro de Asesorías desktop application."""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

import styles
from main_window import MainWindow


def main():
    # High-DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName('RegistroAsesorias')
    app.setOrganizationName('TheAgency')
    app.setApplicationDisplayName('Registro de Asesorías')

    # Fusion base style for consistent cross-platform rendering
    app.setStyle('Fusion')

    # Global dark stylesheet
    app.setStyleSheet(styles.GLOBAL_STYLESHEET)

    # Default font — use Qt system font
    from PyQt6.QtGui import QFontDatabase
    font = QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont)
    font.setPointSize(10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
