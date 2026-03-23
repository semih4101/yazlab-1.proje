import customtkinter as ctk
from arayuz_py.veritabani import bolumleri_getir, kullanici_ekle


def kullanici_ekle_form(content):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="Yeni Kullanıcı Ekle", font=("Arial", 16, "bold")).pack(pady=(10,20))

    email_entry = ctk.CTkEntry(master=content, placeholder_text="E-posta")
    email_entry.pack(pady=5, fill="x", padx=20)

    sifre_entry = ctk.CTkEntry(master=content, placeholder_text="Şifre", show="*")
    sifre_entry.pack(pady=5, fill="x", padx=20)

    bolumler = [row[1] for row in bolumleri_getir()]
    bolum_combo = ctk.CTkComboBox(master=content, values=bolumler, state="readonly")
    bolum_combo.set("Bölüm Seçin")
    bolum_combo.pack(pady=5, fill="x", padx=20)

    def kaydet():
        eposta = email_entry.get().strip()
        sifre = sifre_entry.get().strip()
        bolum = bolum_combo.get().strip()
        if eposta and sifre and bolum and bolum != "Bölüm Seçin":
            kullanici_ekle(eposta, sifre, bolum)
            ctk.CTkLabel(master=content, text="✅ Kullanıcı eklendi!", text_color="#4CAF50").pack(pady=10)
        else:
            ctk.CTkLabel(master=content, text="⚠ Tüm alanları doldurun!", text_color="#ff4444").pack(pady=10)

    ctk.CTkButton(master=content, text="Kullanıcı Ekle", command=kaydet,
                  fg_color="#3a3a3a", hover_color="#505050").pack(pady=15)
