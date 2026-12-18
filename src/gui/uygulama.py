
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F


class Uygulama:

    def __init__(self, kok):
        self.kok = kok
        self.kok.title("Mini Foto Filtre")
        self.kok.geometry("1000x850")
        self.kok.configure(bg="#20242b")

        # Görüntü verileri
        self.orijinal = None
        self.dizi = None
        self.taban = None
        self.tk_resim = None

        # Ana çerçeve
        self.cerceve = tk.Frame(
            self.kok,
            bg="#20242b",
            padx=15,
            pady=15
        )
        self.cerceve.pack(fill="both", expand=True)

        # Başlık
        self.baslik = tk.Label(
            self.cerceve,
            text="FOTO FİLTRE",
            font=("Arial", 22, "bold"),
            fg="white",
            bg="#20242b"
        )
        self.baslik.pack(pady=10)

        # Görüntü alanı
        self.resim_etiketi = tk.Label(
            self.cerceve,
            text="Henüz fotoğraf seçilmedi.\nFotoğraf açmak için butona basın.",
            font=("Arial", 13),
            fg="#cccccc",
            bg="#303640"
        )
        self.resim_etiketi.pack(
            fill="both",
            expand=True,
            pady=10
        )

        # Dosya işlemleri
        self._buton_cubugu([
            ("Fotoğraf Aç", self.ac),
            ("Kaydet", self.kaydet),
            ("Sıfırla", self.sifirla),
        ])

        # Filtre butonları
        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri)),
            ("Negatif", lambda: self.uygula(F.negatif)),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
        ])

        # Parlaklık kaydırıcısı
        tk.Label(
            self.cerceve,
            text="Parlaklık",
            fg="white",
            bg="#20242b",
            font=("Arial", 11, "bold")
        ).pack(pady=(10, 0))

        self.kaydirici = tk.Scale(
            self.cerceve,
            from_=-100,
            to=100,
            orient="horizontal",
            command=self.kaydir,
            length=400,
            bg="#20242b",
            fg="white",
            troughcolor="#586474",
            highlightthickness=0
        )
        self.kaydirici.pack()

        # Damga alanı
        damga_cercevesi = tk.Frame(
            self.cerceve,
            bg="#20242b"
        )
        damga_cercevesi.pack(pady=10)

        tk.Label(
            damga_cercevesi,
            text="Damga metni:",
            fg="white",
            bg="#20242b"
        ).pack(side="left", padx=5)

        self.damga_metni = tk.Entry(
            damga_cercevesi,
            width=25,
            font=("Arial", 11)
        )
        self.damga_metni.pack(side="left", padx=5)

        self.damga_buton = tk.Button(
            damga_cercevesi,
            text="Damga Ekle",
            command=self.damgala,
            bg="#3b82f6",
            fg="white",
            padx=12
        )
        self.damga_buton.pack(side="left", padx=5)

        # Histogram başlığı
        self.histogram_baslik = tk.Label(
            self.cerceve,
            text="PİKSEL PARLAKLIK DAĞILIMI",
            font=("Arial", 12, "bold"),
            fg="white",
            bg="#20242b"
        )
        self.histogram_baslik.pack(pady=(12, 3))

        # Histogram grafiği
        self.histogram_canvas = tk.Canvas(
            self.cerceve,
            width=600,
            height=150,
            bg="#303640",
            highlightthickness=0
        )
        self.histogram_canvas.pack(pady=5)

        # Histogram açıklaması
        self.histogram_bilgi = tk.Label(
            self.cerceve,
            text="0: Siyah     128: Orta ton     255: Beyaz",
            fg="#aab4c3",
            bg="#20242b",
            font=("Arial", 9)
        )
        self.histogram_bilgi.pack()

        # Durum bilgisi
        self.durum = tk.Label(
            self.cerceve,
            text="Hazır. Bir fotoğraf açabilirsiniz.",
            fg="#aab4c3",
            bg="#20242b",
            font=("Arial", 10)
        )
        self.durum.pack(pady=5)

    def _buton_cubugu(self, butonlar):
        """Yan yana butonlar oluşturur."""
        cubuk = tk.Frame(
            self.cerceve,
            bg="#20242b"
        )
        cubuk.pack(pady=5)

        for metin, komut in butonlar:
            buton = tk.Button(
                cubuk,
                text=metin,
                command=komut,
                bg="#3b82f6",
                fg="white",
                activebackground="#2563eb",
                activeforeground="white",
                font=("Arial", 10, "bold"),
                padx=10,
                pady=7,
                relief="flat",
                cursor="hand2"
            )
            buton.pack(side="left", padx=4)

    def ac(self):
        """Bilgisayardan fotoğraf açar."""
        yol = filedialog.askopenfilename(
            title="Fotoğraf Seç",
            filetypes=[
                ("Resim Dosyaları", "*.png *.jpg *.jpeg *.bmp"),
                ("Tüm Dosyalar", "*.*")
            ]
        )

        if not yol:
            return

        try:
            im = Image.open(yol).convert("RGB")

            self.orijinal = np.array(im)
            self.dizi = self.orijinal.copy()
            self.taban = self.dizi.copy()

            self.kaydirici.set(0)
            self.goster()

            self.durum.config(
                text=f"Fotoğraf açıldı: {im.width}x{im.height}"
            )

        except Exception as hata:
            messagebox.showerror(
                "Fotoğraf Açma Hatası",
                str(hata)
            )

    def goster(self):
        """Güncel görüntüyü ve histogramı gösterir."""
        if self.dizi is None:
            return

        im = Image.fromarray(
            self.dizi.astype(np.uint8)
        )

        # Büyük fotoğrafları pencereye sığdır.
        gosterim = im.copy()
        gosterim.thumbnail((850, 350))

        self.tk_resim = ImageTk.PhotoImage(gosterim)

        self.resim_etiketi.config(
            image=self.tk_resim,
            text=""
        )

        # Histogramı da güncelle.
        self.histogram_goster()

    def histogram_goster(self):
        """256 seviyeli piksel parlaklık histogramını çizer."""

        if self.dizi is None:
            return

        # Çekirdek modülündeki histogram fonksiyonunu kullan.
        histogram = F.histogram(self.dizi)

        canvas = self.histogram_canvas
        canvas.delete("all")

        genislik = 600
        yukseklik = 150

        sol = 10
        ust = 10
        grafik_yuksekligi = 105
        grafik_genisligi = 580

        maksimum = max(int(histogram.max()), 1)

        # Eksen çizgileri
        canvas.create_line(
            sol,
            ust,
            sol,
            ust + grafik_yuksekligi,
            fill="#aab4c3"
        )

        canvas.create_line(
            sol,
            ust + grafik_yuksekligi,
            sol + grafik_genisligi,
            ust + grafik_yuksekligi,
            fill="#aab4c3"
        )

        # Histogram çubukları
        cubuk_genisligi = grafik_genisligi / 256

        for i in range(256):

            yukseklik = (
                histogram[i] / maksimum
            ) * grafik_yuksekligi

            x1 = sol + i * cubuk_genisligi
            x2 = x1 + max(cubuk_genisligi, 1)

            y1 = ust + grafik_yuksekligi - yukseklik
            y2 = ust + grafik_yuksekligi

            canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill="#38a1db",
                outline=""
            )

        # X ekseni etiketleri
        etiket_y = 135

        canvas.create_text(
            sol,
            etiket_y,
            text="0",
            fill="white",
            anchor="w"
        )

        canvas.create_text(
            sol + grafik_genisligi / 2,
            etiket_y,
            text="128",
            fill="white"
        )

        canvas.create_text(
            sol + grafik_genisligi,
            etiket_y,
            text="255",
            fill="white",
            anchor="e"
        )

        # Piksel sayısı bilgisi
        toplam = int(histogram.sum())

        self.histogram_bilgi.config(
            text=f"Toplam piksel: {toplam:,}    |    "
                 f"0: Siyah    128: Orta ton    255: Beyaz"
        )

    def uygula(self, fn):
        """Seçilen filtreyi güncel görüntüye uygular."""
        if self.dizi is None:
            messagebox.showwarning(
                "Uyarı",
                "Önce bir fotoğraf açmalısınız."
            )
            return

        try:
            sonuc = fn(self.dizi)

            self.dizi = np.asarray(sonuc).astype(np.uint8)
            self.taban = self.dizi.copy()

            self.kaydirici.set(0)
            self.goster()

            self.durum.config(
                text="Filtre uygulandı."
            )

        except Exception as hata:
            messagebox.showerror(
                "Filtre Hatası",
                str(hata)
            )

    def kaydir(self, deger):
        """Parlaklığı taban görüntü üzerinden ayarlar."""
        if self.taban is None:
            return

        try:
            self.dizi = np.asarray(
                F.parlaklik(self.taban, int(float(deger)))
            ).astype(np.uint8)

            self.goster()

            self.durum.config(
                text=f"Parlaklık: {int(float(deger))}"
            )

        except Exception as hata:
            messagebox.showerror(
                "Parlaklık Hatası",
                str(hata)
            )

    def damgala(self):
        """Fotoğrafa metin damgası ekler."""
        if self.dizi is None:
            messagebox.showwarning(
                "Uyarı",
                "Önce bir fotoğraf açmalısınız."
            )
            return

        try:
            metin = (
                self.damga_metni.get().strip()
                or "© Foto Filtre"
            )

            self.dizi = np.asarray(
                F.damga(self.dizi, metin)
            ).astype(np.uint8)

            self.taban = self.dizi.copy()
            self.kaydirici.set(0)
            self.goster()

            self.durum.config(
                text=f"Damga eklendi: {metin}"
            )

        except Exception as hata:
            messagebox.showerror(
                "Damga Hatası",
                str(hata)
            )

    def sifirla(self):
        """Fotoğrafı orijinal hâline döndürür."""
        if self.orijinal is None:
            return

        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()

        self.kaydirici.set(0)
        self.goster()

        self.durum.config(
            text="Fotoğraf orijinal hâline döndürüldü."
        )

    def kaydet(self):
        """Düzenlenmiş fotoğrafı kaydeder."""
        if self.dizi is None:
            messagebox.showwarning(
                "Uyarı",
                "Kaydetmek için önce fotoğraf açın."
            )
            return

        yol = filedialog.asksaveasfilename(
            title="Fotoğrafı Kaydet",
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg"),
                ("Tüm Dosyalar", "*.*")
            ]
        )

        if not yol:
            return

        try:
            im = Image.fromarray(
                self.dizi.astype(np.uint8)
            )
            im.save(yol)

            self.durum.config(
                text="Fotoğraf başarıyla kaydedildi."
            )

            messagebox.showinfo(
                "Başarılı",
                "Fotoğraf kaydedildi!"
            )

        except Exception as hata:
            messagebox.showerror(
                "Kaydetme Hatası",
                str(hata)
            )


def calistir():
    """Uygulamayı başlatır."""
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()
