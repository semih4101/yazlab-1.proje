import customtkinter as ctk
from arayuz_py.login import giris_ekrani

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Giriş Ekranı")
root.geometry("500x400")

giris_ekrani(root)
root.mainloop()
