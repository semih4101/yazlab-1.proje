import customtkinter as ctk
from functools import partial
from .ekle import derslik_ekle_form
from .duzenle import derslik_duzenle_form
from .sil import derslik_sil_form
from .ara import derslik_ara_form

def derslik_sidebar(sidebar, content, kullanici_rol, kullanici_bolum=None):
    # ---------------- Derslik Menüsü ----------------
    derslik_container = ctk.CTkFrame(master=sidebar, fg_color="transparent")
    derslik_container.pack(fill="x")

    derslik_alt_menu = ctk.CTkFrame(master=derslik_container, fg_color="transparent", corner_radius=6)

    def toggle_derslik_menu():
        if derslik_alt_menu.winfo_ismapped():
            derslik_alt_menu.pack_forget()
        else:
            derslik_alt_menu.pack(fill="x", padx=10, pady=(2, 5))

    derslik_btn = ctk.CTkButton(
        master=derslik_container,
        text="Derslik",
        width=125,
        height=35,
        corner_radius=6,
        command=toggle_derslik_menu,
        fg_color="#3a3a3a",
        hover_color="#505050"
    )
    derslik_btn.pack(pady=(0, 6))

    # Alt menü butonları rol ve bölüm bazlı
    buttons = [
        ("➜ Derslik Ekle ", derslik_ekle_form),
        ("➜ Derslik Düzenle", derslik_duzenle_form),
        ("➜ Derslik Sil", derslik_sil_form),
        ("➜ Derslik Ara", derslik_ara_form)
    ]

    for text, func in buttons:
        if kullanici_rol.lower() == "admin":
            # Admin tüm bölümleri görebilir
            cmd = partial(func, content, "admin")
        else:
            # Koordinatör sadece kendi bölümü
            cmd = partial(func, content, "koordinator", kullanici_bolum)

        ctk.CTkButton(
            master=derslik_alt_menu,
            text=text,
            width=100,
            height=25,
            fg_color="#3a3a3a",
            hover_color="#505050",
            font=("Arial", 10),
            command=cmd
        ).pack(pady=2)
