import customtkinter as ctk
from tkinter import filedialog, messagebox, Canvas
import threading, os, sys, time

# 2 klasör yukarı çık
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
from excel_okuma import ogrenci_listesi_parse_et

def ogrenci_listesi_ekle_form(content):
    for widget in content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(master=content, text="📄 Öğrenci ve Ders Listesi Ekle", font=("Arial", 16, "bold")).pack(pady=(10,20))

    # Status label
    status_label = ctk.CTkLabel(master=content, text="", font=("Arial", 12), fg_color="transparent")
    status_label.pack(pady=(5,10))

    ogrenci_dosya = [None]
    ders_dosya = [None]

    # Yuvarlak progress bar (canvas ile)
    canvas_size = 80
    progress_canvas = Canvas(content, width=canvas_size, height=canvas_size, bg="#2b2b2b", highlightthickness=0)
    progress_canvas.pack(pady=20)

    # Arc başlangıç
    arc = progress_canvas.create_arc(5, 5, canvas_size-5, canvas_size-5, start=90, extent=0, width=8, style="arc", outline="#1e90ff")

    # İşlemi başlat butonu (başlangıçta pasif)
    start_button = ctk.CTkButton(master=content, text="İşlemi Başlat", fg_color="#3a3a3a", hover_color="#505050", state="disabled")
    start_button.pack(pady=5, padx=50, fill="x")

    def update_start_button():
        if ogrenci_dosya[0] and ders_dosya[0]:
            start_button.configure(state="normal")
        else:
            start_button.configure(state="disabled")

    # Öğrenci dosyası seç
    def ogrenci_sec():
        ogrenci_dosya[0] = filedialog.askopenfilename(title="Öğrenci Listesi Seç (.xlsx)", filetypes=[("Excel Dosyası", "*.xlsx")])
        if ogrenci_dosya[0]:
            status_label.configure(text=f"Öğrenci dosyası seçildi: {os.path.basename(ogrenci_dosya[0])}")
        update_start_button()

    # Ders dosyası seç
    def ders_sec():
        ders_dosya[0] = filedialog.askopenfilename(title="Ders Listesi Seç (.xlsx)", filetypes=[("Excel Dosyası", "*.xlsx")])
        if ders_dosya[0]:
            status_label.configure(text=f"Ders dosyası seçildi: {os.path.basename(ders_dosya[0])}")
        update_start_button()

    # Butonlar
    ctk.CTkButton(master=content, text="Öğrenci Listesi Seç", fg_color="#3a3a3a", hover_color="#505050", command=ogrenci_sec).pack(pady=(10,5), padx=50, fill="x")
    ctk.CTkButton(master=content, text="Ders Listesi Seç", fg_color="#3a3a3a", hover_color="#505050", command=ders_sec).pack(pady=(5,10), padx=50, fill="x")

    # Yuvarlak progress bar animasyonu
    def animate_progress():
        for i in range(0, 361, 5):
            progress_canvas.itemconfig(arc, extent=i)
            progress_canvas.update()
            time.sleep(0.01)

    # İşlem fonksiyonu
    def isle():
        def run_task():
            try:
                status_label.configure(text="⏳ İşlem başladı...", fg_color="transparent")
                # Progress bar dönsün
                threading.Thread(target=animate_progress).start()

                ogrenci_listesi_parse_et(ogrenci_dosya[0], ders_dosya[0])

                status_label.configure(text="✅ Dosyalar başarıyla veritabanına aktarıldı.", fg_color="transparent")
                progress_canvas.itemconfig(arc, extent=360)
            except Exception as e:
                status_label.configure(text="❌ Bir hata oluştu!", fg_color="transparent")
                messagebox.showerror("Hata", f"Bir hata oluştu:\n{e}")
                progress_canvas.itemconfig(arc, extent=0)

        threading.Thread(target=run_task).start()

    start_button.configure(command=isle)
