"""Arac kiralama uygulamasinin baslangic noktasi."""

import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QFont
from main_window import MainWindow


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_DisableWindowContextHelpButton)
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 9))
    try:
        window = MainWindow()
    except (OSError, ValueError) as hata:
        QMessageBox.critical(None, "Veri Dosyas? Hatas?", f"Ara? verileri okunamad?. Dosya korunmu?tur.\n\n{hata}")
        sys.exit(1)
    window.show()
    sys.exit(app.exec_())
