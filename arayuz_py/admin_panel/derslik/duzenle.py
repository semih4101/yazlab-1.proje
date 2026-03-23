import customtkinter as ctk
from arayuz_py.veritabani import derslikleri_getir, bolumleri_getir, derslik_duzenle

def derslik_duzenle_form(content, kullanici_rol, kullanici_bolum=None):
    # Sağ tarafı temizle
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="Derslik Düzenle", font=("Arial", 16, "bold")).pack(pady=(10,20))

    scroll_frame = ctk.CTkScrollableFrame(master=content)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

    derslikler = derslikleri_getir()

    # Koordinatör sadece kendi bölümü
    if kullanici_rol.lower() != "admin" and kullanici_bolum:
        derslikler = [d for d in derslikler if d[1] == kullanici_bolum]

    for d in derslikler:
        ctk.CTkButton(
            master=scroll_frame,
            text=f"{d[0]} - {d[1]} - {d[2]} - {d[3]}",
            command=lambda d=d: derslik_bilgilerini_duzenle(content, d, kullanici_rol, kullanici_bolum)
        ).pack(fill="x", pady=5)

def derslik_bilgilerini_duzenle(content, derslik, kullanici_rol, kullanici_bolum=None):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="Derslik Bilgilerini Düzenle", font=("Arial", 16, "bold")).pack(pady=(10,20))

    derslik_kodu = ctk.CTkEntry(master=content, placeholder_text="Derslik Kodu")
    derslik_kodu.insert(0, derslik[0])
    derslik_kodu.pack(pady=5, fill="x", padx=20)

    if kullanici_rol.lower() == "admin":
        bolumler = [row[1] for row in bolumleri_getir()]
    else:
        bolumler = [kullanici_bolum]

    bolum_combo = ctk.CTkComboBox(master=content, values=bolumler, state="readonly")
    bolum_combo.set(derslik[1])
    bolum_combo.pack(pady=5, fill="x", padx=20)

    derslik_adi = ctk.CTkEntry(master=content, placeholder_text="Derslik Adı")
    derslik_adi.insert(0, derslik[2])
    derslik_adi.pack(pady=5, fill="x", padx=20)

    enine = ctk.CTkEntry(master=content, placeholder_text="Enine Sıra")
    enine.insert(0, derslik[4])
    enine.pack(pady=5, fill="x", padx=20)

    boyuna = ctk.CTkEntry(master=content, placeholder_text="Boyuna Sıra")
    boyuna.insert(0, derslik[5])
    boyuna.pack(pady=5, fill="x", padx=20)

    sira_yapisi = ctk.CTkComboBox(master=content, values=["2","3","4"], state="readonly")
    sira_yapisi.set(str(derslik[6]))
    sira_yapisi.pack(pady=5, fill="x", padx=20)

    kapasite = ctk.CTkEntry(master=content, placeholder_text="Kapasite")
    kapasite.insert(0, derslik[3])
    kapasite.pack(pady=5, fill="x", padx=20)

    def kaydet_duzenle():
        derslik_duzenle(
            derslik_kodu.get(),
            bolum_combo.get(),
            derslik_adi.get(),
            enine.get(),
            boyuna.get(),
            int(sira_yapisi.get()),
            kapasite.get()
        )
        ctk.CTkLabel(master=content, text="✅ Derslik güncellendi!", text_color="#4CAF50").pack(pady=10)

    ctk.CTkButton(master=content, text="Kaydet", command=kaydet_duzenle,
                  fg_color="#3a3a3a", hover_color="#505050").pack(pady=15)
