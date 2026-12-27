# Araç Kiralama Uygulaması

PyQt5 ile geliştirilmiş masaüstü araç kiralama uygulaması. Araç ekleme, listeleme, arama, durum filtreleme, kiralama ve iade işlemlerini destekler. Araç bilgileri JSON dosyasında, araç görselleri `images/` klasöründe saklanır.

## Gereksinimler

- Python 3.8 veya üzeri
- PyQt5

## Kurulum ve çalıştırma

Proje klasöründe terminal açıp aşağıdaki komutları çalıştırın:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install PyQt5
python main.py
```

PowerShell sanal ortamı etkinleştirmeye izin vermezse etkinleştirme adımını atlayıp şu komutlarla devam edebilirsiniz:

```powershell
.\.venv\Scripts\python.exe -m pip install PyQt5
.\.venv\Scripts\python.exe main.py
```

## Proje yapısı

| Dosya / klasör | Görevi |
| --- | --- |
| `main.py` | Uygulamayı başlatır. |
| `main_window.py` | Ana pencere ve arayüzü oluşturur. |
| `vehicle_actions.py` | Araç ekleme, silme, kiralama, iade ve görsel seçme işlemlerini yönetir. |
| `vehicle_list.py` | Araç arama, filtreleme ve liste yenileme işlemlerini yönetir. |
| `vehicle_card.py` | Listedeki araç kartlarını oluşturur. |
| `data_manager.py` | Araç verilerini ve görsel dosyalarının yollarını yönetir. |
| `araclar.json` | Araç kayıtlarını JSON biçiminde tutar. |
| `images/` | Araç görsellerini içerir. |

## Kullanım

1. Sol panelden plaka, marka, model ve günlük ücret bilgilerini girin.
2. İsterseniz araç görseli seçin. Görsel proje içindeki `images/` klasörüne kopyalanır.
3. **Sisteme Kaydet** düğmesiyle aracı ekleyin.
4. Arama alanı ve durum filtresiyle araçları bulun.
5. Araç kartındaki **KİRALA** ve **İADE AL** düğmeleriyle kiralama durumunu yönetin.

Araç verileri uygulamanın bulunduğu klasördeki `araclar.json` dosyasına kaydedilir. Dosya yolu proje konumuna göre belirlendiği için uygulama farklı bir çalışma klasöründen de başlatılabilir.
