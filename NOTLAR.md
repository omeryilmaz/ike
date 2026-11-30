# Yarışma Arşivi Çalışması

Kaynak: Drive › yarismaylayap › __arsiv (on yıl › yıl › YYYYNNN_isim)

## Hedefler
1. Şartnameden: yarışma adı, türü, idare, takvim, jüri, ödüller
2. Tutanaktan: ödül kazananlar
3. Drive'da paylaşılabilir kopya ağacı: yarismalar_paylasim/YYYY/YYYYNNN_isim/{1_sartname,2_soru_yanit,3_rapor,4_tutanak}

## Kararlar
- Arşivdeki dosyalara dokunulmuyor (bağlayıcı taşıma yetkisi vermiyor); dosyalar kopyalanıyor.
- Sıra: en yeni yıldan geriye.

## Dosyalar
- data/yarismalar.jsonl — yarışma başına bir kayıt
- data/dosyalar.csv — dosya envanteri ve sınıflandırması

## İlerleme günlüğü
- 2026: 8/8 tamam. Sonuç belgesi olanlar: 001 Alaşehir, 002 Balıkesir, 003 Bodrum, 008 Trabzon. Sonucu arşivde olmayanlar: 004 Keçiören, 005 Kuşadası, 006 Muğla, 007 Samsun.
- 2025: 5/5 tamam. Sonuçlu: 003 Dışişleri Şehitleri Anıtı, 004 Kadıköy Belediyesi. Sonuçsuz: 001 Biga, 002 Bursa Setbaşı, 005 Trabzon Ortahisar.
- 2024: 3/3 tamam. Sonuçlu: 001 Hopa, 003 Bodrum Sağlık Vakfı. Sonuçsuz: 002 Milas Balavca.
- 2023: 2/2 tamam. Sonuçlu: 001 İBB Kültür Sanat Odağı. Sonuçsuz: 002 İzmir Şehir Meclisleri.
- 2022: 12 klasör, 11 yarışma (2022014 = 2022005'in kopyası). Sonuçlu (isimli): 001 Fatih Topkapı Kaleiçi, 008 Küçükçekmece Lagünü. Sonuç var ama isimsiz (yalnız sıra no): 002 Ankara 100. Yıl Anıtı, 004 100. Yıl Çarşısı. Ödül verilmedi: 006 Edirne. Sonuçsuz: 003 İzmir Ekonomi (şartname görüntü, OCR gerek), 005 Yeşil Alanlarda Sanat, 007 AKM Heykel, 009 Konya, 010 Gebze, 015 Söğüt.
- 2021: 12 yarışma. Sonuçlu (isimli): 004 Büyükada Fayton Meydanı, 007 Salgınlar ve Sağlık Emekçileri (İBB), 016 Tarsus Şelalesi. Sonuç var ama isimsiz: 003 İBB Sosyal Merkezler (5 alan, 30 derece; yalnız sıra/rumuz). Tam kayıt ama sonuçsuz: 012 Bursa Kent Mobilyaları. Kısa kayıt (yalnız ad + şartname kopyası; takvim/jüri okunmadı): 001 Ankara Sağlık Çalışanlarına Şükran, 005 Gaziantep 100. Yıl Anıtı, 010 Talas Millet Bahçesi, 013 Antakya Köprübaşı, 014 Şanlıurfa Kızılay, 015 Nilüfer Sağlık Çalışanlarına Yapıt, 017 Adana 5 Ocak Parkı. Bu kısa kayıtlarda paylaşım klasöründe yalnız dolu alt klasörler açıldı.

## Arşivde tespit edilen sorunlar
- Kullanıcının yerinde açtığı 1_/3_/4_ klasörlerindeki bazı dosyalar yanlış sınıflanmış (zemin etüdü "rapor", yol kotu tutanağı "tutanak" sayılmış). Paylaşım ağacında içeriğe göre düzeltildi.
- 2026007_samsun/5_projeler içindeki proje rumuzları Balıkesir (2026002) kazananlarıyla aynı → yanlış klasör olabilir.
- 2025005_trabzon_ortahisar/2_soru_yanit içindeki dosyalar 2026008 Trabzon Kültür Merkezi'ne ait.
- 2025004_kadikoy/4_tutanak: her tutanak 3 kopya (orijinal, kopya_2, kopya_3).

- 2022014_yesil_alanlarda_sanat klasörü 2022005'in birebir kopyası.
- 2022015 Söğüt/3_rapor, 2022008/3_rapor, 2022004/3_rapor: şartname ekleri (analiz/jeoradar/KAİP raporları) rapor klasörüne konmuş.
- 2022002 ve 2022004: ödül alanların kimlik tespit tutanağı arşivde yok.

## Yöntem notları
- Klasör başına: 1_/2_/3_/4_ alt klasörlerinin doğrudan çocukları + kök listelenir (sartname_ekleri ve 5_projeler atlanır).
- Okuma önceliği: ilan_metni (kısa) → sonuç/kimlik tutanağı → şartname (uzunsa dosyadan bölüm çekilir).
