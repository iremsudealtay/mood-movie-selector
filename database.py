"""
database.py
-----------
SQLite veritabanı işlemlerini yöneten modül.
İzleme geçmişi kaydetme ve sorgulama işlemleri burada gerçekleştirilir.
"""

import sqlite3
import csv
import os
from datetime import datetime


DB_FILE = "mood_movies.db"
CSV_FILE = "movies.csv"


def baglanti_kur():
    """Veritabanına bağlantı döndürür."""
    return sqlite3.connect(DB_FILE)


def tablolari_olustur():
    """Gerekli tabloları oluşturur (yoksa). Her çağrıda güvenle çalışır."""
    conn = baglanti_kur()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS filmler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baslik TEXT NOT NULL,
            tur TEXT NOT NULL,
            tur_etiketi TEXT NOT NULL,
            ruh_hali TEXT NOT NULL,
            yil INTEGER,
            imdb_puani REAL,
            aciklama TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS izleme_gecmisi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            film_baslik TEXT NOT NULL,
            ruh_hali TEXT NOT NULL,
            tarih TEXT NOT NULL,
            ai_yorumu TEXT
        )
    """)

    conn.commit()
    conn.close()


def csv_den_yukle():
    """movies.csv dosyasından verileri veritabanına yükler (tekrar yüklemez)."""
    conn = baglanti_kur()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM filmler")
    sayi = cursor.fetchone()[0]

    if sayi == 0:
        if not os.path.exists(CSV_FILE):
            conn.close()
            return False

        with open(CSV_FILE, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for satir in reader:
                cursor.execute("""
                    INSERT INTO filmler (baslik, tur, tur_etiketi, ruh_hali, yil, imdb_puani, aciklama)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    satir["baslik"],
                    satir["tur"],
                    satir["tur_etiketi"],
                    satir["ruh_hali"],
                    int(satir["yil"]),
                    float(satir["imdb_puani"]),
                    satir["aciklama"]
                ))
        conn.commit()

    conn.close()
    return True


def filme_gore_getir(ruh_hali: str, adet: int = 3) -> list:
    """Belirtilen ruh haline göre rastgele film listesi döndürür."""
    tablolari_olustur()
    conn = baglanti_kur()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT baslik, tur, tur_etiketi, ruh_hali, yil, imdb_puani, aciklama
        FROM filmler
        WHERE ruh_hali = ?
        ORDER BY RANDOM()
        LIMIT ?
    """, (ruh_hali, adet))

    satirlar = cursor.fetchall()
    conn.close()

    filmler = []
    for s in satirlar:
        filmler.append({
            "baslik": s[0],
            "tur": s[1],
            "tur_etiketi": s[2],
            "ruh_hali": s[3],
            "yil": s[4],
            "imdb_puani": s[5],
            "aciklama": s[6]
        })
    return filmler


def gecmise_kaydet(film_baslik: str, ruh_hali: str, ai_yorumu: str = ""):
    """İzlenen filmi geçmişe kaydeder."""
    tablolari_olustur()
    conn = baglanti_kur()
    cursor = conn.cursor()

    tarih = datetime.now().strftime("%d.%m.%Y %H:%M")
    cursor.execute("""
        INSERT INTO izleme_gecmisi (film_baslik, ruh_hali, tarih, ai_yorumu)
        VALUES (?, ?, ?, ?)
    """, (film_baslik, ruh_hali, tarih, ai_yorumu))

    conn.commit()
    conn.close()


def gecmisi_getir() -> list:
    """Tüm izleme geçmişini döndürür (en yeni önce)."""
    # Tablo yoksa önce oluştur — eski DB dosyası varsa da güvenle çalışır
    tablolari_olustur()

    conn = baglanti_kur()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT film_baslik, ruh_hali, tarih, ai_yorumu
        FROM izleme_gecmisi
        ORDER BY id DESC
    """)

    satirlar = cursor.fetchall()
    conn.close()

    gecmis = []
    for s in satirlar:
        gecmis.append({
            "film_baslik": s[0],
            "ruh_hali": s[1],
            "tarih": s[2],
            "ai_yorumu": s[3]
        })
    return gecmis


def gecmisi_temizle():
    """Tüm izleme geçmişini siler."""
    tablolari_olustur()
    conn = baglanti_kur()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM izleme_gecmisi")
    conn.commit()
    conn.close()


def veritabanini_hazirla():
    """Veritabanını başlatır ve CSV'den verileri yükler."""
    tablolari_olustur()
    csv_den_yukle()
