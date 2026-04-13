import json
import os

FILE_PATH = "araclar.json"

def verileri_yukle():
    #Program açıldığında JSON dosyasını okur.
    if os.path.exists(FILE_PATH):
        try:
            with open(FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Dosya okuma hatası: {e}")
            return []
    return []

def verileri_kaydet(arac_listesi):
    #Araç listesini JSON dosyasına kaydeder.
    try:
        with open(FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(arac_listesi, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Kaydetme hatası: {e}")
        return False