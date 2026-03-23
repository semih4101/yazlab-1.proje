import customtkinter as ctk
from arayuz_py.veritabani import derslikleri_getir, derslik_sil

def derslik_sil_form(content, kullanici_rol, kullanici_bolum=None):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="Derslik Sil", font=("Arial", 16, "bold")).pack(pady=(10,20))

    scroll_frame = ctk.CTkScrollableFrame(master=content)
    scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

    derslikler = derslikleri_getir()

    if kullanici_rol.lower() != "admin" and kullanici_bolum:
        derslikler = [d for d in derslikler if d[1] == kullanici_bolum]

    for d in derslikler:
        ctk.CTkButton(
            master=scroll_frame,
            text=f"{d[0]} - {d[1]} - {d[2]} - {d[3]}",
            command=lambda d=d: secilen_dersligi_sil(content, d)
        ).pack(fill="x", pady=5)

def secilen_dersligi_sil(content, derslik):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text=f"{derslik[0]} dersliği silinecek!", font=("Arial", 14)).pack(pady=(10,10))

    def sil():
        derslik_sil(derslik[0])
        ctk.CTkLabel(master=content, text="✅ Derslik silindi!", text_color="#4CAF50").pack(pady=10)

    ctk.CTkButton(master=content, text="Sil", command=sil,
                  fg_color="#E57373", hover_color="#C62828").pack(pady=15)
