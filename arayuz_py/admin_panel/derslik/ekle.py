import customtkinter as ctk
from arayuz_py.veritabani import derslik_ekle, bolumleri_getir

def derslik_ekle_form(content, kullanici_rol, kullanici_bolum=None):
    # Mevcut içerikleri temizle
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="Derslik Ekle", font=("Arial", 16, "bold")).pack(pady=(10, 20))

    derslik_kodu = ctk.CTkEntry(master=content, placeholder_text="Derslik Kodu")
    derslik_kodu.pack(pady=5, fill="x", padx=20)

    # Bölümleri rol bazlı getir
    if kullanici_rol.lower() == "admin":
        bolumler = [row[1] for row in bolumleri_getir()]
        bolum_combo_default = "Bölüm Seçin"
    else:
        bolumler = [kullanici_bolum]
        bolum_combo_default = kullanici_bolum

    bolum_combo = ctk.CTkComboBox(master=content, values=bolumler, state="readonly")
    bolum_combo.set(bolum_combo_default)
    bolum_combo.pack(pady=5, fill="x", padx=20)

    # Diğer alanlar (derslik adı, enine, boyuna, sira, kapasite)
    derslik_adi = ctk.CTkEntry(master=content, placeholder_text="Derslik Adı")
    derslik_adi.pack(pady=5, fill="x", padx=20)

    enine = ctk.CTkEntry(master=content, placeholder_text="Enine Sıra")
    enine.pack(pady=5, fill="x", padx=20)

    boyuna = ctk.CTkEntry(master=content, placeholder_text="Boyuna Sıra")
    boyuna.pack(pady=5, fill="x", padx=20)

    sira_yapisi = ctk.CTkComboBox(master=content, values=["2","3","4"], state="readonly")
    sira_yapisi.set("Sıra Yapısı Seç")
    sira_yapisi.pack(pady=5, fill="x", padx=20)

    kapasite = ctk.CTkEntry(master=content, placeholder_text="Kapasite")
    kapasite.pack(pady=5, fill="x", padx=20)

    def kaydet():
        derslik_ekle(
            derslik_kodu.get(),
            bolum_combo.get(),
            derslik_adi.get(),
            enine.get(),
            boyuna.get(),
            int(sira_yapisi.get()),
            kapasite.get()
        )
        ctk.CTkLabel(master=content, text="✅ Derslik eklendi!", text_color="#4CAF50").pack(pady=10)

    ctk.CTkButton(master=content, text="Ekle", command=kaydet,
                  fg_color="#3a3a3a", hover_color="#505050").pack(pady=15)
