"""
main.py
-------
Ruh Haline Göre Film Öneri Sistemi — Ana Uygulama
Tkinter ile grafiksel kullanıcı arayüzü (GUI) sunar.
SQLite veritabanı ve Google Gemini AI entegrasyonu içerir.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading

from database import veritabanini_hazirla, filme_gore_getir, gecmise_kaydet, gecmisi_getir, gecmisi_temizle
from ai_helper import film_yorumu_al, ruh_hali_analiz_et


# ── Renk paleti ──────────────────────────────────────────────
RENKLER = {
    "arka_plan":  "#1a1a2e",
    "panel":      "#16213e",
    "kart":       "#0f3460",
    "vurgu":      "#e94560",
    "yesil":      "#4ecca3",
    "metin":      "#eaeaea",
    "soluk":      "#8892a4",
    "beyaz":      "#ffffff",
}

MOD_HARITASI = {
    "1": "Romantik",
    "2": "Aksiyon",
    "3": "Dram",
    "4": "Komedi",
    "5": "Gerilim",
}

MOD_EMOJILERI = {
    "Romantik":  "❤️",
    "Aksiyon":   "⚡",
    "Dram":      "🎭",
    "Komedi":    "😂",
    "Gerilim":   "😱",
}


# ─────────────────────────────────────────────────────────────
class FilmOneriUygulamasi:
    """Ana uygulama sınıfı."""

    def __init__(self, kok: tk.Tk):
        self.kok = kok
        self.kok.title("🎬 Ruh Haline Göre Film Öneri Sistemi")
        self.kok.geometry("900x680")
        self.kok.configure(bg=RENKLER["arka_plan"])
        self.kok.resizable(True, True)

        self.secili_mod = tk.StringVar(value="")
        self.mevcut_filmler: list[dict] = []

        self._arayuz_kur()
        veritabanini_hazirla()

    # ── Arayüz kurulumu ──────────────────────────────────────

    def _arayuz_kur(self):
        """Ana arayüz bileşenlerini oluşturur."""
        # Başlık
        baslik_cerceve = tk.Frame(self.kok, bg=RENKLER["panel"], pady=12)
        baslik_cerceve.pack(fill="x")

        tk.Label(
            baslik_cerceve,
            text="🎬 Ruh Haline Göre Film Öneri Sistemi",
            font=("Segoe UI", 16, "bold"),
            bg=RENKLER["panel"],
            fg=RENKLER["vurgu"],
        ).pack()

        tk.Label(
            baslik_cerceve,
            text="Bugün nasıl hissediyorsun? Sana uygun filmleri seçelim.",
            font=("Segoe UI", 10),
            bg=RENKLER["panel"],
            fg=RENKLER["soluk"],
        ).pack()

        # Sekmeler
        self.sekme_kontrolu = ttk.Notebook(self.kok)
        self.sekme_kontrolu.pack(fill="both", expand=True, padx=10, pady=10)

        self._sekme_stil_ayarla()

        self.ana_cerceve = tk.Frame(self.sekme_kontrolu, bg=RENKLER["arka_plan"])
        self.gecmis_cerceve = tk.Frame(self.sekme_kontrolu, bg=RENKLER["arka_plan"])

        self.sekme_kontrolu.add(self.ana_cerceve, text="  🎥 Film Öner  ")
        self.sekme_kontrolu.add(self.gecmis_cerceve, text="  📋 İzleme Geçmişi  ")

        self._ana_sekme_kur()
        self._gecmis_sekme_kur()

    def _sekme_stil_ayarla(self):
        """ttk Notebook için özel stil."""
        stil = ttk.Style()
        stil.theme_use("clam")
        stil.configure(
            "TNotebook",
            background=RENKLER["arka_plan"],
            borderwidth=0,
        )
        stil.configure(
            "TNotebook.Tab",
            background=RENKLER["panel"],
            foreground=RENKLER["soluk"],
            padding=[12, 6],
            font=("Segoe UI", 10),
        )
        stil.map(
            "TNotebook.Tab",
            background=[("selected", RENKLER["kart"])],
            foreground=[("selected", RENKLER["beyaz"])],
        )

    def _ana_sekme_kur(self):
        """Film öner sekmesinin içeriğini kurar."""
        # Sol: Mod seçimi + AI serbest metin
        sol = tk.Frame(self.ana_cerceve, bg=RENKLER["panel"], width=260)
        sol.pack(side="left", fill="y", padx=(0, 5), pady=0)
        sol.pack_propagate(False)

        tk.Label(
            sol,
            text="Ruh Halini Seç",
            font=("Segoe UI", 12, "bold"),
            bg=RENKLER["panel"],
            fg=RENKLER["yesil"],
        ).pack(pady=(20, 10))

        # Mod butonları
        for kod, ad in MOD_HARITASI.items():
            emoji = MOD_EMOJILERI[ad]
            btn = tk.Radiobutton(
                sol,
                text=f"  {emoji}  {ad}",
                variable=self.secili_mod,
                value=ad,
                font=("Segoe UI", 11),
                bg=RENKLER["panel"],
                fg=RENKLER["metin"],
                selectcolor=RENKLER["kart"],
                activebackground=RENKLER["panel"],
                activeforeground=RENKLER["vurgu"],
                indicatoron=True,
                cursor="hand2",
            )
            btn.pack(anchor="w", padx=20, pady=4)

        ttk.Separator(sol, orient="horizontal").pack(fill="x", padx=15, pady=15)

        # Serbest metin ile AI analizi
        tk.Label(
            sol,
            text="Ya da nasıl hissediyorsun\nyaz, AI bulsun:",
            font=("Segoe UI", 9),
            bg=RENKLER["panel"],
            fg=RENKLER["soluk"],
            justify="center",
        ).pack()

        self.serbest_giris = tk.Entry(
            sol,
            font=("Segoe UI", 10),
            bg=RENKLER["kart"],
            fg=RENKLER["metin"],
            insertbackground=RENKLER["metin"],
            relief="flat",
            width=22,
        )
        self.serbest_giris.pack(pady=8, padx=15, ipady=5)
        self.serbest_giris.insert(0, "ör: bugün çok yorgunum...")

        tk.Button(
            sol,
            text="🤖 AI ile Analiz Et",
            font=("Segoe UI", 9, "bold"),
            bg=RENKLER["vurgu"],
            fg=RENKLER["beyaz"],
            relief="flat",
            cursor="hand2",
            command=self._ai_analiz_et,
        ).pack(pady=4, padx=15, fill="x")

        ttk.Separator(sol, orient="horizontal").pack(fill="x", padx=15, pady=15)

        # Öner butonu
        tk.Button(
            sol,
            text="🎬 Film Öner!",
            font=("Segoe UI", 12, "bold"),
            bg=RENKLER["yesil"],
            fg=RENKLER["arka_plan"],
            relief="flat",
            cursor="hand2",
            command=self._film_oner,
        ).pack(pady=4, padx=15, fill="x", ipady=8)

        # Sağ: Sonuç alanı
        sag = tk.Frame(self.ana_cerceve, bg=RENKLER["arka_plan"])
        sag.pack(side="right", fill="both", expand=True)

        # Film kartları alanı
        self.kartlar_cerceve = tk.Frame(sag, bg=RENKLER["arka_plan"])
        self.kartlar_cerceve.pack(fill="both", expand=True, padx=10, pady=10)

        self._bos_durum_goster()

        # AI yorum alanı
        ai_cerceve = tk.Frame(sag, bg=RENKLER["panel"])
        ai_cerceve.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(
            ai_cerceve,
            text="🤖 Yapay Zeka Yorumu",
            font=("Segoe UI", 10, "bold"),
            bg=RENKLER["panel"],
            fg=RENKLER["yesil"],
        ).pack(anchor="w", padx=10, pady=(8, 4))

        self.ai_yorum_metin = scrolledtext.ScrolledText(
            ai_cerceve,
            font=("Segoe UI", 9),
            bg=RENKLER["kart"],
            fg=RENKLER["metin"],
            relief="flat",
            height=5,
            wrap="word",
            state="disabled",
        )
        self.ai_yorum_metin.pack(fill="x", padx=10, pady=(0, 10))

    def _gecmis_sekme_kur(self):
        """İzleme geçmişi sekmesinin içeriğini kurar."""
        ust = tk.Frame(self.gecmis_cerceve, bg=RENKLER["panel"])
        ust.pack(fill="x", padx=10, pady=10)

        tk.Label(
            ust,
            text="📋 İzleme Geçmişin",
            font=("Segoe UI", 13, "bold"),
            bg=RENKLER["panel"],
            fg=RENKLER["yesil"],
        ).pack(side="left", padx=10, pady=10)

        tk.Button(
            ust,
            text="🗑 Geçmişi Temizle",
            font=("Segoe UI", 9),
            bg=RENKLER["vurgu"],
            fg=RENKLER["beyaz"],
            relief="flat",
            cursor="hand2",
            command=self._gecmisi_temizle,
        ).pack(side="right", padx=10, pady=10)

        tk.Button(
            ust,
            text="🔄 Yenile",
            font=("Segoe UI", 9),
            bg=RENKLER["kart"],
            fg=RENKLER["metin"],
            relief="flat",
            cursor="hand2",
            command=self._gecmisi_yukle,
        ).pack(side="right", padx=5, pady=10)

        # Tablo
        sutunlar = ("Film", "Ruh Hali", "Tarih")
        self.gecmis_tablo = ttk.Treeview(
            self.gecmis_cerceve,
            columns=sutunlar,
            show="headings",
            height=15,
        )

        stil = ttk.Style()
        stil.configure(
            "Treeview",
            background=RENKLER["kart"],
            foreground=RENKLER["metin"],
            rowheight=30,
            fieldbackground=RENKLER["kart"],
            font=("Segoe UI", 10),
        )
        stil.configure(
            "Treeview.Heading",
            background=RENKLER["panel"],
            foreground=RENKLER["yesil"],
            font=("Segoe UI", 10, "bold"),
        )

        for s in sutunlar:
            self.gecmis_tablo.heading(s, text=s)
            self.gecmis_tablo.column(s, width=260 if s == "Film" else 150)

        self.gecmis_tablo.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Kaydırma çubuğu
        kaydirma = ttk.Scrollbar(self.gecmis_cerceve, orient="vertical", command=self.gecmis_tablo.yview)
        self.gecmis_tablo.configure(yscroll=kaydirma.set)

        self._gecmisi_yukle()

    # ── İşlemler ─────────────────────────────────────────────

    def _bos_durum_goster(self):
        """Henüz öneri yapılmamışsa bilgilendirici mesaj gösterir."""
        for widget in self.kartlar_cerceve.winfo_children():
            widget.destroy()

        tk.Label(
            self.kartlar_cerceve,
            text="🎬\n\nSoldan bir ruh hali seç\nve 'Film Öner!' butonuna bas.",
            font=("Segoe UI", 12),
            bg=RENKLER["arka_plan"],
            fg=RENKLER["soluk"],
            justify="center",
        ).pack(expand=True)

    def _film_oner(self):
        """Seçilen moda göre filmleri önerir."""
        mod = self.secili_mod.get()
        if not mod:
            messagebox.showwarning("Uyarı", "Lütfen önce bir ruh hali seçin.")
            return

        filmler = filme_gore_getir(mod, adet=3)
        if not filmler:
            messagebox.showerror("Hata", "Film bulunamadı. Veritabanını kontrol edin.")
            return

        self.mevcut_filmler = filmler
        self._film_kartlarini_goster(filmler, mod)

        # AI yorumunu arka planda al
        threading.Thread(
            target=self._ai_yorum_guncelle,
            args=(filmler, mod),
            daemon=True
        ).start()

    def _film_kartlarini_goster(self, filmler: list[dict], mod: str):
        """Film kartlarını arayüze çizer."""
        for widget in self.kartlar_cerceve.winfo_children():
            widget.destroy()

        emoji = MOD_EMOJILERI.get(mod, "🎬")
        tk.Label(
            self.kartlar_cerceve,
            text=f"{emoji}  {mod} modunda önerilen filmler",
            font=("Segoe UI", 12, "bold"),
            bg=RENKLER["arka_plan"],
            fg=RENKLER["yesil"],
        ).pack(anchor="w", pady=(5, 10))

        for film in filmler:
            kart = tk.Frame(
                self.kartlar_cerceve,
                bg=RENKLER["kart"],
                relief="flat",
                pady=10,
                padx=12,
            )
            kart.pack(fill="x", pady=5)

            # Başlık + yıl
            ust_satir = tk.Frame(kart, bg=RENKLER["kart"])
            ust_satir.pack(fill="x")

            tk.Label(
                ust_satir,
                text=film["baslik"],
                font=("Segoe UI", 11, "bold"),
                bg=RENKLER["kart"],
                fg=RENKLER["beyaz"],
            ).pack(side="left")

            tk.Label(
                ust_satir,
                text=f"({film['yil']})  ⭐ {film['imdb_puani']}",
                font=("Segoe UI", 9),
                bg=RENKLER["kart"],
                fg=RENKLER["soluk"],
            ).pack(side="right")

            # Tür
            tk.Label(
                kart,
                text=film["tur"],
                font=("Segoe UI", 9, "italic"),
                bg=RENKLER["kart"],
                fg=RENKLER["vurgu"],
            ).pack(anchor="w")

            # Açıklama
            tk.Label(
                kart,
                text=film["aciklama"],
                font=("Segoe UI", 9),
                bg=RENKLER["kart"],
                fg=RENKLER["metin"],
                wraplength=500,
                justify="left",
            ).pack(anchor="w", pady=(4, 6))

            # İzledim butonu
            tk.Button(
                kart,
                text="✓ İzledim olarak işaretle",
                font=("Segoe UI", 8),
                bg=RENKLER["panel"],
                fg=RENKLER["yesil"],
                relief="flat",
                cursor="hand2",
                command=lambda f=film, m=mod: self._izlendi_kaydet(f, m),
            ).pack(anchor="e")

    def _ai_yorum_guncelle(self, filmler: list[dict], mod: str):
        """Arka planda AI yorumu alıp arayüzü günceller."""
        self._ai_metin_yaz("⏳ Yapay zeka yorumu hazırlanıyor...")
        yorum = film_yorumu_al(filmler, mod)
        self._ai_metin_yaz(yorum)

    def _ai_metin_yaz(self, metin: str):
        """AI yorum alanına metin yazar (thread-safe)."""
        self.ai_yorum_metin.config(state="normal")
        self.ai_yorum_metin.delete("1.0", "end")
        self.ai_yorum_metin.insert("1.0", metin)
        self.ai_yorum_metin.config(state="disabled")

    def _ai_analiz_et(self):
        """Kullanıcının serbest metin girişini AI ile analiz eder."""
        giris = self.serbest_giris.get().strip()
        if not giris or giris == "ör: bugün çok yorgunum...":
            messagebox.showwarning("Uyarı", "Lütfen nasıl hissettiğini yaz.")
            return

        def analiz_thread():
            bulunan_mod = ruh_hali_analiz_et(giris)
            self.secili_mod.set(bulunan_mod)
            self.kok.after(0, lambda: messagebox.showinfo(
                "AI Analizi",
                f"Ruh halin '{bulunan_mod}' olarak belirlendi!\nŞimdi 'Film Öner!' butonuna basabilirsin."
            ))

        threading.Thread(target=analiz_thread, daemon=True).start()

    def _izlendi_kaydet(self, film: dict, mod: str):
        """Filmi izleme geçmişine kaydeder."""
        ai_yorumu = self.ai_yorum_metin.get("1.0", "end").strip()
        gecmise_kaydet(film["baslik"], mod, ai_yorumu)
        self._gecmisi_yukle()
        messagebox.showinfo("Kaydedildi", f"'{film['baslik']}' izleme geçmişine eklendi! ✓")

    def _gecmisi_yukle(self):
        """Geçmiş tablosunu veritabanından yeniler."""
        for satir in self.gecmis_tablo.get_children():
            self.gecmis_tablo.delete(satir)

        gecmis = gecmisi_getir()
        for kayit in gecmis:
            self.gecmis_tablo.insert("", "end", values=(
                kayit["film_baslik"],
                kayit["ruh_hali"],
                kayit["tarih"],
            ))

    def _gecmisi_temizle(self):
        """Kullanıcı onayı alarak geçmişi siler."""
        onay = messagebox.askyesno("Onay", "Tüm izleme geçmişini silmek istediğine emin misin?")
        if onay:
            gecmisi_temizle()
            self._gecmisi_yukle()
            messagebox.showinfo("Tamam", "İzleme geçmişi temizlendi.")


# ── Giriş noktası ────────────────────────────────────────────
if __name__ == "__main__":
    kok = tk.Tk()
    uygulama = FilmOneriUygulamasi(kok)
    kok.mainloop()
