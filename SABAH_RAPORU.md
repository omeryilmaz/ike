# Sabah raporu — yarışma arşivi (gece çalışması)

## Ne yapıldı
- **2026 → 2020** arası işlendi: **60 yarışma** kaydı (`data/yarismalar.jsonl`).
- **28 yarışmada** sonuç belgesi bulundu; **23'ünde** kazananların adları var, **5'inde** yalnız sıra no/rumuz var (kimlik tutanağı eksik).
- Her yarışma için Drive'da paylaşım klasörü: `yarismaylayap/yarismalar_paylasim/<yıl>/<kod_ad>/` altında `1_sartname`, `2_soru_yanit`, `3_rapor`, `4_tutanak`. Arşivdeki dosyalara dokunulmadı; kopyalandı.
- Site için dışa aktarma: `data/yarismalar.json` (görüntüleme + gömme linkleri), `data/kazananlar.csv`, `data/juri.csv`, `OZET.md`. Yeniden üretmek: `python3 scripts/export.py`.

## Henüz yapılmayanlar
- **2019 → 2010** arası işlendi (Drive __arsiv/2010_2019): **112 yarışma** kaydı, **11'ünde** kazanan listesi var; geri kalanı kısa kayıt (çoğunun adı klasör adından). Ayrıntı: NOTLAR.md '2010–2019 arşivi'.
- **2009 → 2000** işlendi (Drive __arsiv/2000_2009): **35 yarışma**, **8'inde** kazanan listesi (2000001 yalnız sıra no). Paylaşım klasörü + tutanak kopyası yalnız bu 8'i için açıldı. Ayrıntı: NOTLAR.md '2000–2009 arşivi'.
- **1999 → 1990** işlendi: **70 yarışma**, **24'ünde** kazanan listesi (birkaçı kısmi). Paylaşım klasörleri henüz açılmadı. Ayrıntı: NOTLAR.md '1990–1999 arşivi'.
- **1989 → 1980** işlendi: **68 yarışma**, **23'ünde** kazanan listesi (21'inde adlar, 2'sinde yalnız derece–sıra no). OCR kalitesi düşük; birçok eşleme tahmini. Paylaşım klasörleri açılmadı. Ayrıntı: NOTLAR.md '1980–1989 arşivi'.
- **1979 → 1970** işlendi: arşivde yalnız **6 yarışma**; **4'ünde** sonuç (1973008 Gaziantep tam isimli). 1976001'in tutanakları yalnız görüntü (OCR gerekli). Ayrıntı: NOTLAR.md '1970–1979 arşivi'.
- **Açık:** 1990'lar, 1980'ler, 1970'ler için paylaşım klasörleri açılmadı; __arsiv/Sartnameler ile eşleştirme yapılmadı.
- 2020'den 7 yarışma kısa kayıt: 001, 002, 006, 008, 013, 016, 018; 017 Aydınlatma'nın yalnız ön seçimi var.
- 2021'den 7 yarışma **kısa kayıt** (ad + şartname kopyası; takvim/jüri/ödül okunmadı): 001, 005, 010, 013, 014, 015, 017.
- 2022003 İzmir Ekonomi şartnamesi görüntü tabanlı → OCR gerekli.

## v3 sitesi
- 2020 belgeleri, boş takvim tarihleri ve arşiv notları veritabanına yazıldı (`aktar_2020.sql`, 19/19 başarılı).
- **Açık:** ödül tutarları sitede görünmüyor; `aktar_2021_2026.sql` sonucu teyit edilmedi. Ayrıntı: NOTLAR.md.

## Senin kararın gereken
1. ~~Paylaşım izni~~ — **yapıldı:** `yarismalar_paylasim` ve altındaki her şey "bağlantıya sahip herkes görüntüleyebilir". Kök: https://drive.google.com/drive/folders/1OpbuDT0tQOIxoJK9Z0JRl-guowiuRytg

## Arşivde eksik / hatalı
- **Sonucu arşivde olmayanlar:** 2026004 Keçiören, 2026005 Kuşadası, 2026006 Muğla, 2026007 Samsun, 2025001 Biga, 2025002 Bursa Setbaşı, 2025005 Trabzon Ortahisar, 2024002 Milas Balavca, 2023002 İzmir Şehir Meclisleri, 2022003, 005, 007, 009, 010, 015, 2021001, 005, 010, 012, 013, 014, 015, 017, 2020001, 002, 006, 008, 013, 016, 017 (yalnız ön seçim), 018.
- **Kazanan adları eksik (kimlik tutanağı yok):** 2022002 Ankara 100. Yıl Anıtı, 2022004 100. Yıl Çarşısı, 2021003 İBB Sosyal Merkezler, 2020009 Bakırköy Meydanı.
- **2022006 Edirne:** jüri ödül kararı verdi ama kimlik zarfları eksik olduğundan ödül verilemedi.
- **Yanlış yere konmuş dosyalar:** 2026007 Samsun/5_projeler'de Balıkesir rumuzları; 2025005 Ortahisar/2_soru_yanit'te 2026008'in dosyaları; birçok `3_rapor` klasöründe şartname ekleri (zemin etüdü, jeoradar, analiz raporu).
- **Kopya klasör:** 2022014 = 2022005'in birebir kopyası.
- **Başıboş dosya:** 2021 yıl klasörünün kökünde Bursa Kent Mobilyaları şartnamesi.
