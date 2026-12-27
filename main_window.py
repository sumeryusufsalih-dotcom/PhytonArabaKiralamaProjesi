"""Ana pencerenin arayuz duzeni."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QLineEdit, QFormLayout, QGroupBox, QFrame, QComboBox
)
from PyQt5.QtGui import QFont
import data_manager
from vehicle_actions import VehicleActionsMixin
from vehicle_list import VehicleListMixin


class MainWindow(VehicleActionsMixin, VehicleListMixin, QMainWindow):

    # Uygulamayı başlatır ve veri tabanından araçları yükler
    def __init__(self):
        super().__init__()
        self.araclar = data_manager.verileri_yukle()
        self.secilen_resim_yolu = ""
        self.init_ui()


    # Ana pencerenin sol panel (ekleme) ve sağ panel (listeleme) arayüzlerini kurar
    def init_ui(self):
        self.setWindowTitle("Araç Kiralama Portalı")
        self.setGeometry(100, 100, 1250, 750)
        self.setStyleSheet("background-color: #f5f5f5;")

        ana_widget = QWidget()
        ana_layout = QHBoxLayout(ana_widget)
        ana_layout.setContentsMargins(20, 20, 20, 20)
        ana_layout.setSpacing(20)

        # ------- SOL PANEL -------
        sol_panel = QFrame()
        sol_panel.setFixedWidth(320)
        sol_panel.setStyleSheet("background-color: white; border-radius: 10px; border: 1px solid #ddd;")
        sol_layout = QVBoxLayout(sol_panel)
        sol_layout.setContentsMargins(20, 20, 20, 20)

        baslik = QLabel("Yönetim Paneli")
        baslik.setFont(QFont("Arial", 16, QFont.Bold))
        baslik.setAlignment(Qt.AlignCenter)
        baslik.setStyleSheet("margin-bottom: 10px; color: #333;")
        sol_layout.addWidget(baslik)

        form_grup = QGroupBox("Yeni Araç Ekle")
        form_grup.setStyleSheet("""
            QGroupBox { font-weight: bold; border: 1px solid #ccc; border-radius: 8px; margin-top: 20px; padding-top: 15px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """)

        form_layout = QFormLayout()
        form_layout.setContentsMargins(10, 20, 10, 10)
        form_layout.setVerticalSpacing(15)

        self.txt_plaka = QLineEdit()
        self.txt_marka = QLineEdit()
        self.txt_model = QLineEdit()
        self.txt_ucret = QLineEdit()
        self.txt_ucret.setPlaceholderText("Örn: 1000")

        input_style = "QLineEdit { padding: 5px; border: 1px solid #ccc; border-radius: 4px; }"

        for w in [self.txt_plaka, self.txt_marka, self.txt_model, self.txt_ucret]:
            w.setStyleSheet(input_style)

        # --------- RESİM SEÇME ALANI --------
        resim_layout = QHBoxLayout()
        self.btn_resim_sec = QPushButton("Resim Seç")
        self.btn_resim_sec.setStyleSheet("background-color: #3498db; color: white; padding: 5px; border-radius: 3px;")
        self.btn_resim_sec.clicked.connect(self.resim_sec)

        self.lbl_dosya_adi = QLabel("Dosya Seçilmedi")
        self.lbl_dosya_adi.setStyleSheet("color: #7f8c8d; font-size: 11px;")

        resim_layout.addWidget(self.btn_resim_sec)
        resim_layout.addWidget(self.lbl_dosya_adi)

        form_layout.addRow("Plaka:", self.txt_plaka)
        form_layout.addRow("Marka:", self.txt_marka)
        form_layout.addRow("Model:", self.txt_model)
        form_layout.addRow("Ücret:", self.txt_ucret)
        form_layout.addRow("Görsel:", resim_layout)

        form_grup.setLayout(form_layout)
        sol_layout.addWidget(form_grup)

        # Ekle Butonu
        btn_ekle = QPushButton("Sisteme Kaydet")
        btn_ekle.setStyleSheet("""
            QPushButton { background-color: #2ecc71; color: white; padding: 12px; font-weight: bold; border-radius: 5px; margin-top: 10px; }
            QPushButton:hover { background-color: #27ae60; }
        """)
        btn_ekle.clicked.connect(self.arac_ekle)
        sol_layout.addWidget(btn_ekle)

        sol_layout.addStretch()

        # İstatistik
        bilgi_lbl = QLabel("Toplam Araç Sayısı")
        bilgi_lbl.setAlignment(Qt.AlignCenter)
        self.lbl_sayi = QLabel("0")
        self.lbl_sayi.setStyleSheet("font-size: 32px; font-weight: bold; color: #333;")
        self.lbl_sayi.setAlignment(Qt.AlignCenter)

        sol_layout.addWidget(bilgi_lbl)
        sol_layout.addWidget(self.lbl_sayi)
        ana_layout.addWidget(sol_panel)

        # ------ SAĞ PANEL LİSTELEME ve FİLTRELEME --------------
        sag_panel = QWidget()
        sag_layout = QVBoxLayout(sag_panel)
        sag_layout.setContentsMargins(0,0,0,0)

        # Filtreleme Barı
        filtre_bar = QHBoxLayout()
        self.txt_ara = QLineEdit()
        self.txt_ara.setPlaceholderText("Marka veya Plaka Ara...")
        self.txt_ara.setStyleSheet("padding: 8px; border: 1px solid #ccc; border-radius: 5px; background: white;")
        self.txt_ara.textChanged.connect(self.listeyi_yenile)

        self.cmb_filtre = QComboBox()
        self.cmb_filtre.addItems(["Tümü", "Müsait", "Kirada"])
        self.cmb_filtre.setStyleSheet("padding: 8px; border: 1px solid #ccc; border-radius: 5px; background: white;")
        self.cmb_filtre.currentIndexChanged.connect(self.listeyi_yenile)

        filtre_bar.addWidget(QLabel("Ara:"))
        filtre_bar.addWidget(self.txt_ara, 2)
        filtre_bar.addWidget(QLabel("Durum:"))
        filtre_bar.addWidget(self.cmb_filtre, 1)
        sag_layout.addLayout(filtre_bar)

        # Scroll Alanı
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background-color: transparent;")

        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setSpacing(15)
        self.scroll_layout.setAlignment(Qt.AlignTop)

        scroll.setWidget(self.scroll_content)
        sag_layout.addWidget(scroll)
        ana_layout.addWidget(sag_panel, 1)

        self.setCentralWidget(ana_widget)
        self.listeyi_yenile()


