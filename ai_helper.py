"""
ai_helper.py
------------
Groq API entegrasyonunu yöneten modül.
Film önerileri için yapay zeka yorumu üretir.
Groq, ücretsiz ve yüksek hızlı LLM API sunar.
"""

from groq import Groq

# ---------------------------------------------------------------
# API anahtarınızı buraya yapıştırın.
# Groq API anahtarı almak için: https://console.groq.com
# Kayıt ol → API Keys → Create API Key (tamamen ücretsiz)
# ---------------------------------------------------------------
GROQ_API_KEY = "BURAYA_GROQ_API_ANAHTARINIZI_YAZIN"
MODEL = "llama-3.3-70b-versatile"


def _istemci_olustur():
    """Groq istemcisini oluşturur."""
    return Groq(api_key=GROQ_API_KEY)


def film_yorumu_al(film_listesi: list, ruh_hali: str) -> str:
    """
    Verilen film listesi ve ruh haline göre Groq'tan kısa yorum alır.
    """
    if GROQ_API_KEY == "BURAYA_GROQ_API_ANAHTARINIZI_YAZIN":
        return (
            "⚠️  Groq API anahtarı henüz girilmemiş.\n"
            "ai_helper.py dosyasındaki GROQ_API_KEY değişkenini doldurun.\n"
            "Ücretsiz anahtar almak için: https://console.groq.com"
        )

    try:
        istemci = _istemci_olustur()

        film_bilgisi = "\n".join([
            f"- {f['baslik']} ({f['tur']}, {f['yil']}) — {f['aciklama']}"
            for f in film_listesi
        ])

        yanit = istemci.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Sen deneyimli bir Türk film eleştirmenisin. Kısa, samimi ve ilgi çekici yorumlar yazıyorsun."
                },
                {
                    "role": "user",
                    "content": f"""Kullanıcı bugün kendini '{ruh_hali}' hissediyor.
Aşağıdaki filmler önerildi:

{film_bilgisi}

Bu üç film hakkında kullanıcıya hitap eden, samimi ve kısa (3-4 cümle) bir Türkçe yorum yaz.
Hangi filmin hangi ruh haline neden uyduğunu kısaca açıkla. Emoji kullanabilirsin."""
                }
            ],
            max_tokens=400,
            temperature=0.8,
        )
        return yanit.choices[0].message.content

    except Exception as hata:
        return f"⚠️  Yapay zeka yorumu alınamadı: {hata}"


def ruh_hali_analiz_et(kullanici_girdisi: str) -> str:
    """
    Kullanıcının serbest metin girişinden ruh halini analiz eder.
    'Romantik', 'Aksiyon', 'Dram', 'Komedi', 'Gerilim' döndürür.
    """
    if GROQ_API_KEY == "BURAYA_GROQ_API_ANAHTARINIZI_YAZIN":
        return "Dram"

    try:
        istemci = _istemci_olustur()

        yanit = istemci.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Kullanıcının ruh halini analiz edip yalnızca tek kelime döndürüyorsun: Romantik, Aksiyon, Dram, Komedi veya Gerilim."
                },
                {
                    "role": "user",
                    "content": f"""Kullanıcı şu şekilde hissediyor: "{kullanici_girdisi}"

Bu ifadeye göre kullanıcının ruh hali şu beş kategoriden hangisine en uygun?
Romantik / Aksiyon / Dram / Komedi / Gerilim

Sadece tek bir kelime döndür. Başka hiçbir şey yazma."""
                }
            ],
            max_tokens=10,
            temperature=0.3,
        )
        kategori = yanit.choices[0].message.content.strip()
        gecerli = ["Romantik", "Aksiyon", "Dram", "Komedi", "Gerilim"]
        return kategori if kategori in gecerli else "Dram"

    except Exception:
        return "Dram"
