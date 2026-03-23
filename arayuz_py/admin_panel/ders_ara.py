import customtkinter as ctk
from functools import partial
from ..veritabani import ders_getir, tum_dersleri_getir  

def ders_ara_form(content):
    """
    content : CTkFrame içine yerleştirilecek alan
    Dersleri sadece bir kez listeler, detay alanıyla uyumlu.
    """
    # İçeriği temizle
    for w in content.winfo_children():
        w.destroy()

    # Başlık
    ctk.CTkLabel(content, text="Ders Ara", font=("Arial", 16, "bold")).pack(pady=(10, 10))

    # Arama kutusu
    entry = ctk.CTkEntry(content, placeholder_text="Ders Kodu veya Adı Giriniz")
    entry.pack(pady=(5, 10))

    # Scroll frame ve detay alanı
    scroll_frame = ctk.CTkScrollableFrame(content, width=400, height=250)
    scroll_frame.pack(pady=(5, 10), fill="both", expand=True)

    detay_box = ctk.CTkTextbox(content, width=400, height=150)
    detay_box.pack(pady=(5, 10))

    # 🔹 Dersleri sadece bir kez çek
    tum_dersler = tum_dersleri_getir()

    # Ders detaylarını göster
    def ogrencileri_goster(ders_kodu):
        ders = ders_getir(ders_kodu)
        detay_box.delete("0.0", "end")

        if not ders:
            detay_box.insert("end", "❌ Ders bulunamadı.")
            return

        detay_box.insert("end", f"Ders: {ders['ders_adi']} (Kodu: {ders['ders_kodu']})\n\n")
        detay_box.insert("end", "Dersi Alan Öğrenciler:\n")
        for ogr in ders.get("ogrenciler", []):
            detay_box.insert("end", f"- {ogr['ogrenci_no']} | {ogr['ad_soyad']} | {ogr.get('sinif','N/A')}\n")

    # Dersleri listele ve filtre uygula
    def dersleri_listele(filtre=""):
        # Önceki butonları temizle
        for widget in scroll_frame.winfo_children():
            widget.destroy()

        # Filtreleme
        filtreli = [
            d for d in tum_dersler
            if filtre.lower() in d["ders_kodu"].lower() or filtre.lower() in d["ders_adi"].lower()
        ]

        if not filtreli:
            ctk.CTkLabel(scroll_frame, text="Hiç ders bulunamadı.", text_color="gray").pack(pady=5)
            return

        # Kod sırasına göre sırala
        filtreli.sort(key=lambda x: x["ders_kodu"])

        # Butonları oluştur
        for ders in filtreli:
            ctk.CTkButton(
                scroll_frame,
                text=f"{ders['ders_kodu']} - {ders['ders_adi']}",
                fg_color="#3a3a3a",
                hover_color="#505050",
                command=partial(ogrencileri_goster, ders["ders_kodu"])
            ).pack(pady=3, fill="x")

    # Arama kutusuna yazıldıkça filtrele
    entry.bind("<KeyRelease>", lambda e: dersleri_listele(entry.get().strip()))

    # İlk açıldığında listele
    dersleri_listele()
