import customtkinter as ctk
from arayuz_py.veritabani import kullanici_var_mi

def giris_ekrani(root):
    from arayuz_py import admin_panel
    from arayuz_py.koordinator_paneli import koordinator_panel   
    
    global frame, eposta_entry, sifre_entry, kullanici_box, mesaj_label

    frame = ctk.CTkFrame(master=root)
    frame.pack(pady=20, padx=30, fill="both", expand=True)

    label = ctk.CTkLabel(master=frame, text="Giriş Ekranı", font=("Arial", 20, "bold"))
    label.pack(pady=(15, 20))

    eposta_entry = ctk.CTkEntry(master=frame, placeholder_text="E-posta")
    eposta_entry.pack(pady=5, fill="x", padx=10)

    sifre_entry = ctk.CTkEntry(master=frame, placeholder_text="Şifre", show="*")
    sifre_entry.pack(pady=5, fill="x", padx=10)

    kullanici_box = ctk.CTkComboBox(master=frame, values=["Admin", "Bölüm Koordinatörü"], state="readonly")
    kullanici_box.set("Admin")
    kullanici_box.pack(pady=(15, 15))

    mesaj_label = ctk.CTkLabel(master=frame, text="", font=("Arial", 12), fg_color="#2b2b2b", corner_radius=8)

    giris_buton = ctk.CTkButton(master=frame, text="Giriş Yap", command=lambda: giris(root), fg_color="#00CC0A", hover_color="#007E06")
    giris_buton.pack(pady=(20, 10))

def giris(root):
    from arayuz_py import admin_panel
    from arayuz_py.koordinator_paneli import koordinator_panel   
    eposta = eposta_entry.get().strip()
    sifre = sifre_entry.get().strip()
    secilen_rol = kullanici_box.get().strip()

    mesaj_label.pack_forget()
    kullanici = kullanici_var_mi(eposta, sifre)
    
    
    if kullanici:
        db_eposta, db_rol = kullanici
        if db_rol.lower() == secilen_rol.lower():
            mesaj_label.configure(text=f" Hoşgeldiniz, {db_rol} ✅", text_color="#4CAF50")
            mesaj_label.pack(pady=(5,0))
            root.after(500, lambda: (frame.pack_forget(),
                                     admin_panel.admin_panel(root) if db_rol.lower() == "admin" else koordinator_panel.bolum_koord_panel(root, db_eposta)))
        else:
            mesaj_label.configure(text=f" Seçtiğiniz rol ({secilen_rol}) yanlış❗️", text_color="#ff4444")
            mesaj_label.pack(pady=(5,0))
    else:
        mesaj_label.configure(text=" E-posta veya şifre yanlış❗️", text_color="#ff4444")
        mesaj_label.pack(pady=(5,0))
    
    
    
