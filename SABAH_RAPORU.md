# Sabah raporu — yarışma arşivi (gece çalışması)

## Ne yapıldı
- **2026 → 2021** arası işlendi: **41 yarışma** kaydı (`data/yarismalar.jsonl`).
- **17 yarışmada** sonuç belgesi bulundu; **13'ünde** kazananların adları var, **4'ünde** yalnız sıra no/rumuz var (kimlik tutanağı eksik).
- Her yarışma için Drive'da paylaşım klasörü: `yarismaylayap/yarismalar_paylasim/<yıl>/<kod_ad>/` altında `1_sartname`, `2_soru_yanit`, `3_rapor`, `4_tutanak`. Arşivdeki dosyalara dokunulmadı; kopyalandı.
- Site için dışa aktarma: `data/yarismalar.json` (görüntüleme + gömme linkleri), `data/kazananlar.csv`, `data/juri.csv`, `OZET.md`. Yeniden üretmek: `python3 scripts/export.py`.

## Henüz yapılmayanlar
- **2020 ve öncesi** (2010–2019, 2000–2009, 1990'lar, 1980'ler, 1970'ler) işlenmedi.
- 2021'den 7 yarışma **kısa kayıt** (ad + şartname kopyası; takvim/jüri/ödül okunmadı): 001, 005, 010, 013, 014, 015, 017.
- 2022003 İzmir Ekonomi şartnamesi görüntü tabanlı → OCR gerekli.

## Senin kararın gereken
1. **Paylaşım izni:** `yarismalar_paylasim` klasörü şu an yalnız sana açık. Siteye gömmek için "bağlantıya sahip herkes görüntüleyebilir" yapayım mı? (Herkese açık bir değişiklik olduğu için sormadan yapmadım.)

## Arşivde eksik / hatalı
- **Sonucu arşivde olmayanlar:** 2026004 Keçiören, 2026005 Kuşadası, 2026006 Muğla, 2026007 Samsun, 2025001 Biga, 2025002 Bursa Setbaşı, 2025005 Trabzon Ortahisar, 2024002 Milas Balavca, 2023002 İzmir Şehir Meclisleri, 2022003, 005, 007, 009, 010, 015, 2021001, 005, 010, 012, 013, 014, 015, 017.
- **Kazanan adları eksik (kimlik tutanağı yok):** 2022002 Ankara 100. Yıl Anıtı, 2022004 100. Yıl Çarşısı, 2021003 İBB Sosyal Merkezler.
- **2022006 Edirne:** jüri ödül kararı verdi ama kimlik zarfları eksik olduğundan ödül verilemedi.
- **Yanlış yere konmuş dosyalar:** 2026007 Samsun/5_projeler'de Balıkesir rumuzları; 2025005 Ortahisar/2_soru_yanit'te 2026008'in dosyaları; birçok `3_rapor` klasöründe şartname ekleri (zemin etüdü, jeoradar, analiz raporu).
- **Kopya klasör:** 2022014 = 2022005'in birebir kopyası.
- **Başıboş dosya:** 2021 yıl klasörünün kökünde Bursa Kent Mobilyaları şartnamesi.
