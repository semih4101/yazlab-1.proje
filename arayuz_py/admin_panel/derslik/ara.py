import customtkinter as ctk
from arayuz_py.veritabani import derslikleri_getir
from functools import partial

def derslik_ara_form(content, kullanici_rol, kullanici_bolum=None):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="Derslik Ara", font=("Arial", 16, "bold")).pack(pady=(10, 10))

    arama_entry = ctk.CTkEntry(master=content, placeholder_text="Derslik kodu girin...")
    arama_entry.pack(pady=5, padx=20, fill="x")

    scroll_frame = ctk.CTkScrollableFrame(master=content)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def guncelle_listeleme(aranan=None):
        for w in scroll_frame.winfo_children():
            w.destroy()

        derslikler = derslikleri_getir()
        if kullanici_rol.lower() != "admin" and kullanici_bolum:
            derslikler = [d for d in derslikler if d[1] == kullanici_bolum]

        if aranan:
            derslikler = [d for d in derslikler if aranan.lower() in d[0].lower()]

        for d in derslikler:
            ctk.CTkButton(
                master=scroll_frame,
                text=f"{d[0]} - {d[1]} - {d[2]} - {d[3]}",
                command=partial(derslik_gorsellestir, content, d, kullanici_rol, kullanici_bolum)
            ).pack(fill="x", pady=3)

    def ara():
        aranan = arama_entry.get().strip()
        guncelle_listeleme(aranan)

    ctk.CTkButton(master=content, text="Ara", command=ara, width=80).pack(pady=5)
    guncelle_listeleme()


def derslik_gorsellestir(content, derslik, kullanici_rol, kullanici_bolum=None):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text=f"{derslik[0]} - {derslik[2]}", font=("Arial", 16, "bold")).pack(pady=(10, 20))

    enine = int(derslik[4])
    boyuna = int(derslik[5])
    sira_tipi = int(derslik[6])

    frame = ctk.CTkFrame(master=content)
    frame.pack(pady=10, padx=20)

    for i in range(boyuna):
        satir = "   ".join(["-" * sira_tipi for _ in range(enine)])
        ctk.CTkLabel(master=frame, text=satir, font=("Consolas", 12)).pack()

    # Geri dön butonu artık rol ve bölüm bilgisi ile çağırıyor
    geri_btn = partial(derslik_ara_form, content, kullanici_rol, kullanici_bolum)
    ctk.CTkButton(master=content, text="← Geri Dön", command=geri_btn,
                  fg_color="#3a3a3a", hover_color="#505050").pack(pady=15)
