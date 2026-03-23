import os
import pandas as pd
from sqlalchemy import create_engine

def ogrenci_listesi_parse_et(file_path_ogrenci, file_path_ders):
    engine = create_engine('postgresql+psycopg2://postgres:1221@localhost:5432/sinav_db')

    # --- 1. Öğrenciler ---
    ogrenci_df = pd.read_excel(file_path_ogrenci)
    ogrenci_df2 = pd.read_excel(file_path_ogrenci)

    ogrenci_df.rename(columns={
        "Öğrenci No": "ogrenci_no",
        "Ad Soyad": "ad_soyad",
        "Sınıf": "sinif"
    }, inplace=True)

    ogrenciler_unique = ogrenci_df.drop_duplicates(subset=['ogrenci_no'])
    existing_ogrenciler = pd.read_sql("SELECT ogrenci_no FROM ogrenciler", engine)
    existing_ogrenciler['ogrenci_no'] = existing_ogrenciler['ogrenci_no'].astype(str)
    ogrenciler_unique['ogrenci_no'] = ogrenciler_unique['ogrenci_no'].astype(str)

    new_ogrenciler = ogrenciler_unique[~ogrenciler_unique['ogrenci_no'].isin(existing_ogrenciler['ogrenci_no'])]

    if not new_ogrenciler.empty:
        new_ogrenciler[['ogrenci_no','ad_soyad','sinif']].to_sql(
            'ogrenciler',
            engine,
            if_exists='append',
            index=False
        )
        print(f"{len(new_ogrenciler)} yeni öğrenci eklendi.")
    else:
        print("Yeni öğrenci yok, ekleme yapılmadı.")

    # --- 2. Dersler ---
    ders_df = pd.read_excel(file_path_ders, header=None)
    rows = []
    current_class = None

    for idx, row in ders_df.iterrows():
        if isinstance(row[0], str) and "Sınıf" in row[0]:
            current_class = row[0].strip()
            continue
        if row[0] == "DERS KODU":
            continue
        if pd.notna(row[0]):
            rows.append({
                'ders_kodu': row[0],
                'ders_adi': row[1],
                'ogretim_gorevlisi': row[2],
                'sinif': current_class
            })

    ders_df2 = pd.DataFrame(rows)
    ders_df2.to_sql('dersler', engine, if_exists='append', index=False)
    print("Ders verileri eklendi")

    # --- 3. Öğrenci-Ders ilişkisi ---
    ogrenci_ders_df = ogrenci_df2[['Öğrenci No', 'Ders']].copy()
    ogrenci_ders_df.rename(columns={
        'Öğrenci No': 'ogrenci_no',
        'Ders': 'ders_kodu'
    }, inplace=True)

    ogrenci_ders_df.dropna(subset=['ogrenci_no', 'ders_kodu'], inplace=True)
    ogrenci_ders_df.drop_duplicates(inplace=True)
    ogrenci_ders_df['ogrenci_no'] = ogrenci_ders_df['ogrenci_no'].astype(str)

    existing_ogrenci_ders = pd.read_sql("SELECT ogrenci_no, ders_kodu FROM ogrenci_ders", engine)
    existing_ogrenci_ders['ogrenci_no'] = existing_ogrenci_ders['ogrenci_no'].astype(str)

    new_ogrenci_ders = ogrenci_ders_df.merge(existing_ogrenci_ders, on=['ogrenci_no', 'ders_kodu'], how='left', indicator=True)
    new_ogrenci_ders = new_ogrenci_ders[new_ogrenci_ders['_merge'] == 'left_only']
    new_ogrenci_ders = new_ogrenci_ders[['ogrenci_no', 'ders_kodu']]

    if not new_ogrenci_ders.empty:
        new_ogrenci_ders.to_sql('ogrenci_ders', engine, if_exists='append', index=False)
        print(f"{len(new_ogrenci_ders)} yeni öğrenci-ders ilişkisi eklendi.")
    else:
        print("Yeni öğrenci-ders ilişkisi yok, ekleme yapılmadı.")