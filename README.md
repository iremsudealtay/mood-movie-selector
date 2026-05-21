# 🎬 Ruh Haline Göre Film Öneri Sistemi

> **Yapay Zeka Destekli Yazılım Geliştirme** dersi dönem projesi  
> Pamukkale Üniversitesi — Yönetim Bilişim Sistemleri

---

## 📌 Proje Hakkında

Bu uygulama, kullanıcının anlık **ruh haline (moduna)** göre film ve dizi önerileri sunan, yapay zeka destekli bir Python masaüstü uygulamasıdır.

Kullanıcı beş farklı kategori arasından seçim yapabilir ya da nasıl hissettiğini **serbest metin** olarak yazarak yapay zekanın uygun kategoriyi belirlemesini isteyebilir. Sistem veritabanından rastgele 3 film seçer, **Groq API (LLaMA 3.3 70B)** aracılığıyla kişiselleştirilmiş Türkçe yorum üretir ve kullanıcının izlediği filmleri **SQLite veritabanına** kaydeder.

---

## 🏗️ Mimari Tasarım

Proje **katmanlı mimari (Layered Architecture)** prensibiyle geliştirilmiştir. Her dosya tek bir sorumluluk üstlenir:

```
mood-movie-selector/
│
├── main.py          → Sunum Katmanı: Tkinter GUI ve uygulama akışı
├── database.py      → Veri Katmanı: SQLite veritabanı işlemleri
├── ai_helper.py     → Servis Katmanı: Groq AI entegrasyonu
├── movies.csv       → Ham veri kaynağı (50 film)
├── requirements.txt → Bağımlılık listesi
├── .gitignore       → Git dışı tutulan dosyalar
└── README.md        → Proje dokümantasyonu
```

---

## 🤖 Kullanılan Yapay Zeka Dil Modeli

| Model | Platform | Kullanım Amacı |
|-------|----------|----------------|
| **LLaMA 3.3 70B Versatile** | Groq API | Film yorumu üretme ve ruh hali analizi |

Groq API iki farklı senaryoda kullanılmaktadır:

1. **Film Yorumu:** Önerilen 3 film için ruh haline uygun, kişiselleştirilmiş Türkçe yorum üretir.
2. **Ruh Hali Analizi:** Kullanıcının serbest metin girişini ("bugün çok yorgunum" gibi) analiz ederek 5 kategoriden birini belirler.

---

## ⚙️ Kullanılan Teknolojiler

| Teknoloji | Versiyon | Amaç |
|-----------|----------|------|
| Python | 3.10+ | Ana programlama dili |
| Tkinter | Dahili | Grafiksel kullanıcı arayüzü (GUI) |
| SQLite | Dahili | Yerel veritabanı yönetimi |
| Groq API / LLaMA 3.3 | Güncel | Yapay zeka dil modeli |
| csv modülü | Dahili | Ham veri okuma |
| threading | Dahili | AI işlemini arka planda çalıştırma |
| datetime | Dahili | İzleme geçmişi tarih kaydı |

---

## 🗂️ Ruh Hali Kategorileri

| Seçim | Ruh Hali | Tür Etiketleri |
|-------|----------|----------------|
| 1 | ❤️ Romantik | romantik, duygusal, aile |
| 2 | ⚡ Aksiyon | aksiyon, macera, bilim kurgu |
| 3 | 🎭 Dram | dram, hayat, psikolojik |
| 4 | 😂 Komedi | komedi, gülme, romantik komedi |
| 5 | 😱 Gerilim | gerilim, suç, korku |

---

## 🗄️ Veritabanı Tasarımı (SQLite)

Uygulama `mood_movies.db` adlı SQLite veritabanı kullanır. İki tablo içerir:

### `filmler` tablosu
| Alan | Tip | Açıklama |
|------|-----|----------|
| id | INTEGER PK | Otomatik artan anahtar |
| baslik | TEXT | Film adı |
| tur | TEXT | Film türü |
| tur_etiketi | TEXT | Filtreleme etiketi |
| ruh_hali | TEXT | Kategori |
| yil | INTEGER | Yapım yılı |
| imdb_puani | REAL | IMDb puanı |
| aciklama | TEXT | Kısa açıklama |

### `izleme_gecmisi` tablosu
| Alan | Tip | Açıklama |
|------|-----|----------|
| id | INTEGER PK | Otomatik artan anahtar |
| film_baslik | TEXT | İzlenen film adı |
| ruh_hali | TEXT | O anki ruh hali |
| tarih | TEXT | Kayıt tarihi ve saati |
| ai_yorumu | TEXT | O an üretilen AI yorumu |

---

## ✅ Clean Code & SOLID Prensipleri

| Prensip | Uygulama |
|---------|----------|
| **Single Responsibility** | Her dosya tek sorumluluk üstlenir (GUI / DB / AI) |
| **DRY** | Tekrar eden kodlar fonksiyonlara taşındı |
| **Anlamlı İsimlendirme** | `mevcut_filmler`, `secili_mod` gibi açıklayıcı isimler |
| **Hata Yönetimi** | AI ve DB işlemleri try/except ile sarmalandı |
| **Docstring** | Her fonksiyon Türkçe açıklama içeriyor |
| **Thread Kullanımı** | AI sorgusu arka planda çalışır, GUI donmaz |

---

## 🚀 Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.10+
- `groq` kütüphanesi

### Adımlar

```bash
# 1. Repoyu klonla
git clone https://github.com/iremsudealtay/mood-movie-selector.git
cd mood-movie-selector

# 2. Gerekli kütüphaneyi kur
pip install -r requirements.txt

# 3. Groq API anahtarını ekle
# ai_helper.py dosyasında GROQ_API_KEY değişkenini doldur
# Ücretsiz anahtar: https://console.groq.com

# 4. Uygulamayı başlat
python main.py
```

---

## 🔑 API Anahtarı Alma

Groq API tamamen ücretsizdir:
1. [console.groq.com](https://console.groq.com) → Google ile giriş yap
2. **"API Keys"** → **"Create API Key"**
3. Anahtarı `ai_helper.py` dosyasındaki `GROQ_API_KEY` değişkenine yapıştır

> ⚠️ API anahtarını asla GitHub'a yükleme! `.gitignore` dosyası `*.env` uzantılı dosyaları zaten dışarıda bırakır.

---

## 🎯 Proje Kriterlerine Uygunluk

| Kriter | Durum | Açıklama |
|--------|-------|----------|
| Yapay Zeka Dil Modeli | ✅ | Groq API — LLaMA 3.3 70B |
| Veritabanı | ✅ | SQLite (mood_movies.db) |
| Clean Code | ✅ | SoC, DRY, docstring, hata yönetimi |
| SOLID Prensipleri | ✅ | Single Responsibility uygulandı |
| Dokümantasyon (README) | ✅ | Bu dosya |
| Teknik Borç < %5 | ✅ | Minimal bağımlılık, temiz mimari |

---

## 👤 Geliştirici

**İrem Sude Altay** — Yönetim Bilişim Sistemleri  
Pamukkale Üniversitesi  
GitHub: [@iremsudealtay](https://github.com/iremsudealtay)

---

*Bu proje, Yapay Zeka Destekli Yazılım Geliştirme dersi dönem projesi kapsamında geliştirilmiştir.*
