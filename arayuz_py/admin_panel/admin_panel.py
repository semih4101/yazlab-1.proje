import customtkinter as ctk
from .derslik.ekle import derslik_ekle_form
from .derslik.duzenle import derslik_duzenle_form
from .derslik.sil import derslik_sil_form
from .derslik.ara import derslik_ara_form
from .kullanıcı.kullanici_ekle import kullanici_ekle_form
from .liste.ogrenci_listesi_ekle import ogrenci_listesi_ekle_form
from .ders_ara import ders_ara_form
from .ogrenci_ara import ogrenci_ara_form
from .sinav_programi_olustur import sinav_programi_olustur_sayfa
from ..sinav_plani_goruntule import sinav_plani_goruntule_sayfa

def admin_panel(root):
    admin_frame = ctk.CTkFrame(master=root, fg_color="#1e1e1e")
    admin_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # ---------------- Sidebar ----------------
    sidebar = ctk.CTkFrame(master=admin_frame, width=180, corner_radius=15, fg_color="#2b2b2b")
    sidebar.pack(side="left", fill="y", padx=(0,10), pady=10)

    content = ctk.CTkFrame(master=admin_frame, fg_color="#2b2b2b", corner_radius=15)
    content.pack(side="right", fill="both", expand=True, padx=(10,0), pady=10)

    # Başlık
    baslik = ctk.CTkLabel(master=sidebar, text="Admin Paneli", font=("Arial", 18, "bold"))
    baslik.pack(pady=(15, 25))

    # Derslik sidebar menüsü
    from .derslik.sidebar import derslik_sidebar
    derslik_sidebar(sidebar, content, kullanici_rol="admin")


    # Kullanıcı ekleme sidebar butonu
    ctk.CTkButton(master=sidebar, text="Kullanıcı Ekle", width=125, height=35,
                  fg_color="#3a3a3a", hover_color="#505050",
                  command=lambda: kullanici_ekle_form(content)).pack(pady=(0,6))

    
    # Öğrenci Listesi EKleme sidebar  Butonu 
    ctk.CTkButton(
             master=sidebar,
             text="Liste Ekle",
             fg_color="#3a3a3a",
             width=125,
             height=35,
             hover_color="#505050",
             command=lambda: ogrenci_listesi_ekle_form(content)
            ).pack(pady=(0,6))

   # Öğrenci Ara Butonu
    ctk.CTkButton(
        master=sidebar,
        text="Öğrenci Ara",
        fg_color="#3a3a3a",
        width=125,
        height=35,
        hover_color="#505050",
        command=lambda: ogrenci_ara_form(content)  # content frame gönderiliyor
    ).pack(pady=(0,6))


    # Ders Ara Butonu
    ctk.CTkButton(
        master=sidebar,
        text="Ders Ara",
        fg_color="#3a3a3a",
        width=125,
        height=35,
        hover_color="#505050",
        command=lambda: ders_ara_form(content)
    ).pack(pady=(0,6))

    # Sınav Progrramı butonu
    ctk.CTkButton(
        master=sidebar,
        text="Sınav Programı",
        command=lambda: sinav_programi_olustur_sayfa(content),
        fg_color="#3a3a3a",
        width=125,
        height=35,
        hover_color="#454545",
    ).pack(pady=(0,6))

    # Sınav Oturma Planı butonu
    ctk.CTkButton(
        master=sidebar,
        text="Oturma Planı",
        command=lambda: sinav_plani_goruntule_sayfa(content),
        fg_color="#3a3a3a",
        width=125,
        height=35,
        hover_color="#454545",
    ).pack(pady=(0,6))


    # ---------------- Çıkış Butonu ----------------
    ctk.CTkButton(master=sidebar, text="Çıkış Yap", width=120, height=35,
                  fg_color="#E57373", hover_color="#C62828",
                  command=lambda: (admin_frame.pack_forget(),
                                   __import__("arayuz_py.login").login.giris_ekrani(root))
                  ).pack(side="bottom", pady=15)