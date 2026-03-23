from sqlalchemy import create_engine,text
from datetime import datetime, timedelta
import pandas as pd
import itertools

engine=create_engine('postgresql+psycopg2://postgres:1221@localhost:5432/sinav_db')

def kullanici_var_mi(eposta, sifre):
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT eposta, rol FROM kullanicilar WHERE eposta = :e AND sifre_hash = crypt(:s ,sifre_hash)"),
            {"e": eposta, "s": sifre}
        )
        return result.fetchone()
    
def kullanici_ekle(eposta, sifre, bolum, ad_soyad="Bilinmiyor"):
    with engine.connect() as conn:
        conn.execute(
            text(
                "INSERT INTO kullanicilar (ad_soyad, eposta, sifre_hash, bolum, rol) "
                "VALUES (:ad, :e, crypt(:s, gen_salt('bf')), :b, 'Bölüm Koordinatörü')"
            ),
            {"ad": ad_soyad, "e": eposta, "s": sifre, "b": bolum}
        )
        conn.commit()


def bolumleri_getir():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT* FROM bolumler"))
        return result.fetchall()
    

def derslik_ekle(derslik_kodu, bolum_adi, derslik_adi, enine_sira, boyuna_sira, sira_yapisi, kapasite):
    with engine.connect() as conn:
        conn.execute(
            text("""
                INSERT INTO derslikler (derslik_kodu, bolum_adi, derslik_adi, enine_sira, boyuna_sira, sira_yapisi, kapasite)
                VALUES (:dk, :ba, :da, :es, :bs, :sy, :kap)
            """),
            {
                "dk": derslik_kodu,
                "ba": bolum_adi,
                "da": derslik_adi,
                "es": enine_sira,
                "bs": boyuna_sira,
                "sy": sira_yapisi,
                "kap": kapasite
            }
        )
        conn.commit()


def derslikleri_getir():
    """Tüm derslikleri getirir."""
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM derslikler ORDER BY derslik_kodu"))
        return result.fetchall()

def derslik_duzenle(derslik_kodu, bolum_adi, derslik_adi, enine_sira, boyuna_sira, sira_yapisi, kapasite):
    """derslik_kodu'na göre belirli bir dersliği günceller."""
    with engine.begin() as conn:
        conn.execute(
            text("""
                UPDATE derslikler
                SET bolum_adi = :ba,
                    derslik_adi = :da,
                    enine_sira = :es,
                    boyuna_sira = :bs,
                    sira_yapisi = :sy,
                    kapasite = :kap
                WHERE derslik_kodu = :dk
            """),
            {
                "dk": derslik_kodu,
                "ba": bolum_adi,
                "da": derslik_adi,
                "es": enine_sira,
                "bs": boyuna_sira,
                "sy": sira_yapisi,
                "kap": kapasite
            }
        )
        conn.commit()
        
def derslik_sil(derslik_kodu):
    with engine.connect() as conn:
        conn.execute(
            text("DELETE FROM derslikler WHERE derslik_kodu=:dk"),
            {"dk": derslik_kodu}
        )
        conn.commit()
        
def ogrenci_getir(ogrenci_no):
    ogrenci_no = str(ogrenci_no).strip()
    with engine.connect() as conn:
        # Öğrenci bilgisi
        ogrenci = conn.execute(
            text("SELECT ogrenci_no, ad_soyad, sinif FROM ogrenciler WHERE ogrenci_no = :no"),
            {"no": ogrenci_no}
        ).fetchone()
        if not ogrenci:
            return None

        # Aldığı dersler (DISTINCT ile tekrarları önle)
        dersler = conn.execute(
            text("""
                SELECT DISTINCT d.ders_kodu, d.ders_adi
                FROM ogrenci_ders od
                JOIN dersler d ON od.ders_kodu = d.ders_kodu
                WHERE od.ogrenci_no = :no
            """),
            {"no": ogrenci_no}
        ).fetchall()

        return {
            "ogrenci_no": ogrenci.ogrenci_no,
            "ad_soyad": ogrenci.ad_soyad,
            "sinif": ogrenci.sinif,
            "dersler": [{"ders_kodu": d.ders_kodu, "ders_adi": d.ders_adi} for d in dersler]
        }
    
def tum_dersleri_getir():
    with engine.connect() as conn:
        result = conn.execute(text(
            "SELECT DISTINCT ders_kodu, ders_adi FROM dersler ORDER BY ders_kodu"
        ))
        return [{"ders_kodu": r.ders_kodu, "ders_adi": r.ders_adi} for r in result.fetchall()]

    
def tum_ogrencileri_getir():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT ogrenci_no, ad_soyad FROM ogrenciler ORDER BY ogrenci_no"))
        return [{"ogrenci_no": r.ogrenci_no, "ad_soyad": r.ad_soyad} for r in result.fetchall()]

# ------------------- 2️⃣ Derse göre öğrencileri getir -------------------
def ders_getir(ders_kodu):
    ders_kodu = ders_kodu.strip()
    with engine.connect() as conn:
        # Ders bilgisi
        ders = conn.execute(
            text("SELECT ders_kodu, ders_adi FROM dersler WHERE ders_kodu = :dk"),
            {"dk": ders_kodu}
        ).fetchone()
        if not ders:
            return None  # ders yoksa None döndür

        # Bu dersi alan öğrenciler
        ogrenciler = conn.execute(
            text("""
                SELECT o.ogrenci_no, o.ad_soyad, o.sinif
                FROM ogrenciler o
                JOIN ogrenci_ders od ON o.ogrenci_no = od.ogrenci_no
                WHERE od.ders_kodu = :dk
            """),
            {"dk": ders_kodu}
        ).fetchall()

        return {
            "ders_kodu": ders.ders_kodu,
            "ders_adi": ders.ders_adi,
            "ogrenciler": [{"ogrenci_no": o.ogrenci_no, "ad_soyad": o.ad_soyad, "sinif": o.sinif} for o in ogrenciler]
        }
    
def koordinator_bolum_getir(eposta):
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT bolum FROM kullanicilar WHERE eposta = :eposta"),
            {"eposta": eposta}
        ).fetchone()
        
        if result:
            return result[0]  # bolum sütunundaki değer
        else:
            return None
        

import collections.abc
import pandas as pd
from sqlalchemy import text
from datetime import datetime, timedelta
import random


def sinav_programi_optimize_et(aktif_dersler, baslangic, bitis, gunler, sinav_suresi_dk, bekleme_suresi_dk, cakisma, gunluk_sinav_limiti=2, debug=False):
    """
    NİHAİ VERSİYON: SINAV BÖLME (ÇOKLU DERSLİK ATAMA)
    Büyük sınavları aynı anda birden fazla dersliğe bölerek atama yapabilir.
    Derslik kombinasyonlarını ve öğrenci bekleme sürelerini optimize eder.
    Derslik kullanımını çeşitlendirmek için rastgelelik içerir.
    """
    # ... (Veri ve Tarih/Saat hazırlık kısmı öncekiyle aynı, değişiklik yok)
    if not isinstance(aktif_dersler, (list, tuple)): aktif_dersler = [aktif_dersler]
    aktif_list_str = ",".join(f"'{x}'" for x in aktif_dersler)
    
    if baslangic > bitis:
        raise ValueError(f"Başlangıç tarihi ({baslangic.strftime('%d.%m.%Y')}), bitiş tarihinden ({bitis.strftime('%d.%m.%Y')}) sonra olamaz!")

    tarih_listesi = []
    gun = baslangic
    while gun <= bitis:
        if not (gun.weekday() == 5 and not gunler.get("Cumartesi", False)) and \
           not (gun.weekday() == 6 and not gunler.get("Pazar", False)):
            tarih_listesi.append(gun)
        gun += timedelta(days=1)
    if not tarih_listesi: raise Exception("Seçilen tarih aralığı, hafta sonu kuralları uygulandıktan sonra uygun bir sınav günü barındırmıyor!")
        
    saatler = []
    mevcut_saat = datetime.strptime("09:00", "%H:%M")
    bitis_saati_sinir = datetime.strptime("17:00", "%H:%M")
    while mevcut_saat <= bitis_saati_sinir:
        saatler.append(mevcut_saat.time())
        mevcut_saat += timedelta(minutes=15)

    with engine.connect() as conn:
        ders_query = f"""
            SELECT d.ders_kodu, d.ders_adi, d.sinif, MAX(d.ogretim_gorevlisi) as ogretim_gorevlisi
            FROM dersler d WHERE d.ders_kodu IN ({aktif_list_str})
            GROUP BY d.ders_kodu, d.ders_adi, d.sinif ORDER BY d.sinif, d.ders_kodu
        """
        dersler = conn.execute(text(ders_query)).fetchall()
        
        # Derslikleri büyükten küçüğe sıralamak başlangıç için hala iyi bir strateji
        derslikler_query = text("SELECT derslik_adi, kapasite FROM derslikler ORDER BY kapasite DESC")
        tum_derslikler = conn.execute(derslikler_query).fetchall()
        if not tum_derslikler: raise Exception("Veritabanında hiç derslik bulunamadı!")

        # ... (Ders veri hazırlığı kısmında değişiklik yok)
        ders_verileri = {}
        for ders in dersler:
            ogrenciler = [o.ogrenci_no for o in conn.execute(text("SELECT ogrenci_no FROM ogrenci_ders WHERE ders_kodu=:kod"), {"kod": ders.ders_kodu}).fetchall()]
            if not ogrenciler:
                if debug: print(f"UYARI: '{ders.ders_adi}' dersine kayıtlı öğrenci bulunamadı. Bu ders planlama dışı bırakıldı.")
                continue
            toplam_kapasite = sum(d.kapasite for d in tum_derslikler)
            if len(ogrenciler) > toplam_kapasite:
                    raise Exception(f"KAPASİTE YETERSİZ: '{ders.ders_adi}' dersinin {len(ogrenciler)} öğrencisi var, ancak tüm dersliklerin toplam kapasitesi ({toplam_kapasite}) bile yetersiz!")
            ders_verileri[ders.ders_kodu] = {'ders': ders, 'ogrenciler': ogrenciler}

    program = []
    derslik_programi = {}
    ogrenci_programi = {}
    ogretmen_programi = {}
    sinif_gun_sayaci = {} 
    
    def zaman_cakisiyor_mu(yeni_bas, yeni_bit, mevcut_araliklar):
        for bas, bit in mevcut_araliklar:
            if max(yeni_bas, bas) < min(yeni_bit, bit): return True
        return False

    def find_classroom_combo(ogrenci_sayisi, musait_derslikler):
        # Bu fonksiyonda değişiklik yok, hala en verimli kombinasyonu bulmaya çalışıyor.
        # Rastgelelik, bu fonksiyona gelen listenin sırasından kaynaklanacak.
        for derslik in musait_derslikler:
            if ogrenci_sayisi <= derslik.kapasite:
                return [derslik]

        for r in range(2, len(musait_derslikler) + 1):
            gecerli_kombinasyonlar = []
            for combo in itertools.combinations(musait_derslikler, r):
                toplam_kapasite = sum(d.kapasite for d in combo)
                if toplam_kapasite >= ogrenci_sayisi:
                    gecerli_kombinasyonlar.append(combo)
            
            if gecerli_kombinasyonlar:
                en_iyi_kombinasyon = min(gecerli_kombinasyonlar, key=lambda c: sum(d.kapasite for d in c))
                return list(en_iyi_kombinasyon)
        
        return None

    # --- ANA ATAMA DÖNGÜSÜ ---
    for ders_kodu, veri in ders_verileri.items():
        ders = veri['ders']
        ogrenciler = veri['ogrenciler']
        if debug: print(f"\n--- YERLEŞTİRİLİYOR: {ders.ders_adi} ({ders.ders_kodu}, {len(ogrenciler)} öğrenci) ---")
        yerlestirildi = False
        
        for tarih in tarih_listesi:
            if sinif_gun_sayaci.get((ders.sinif, tarih), 0) >= gunluk_sinav_limiti: continue

            for saat in saatler:
                sinav_baslangic = datetime.combine(tarih, saat)
                sinav_bitis = sinav_baslangic + timedelta(minutes=sinav_suresi_dk)

                if zaman_cakisiyor_mu(sinav_baslangic, sinav_bitis, ogretmen_programi.get((ders.ogretim_gorevlisi, tarih), [])): continue
                
                ogrenci_sorunu_var = False
                bekleme_araligi = timedelta(minutes=bekleme_suresi_dk)
                genisletilmis_baslangic = sinav_baslangic - bekleme_araligi
                genisletilmis_bitis = sinav_bitis + bekleme_araligi
                for ogr in ogrenciler:
                    mevcut_sinavlar = ogrenci_programi.get((ogr, tarih), [])
                    if zaman_cakisiyor_mu(genisletilmis_baslangic, genisletilmis_bitis, mevcut_sinavlar):
                        ogrenci_sorunu_var = True; break
                if ogrenci_sorunu_var: continue

                musait_derslikler = [d for d in tum_derslikler if not zaman_cakisiyor_mu(sinav_baslangic, sinav_bitis, derslik_programi.get((d.derslik_adi, tarih), []))]
                
                # --- DEĞİŞİKLİK 2: DERSLİK KULLANIMINI ÇEŞİTLENDİRME ---
                # Kombinasyon aramadan önce müsait derslik listesini karıştırıyoruz.
                # Bu sayede her denemede farklı bir sonuç çıkma olasılığı artar.
                random.shuffle(musait_derslikler)
                
                uygun_kombinasyon = find_classroom_combo(len(ogrenciler), musait_derslikler)

                if uygun_kombinasyon:
                    derslik_adlari = "-".join(sorted([d.derslik_adi for d in uygun_kombinasyon]))
                    if debug: print(f"-> [{tarih.strftime('%d.%m')} {saat.strftime('%H:%M')}] ONAYLANDI. Derslikler: {derslik_adlari}")
                    
                    program.append({"Tarih": tarih.strftime("%d.%m.%Y"), "Sınav Saati": saat.strftime("%H:%M"), "Ders Adı": ders.ders_adi, "Öğretim Elemanı": ders.ogretim_gorevlisi or "Belirtilmemiş", "Derslik": derslik_adlari, "Sınıf": ders.sinif})
                    
                    aralik = (sinav_baslangic, sinav_bitis)
                    ogretmen_programi.setdefault((ders.ogretim_gorevlisi, tarih), []).append(aralik)
                    for ogr in ogrenciler: ogrenci_programi.setdefault((ogr, tarih), []).append(aralik)
                    for derslik in uygun_kombinasyon:
                        derslik_programi.setdefault((derslik.derslik_adi, tarih), []).append(aralik)
                    sinif_gun_sayaci[(ders.sinif, tarih)] = sinif_gun_sayaci.get((ders.sinif, tarih), 0) + 1
                    # --- YENİ EKLENEN OTURMA PLANI KODU ---
                    try:
                        derslik_kodlari_listesi = [d.derslik_adi for d in uygun_kombinasyon]
                        
                        # Yeni oturma planı fonksiyonunu çağır
                        oturma_plani_olustur(
                            ders_kodu=ders.ders_kodu,
                            tarih=tarih,   
                            saat=saat,       
                            atanan_derslik_kodlari=derslik_kodlari_listesi,
                            ogrenci_listesi=ogrenciler  # Bu dersin öğrenci listesi
                        )
                        if debug: print(f"-> Oturma planı '{ders.ders_kodu}' için oluşturuldu.")
                    except Exception as e:
                        # Hata olursa ana program çökmesin, sadece uyarı versin
                        if debug: print(f"-> UYARI: Oturma planı oluşturulamadı: {e}")
                    # --- YENİ KOD BİTİŞİ ---
                    yerlestirildi = True; break
            if yerlestirildi: break
        
        if not yerlestirildi:
            raise Exception(f"'{ders.ders_adi}' dersi için belirtilen kısıtlarla uygun bir zaman/derslik kombinasyonu bulunamadı!")

    df = pd.DataFrame(program)
    df.to_excel("sinav_programi_nihai.xlsx", index=False)
    return program


def oturma_plani_olustur(ders_kodu, tarih, saat, atanan_derslik_kodlari, ogrenci_listesi):
    """
    Öğrencileri, dersliklerin 'kapasite' sütununa GÖRE BÖLÜŞTÜREREK
    doğru ızgaraya yerleştirir.
    """
    ogrenciler_kopyasi = list(ogrenci_listesi)
    random.shuffle(ogrenciler_kopyasi)
    
    with engine.begin() as conn:
        # (Eski planları silme kodunu daha önce sildiğimizi varsayıyorum)
        
        insert_query = text("""
            INSERT INTO sinav_oturma_planlari 
            (ders_kodu, tarih, saat, derslik_kodu, ogrenci_no, sira_numarasi, koltuk_numarasi)
            VALUES (:dk, :t, :s, :d_kod, :o_no, :sira, :koltuk)
        """)

        for derslik_kodu in atanan_derslik_kodlari:
            if not ogrenciler_kopyasi:
                break # Yerleşecek öğrenci kalmadı

            # Dersliğin TÜM bilgilerini çek (KAPASİTE DAHİL)
            derslik_info = conn.execute(
                text("SELECT enine_sira, boyuna_sira, sira_yapisi, kapasite FROM derslikler WHERE derslik_adi = :da"),
                {"da": derslik_kodu}
            ).fetchone()

            if not derslik_info or not derslik_info.sira_yapisi or not derslik_info.enine_sira:
                print(f"UYARI: {derslik_kodu} için (enine_sira/boyuna_sira/sira_yapisi) bilgisi eksik. Atlanıyor.")
                continue
            
            try:
                # GERÇEK BOYUTLARI HESAPLA
                blok_sayisi = derslik_info.enine_sira     # Örn: 7 blok
                blok_genisligi = int(derslik_info.sira_yapisi) # Örn: 4 koltuk
                toplam_genislik = blok_sayisi * blok_genisligi # Örn: 7 * 4 = 28 (GERÇEK KOLTUK SAYISI)
                toplam_yukseklik = derslik_info.boyuna_sira # Örn: 9 (GERÇEK SIRA SAYISI)
                
                # --- YENİ EKLENEN KAPASİTE KONTROLÜ ---
                sinav_kapasitesi = int(derslik_info.kapasite) # Örn: 40
                yerlestirilen_ogrenci_sayisi = 0
                # --- BİTTİ ---

            except Exception as e:
                print(f"UYARI: {derslik_kodu} sira_yapisi ('{derslik_info.sira_yapisi}') anlaşılamadı. Hata: {e}. Atlanıyor.")
                continue

            # 3. Satranç tahtası yerleşimi (KAPASİTE LİMİTLİ)
            for sira in range(toplam_yukseklik): # 0'dan 8'e (9 sıra)
                if not ogrenciler_kopyasi: break
                if yerlestirilen_ogrenci_sayisi >= sinav_kapasitesi: break # Bu dersliğin kapasitesi doldu

                for koltuk in range(toplam_genislik): # 0'dan 27'ye (28 koltuk)
                    if not ogrenciler_kopyasi: break
                    if yerlestirilen_ogrenci_sayisi >= sinav_kapasitesi: break # Bu dersliğin kapasitesi doldu
                    
                    # Çapraz yerleşim kuralı
                    if (sira % 2 == 0 and koltuk % 2 == 0) or \
                       (sira % 2 != 0 and koltuk % 2 != 0):
                        
                        ogrenci_no = ogrenciler_kopyasi.pop(0) # Ana listeden öğrenciyi al
                        
                        conn.execute(insert_query, {
                            "dk": ders_kodu, "t": tarih, "s": saat,
                            "d_kod": derslik_kodu, "o_no": ogrenci_no,
                            "sira": sira,     # 0-8 arası
                            "koltuk": koltuk  # 0-27 arası
                        })
                        yerlestirilen_ogrenci_sayisi += 1 # Bu dersliğe 1 öğrenci eklendi
                        
    if ogrenciler_kopyasi:
        # Bu uyarı normal, çünkü Excel kapasitesi (130) ile Gerçek kapasite (örn: 126+126+126) farklı olabilir
        # Ama öğrencilerin tamamı Excel'in hesabına göre yerleşmiş olmalı.
        # Asıl sorun, Excel'in sığar dediği (100) öğrencinin sığmaması olurdu.
        print(f"UYARI: {ders_kodu} sınavı için {len(ogrenciler_kopyasi)} öğrenciye yer bulunamadı! (Kapasite/Çapraz Oturtma uyuşmazlığı olabilir)")


def planlanmis_sinavlari_getir():
    """
    Oturma planı oluşturulmuş sınavları ders adlarıyla birlikte getirir.
    """
    with engine.connect() as conn:
        query = text("""
            SELECT DISTINCT
                p.ders_kodu,
                d.ders_adi,
                p.tarih,
                p.saat
            FROM sinav_oturma_planlari p
            LEFT JOIN dersler d ON p.ders_kodu = d.ders_kodu
            ORDER BY p.tarih, p.saat, d.ders_adi
        """)
        result = conn.execute(query).fetchall()
        # Arayüzde daha kolay göstermek için formatlayalım
        return [
            {
                "text": f"{r.tarih.strftime('%d.%m.%Y')} - {r.saat.strftime('%H:%M')} - {r.ders_adi or r.ders_kodu}",
                "ders_kodu": r.ders_kodu,
                "tarih": r.tarih,
                "saat": r.saat
            }
            for r in result
        ]

def sinav_icin_derslikleri_getir(ders_kodu, tarih, saat):
    """
    Belirli bir sınava atanan dersliklerin kodlarını getirir.
    """
    with engine.connect() as conn:
        query = text("""
            SELECT DISTINCT derslik_kodu 
            FROM sinav_oturma_planlari
            WHERE ders_kodu = :dk AND tarih = :t AND saat = :s
            ORDER BY derslik_kodu
        """)
        result = conn.execute(query, {"dk": ders_kodu, "t": tarih, "s": saat}).fetchall()
        return [r.derslik_kodu for r in result]


# veritabani.py içindeki bu fonksiyonu TAMAMEN DEĞİŞTİR

def oturma_planini_getir(ders_kodu, tarih, saat, derslik_kodu):
    """
    Arayüz için derslik bileşenlerini (7, 9, "4") ve
    doğru öğrenci haritasını (0-27 koltuk aralığında) getirir.
    """
    with engine.connect() as conn:
        # 1. Derslik BİLEŞENLERİ (en, boy, sira_yapisi)
        derslik_info = conn.execute(
            text("SELECT enine_sira, boyuna_sira, sira_yapisi FROM derslikler WHERE derslik_adi = :da"),
            {"da": derslik_kodu}
        ).fetchone()
        
        if not derslik_info:
            raise Exception(f"{derslik_kodu} için derslik bilgisi bulunamadı.")
            
        # 2. Öğrenci yerleşimi (Adım 2'de kaydettiğimiz koordinatlara göre)
        plan_query = text("""
            SELECT ogrenci_no, sira_numarasi, koltuk_numarasi 
            FROM sinav_oturma_planlari
            WHERE ders_kodu = :dk AND tarih = :t AND saat = :s AND derslik_kodu = :d_kod
        """)
        
        # --- KRİTİK HATA DÜZELTMESİ (BOŞ GÖRÜNME SORUNU) ---
        result = conn.execute(plan_query, {
            "dk": ders_kodu, 
            "t": tarih, 
            "s": saat, 
            "d_kod": derslik_kodu  # <-- Burası "d" idi, "d_kod" olarak düzeltildi
        }).fetchall()
        # --- DÜZELTME BİTTİ ---
        
        ogrenci_haritasi = {
            (r.sira_numarasi, r.koltuk_numarasi): r.ogrenci_no 
            for r in result
        }
        
        # 4 DEĞER DÖNDÜRÜLÜYOR: (Blok sayısı, Satır sayısı, Blok genişliği, Öğrenci haritası)
        return derslik_info.enine_sira, derslik_info.boyuna_sira, derslik_info.sira_yapisi, ogrenci_haritasi

def tum_oturma_planlarini_sil():
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE sinav_oturma_planlari RESTART IDENTITY"))