"""Arac listesini arama ve durum filtresine gore gosterir."""

from vehicle_card import Arac_Karti


class VehicleListMixin:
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


