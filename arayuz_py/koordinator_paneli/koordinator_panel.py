import customtkinter as ctk
from ..veritabani import koordinator_bolum_getir
from .liste.ogrenci_listesi_ekle import ogrenci_listesi_ekle_form
from ..veritabani import ogrenci_getir, tum_ogrencileri_getir  
from .ogrenci_ara import ogrenci_ara_form
from .ders_ara import ders_ara_form
from ..admin_panel.sinav_programi_olustur import sinav_programi_olustur_sayfa
from ..sinav_plani_goruntule import sinav_plani_goruntule_sayfa # YENİ

def bolum_koord_panel(root, eposta):
    koordinat_frame = ctk.CTkFrame(master=root, fg_color="#1e1e1e")
    koordinat_frame.pack(pady=20, padx=30, fill="both", expand=True)


  # ---------------- Sidebar ----------------
    sidebar = ctk.CTkFrame(master=koordinat_frame, width=180, corner_radius=15, fg_color="#2b2b2b")
    sidebar.pack(side="left", fill="y", padx=(0,10), pady=10)

    content = ctk.CTkFrame(master=koordinat_frame, fg_color="#2b2b2b", corner_radius=15)
    content.pack(side="right", fill="both", expand=True, padx=(10,0), pady=10)

    # Başlık
    baslik = ctk.CTkLabel(master=sidebar, text="Bolum Koordinatörü Paneli", font=("Arial", 14, "bold"))
    baslik.pack(pady=(15, 25))

    # Dinamik olarak login yapan kullanıcının bölümünü çekiyoruz
    bolum = koordinator_bolum_getir(eposta)

    alt_yazi = ctk.CTkLabel(master=sidebar, text=f"Bölüm: {bolum}", font=("Arial", 13))
    alt_yazi.pack(pady=(0, 25))


    # Derslik sidebar menüsü
    from arayuz_py.admin_panel.derslik.sidebar import derslik_sidebar
    derslik_sidebar(sidebar, content, kullanici_rol="koordinator", kullanici_bolum=bolum) 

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
        command=lambda: ders_ara_form(content) # content frame gönderiliyor
    ).pack(pady=(0,6))

  #Sınav Ara Butonu
    ctk.CTkButton(
        master=sidebar,
        text="Sınav Programı",
        fg_color="#3a3a3a",
        width=125,
        height=35,
        hover_color="#505050",
        command=lambda:sinav_programi_olustur_sayfa(content)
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
                  command=lambda: (koordinat_frame.pack_forget(),
                                   __import__("arayuz_py.login").login.giris_ekrani(root))
                  ).pack(side="bottom", pady=15)