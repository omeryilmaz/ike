"""Arşivdeki ödül tutarlarını v3 'oduller.tutar' alanına yazan SQL'i üretir -> sql/odul_tutarlari.sql
Yalnız tutarı boş ödül satırlarını doldurur. Satın almalar (çoğunlukla 'toplam' verilir) atlanır.
"""
import json, re, csv, os

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
veri = {r['kod']: r for r in json.load(open(os.path.join(KOK, 'data/yarismalar.json'), encoding='utf-8'))}
esl = {r['kod']: int(r['site_id']) for r in csv.DictReader(open(os.path.join(KOK, 'data/v3_eslesme.csv'), encoding='utf-8'))}

def para(s): return 'EUR' if '€' in s or 'EUR' in s else 'TL'
def sayi(s): return float(s.replace('.', '').replace(',', '.'))
TUTAR = r'(\d{1,3}(?:\.\d{3})+|\d+)'
DER = {'1': 'birinci_odul', '2': 'ikinci_odul', '3': 'ucuncu_odul'}

def kurallar(od):
    k = []  # (derece, sira|None, tutar, para, bol)
    def ekle(d, s, t, p, bol=False): k.append((d, s, t, p, bol))
    def coklu(metin, derece):            # "5 x 600.000 TL" | "40.000 / 35.000 / 30.000 TL"
        p = para(metin)
        m = re.search(r'\d+\s*[x×]\s*' + TUTAR, metin)
        if m: return [(derece, None, sayi(m.group(1)), p, False)]
        if '/' in metin:
            return [(derece, i + 1, sayi(x), p, False) for i, x in enumerate(re.findall(TUTAR, metin))]
        m = re.search(TUTAR, metin)
        return [(derece, None, sayi(m.group(1)), p, False)] if m else []
    for anahtar, metin in od.items():
        if not isinstance(metin, str): continue
        if anahtar in DER:
            m = re.search(TUTAR, metin)
            if m: ekle(DER[anahtar], None, sayi(m.group(1)), para(metin))
        elif anahtar == 'esdeger_odul':
            k += coklu(metin, 'esdeger_odul')
        elif anahtar == 'esdeger_mansiyon':
            r = coklu(metin, 'esdeger_mansiyon'); k += r
            if 'mansiyon' not in od:            # sitede düz mansiyon olarak girilmiş olabilir
                k += [('mansiyon', s, t, p, b) for _, s, t, p, b in r if s is None]
        elif anahtar == 'mansiyon':
            r = coklu(metin, 'mansiyon'); k += r
            if 'esdeger_mansiyon' not in od:   # sitede eşdeğer mansiyon olarak girilmiş olabilir
                k += [('esdeger_mansiyon', s, t, p, b) for _, s, t, p, b in r if s is None]
        elif anahtar == 'satin_alma' and not metin.lower().startswith('her'):  # toplam bütçe -> eşit bölünür
            m = re.search(TUTAR, metin)
            if m: ekle('satinalma', None, sayi(m.group(1)), para(metin), True)
        elif anahtar.startswith('her_'):       # her bölge/kategori/mezar/yapıt için aynı tablo
            p = para(metin)
            for no, t in re.findall(r'(?<![\d.])([123])(?:\.\s*Ödül|\.|:)\s*' + TUTAR, metin):
                ekle(DER[no], None, sayi(t), p)
            m = re.search(r'Mansiyon\s*' + TUTAR, metin)
            if m:
                ekle('mansiyon', None, sayi(m.group(1)), p); ekle('esdeger_mansiyon', None, sayi(m.group(1)), p)
    return k

satirlar, ozet = [], []
for kod, r in sorted(veri.items()):
    kr = kurallar(r.get('oduller') or {})
    if not kr: continue
    ozet.append(f"-- {kod}: " + '; '.join(f"{d}{'#'+str(s) if s else ''}={int(t):,} {p}{' (toplam, eşit bölünür)' if b else ''}".replace(',', '.') for d, s, t, p, b in kr))
    for d, s, t, p, b in kr:
        satirlar.append(f"({esl[kod]},'{kod}','{d}',{s if s else 'null'},{t},'{p}',{'true' if b else 'false'})")

sql = f"""-- Ödül tutarları: arşivdeki şartname tutarlarını sitedeki ödüllere yazar.
-- Yalnız tutarı BOŞ ya da 0 olan ödül satırları doldurulur. Satın alma bütçesi (toplam) sitedeki satın alma sayısına eşit bölünür.
{chr(10).join(ozet)}
with k(yid, kod, derece, sira, tutar, para, bol) as (values
{','.join(chr(10) + x for x in satirlar)}),
g as (
  update oduller o set para_birimi = k.para::para_birimi,
    tutar = case when k.bol then round(k.tutar / (select count(*) from oduller x where x.yarisma_id = o.yarisma_id and x.derece = 'satinalma'), 2)
                 else k.tutar end
  from k
  where o.yarisma_id = k.yid and o.derece = k.derece::odul_derecesi
    and (k.sira is null or o.sira = k.sira) and (o.tutar is null or o.tutar = 0)
  returning k.kod, o.id)
select k2.kod,
  (select count(*) from g where g.kod = k2.kod) as doldurulan,
  (select count(*) from oduller o where o.yarisma_id = k2.yid) as sitedeki_odul,
  (select count(*) from oduller o where o.yarisma_id = k2.yid and (o.tutar is null or o.tutar = 0))
    - (select count(*) from g where g.kod = k2.kod) as hala_bos,
  (select string_agg(distinct o.derece::text, ', ') from oduller o where o.yarisma_id = k2.yid
     and (o.tutar is null or o.tutar = 0) and o.id not in (select id from g)) as bos_kalan_dereceler
from (select distinct kod, yid from k) k2
order by k2.kod;
"""
open(os.path.join(KOK, 'sql/odul_tutarlari.sql'), 'w', encoding='utf-8').write(sql)
print(len(satirlar), 'kural,', len(ozet), 'yarışma')
print('\n'.join(ozet))
