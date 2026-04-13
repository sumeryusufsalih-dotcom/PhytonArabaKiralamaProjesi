import sys
import os
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QLineEdit, QFormLayout, QGroupBox, QFrame,
    QMessageBox, QInputDialog, QComboBox, QFileDialog, QDialog, QCalendarWidget
)
from PyQt5.QtGui import QFont, QColor, QPixmap
from PyQt5.QtCore import Qt
QApplication.setAttribute(Qt.AA_DisableWindowContextHelpButton)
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
        resim_yolu = self.arac.get('resim', '')
        if resim_yolu and os.path.exists(resim_yolu):
            pixmap = QPixmap(resim_yolu)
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


# --- ANA UYGULAMA ---
class MainWindow(QMainWindow):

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


    # Bilgisayardan bir araç resmi seçilmesini sağlayan dosya diyaloğunu açar
    def resim_sec(self):
        dosya_yolu, _ = QFileDialog.getOpenFileName(self, "Araç Resmi Seç", "", "Resim Dosyaları (*.png *.jpg *.jpeg)")
        if dosya_yolu:
            self.secilen_resim_yolu = dosya_yolu
            dosya_adi = os.path.basename(dosya_yolu)
            self.lbl_dosya_adi.setText(dosya_adi)


    # Arama ve filtreleme kriterlerine göre araçları filtreler ve ekrana yeniden çizer
    def listeyi_yenile(self):
        for i in range(self.scroll_layout.count()):
            widget = self.scroll_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Filtrele ve Ekle
        arama_metni = self.txt_ara.text().lower()
        durum_filtresi = self.cmb_filtre.currentText()

        gosterilen_sayi = 0
        for arac in self.araclar:
            marka_model = (arac['marka'] + " " + arac['model']).lower()
            plaka = arac['plaka'].lower()

            eslesme = (arama_metni in marka_model) or (arama_metni in plaka)
            durum_uygun = (durum_filtresi == "Tümü") or (durum_filtresi == arac['durum'])

            if eslesme and durum_uygun:
                kart = Arac_Karti(arac, self)
                self.scroll_layout.addWidget(kart)
                gosterilen_sayi += 1

        self.lbl_sayi.setText(str(gosterilen_sayi))


    # Form alanlarındaki verileri kontrol eder, yeni aracı listeye ekler ve kaydeder
    def arac_ekle(self):
        plaka = self.txt_plaka.text().strip().upper()
        marka = self.txt_marka.text().strip()
        ucret = self.txt_ucret.text().strip()

        if not plaka or not ucret:
            QMessageBox.warning(self, "Eksik Bilgi", "Plaka ve Ücret alanları zorunludur!")
            return

        if not ucret.isdigit():
            QMessageBox.warning(self, "Hata", "Ücret sayısal olmalıdır!")
            return

        yeni_arac = {
            "plaka": plaka,
            "marka": marka,
            "model": self.txt_model.text(),
            "ucret": ucret,
            "durum": "Müsait",
            "kiralayan": "",
            "resim": self.secilen_resim_yolu
        }

        self.araclar.append(yeni_arac)
        data_manager.verileri_kaydet(self.araclar)
        self.listeyi_yenile()

        # Temizlik
        self.txt_plaka.clear()
        self.txt_marka.clear()
        self.txt_model.clear()
        self.txt_ucret.clear()
        self.lbl_dosya_adi.setText("Dosya Seçilmedi")
        self.secilen_resim_yolu = ""


    # Kullanıcı onaylarsa seçilen aracı listeden ve veri tabanından siler
    def arac_sil(self, arac):
        onay = QMessageBox.question(self, "Silme Onayı", f"{arac['marka']} aracını silmek istiyor musunuz?", QMessageBox.Yes | QMessageBox.No)
        if onay == QMessageBox.Yes:
            self.araclar.remove(arac)
            data_manager.verileri_kaydet(self.araclar)
            self.listeyi_yenile()


    # Tarih seçimi ve ücret hesaplaması yaparak aracı "Kirada" durumuna getirir
    def arac_kirala_popup(self, arac):
        # 1. Müşteri Adı Al
        musteri, ok1 = QInputDialog.getText(self, "Kiralama", f"{arac['marka']} için Müşteri Adı:")
        if not ok1 or not musteri: return

        takvim_stili = """
                    QCalendarWidget QWidget { 
                        background-color: white; 
                    }
                    /* Üst paneldeki ay ve yıl yazılarını siyah yapar */
                    QCalendarWidget QToolButton {
                        color: black;
                        font-weight: bold;
                        background-color: white;
                    }
                    /* Takvim içindeki gün numaralarını siyah yapar */
                    QCalendarWidget QAbstractItemView:enabled {
                        color: black;
                        selection-background-color: #3498db;
                        selection-color: white;
                    }
                    /* Hafta sonu veya devre dışı günlerin rengi */
                    QCalendarWidget QAbstractItemView:disabled { 
                        color: #ecf0f1; 
                    }
                """

        # 2. Tarih Seçim Penceresi
        tarih_dialog = QDialog(self)
        tarih_dialog.setWindowTitle("Kiralama Tarih Aralığı")
        tarih_dialog.setFixedWidth(400)
        layout = QVBoxLayout(tarih_dialog)

        # Başlangıç Tarihi
        layout.addWidget(QLabel("Kiralama Başlangıç Tarihi:"))
        cal_baslangic = QCalendarWidget()
        cal_baslangic.setStyleSheet(takvim_stili)
        cal_baslangic.setGridVisible(True)
        cal_baslangic.setMinimumDate(QDate.currentDate())
        layout.addWidget(cal_baslangic)

        # Bitiş Tarihi
        layout.addWidget(QLabel("Kiralama Bitiş (İade) Tarihi:"))
        cal_bitis = QCalendarWidget()
        cal_bitis.setStyleSheet(takvim_stili)
        cal_bitis.setGridVisible(True)
        cal_bitis.setMinimumDate(QDate.currentDate().addDays(1))
        layout.addWidget(cal_bitis)

        # Seç butonu
        btn_onay = QPushButton("Tarihleri Onayla ve Hesapla")
        btn_onay.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold; padding: 10px;")
        btn_onay.clicked.connect(tarih_dialog.accept)
        layout.addWidget(btn_onay)

        if tarih_dialog.exec_() == QDialog.Accepted:
            bas_tarih = cal_baslangic.selectedDate()
            bit_tarih = cal_bitis.selectedDate()

            # Gün farkı hesapla
            gun_sayisi = bas_tarih.daysTo(bit_tarih)

            if gun_sayisi <= 0:
                QMessageBox.warning(self, "Hata", "Bitiş tarihi başlangıçtan sonra olmalıdır!")
                return

            # Ücret Hesaplama
            toplam_tutar = int(arac['ucret']) * gun_sayisi

            # Son Onay Özeti
            ozet = (f"Müşteri: {musteri}\n"
                    f"Başlangıç: {bas_tarih.toString('dd.MM.yyyy')}\n"
                    f"Bitiş: {bit_tarih.toString('dd.MM.yyyy')}\n"
                    f"Toplam Süre: {gun_sayisi} Gün\n"
                    f"Toplam Tutar: {toplam_tutar} TL\n\n"
                    "İşlemi onaylıyor musunuz?")

            onay = QMessageBox.question(self, "Kiralama Onayı", ozet, QMessageBox.Yes | QMessageBox.No)

            if onay == QMessageBox.Yes:
                # Veriyi Güncelle
                arac['durum'] = "Kirada"
                arac['kiralayan'] = musteri
                arac['baslangic_tarihi'] = bas_tarih.toString('dd.MM.yyyy')
                arac['bitis_tarihi'] = bit_tarih.toString('dd.MM.yyyy')

                data_manager.verileri_kaydet(self.araclar)
                self.listeyi_yenile()
                QMessageBox.information(self, "Başarılı", "Kiralama kaydı oluşturuldu.")


    # Aracı "Müsait" durumuna getirir ve kiracı bilgisini temizler
    def arac_iade_et(self, arac):
        onay = QMessageBox.question(self, "İade", f"{arac['plaka']} iade alınıyor mu?", QMessageBox.Yes | QMessageBox.No)
        if onay == QMessageBox.Yes:
            arac['durum'] = "Müsait"
            arac['kiralayan'] = ""
            arac['baslangic_tarihi'] = ""
            arac['bitis_tarihi'] = ""
            data_manager.verileri_kaydet(self.araclar)
            self.listeyi_yenile()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 9))
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())