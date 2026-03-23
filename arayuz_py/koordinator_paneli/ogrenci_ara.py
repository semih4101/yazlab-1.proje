import customtkinter as ctk
from tkinter import messagebox
from ..veritabani import ogrenci_getir, tum_ogrencileri_getir  # 👈 tüm öğrencileri alacağız

def ogrenci_ara_form(content):
    for w in content.winfo_children():
        w.destroy()

    ctk.CTkLabel(content, text="Öğrenci Ara", font=("Arial", 16, "bold")).pack(pady=(10, 10))
    entry = ctk.CTkEntry(content, placeholder_text="Öğrenci Adı veya No Giriniz")
    entry.pack(pady=(5, 10))
    
    # Liste alanı
    scroll_frame = ctk.CTkScrollableFrame(content, width=400, height=250)
    scroll_frame.pack(pady=(5, 10), fill="both", expand=True)

    # Detay alanı
    detay_box = ctk.CTkTextbox(content, width=400, height=150)
    detay_box.pack(pady=(5, 10))

    # 🔹 Tüm öğrencileri çekelim
    tum_ogrenciler = tum_ogrencileri_getir()

    def ogrenci_detay_goster(ogr_no):
        ogr = ogrenci_getir(ogr_no)
        detay_box.delete("0.0", "end")

        if not ogr:
            detay_box.insert("end", "❌ Öğrenci bulunamadı.")
            return

        detay_box.insert("end", f"Öğrenci: {ogr['ad_soyad']} | No: {ogr['ogrenci_no']}\n")
        detay_box.insert("end", f"Sınıf: {ogr.get('sinif', 'Belirtilmemiş')}\n\n")
        detay_box.insert("end", "Aldığı Dersler:\n")
        for ders in ogr["dersler"]:
            detay_box.insert("end", f"- {ders['ders_adi']} (Kodu: {ders['ders_kodu']})\n")

    def ogrencileri_listele(filtre=""):
        # Önceki listeyi temizle
        for widget in scroll_frame.winfo_children():
            widget.destroy()

        # Filtre uygula
        filtreli = [
            o for o in tum_ogrenciler
            if filtre.lower() in o["ad_soyad"].lower() or filtre.lower() in o["ogrenci_no"].lower()
        ]

        if not filtreli:
            ctk.CTkLabel(scroll_frame, text="Hiç öğrenci bulunamadı.", text_color="gray").pack(pady=5)
            return

        # Sıralama: numaraya göre
        filtreli.sort(key=lambda x: x["ogrenci_no"])

        for ogr in filtreli:
            ctk.CTkButton(
                scroll_frame,
                text=f"{ogr['ogrenci_no']} - {ogr['ad_soyad']}",
                fg_color="#3a3a3a",
                hover_color="#505050",
                command=lambda no=ogr["ogrenci_no"]: ogrenci_detay_goster(no)
            ).pack(pady=3, fill="x")

    # Arama kutusuna yazıldıkça filtreleme
    def filtrele(event):
        ogrencileri_listele(entry.get().strip())

    entry.bind("<KeyRelease>", filtrele)

    # İlk açılışta tüm öğrencileri göster
    ogrencileri_listele()
