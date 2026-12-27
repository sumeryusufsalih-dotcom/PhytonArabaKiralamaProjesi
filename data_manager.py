"""Proje verileri ve araç görselleri için dosya işlemleri."""

import json
import os
import shutil
import tempfile
import uuid
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
FILE_PATH = PROJECT_DIR / "araclar.json"
IMAGE_DIR = PROJECT_DIR / "images"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


def verileri_yukle():
    """Araç listesini yükler; bozuk veriyi sessizce boş listeye çevirmez."""
    if not FILE_PATH.exists():
        return []

    with FILE_PATH.open("r", encoding="utf-8") as file:
        veriler = json.load(file)

    zorunlu_alanlar = {"plaka", "marka", "model", "ucret", "durum"}
    if not isinstance(veriler, list) or any(
        not isinstance(arac, dict) or not zorunlu_alanlar.issubset(arac)
        for arac in veriler
    ):
        raise ValueError("araclar.json bir araç listesi içermiyor.")
    return veriler


def verileri_kaydet(arac_listesi):
    """JSON'u geçici dosyaya yazıp atomik olarak değiştirir."""
    gecici_yol = None
    try:
        IMAGE_DIR.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", newline="\n", dir=PROJECT_DIR,
            prefix=".araclar-", suffix=".tmp", delete=False
        ) as file:
            gecici_yol = Path(file.name)
            json.dump(arac_listesi, file, indent=4, ensure_ascii=False)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.replace(gecici_yol, FILE_PATH)
        return True
    except (OSError, TypeError, ValueError) as hata:
        print(f"Kaydetme hatası: {hata}")
        return False
    finally:
        if gecici_yol and gecici_yol.exists():
            try:
                gecici_yol.unlink(missing_ok=True)
            except OSError:
                pass


def resmi_kopyala(kaynak_yolu):
    """Seçilen resmi proje içindeki images klasörüne alır, göreli yol döndürür."""
    kaynak = Path(kaynak_yolu)
    uzanti = kaynak.suffix.lower()
    if uzanti not in IMAGE_EXTENSIONS:
        raise ValueError("Yalnızca PNG, JPG ve JPEG görseller kullanılabilir.")
    if not kaynak.is_file():
        raise FileNotFoundError(f"Görsel bulunamadı: {kaynak}")

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    hedef = IMAGE_DIR / f"{uuid.uuid4().hex}{uzanti}"
    shutil.copy2(kaynak, hedef)
    return hedef.relative_to(PROJECT_DIR).as_posix()


def resim_yolunu_coz(yol):
    """Yeni göreli yolları ve eski mutlak yolları görüntüleme için çözer."""
    if not yol:
        return None
    yol = Path(yol)
    cozulmus = yol if yol.is_absolute() else PROJECT_DIR / yol
    if cozulmus.is_file():
        return cozulmus

    # Eski sürümlerde resimler farklı bilgisayarlardaki mutlak yollarla tutuluyordu.
    # Aynı dosya proje images klasörüne taşındıysa dosya adından bulmayı dene.
    yerel_kopya = IMAGE_DIR / yol.name
    return yerel_kopya if yerel_kopya.is_file() else cozulmus
