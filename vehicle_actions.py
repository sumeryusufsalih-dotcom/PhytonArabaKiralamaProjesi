"""Arac ekleme, silme, kiralama, iade ve gorsel secimi islemleri."""

import copy
import os
from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import (
    QFileDialog, QMessageBox, QInputDialog, QDialog, QCalendarWidget,
    QVBoxLayout, QLabel, QPushButton
)
import data_manager


class VehicleActionsMixin:
    def resim_sec(self):
        baslangic = str(data_manager.IMAGE_DIR) if data_manager.IMAGE_DIR.exists() else str(data_manager.PROJECT_DIR)
        dosya_yolu, _ = QFileDialog.getOpenFileName(self, "Araç Resmi Seç", baslangic, "Resim Dosyaları (*.png *.jpg *.jpeg)")
        if dosya_yolu:
            try:
                self.secilen_resim_yolu = data_manager.resmi_kopyala(dosya_yolu)
            except (OSError, ValueError) as hata:
                QMessageBox.warning(self, "Görsel Hatası", str(hata))
                return
            dosya_adi = os.path.basename(dosya_yolu)
            self.lbl_dosya_adi.setText(dosya_adi)


    # Arama ve filtreleme kriterlerine göre araçları filtreler ve ekrana yeniden çizer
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
        if not data_manager.verileri_kaydet(self.araclar):
            self.araclar.pop()
            QMessageBox.critical(self, "Kayıt Hatası", "Araç dosyaya kaydedilemedi. Yazma izinlerini ve disk alanını kontrol edin.")
            return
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
            onceki_araclar = copy.deepcopy(self.araclar)
            self.araclar.remove(arac)
            if not data_manager.verileri_kaydet(self.araclar):
                self.araclar = onceki_araclar
                QMessageBox.critical(self, "Kayıt Hatası", "Silme işlemi kaydedilemedi.")
                return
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
                onceki_arac = copy.deepcopy(arac)
                arac['durum'] = "Kirada"
                arac['kiralayan'] = musteri
                arac['baslangic_tarihi'] = bas_tarih.toString('dd.MM.yyyy')
                arac['bitis_tarihi'] = bit_tarih.toString('dd.MM.yyyy')

                if not data_manager.verileri_kaydet(self.araclar):
                    arac.clear()
                    arac.update(onceki_arac)
                    QMessageBox.critical(self, "Kayıt Hatası", "Kiralama bilgileri dosyaya kaydedilemedi.")
                    return
                self.listeyi_yenile()
                QMessageBox.information(self, "Başarılı", "Kiralama kaydı oluşturuldu.")


    # Aracı "Müsait" durumuna getirir ve kiracı bilgisini temizler
    def arac_iade_et(self, arac):
        onay = QMessageBox.question(self, "İade", f"{arac['plaka']} iade alınıyor mu?", QMessageBox.Yes | QMessageBox.No)
        if onay == QMessageBox.Yes:
            onceki_arac = copy.deepcopy(arac)
            arac['durum'] = "Müsait"
            arac['kiralayan'] = ""
            arac['baslangic_tarihi'] = ""
            arac['bitis_tarihi'] = ""
            if not data_manager.verileri_kaydet(self.araclar):
                arac.clear()
                arac.update(onceki_arac)
                QMessageBox.critical(self, "Kayıt Hatası", "İade bilgileri dosyaya kaydedilemedi.")
                return
            self.listeyi_yenile()
