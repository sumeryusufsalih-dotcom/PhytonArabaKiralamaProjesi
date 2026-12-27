"""Arac karti arayuzu."""

import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtGui import QPixmap
import data_manager


# ---- ARAÇ KARTI -----
class Arac_Karti(QFrame):


    # Araç kartının görsel tasarımını, resmini ve üzerindeki butonları oluşturur
    def __init__(self, arac_verisi, parent_window):
        super().__init__()
        self.arac = arac_verisi
        self.parent_window = parent_window

        self.setFrameShape(QFrame.StyledPanel)
        self.setFixedHeight(180)

        #Araç arkaplan
        border_color = "#A8A0A0" if self.arac['durum'] == "Müsait" else "#F098A1"
        bg_color = "#FFFFFF" if self.arac['durum'] == "Müsait" else "#fff5f5"

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 10px;
            }}
            QLabel {{ border: none; background: transparent; }}""")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)

        #----- RESİM ALANI ---------
        self.resim_lbl = QLabel()
        self.resim_lbl.setFixedSize(200, 140)
        self.resim_lbl.setAlignment(Qt.AlignCenter)
        self.resim_lbl.setStyleSheet("background-color: #eee; color: #888; border-radius: 5px; font-weight: bold;")

        # Resim yükleme kısmı
        resim_yolu = data_manager.resim_yolunu_coz(self.arac.get('resim', ''))
        if resim_yolu and resim_yolu.is_file():
            pixmap = QPixmap(str(resim_yolu))
            self.resim_lbl.setPixmap(pixmap.scaled(200, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.resim_lbl.setText("RESİM YOK")
        layout.addWidget(self.resim_lbl)

        # ------------ SAĞ PANEL ARAÇ BİLGİLERİ ---------
        bilgi_layout = QVBoxLayout()

        baslik = QLabel(f"{self.arac['marka']} {self.arac['model']}")
        baslik.setStyleSheet("font-size: 20px; font-weight: bold; color: #333;")

        plaka = QLabel(f"Plaka: {self.arac['plaka']}")
        plaka.setStyleSheet("font-size: 14px; color: #666;")

        durum_yazisi = f"DURUM: {self.arac['durum']}"
        durum_lbl = QLabel(durum_yazisi)
        durum_lbl.setStyleSheet(f"font-weight: bold; color: {'green' if self.arac['durum']=='Müsait' else 'red'};")

        bilgi_layout.addWidget(baslik)
        bilgi_layout.addWidget(plaka)
        bilgi_layout.addWidget(durum_lbl)
        bilgi_layout.addStretch()
        layout.addLayout(bilgi_layout)

        # ---------------- SAĞ PANEL BUTONLAR ---------
        islem_layout = QVBoxLayout()

        fiyat = QLabel(f"{self.arac['ucret']} TL")
        fiyat.setStyleSheet("font-size: 24px; font-weight: bold; color: #d32f2f;")
        fiyat.setAlignment(Qt.AlignRight)

        gunluk_lbl = QLabel("/ Günlük")
        gunluk_lbl.setStyleSheet("color: #888;")
        gunluk_lbl.setAlignment(Qt.AlignRight)

        islem_layout.addWidget(fiyat)
        islem_layout.addWidget(gunluk_lbl)
        islem_layout.addStretch()

        btn_layout = QHBoxLayout()

        # Sil Butonu
        btn_sil = QPushButton("SİL")
        btn_sil.setFixedSize(50, 35)
        btn_sil.setStyleSheet("""
            QPushButton { background-color: #e0e0e0; color: #333; font-weight: bold; border-radius: 5px; }
            QPushButton:hover { background-color: #bdbdbd; color: red; }
        """)
        btn_sil.clicked.connect(self.sil_tiklandi)
        btn_layout.addWidget(btn_sil)

        # Kirala Butonu
        if self.arac['durum'] == "Müsait":
            btn_islem = QPushButton("KİRALA")
            btn_islem.setFixedSize(120, 35)
            btn_islem.setStyleSheet("""
                QPushButton { background-color: #d32f2f; color: white; font-weight: bold; border-radius: 5px; }
                QPushButton:hover { background-color: #b71c1c; }
            """)
            btn_islem.clicked.connect(self.kirala_tiklandi)
        else:
            bilgi_layout.addWidget(QLabel(f"Kiracı: {self.arac.get('kiralayan', '?')}"))
            btn_islem = QPushButton("İADE AL")
            btn_islem.setFixedSize(120, 35)
            btn_islem.setStyleSheet("""
                QPushButton { background-color: #455a64; color: white; font-weight: bold; border-radius: 5px; }
                QPushButton:hover { background-color: #37474f; }
            """)
            btn_islem.clicked.connect(self.iade_tiklandi)

        btn_layout.addWidget(btn_islem)
        islem_layout.addLayout(btn_layout)
        layout.addLayout(islem_layout)


    # Ana penceredeki kiralama fonksiyonunu tetikler
    def kirala_tiklandi(self):
        self.parent_window.arac_kirala_popup(self.arac)


    # Ana penceredeki iade alma fonksiyonunu tetikler
    def iade_tiklandi(self):
        self.parent_window.arac_iade_et(self.arac)


    # Ana penceredeki silme fonksiyonunu tetikler
    def sil_tiklandi(self):
        self.parent_window.arac_sil(self.arac)
