# sinav_programi_olustur_sayfa.py
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from ..veritabani import tum_dersleri_getir, sinav_programi_optimize_et, tum_oturma_planlarini_sil



def sinav_programi_olustur_sayfa(content_frame):
    for widget in content_frame.winfo_children():
        widget.destroy()

    ctk.CTkLabel(content_frame, text="Sınav Programı Oluştur", font=("Arial", 20, "bold")).pack(pady=(10,15))

    # Ders Seçimi
    ctk.CTkLabel(content_frame, text="Programa Dahil Edilecek Dersler:").pack(padx=10, pady=(5,5))
    dersler = tum_dersleri_getir()
    ders_vars = {}
    ders_list_frame = ctk.CTkScrollableFrame(content_frame, width=500, height=200)
    ders_list_frame.pack(padx=10, pady=(5,10))
    unique_dersler = {(d["ders_kodu"], d["ders_adi"]) for d in dersler}
    dersler = [{"ders_kodu": k, "ders_adi": a} for k, a in unique_dersler]
    for ders in dersler:
        kod = ders["ders_kodu"]
        ad = ders["ders_adi"]
        var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(ders_list_frame, text=f"{kod} - {ad}", variable=var).pack(anchor="w", padx=10)
        ders_vars[kod] = var

    # Tarih aralığı
    ctk.CTkLabel(content_frame, text="Sınav Tarih Aralığı (GG.AA.YYYY):").pack(pady=(10,5))
    tarih1 = ctk.CTkEntry(content_frame, placeholder_text="Başlangıç (ör. 01.06.2025)")
    tarih2 = ctk.CTkEntry(content_frame, placeholder_text="Bitiş (ör. 10.06.2025)")
    tarih1.pack(pady=3)
    tarih2.pack(pady=3)

    # Gün seçimi
    cumartesi_var = ctk.BooleanVar(value=False)
    pazar_var = ctk.BooleanVar(value=False)
    ctk.CTkCheckBox(content_frame, text="Cumartesi hariç", variable=cumartesi_var).pack(anchor="w", padx=20)
    ctk.CTkCheckBox(content_frame, text="Pazar hariç", variable=pazar_var).pack(anchor="w", padx=20)

    # Sınav Türü
    sinav_turu = ctk.CTkComboBox(content_frame, values=["Vize", "Final", "Bütünleme"])
    sinav_turu.set("Vize")
    sinav_turu.pack(pady=5)

    # Süre ve bekleme
    sure_entry = ctk.CTkEntry(content_frame, placeholder_text="Sınav Süresi (dk)", width=200)
    sure_entry.insert(0,"75")
    bekleme_entry = ctk.CTkEntry(content_frame, placeholder_text="Bekleme Süresi (dk)", width=200)
    bekleme_entry.insert(0,"15")
    sure_entry.pack(pady=3)
    bekleme_entry.pack(pady=3)

    # Çakışma engeli
    cakisma = ctk.BooleanVar(value=True)
    ctk.CTkCheckBox(content_frame, text="Sınavlar aynı saate denk gelmesin", variable=cakisma).pack(pady=5)

    # Oluştur butonu
    def olustur():
        try:
            
            cevap = messagebox.askyesno(
                "Onay", 
                "Yeni bir program oluşturmak, mevcut tüm eski oturma planlarını veritabanından SİLECEKTİR.\n\nDevam etmek istiyor musunuz?"
            )
            if not cevap:
                return # Kullanıcı iptal etti
            
            tum_oturma_planlarini_sil()
            # --- YENİ KOD BİTİŞİ ---

            aktif_dersler = [k for k,v in ders_vars.items() if v.get()]
            if not aktif_dersler:
                messagebox.showwarning("Uyarı", "Hiç ders seçmedin!")
                return

            baslangic_dt = datetime.strptime(tarih1.get(), "%d.%m.%Y").date()
            bitis_dt = datetime.strptime(tarih2.get(), "%d.%m.%Y").date()
            
            # Arayüzden yeni parametreleri al
            sinav_suresi = int(sure_entry.get())
            bekleme_suresi = int(bekleme_entry.get())
            
            gunler_secimi = {"Cumartesi": not cumartesi_var.get(), "Pazar": not pazar_var.get()}
            cakisma_secimi = cakisma.get()

            # 🔹 YENİ ve OPTİMİZE EDİLMİŞ fonksiyonu çağırıyoruz
            program = sinav_programi_optimize_et(
                cakisma=cakisma_secimi,
                debug=True,
                aktif_dersler=aktif_dersler,
                baslangic=baslangic_dt,
                bitis=bitis_dt,
                gunler=gunler_secimi,
                sinav_suresi_dk=sinav_suresi,       # Yeni parametre
                bekleme_suresi_dk=bekleme_suresi  # Yeni parametre
            )

            messagebox.showinfo(
                "Başarılı",
                f"Optimize edilmiş sınav programı oluşturuldu!\nToplam {len(program)} sınav planlandı.\nExcel dosyası: sinav_programi_optimize_edilmis.xlsx"
            )

        except Exception as e:
            messagebox.showerror("Hata", f"Sınav programı oluşturulamadı!\n\n{e}")
   
    ctk.CTkButton(content_frame, text="Programı Oluştur", command=olustur,
                  fg_color="#3a3a3a", hover_color="#505050").pack(pady=(15,10))

