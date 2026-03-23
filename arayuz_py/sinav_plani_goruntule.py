import customtkinter as ctk

from .veritabani import (
    planlanmis_sinavlari_getir, 
    sinav_icin_derslikleri_getir, 
    oturma_planini_getir
)

def sinav_plani_goruntule_sayfa(content_frame):
    for widget in content_frame.winfo_children():
        widget.destroy()

    ctk.CTkLabel(content_frame, text="Sınav Oturma Planı Görüntüle", font=("Arial", 20, "bold")).pack(pady=(10, 15))

    # --- Sınav Seçim Alanı ---
    sinav_secim_frame = ctk.CTkFrame(content_frame)
    sinav_secim_frame.pack(pady=10, padx=10, fill="x")

    ctk.CTkLabel(sinav_secim_frame, text="Planı Görüntülenecek Sınavı Seçin:").pack(side="left", padx=(10, 5))

    planlanmis_sinavlar = planlanmis_sinavlari_getir()
    sinav_map = {
        s["text"]: (s["ders_kodu"], s["tarih"], s["saat"])
        for s in planlanmis_sinavlar
    }
    
    sinav_secim_box = ctk.CTkComboBox(
        sinav_secim_frame,
        width=350,
        values=list(sinav_map.keys()),
        state="readonly"
    )
    sinav_secim_box.pack(side="left", padx=5)
    
    if not planlanmis_sinavlar:
        sinav_secim_box.set("Hiç oturma planı bulunamadı!")
        sinav_secim_box.configure(state="disabled")

    # --- Derslik Seçim Alanı ---
    derslik_secim_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
    derslik_secim_frame.pack(pady=5, padx=10, fill="x")

    
    # --- YATAY SCROLL İÇİN GÜNCELLEME BURADA BAŞLIYOR ---
    # Eski 'CTkScrollableFrame' yerine yeni bir yapı kuruyoruz
    
    # 1. Ana konteyner (Scrollbar'ları ve Canvas'ı tutacak)
    scroll_container = ctk.CTkFrame(content_frame, fg_color="#1e1e1e")
    scroll_container.pack(pady=10, padx=10, fill="both", expand=True)

    # 2. Yatay (Horizontal) Scrollbar (Canvas'tan ÖNCE pack edilmeli)
    h_scroll = ctk.CTkScrollbar(scroll_container, orientation="horizontal")
    h_scroll.pack(side="bottom", fill="x", padx=1) # Alta yerleştir

    # 3. Dikey (Vertical) Scrollbar
    v_scroll = ctk.CTkScrollbar(scroll_container, orientation="vertical")
    v_scroll.pack(side="right", fill="y", pady=1) # Sağa yerleştir

    # 4. Canvas (Asıl kaydırılacak alan)
    # highlightthickness=0 kenar boşluğunu sıfırlar
    canvas = ctk.CTkCanvas(scroll_container, bg="#1e1e1e", highlightthickness=0,
                           yscrollcommand=v_scroll.set, 
                           xscrollcommand=h_scroll.set)
    canvas.pack(side="left", fill="both", expand=True)

    # 5. Scrollbar'ları Canvas'a bağla
    h_scroll.configure(command=canvas.xview)
    v_scroll.configure(command=canvas.yview)

    # 6. İçerik Frame'i (Bütün butonlar/grid bunun içine girecek)
    # ESKİ 'plan_govde_frame'in YENİ TANIMI BU:
    plan_govde_frame = ctk.CTkFrame(canvas, fg_color="#1e1e1e")
    
    # 7. İçerik frame'ini Canvas'a ekle
    canvas.create_window((0, 0), window=plan_govde_frame, anchor="nw")

    # 8. Canvas'ın ne kadar kaydırabileceğini 'plan_govde_frame'in boyutuna göre ayarla
    def on_frame_configure(event):
        # Canvas'ın kaydırma bölgesini tüm içeriğe (bbox) ayarla
        canvas.configure(scrollregion=canvas.bbox("all"))
    
    # plan_govde_frame'in boyutu her değiştiğinde (butonlar eklendiğinde)
    # on_frame_configure fonksiyonunu çağır
    plan_govde_frame.bind("<Configure>", on_frame_configure)
    
    # --- YATAY SCROLL İÇİN GÜNCELLEME BURADA BİTTİ ---
    

    # --- BU FONKSİYON DEĞİŞMEDİ, SADECE YENİ 'plan_govde_frame' İÇİNE ÇİZECEK ---
    def derslik_plani_goster(ders_kodu, tarih, saat, derslik_kodu):
        """
        Arayüze (örn: 7 blok * 4 koltuk) mantığına göre koridorlu çizer.
        """
        for widget in plan_govde_frame.winfo_children():
            widget.destroy()
            
        try:
            # 1. 4 BİLEŞENİ AL: (blok_sayisi, satir_sayisi, sira_yapisi_str, ogrenci_haritasi)
            blok_sayisi, satir_sayisi, sira_yapisi_str, ogrenci_haritasi = oturma_planini_getir(ders_kodu, tarih, saat, derslik_kodu)
            
            # 2. Bileşenleri doğrula
            try:
                blok_genisligi = int(sira_yapisi_str) # Örn: "4" -> 4
                if blok_sayisi <= 0 or satir_sayisi <= 0 or blok_genisligi <= 0:
                    raise ValueError("Bileşenler pozitif olmalı")
            except Exception as e:
                ctk.CTkLabel(plan_govde_frame, text=f"Derslik yapısı ('{sira_yapisi_str}') anlaşılamadı: {e}").pack()
                return

            # 3. Grid'i (Izgarayı) oluştur
            toplam_grid_genisligi = (blok_sayisi * blok_genisligi) + (blok_sayisi - 1) # (7*4) + (6) = 34
            
            ctk.CTkLabel(plan_govde_frame, text=f"{derslik_kodu} Oturma Planı", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=toplam_grid_genisligi, pady=10)

            for r in range(satir_sayisi):  # Satırlar (Örn: 0-8 arası)
                
                grid_c = 0 # Arayüzdeki Sütun (koridorlar dahil)
                
                for blok_idx in range(blok_sayisi): # Bloklar (Örn: 0-6 arası)
                    
                    # Bu bloktaki koltukları çiz
                    for koltuk_idx in range(blok_genisligi): # Koltuklar (Örn: 0-3 arası)
                        
                        # GERÇEK koltuk no'yu hesapla
                        data_c = (blok_idx * blok_genisligi) + koltuk_idx
                        
                        ogrenci = ogrenci_haritasi.get((r, data_c)) 
                        
                        if ogrenci:
                            koltuk_metni = f"{ogrenci}" 
                            renk = "#00CC0A" 
                            hover_renk = "#007E06"
                        else:
                            koltuk_metni = "BOŞ"
                            renk = "#3a3a3a"
                            hover_renk = "#505050"

                        ctk.CTkButton(
                            plan_govde_frame,
                            text=koltuk_metni,
                            width=80,
                            height=50,
                            fg_color=renk,
                            hover_color=hover_renk,
                            font=("Consolas", 11)
                        ).grid(row=r + 1, column=grid_c, padx=3, pady=3)
                        
                        grid_c += 1
                    
                    # Blok arasına DİKEY koridor ekle (son bloktan sonra değil)
                    if blok_idx < blok_sayisi - 1:
                        koridor = ctk.CTkLabel(plan_govde_frame, text="", width=30)
                        koridor.grid(row=r + 1, column=grid_c, padx=5, pady=3)
                        grid_c += 1

        except Exception as e:
            ctk.CTkLabel(plan_govde_frame, text=f"Hata: {e}", text_color="#ff4444").pack()
    # --- FONKSİYON BİTİŞİ ---


    def sinav_secildi(secilen_sinav_metni):
        """
        ComboBox'tan bir sınav seçildiğinde tetiklenir.
        Derslik butonlarını oluşturur.
        """
        for widget in derslik_secim_frame.winfo_children():
            widget.destroy()
        for widget in plan_govde_frame.winfo_children():
            widget.destroy()

        secim = sinav_map.get(secilen_sinav_metni)
        if not secim:
            return
            
        ders_kodu, tarih, saat = secim
        derslikler = sinav_icin_derslikleri_getir(ders_kodu, tarih, saat)
        
        if not derslikler:
            ctk.CTkLabel(derslik_secim_frame, text="Bu sınav için derslik bulunamadı.").pack()
            return
            
        ctk.CTkLabel(derslik_secim_frame, text="Derslik Seç:").pack(side="left", padx=5)
        
        for derslik_kodu in derslikler:
            ctk.CTkButton(
                derslik_secim_frame,
                text=derslik_kodu,
                command=lambda d=derslik_kodu: derslik_plani_goster(ders_kodu, tarih, saat, d)
            ).pack(side="left", padx=3)
            
    sinav_secim_box.configure(command=sinav_secildi)
    
    if planlanmis_sinavlar:
        ilk_sinav = list(sinav_map.keys())[0]
        sinav_secim_box.set(ilk_sinav)
        sinav_secildi(ilk_sinav)