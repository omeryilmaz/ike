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
- Mevcut sitedeki yarışmalarla eşleştirme `kod` = `yarismalar.arsiv_no` üzerinden yapılmalı (yoksa ad + yıl); hiçbiri tutmazsa yeni kayıt.
- Sitede zaten olan ve elle girilmiş bilgilerin üzerine yazmadan önce farklar kontrol edilmeli.

## v3 veritabanı şemasına eşleme (Prisma modelleri)

| JSON | Tablo / alan |
| --- | --- |
| `kod` | `yarismalar.arsiv_no` (eşleştirme anahtarı); `yil` = ilk 4 hane |
| `ad`, `tur`, `yer` | `yarismalar.ad`; `tur` → `yarisma_turleri` (veya `ek_bilgi`); `yer` → `aciklama`/`ek_bilgi` |
| `idare` | `idareler` (ad ile bul ya da oluştur; `tur` çoğunlukla `belediye`) |
| `takvim.ilan / soru_son / cevap_ilan / teslim / juri / kimlik_tespit / kolokyum*` | `yarisma_takvimi.ilan_tarihi / soru_son_tarihi / cevap_tarihi / teslim_tarihi / juri_tarihi / sonuc_tarihi / kolokyum_tarihi` (yalnız `YYYY-MM-DD` olanlar; diğerleri `ek_bilgi`) |
| `juri.danisman / asli / yedek / raportor` | `juri_gorevleri.gorev` = `danisman_juri / asli_juri / yedek_juri / raportor`; "Jüri Başkanı" geçen kişiye ayrıca `juri_baskani`; kişi `kisiler` (ad_soyad; parantez içi unvan → `unvan`/`meslek`) |
| `juri.raportor_yardimcisi` | enum karşılığı yok → `ek_bilgi` |
| `kazananlar[]` | her öğe: `ekipler` + `ekip_uyeleri` (`muellifler`→`proje_muellifi`, `danismanlar`→`danisman`, `yardimcilar`→`yardimci`) + `oduller` |
| `kazananlar[].derece` | "1./2./3. Ödül"→`birinci/ikinci/ucuncu_odul`, "Eşdeğer Ödül"→`esdeger_odul`, "N. Mansiyon"→`mansiyon` (`sira`=N), "Eşdeğer Mansiyon"→`esdeger_mansiyon`, "Satın Alma"→`satinalma`; "4./5. Ödül", "Teşvik Ödülü" ve bölüm önekleri (ör. "3. Bölge — …") için `ek_bilgi`/ekip_adi kullan |
| `kazananlar[].rumuz`, `sira_no` | `ekipler.ekip_adi` (ör. "Rumuz 13746 · Sıra 2") |
| `oduller` | tutarlar `oduller.tutar` (metin → sayı; "TL"/"€" → `para_birimi`) |
| `belgeler[]` | `yarisma_belgeleri`: `tur` = kategoriye göre `sartname/soru_yanit/rapor/tutanak`, `drive_id` = linkteki `/d/{id}/`, `url` = `goruntule`, `baslik` = `ad` |
| `kazananlar_notu`, `notlar`, `paylasim` | `ek_bilgi` |

Kural: `kazananlar` null ise sitedeki ödül kayıtlarına dokunma. Mevcut kayıtta dolu alanların üzerine yazmadan önce farkı raporla. Kişi eşleştirmede aynı ad_soyad varsa yeni kişi açma.
