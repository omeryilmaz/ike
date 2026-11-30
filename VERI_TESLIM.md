# v3.yarismaylayap.com için veri teslimi

Kaynak repo: https://github.com/omeryilmaz/ike (dal: `claude/lucid-pasteur-kig4ei`)

Ham dosya bağlantıları:
- https://raw.githubusercontent.com/omeryilmaz/ike/claude/lucid-pasteur-kig4ei/data/yarismalar.json
- https://raw.githubusercontent.com/omeryilmaz/ike/claude/lucid-pasteur-kig4ei/data/kazananlar.csv
- https://raw.githubusercontent.com/omeryilmaz/ike/claude/lucid-pasteur-kig4ei/data/juri.csv

Kapsam: 2020–2026, 60 yarışma (2019 ve öncesi henüz işlenmedi). Arşiv işlendikçe aynı dosyalar büyüyecek; site bu dosyayı okuyacak şekilde kurulursa yeniden yükleme yeterli olur.

## `yarismalar.json` — dizi, her öğe bir yarışma

| Alan | Tür | Açıklama |
| --- | --- | --- |
| `kod` | metin | `YYYYNNN` (ör. `2020015`); ilk 4 hane yıl |
| `ad` | metin | Yarışmanın tam adı |
| `idare` | metin | Yarışmayı açan kurum |
| `tur` | metin | Tür/şekil (serbest, ulusal, ön seçimli…) |
| `yer` | metin | Yer/konu alanı |
| `takvim` | nesne | Anahtarlar yarışmaya göre değişir (`ilan`, `soru_son`, `cevap_ilan`, `teslim`, `juri`, `kimlik_tespit`, `kolokyum_odul`…); değerler çoğunlukla `YYYY-MM-DD`, bazen serbest metin |
| `juri` | nesne | `danisman`, `asli`, `yedek`, `raportor`, `raportor_yardimcisi` → metin dizileri ("Ad Soyad (Unvan)") |
| `oduller` | nesne | Anahtar → tutar metni (ör. `"1": "2.000.000 TL"`, `mansiyon`, `satin_alma`, `esdeger_odul`) |
| `kazananlar` | dizi \| null | null = sonuç arşivde yok |
| `kazananlar[].derece` | metin | "1. Ödül", "Eşdeğer Ödül", "Satın Alma"; çok bölümlülerde önek: "3. Bölge — 1. Ödül", "Adile Naşit — 2. Ödül" |
| `kazananlar[].sira_no` / `rumuz` | sayı / metin | null olabilir |
| `kazananlar[].muellifler`, `danismanlar`, `yardimcilar` | metin dizileri | Boş olabilir (yalnız sıra no bilinen sonuçlarda müellif yok) |
| `kazananlar_notu`, `notlar` | metin \| yok | Eksik/özel durum açıklaması — sitede not olarak gösterilebilir |
| `paylasim` | nesne | Drive klasör linkleri: `klasor`, `sartname`, `soru_yanit`, `rapor`, `tutanak` (olmayan anahtar yok) |
| `belgeler` | dizi | `{kategori, ad, goruntule, gomme}`; `gomme` = iframe için `/preview` linki. Herkese açık (bağlantıya sahip herkes) |
| `klasor`, `klasor_id`, `kaynak` | — | Arşiv iç referansları; sitede gösterilmesine gerek yok |

## Dikkat
- Kayıtlarda "kısa kayıt" olanlarda `takvim`/`juri`/`oduller` boş nesne olabilir.
- Mevcut sitedeki yarışmalarla eşleştirme `ad` + yıl üzerinden yapılmalı; `kod` sitede yoksa yeni kayıt.
- Sitede zaten olan ve elle girilmiş bilgilerin üzerine yazmadan önce farklar kontrol edilmeli.
