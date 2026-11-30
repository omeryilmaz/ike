"""data/yarismalar.json -> Supabase SQL Editor'de çalıştırılacak SQL dosyaları (sql/ klasörüne).

  sql/00_kontrol.sql      : yalnız okur; her arşiv kaydının sitede olup olmadığını ve sayıları listeler
  sql/aktar_<yil>.sql     : o yılın yarışmalarını yazar (kurallar: dolu alanın üzerine yazmaz,
                            jüri/ödül yalnız sitede hiç yoksa eklenir, aynı ad-soyadlı kişi varsa yeniden açılmaz)
Her aktar dosyası tek başına çalışır; sonda yarışma başına bir sonuç satırı gösterir.
"""
import json, re, os, collections

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
veri = json.load(open(os.path.join(KOK, 'data/yarismalar.json'), encoding='utf-8'))
os.makedirs(os.path.join(KOK, 'sql'), exist_ok=True)
import csv
ESLESME = {r['kod']: int(r['site_id']) for r in csv.DictReader(open(os.path.join(KOK, 'data/v3_eslesme.csv'), encoding='utf-8'))}

MESLEK = re.compile(r'mimar|plancı|mühendis|müh\.|heykel|sanat|tasarım|restorat|arkeolog|tarihç|sosyolog|psikolog|biyolog|ekolog|ressam|grafik|yazar|küratör|öğrenci|uzman|danışman|akademisyen|ekonomist|hukukçu|avukat|fotoğraf', re.I)
UNVAN = re.compile(r'^((Prof\.|Doç\.|Dr\.|Yrd\.|Öğr\.|Gör\.|Av\.|Arş\.)\s*)+')
def kisi(metin):
    m = re.match(r'^(.*?)\s*(?:\((.*)\))?\s*$', metin)
    ad = (m.group(1) or metin).strip(); ic = (m.group(2) or '').strip()
    unvan = None
    u = UNVAN.match(ad)
    if u: unvan = u.group(0).strip(); ad = ad[u.end():].strip()
    parca = [p.strip() for p in ic.split(',') if p.strip()]
    baskan = any(re.search(r'jüri başkanı', p, re.I) for p in parca)
    meslek = ', '.join(p for p in parca if MESLEK.search(p) and not re.search(r'başkan|müdür|genel sekreter|koordinatör|ekip', p, re.I)) or None
    return {'ad': ad, 'unvan': unvan, 'meslek': meslek, 'baskan': baskan} if ad else None

def derece(d):
    s = d.split('—')[-1].strip()
    if re.fullmatch(r'1\. Ödül', s, re.I): return 'birinci_odul', None
    if re.fullmatch(r'2\. Ödül', s, re.I): return 'ikinci_odul', None
    if re.fullmatch(r'3\. Ödül', s, re.I): return 'ucuncu_odul', None
    if re.fullmatch(r'Eşdeğer Ödül', s, re.I): return 'esdeger_odul', None
    if re.fullmatch(r'Eşdeğer Mansiyon', s, re.I): return 'esdeger_mansiyon', None
    m = re.fullmatch(r'(\d+)\.\s*Mansiyon', s, re.I)
    if m: return 'mansiyon', int(m.group(1))
    if re.fullmatch(r'Mansiyon', s, re.I): return 'mansiyon', None
    if re.fullmatch(r'Satın ?Alma', s, re.I): return 'satinalma', None
    return None, None

def tarih(v): return v[:10] if isinstance(v, str) and re.match(r'\d{4}-\d{2}-\d{2}', v) else None
def ilk(t, *k):
    for x in k:
        if tarih(t.get(x)): return tarih(t.get(x))
    return None
def idare_turu(a):
    for pat, t in [('belediye', 'belediye'), ('bakanlı', 'bakanlik'), ('üniversite', 'universite'),
                   ('odası|tmmob', 'meslek_odasi'), ('vakf|derne', 'vakif_dernek')]:
        if re.search(pat, a, re.I): return t
    return 'diger'
BT = {'1_sartname': 'sartname', '2_soru_yanit': 'soru_yanit', '3_rapor': 'rapor', '4_tutanak': 'tutanak'}

def hazirla(r):
    t = r.get('takvim') or {}
    juri = []
    for grup, gorev in [('danisman', 'danisman_juri'), ('asli', 'asli_juri'), ('yedek', 'yedek_juri'), ('raportor', 'raportor')]:
        for m in (r.get('juri') or {}).get(grup) or []:
            k = kisi(m)
            if not k: continue
            juri.append({**k, 'gorev': gorev})
            if k['baskan'] and grup == 'asli': juri.append({**k, 'gorev': 'juri_baskani'})
    kaz = []
    for w in r.get('kazananlar') or []:
        d, sira = derece(w['derece'])
        etiket = ' · '.join(x for x in [w['derece'].split('—')[0].strip() if '—' in w['derece'] else None,
                                         f"Rumuz {w['rumuz']}" if w.get('rumuz') else None,
                                         f"Sıra {w['sira_no']}" if w.get('sira_no') else None] if x) or None
        uyeler = []
        for alan, rol in [('muellifler', 'proje_muellifi'), ('danismanlar', 'danisman'), ('yardimcilar', 'yardimci')]:
            for m in w.get(alan) or []:
                k = kisi(m)
                if k: uyeler.append({**k, 'rol': rol})
        kaz.append({'derece_metin': w['derece'], 'derece': d, 'sira': sira, 'etiket': etiket, 'uyeler': uyeler})
    belge = []
    for i, b in enumerate(r.get('belgeler') or []):
        m = re.search(r'/d/([^/]+)', b['goruntule'])
        belge.append({'tur': BT.get(b['kategori'], 'diger'), 'baslik': b['ad'], 'drive_id': m.group(1) if m else None,
                      'url': b['goruntule'], 'sira': i})
    teslim = ilk(t, 'teslim', 'teslim_2')
    return {
        'kod': r['kod'], 'site_id': ESLESME[r['kod']], 'yil': int(r['kod'][:4]), 'ad': r['ad'], 'yer': r.get('yer'),
        'idare': r.get('idare'), 'idare_tur': idare_turu(r.get('idare') or ''),
        'durum': 'sonuclandi' if r.get('kazananlar') else ('ilan' if teslim and teslim > '2026-11-30' else 'sonuclandi'),
        'takvim': {'ilan': ilk(t, 'ilan', 'ilan_resmi_gazete'), 'soru': ilk(t, 'soru_son', 'soru_son_1'),
                   'cevap': ilk(t, 'cevap_ilan', 'cevap_ilan_1'), 'teslim': teslim,
                   'juri': ilk(t, 'juri', 'juri_baslangic', 'juri_2'), 'sonuc': ilk(t, 'kimlik_tespit', 'sonuc'),
                   'kolokyum': ilk(t, 'kolokyum_odul', 'kolokyum')},
        'ek': {'arsiv': {'tur': r.get('tur'), 'yer': r.get('yer'), 'oduller': r.get('oduller'), 'takvim': t,
                         'raportor_yardimcisi': (r.get('juri') or {}).get('raportor_yardimcisi'),
                         'kazananlar_notu': r.get('kazananlar_notu'), 'notlar': r.get('notlar'),
                         'paylasim': r.get('paylasim'), 'kaynak': 'yarismaylayap/__arsiv'}},
        'juri': juri, 'kazananlar': kaz, 'belgeler': belge,
    }

def lit(s): return "'" + s.replace("'", "''") + "'"

FONK = r"""
-- Yardımcı fonksiyonlar (yalnız bu oturumda geçerli, pg_temp)
create or replace function pg_temp.slug(s text) returns text language sql immutable as $$
  select trim(both '-' from left(regexp_replace(lower(translate(s,'ÇĞİIÖŞÜÂÎÛçğıöşüâîû','cgiiosuaiucgiosuaiu')),'[^a-z0-9]+','-','g'),80))
$$;
create or replace function pg_temp.tekil(tablo text, taban text) returns text language plpgsql as $$
declare s text := coalesce(nullif(taban,''),'kayit'); i int := 1; v bool;
begin loop execute format('select exists(select 1 from %I where slug=$1)', tablo) into v using s;
  exit when not v; i := i+1; s := taban||'-'||i; end loop; return s; end $$;
create or replace function pg_temp.kisi(k jsonb) returns int language plpgsql as $$
declare kid int;
begin select id into kid from kisiler where lower(ad_soyad)=lower(k->>'ad') order by id limit 1;
  if kid is null then
    insert into kisiler(ad_soyad,slug,unvan,meslek,updated_at)
    values(k->>'ad', pg_temp.tekil('kisiler', pg_temp.slug(k->>'ad')), k->>'unvan', k->>'meslek', now()) returning id into kid;
  end if; return kid; end $$;
create temp table if not exists aktar_sonuc(kod text, durum text, ayrinti text);
create or replace function pg_temp.aktar(j jsonb) returns void language plpgsql as $$
declare yid int; iid int; ekid int; jv int; ov int; x jsonb; u jsonb; yeni bool := false; n int; nb int := 0; atl text := '';
begin
  select id into yid from yarismalar where id=(j->>'site_id')::int;
  if yid is null then raise exception 'site kaydı % bulunamadı', j->>'site_id'; end if;
  if j->>'idare' is not null and (select idare_id from yarismalar where id=yid) is null then
    select id into iid from idareler where lower(ad)=lower(j->>'idare') limit 1;
    if iid is null then insert into idareler(ad,slug,tur,updated_at)
      values(j->>'idare', pg_temp.tekil('idareler', pg_temp.slug(j->>'idare')), (j->>'idare_tur')::idare_turu, now()) returning id into iid; end if;
  end if;
  if yid is null then
    insert into yarismalar(arsiv_no,ad,slug,idare_id,yil,aciklama,durum,ek_bilgi,updated_at)
    values(j->>'kod', j->>'ad', pg_temp.tekil('yarismalar', pg_temp.slug(j->>'ad')), iid, (j->>'yil')::int, j->>'yer',
           (j->>'durum')::yarisma_durumu, j->'ek', now()) returning id into yid; yeni := true;
  else
    update yarismalar set idare_id=coalesce(idare_id,iid), yil=coalesce(yil,(j->>'yil')::int),
      aciklama=coalesce(aciklama,j->>'yer'), ek_bilgi=coalesce(ek_bilgi,'{}'::jsonb)||(j->'ek'), updated_at=now() where id=yid;
  end if;
  x := j->'takvim';
  insert into yarisma_takvimi(yarisma_id,ilan_tarihi,soru_son_tarihi,cevap_tarihi,teslim_tarihi,juri_tarihi,sonuc_tarihi,kolokyum_tarihi)
  values(yid,(x->>'ilan')::date,(x->>'soru')::date,(x->>'cevap')::date,(x->>'teslim')::date,(x->>'juri')::date,(x->>'sonuc')::date,(x->>'kolokyum')::date)
  on conflict(yarisma_id) do update set
    ilan_tarihi=coalesce(yarisma_takvimi.ilan_tarihi,excluded.ilan_tarihi), soru_son_tarihi=coalesce(yarisma_takvimi.soru_son_tarihi,excluded.soru_son_tarihi),
    cevap_tarihi=coalesce(yarisma_takvimi.cevap_tarihi,excluded.cevap_tarihi), teslim_tarihi=coalesce(yarisma_takvimi.teslim_tarihi,excluded.teslim_tarihi),
    juri_tarihi=coalesce(yarisma_takvimi.juri_tarihi,excluded.juri_tarihi), sonuc_tarihi=coalesce(yarisma_takvimi.sonuc_tarihi,excluded.sonuc_tarihi),
    kolokyum_tarihi=coalesce(yarisma_takvimi.kolokyum_tarihi,excluded.kolokyum_tarihi);
  select count(*) into jv from juri_gorevleri where yarisma_id=yid;
  if jv=0 then for x in select * from jsonb_array_elements(j->'juri') loop
    insert into juri_gorevleri(yarisma_id,kisi_id,gorev) values(yid,pg_temp.kisi(x),(x->>'gorev')::juri_gorevi) on conflict do nothing;
  end loop; end if;
  select count(*) into ov from oduller where yarisma_id=yid;
  if ov=0 then for x in select * from jsonb_array_elements(j->'kazananlar') loop
    insert into ekipler(yarisma_id,ekip_adi) values(yid,x->>'etiket') returning id into ekid;
    for u in select * from jsonb_array_elements(x->'uyeler') loop
      insert into ekip_uyeleri(ekip_id,kisi_id,rol) values(ekid,pg_temp.kisi(u),(u->>'rol')::ekip_rolu) on conflict do nothing;
    end loop;
    insert into katilimlar(yarisma_id,ekip_id) values(yid,ekid) on conflict do nothing;
    if x->>'derece' is not null then
      insert into oduller(yarisma_id,ekip_id,derece,sira) values(yid,ekid,(x->>'derece')::odul_derecesi,(x->>'sira')::int);
    else atl := atl || ' [' || (x->>'derece_metin') || ']'; end if;
  end loop; end if;
  select count(*) into n from yarisma_belgeleri where yarisma_id=yid;
  if n=0 then for x in select * from jsonb_array_elements(j->'belgeler') loop
    insert into yarisma_belgeleri(yarisma_id,tur,baslik,drive_id,url,sira)
    values(yid,(x->>'tur')::belge_turu,x->>'baslik',x->>'drive_id',x->>'url',(x->>'sira')::int) on conflict(yarisma_id,url) do nothing;
    get diagnostics n = row_count; nb := nb+n;
  end loop; else nb := -n; end if;
  insert into aktar_sonuc values(j->>'kod', case when yeni then 'YENİ EKLENDİ' else 'GÜNCELLENDİ' end,
    format('id %s; jüri %s; ödül %s; belge %s%s', yid,
      case when jv>0 then 'sitede vardı, dokunulmadı' else jsonb_array_length(j->'juri')||' eklendi' end,
      case when ov>0 then 'sitede vardı, dokunulmadı' else jsonb_array_length(j->'kazananlar')||' eklendi' end,
      case when nb<0 then 'sitede vardı ('||(-nb)||'), dokunulmadı' else nb||' eklendi' end,
      case when atl<>'' then '; ödül satırı eklenmeyen dereceler:'||atl else '' end));
exception when others then
  insert into aktar_sonuc values(j->>'kod','HATA — geri alındı', sqlerrm);
end $$;
"""

# 00_kontrol.sql
satir = ',\n'.join(f"({lit(r['kod'])},{lit(r['ad'])},{int(r['kod'][:4])},{len(r.get('kazananlar') or [])})" for r in veri)
open(os.path.join(KOK, 'sql/00_kontrol.sql'), 'w', encoding='utf-8').write(f"""-- YALNIZ OKUR. Supabase > SQL Editor'de çalıştır, sonucu gönder.
with a(kod, ad, yil, arsiv_odul) as (values
{satir})
select a.kod, coalesce(y.id::text,'YOK') as sitede_id, y.ad as sitedeki_ad,
  (select count(*) from juri_gorevleri g where g.yarisma_id=y.id) as site_juri,
  (select count(*) from oduller o where o.yarisma_id=y.id) as site_odul, a.arsiv_odul,
  (select count(*) from yarisma_belgeleri b where b.yarisma_id=y.id) as site_belge
from a left join lateral (select * from yarismalar y where y.arsiv_no=a.kod
                          or (lower(y.ad)=lower(a.ad) and (y.yil=a.yil or y.yil is null)) order by (y.arsiv_no=a.kod) desc limit 1) y on true
order by a.kod;
""")

yillar = collections.defaultdict(list)
for r in veri: yillar['2020' if r['kod'][:4] == '2020' else '2021_2026'].append(r)
for f in os.listdir(os.path.join(KOK, 'sql')):
    if f.startswith('aktar_'): os.remove(os.path.join(KOK, 'sql', f))
for yil, rs in sorted(yillar.items()):
    cagri = '\n'.join(f"select pg_temp.aktar({lit(json.dumps(hazirla(r), ensure_ascii=False))}::jsonb);" for r in rs)
    open(os.path.join(KOK, f'sql/aktar_{yil}.sql'), 'w', encoding='utf-8').write(
        f"-- {yil}: {len(rs)} yarışma. Supabase > SQL Editor'de tümünü yapıştırıp Run. Sonda sonuç tablosu çıkar.\n"
        + FONK + "\ntruncate aktar_sonuc;\n" + cagri + "\nselect * from aktar_sonuc order by kod;\n")
for f in sorted(os.listdir(os.path.join(KOK, 'sql'))):
    print(f, os.path.getsize(os.path.join(KOK, 'sql', f)))
