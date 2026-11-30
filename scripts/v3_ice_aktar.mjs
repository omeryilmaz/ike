// v3.yarismaylayap.com veritabanına arşiv verisini aktarır.
// Kullanım (v3 proje klasöründe, .env içinde DIRECT_URL veya DATABASE_URL olmalı):
//   node v3_ice_aktar.mjs                 -> yalnız okur, rapor yazar (varsayılan)
//   node v3_ice_aktar.mjs --kod 2020015   -> tek yarışma için rapor
//   node v3_ice_aktar.mjs --yaz --kod 2020015  -> tek yarışmayı yazar (önce böyle dene)
//   node v3_ice_aktar.mjs --yaz           -> hepsini yazar
// Kurallar: sitede dolu olan alanların üzerine yazmaz; jüri/ödül yalnız sitede hiç yoksa eklenir;
// aynı ad-soyadlı kişi varsa yeni kişi açmaz; belgeler (yarisma_id,url) tekilse eklenir.
import fs from 'node:fs';
import pg from 'pg';

const VERI_URL = 'https://raw.githubusercontent.com/omeryilmaz/ike/claude/lucid-pasteur-kig4ei/data/yarismalar.json';
const arg = process.argv.slice(2);
const YAZ = arg.includes('--yaz');
const KOD = arg.includes('--kod') ? arg[arg.indexOf('--kod') + 1] : null;

// ---- .env oku ----
function envOku() {
  const e = {};
  for (const f of ['.env', '.env.local', '.dev.vars']) {
    if (!fs.existsSync(f)) continue;
    for (const l of fs.readFileSync(f, 'utf8').split(/\r?\n/)) {
      const m = l.match(/^\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*)\s*$/);
      if (m && !(m[1] in e)) e[m[1]] = m[2].replace(/^["']|["']$/g, '');
    }
  }
  return e;
}
const env = { ...envOku(), ...process.env };
// Öncelik: PGHOST/PGUSER/PGPASSWORD parçaları (şifrede özel karakter olsa da sorunsuz), sonra DIRECT_URL/DATABASE_URL.
const PARCA = env.PGHOST && env.PGPASSWORD;
const BAGLANTI = PARCA ? null : (env.DIRECT_URL || env.DATABASE_URL);
if (!PARCA && !BAGLANTI) { console.error('HATA: PGHOST+PGPASSWORD ya da DATABASE_URL tanımlı değil.'); process.exit(1); }
if (PARCA) console.log(`Bağlanılıyor: ${env.PGUSER || 'postgres'}@${env.PGHOST}:${env.PGPORT || 5432}/${env.PGDATABASE || 'postgres'}`);
else { try { const u = new URL(BAGLANTI); console.log(`Bağlanılıyor: ${decodeURIComponent(u.username)}@${u.hostname}:${u.port}${u.pathname}`); }
       catch { console.error('HATA: DATABASE_URL okunamadı. Şifrede özel karakter varsa PGHOST/PGUSER/PGPASSWORD ile dene.'); process.exit(1); } }

// ---- yardımcılar ----
const TR = { ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' };
const slugla = s => s.toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g, c => TR[c]).normalize('NFKD').replace(/[̀-ͯ]/g, '')
  .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80);
const tarih = v => (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}/.test(v)) ? v.slice(0, 10) : null;
const UNVAN = /^((Prof\.|Doç\.|Dr\.|Yrd\.|Doç\.|Öğr\.|Gör\.|Av\.|Arş\.)\s*)+/;
function kisiAyir(metin) {               // "Prof. Dr. Ad Soyad (Mimar, Jüri Başkanı)"
  const m = metin.match(/^(.*?)\s*(?:\((.*)\))?\s*$/);
  let ad = (m[1] || metin).trim();
  const ic = (m[2] || '').trim();
  const un = ad.match(UNVAN); let unvan = null;
  if (un) { unvan = un[0].trim(); ad = ad.slice(un[0].length).trim(); }
  const parcalar = ic.split(',').map(s => s.trim()).filter(Boolean);
  const baskan = parcalar.some(p => /jüri başkanı/i.test(p));
  const meslek = parcalar.filter(p => !/jüri başkanı|ekip (başı|temsilcisi|yöneticisi)/i.test(p)).join(', ') || null;
  return { ad, unvan, meslek, baskan };
}
const BELGE_TUR = { '1_sartname': 'sartname', '2_soru_yanit': 'soru_yanit', '3_rapor': 'rapor', '4_tutanak': 'tutanak' };
function derece(d) {                     // -> [enum, sira] ya da null
  const s = d.split('—').pop().trim();
  let m;
  if (/^1\. Ödül$/i.test(s)) return ['birinci_odul', null];
  if (/^2\. Ödül$/i.test(s)) return ['ikinci_odul', null];
  if (/^3\. Ödül$/i.test(s)) return ['ucuncu_odul', null];
  if (/^Eşdeğer Ödül$/i.test(s)) return ['esdeger_odul', null];
  if (/^Eşdeğer Mansiyon$/i.test(s)) return ['esdeger_mansiyon', null];
  if ((m = s.match(/^(\d+)\.\s*Mansiyon$/i))) return ['mansiyon', +m[1]];
  if (/^Mansiyon$/i.test(s)) return ['mansiyon', null];
  if (/^Satın ?Alma$/i.test(s)) return ['satinalma', null];
  return null;                           // 4./5. Ödül, Teşvik Ödülü: şemada karşılığı yok
}
function idareTuru(ad) {
  if (/belediye/i.test(ad)) return 'belediye';
  if (/bakanlı/i.test(ad)) return 'bakanlik';
  if (/üniversite/i.test(ad)) return 'universite';
  if (/odası|tmmob/i.test(ad)) return 'meslek_odasi';
  if (/vakf|derne/i.test(ad)) return 'vakif_dernek';
  return 'diger';
}

// ---- ana iş ----
const veri = await (await fetch(VERI_URL)).json();
const liste = veri.filter(r => !KOD || r.kod === KOD);
if (!liste.length) { console.error('Kayıt yok:', KOD); process.exit(1); }

const db = new pg.Client(PARCA
  ? { host: env.PGHOST, port: +(env.PGPORT || 5432), database: env.PGDATABASE || 'postgres', user: env.PGUSER || 'postgres', password: env.PGPASSWORD, ssl: { rejectUnauthorized: false } }
  : { connectionString: BAGLANTI, ssl: BAGLANTI.includes('localhost') ? false : { rejectUnauthorized: false } });
await db.connect();
const q = (s, p) => db.query(s, p).then(r => r.rows);
const rapor = [];
const yaz = (...x) => { const l = x.join(' '); rapor.push(l); console.log(l); };

async function tekilSlug(tablo, taban) {
  let s = taban || 'kayit', i = 1;
  while ((await q(`select 1 from ${tablo} where slug=$1`, [s])).length) s = `${taban}-${++i}`;
  return s;
}
async function kisiBul(metin) {
  const k = kisiAyir(metin);
  if (!k.ad) return null;
  const v = await q('select id from kisiler where lower(ad_soyad)=lower($1) limit 1', [k.ad]);
  if (v.length) return { id: v[0].id, ...k, yeni: false };
  if (!YAZ) return { id: null, ...k, yeni: true };
  const slug = await tekilSlug('kisiler', slugla(k.ad));
  const r = await q('insert into kisiler(ad_soyad,slug,unvan,meslek,updated_at) values($1,$2,$3,$4,now()) returning id', [k.ad, slug, k.unvan, k.meslek]);
  return { id: r[0].id, ...k, yeni: true };
}

let sayac = { yeni: 0, var: 0, juri: 0, odul: 0, belge: 0, kisi: 0, atlanan_derece: 0 };
for (const r of liste) {
  const yil = +r.kod.slice(0, 4);
  let y = (await q('select * from yarismalar where arsiv_no=$1', [r.kod]))[0];
  if (!y) y = (await q('select * from yarismalar where lower(ad)=lower($1) and (yil=$2 or yil is null) limit 1', [r.ad, yil]))[0];
  const juriVar = y ? +(await q('select count(*) n from juri_gorevleri where yarisma_id=$1', [y.id]))[0].n : 0;
  const odulVar = y ? +(await q('select count(*) n from oduller where yarisma_id=$1', [y.id]))[0].n : 0;
  const juriBizde = Object.values(r.juri || {}).flat().length;
  const kaz = r.kazananlar || [];
  yaz(`\n${r.kod} ${y ? `VAR (id ${y.id}${y.arsiv_no ? '' : ', arsiv_no boş'})` : 'YENİ'} — ${r.ad}`);
  yaz(`   jüri: sitede ${juriVar}, arşivde ${juriBizde}${juriVar ? ' -> dokunulmaz' : juriBizde ? ' -> eklenecek' : ''}`);
  yaz(`   ödül: sitede ${odulVar}, arşivde ${kaz.length}${odulVar ? ' -> dokunulmaz' : kaz.length ? ' -> eklenecek' : ''}`);
  yaz(`   belge: arşivde ${(r.belgeler || []).length} (aynı url varsa atlanır)`);
  if (y) {
    const fark = [];
    if (y.ad !== r.ad) fark.push(`ad: sitede "${y.ad}"`);
    if (y.yil && y.yil !== yil) fark.push(`yıl: sitede ${y.yil}`);
    if (fark.length) yaz('   FARK (sitedeki korunur): ' + fark.join('; '));
  }
  if (!YAZ) { y ? sayac.var++ : sayac.yeni++; continue; }

  await db.query('begin');
  try {
    // idare
    let idareId = null;
    if (r.idare) {
      const v = await q('select id from idareler where lower(ad)=lower($1) limit 1', [r.idare]);
      idareId = v.length ? v[0].id : (await q('insert into idareler(ad,slug,tur,updated_at) values($1,$2,$3::idare_turu,now()) returning id',
        [r.idare, await tekilSlug('idareler', slugla(r.idare)), idareTuru(r.idare)]))[0].id;
    }
    const ek = { arsiv: { tur: r.tur, yer: r.yer, oduller: r.oduller, takvim: r.takvim, raportor_yardimcisi: r.juri?.raportor_yardimcisi,
      kazananlar_notu: r.kazananlar_notu, notlar: r.notlar, paylasim: r.paylasim, kaynak: 'yarismaylayap/__arsiv' } };
    const teslim = tarih(r.takvim?.teslim) || tarih(r.takvim?.teslim_2);
    const durum = kaz.length ? 'sonuclandi' : (teslim && teslim > new Date().toISOString().slice(0, 10) ? 'ilan' : 'sonuclandi');
    if (!y) {
      y = (await q(`insert into yarismalar(arsiv_no,ad,slug,idare_id,yil,aciklama,durum,ek_bilgi,updated_at)
                    values($1,$2,$3,$4,$5,$6,$7::yarisma_durumu,$8,now()) returning *`,
        [r.kod, r.ad, await tekilSlug('yarismalar', slugla(r.ad)), idareId, yil, r.yer || null, durum, JSON.stringify(ek)]))[0];
      sayac.yeni++;
    } else {
      await q(`update yarismalar set arsiv_no=coalesce(arsiv_no,$2), idare_id=coalesce(idare_id,$3), yil=coalesce(yil,$4),
               aciklama=coalesce(aciklama,$5), ek_bilgi=coalesce(ek_bilgi,'{}'::jsonb)||$6::jsonb, updated_at=now() where id=$1`,
        [y.id, r.kod, idareId, yil, r.yer || null, JSON.stringify(ek)]);
      sayac.var++;
    }
    // takvim (yalnız boş alanlar doldurulur)
    const t = r.takvim || {};
    const T = [tarih(t.ilan) || tarih(t.ilan_resmi_gazete), tarih(t.soru_son) || tarih(t.soru_son_1), tarih(t.cevap_ilan) || tarih(t.cevap_ilan_1),
      teslim, tarih(t.juri) || tarih(t.juri_baslangic) || tarih(t.juri_2), tarih(t.kimlik_tespit) || tarih(t.sonuc),
      tarih(t.kolokyum_odul) || tarih(t.kolokyum)];
    if (T.some(Boolean)) await q(`insert into yarisma_takvimi(yarisma_id,ilan_tarihi,soru_son_tarihi,cevap_tarihi,teslim_tarihi,juri_tarihi,sonuc_tarihi,kolokyum_tarihi)
      values($1,$2,$3,$4,$5,$6,$7,$8) on conflict(yarisma_id) do update set
      ilan_tarihi=coalesce(yarisma_takvimi.ilan_tarihi,excluded.ilan_tarihi), soru_son_tarihi=coalesce(yarisma_takvimi.soru_son_tarihi,excluded.soru_son_tarihi),
      cevap_tarihi=coalesce(yarisma_takvimi.cevap_tarihi,excluded.cevap_tarihi), teslim_tarihi=coalesce(yarisma_takvimi.teslim_tarihi,excluded.teslim_tarihi),
      juri_tarihi=coalesce(yarisma_takvimi.juri_tarihi,excluded.juri_tarihi), sonuc_tarihi=coalesce(yarisma_takvimi.sonuc_tarihi,excluded.sonuc_tarihi),
      kolokyum_tarihi=coalesce(yarisma_takvimi.kolokyum_tarihi,excluded.kolokyum_tarihi)`, [y.id, ...T]);
    // jüri
    if (!juriVar) {
      const G = { danisman: 'danisman_juri', asli: 'asli_juri', yedek: 'yedek_juri', raportor: 'raportor' };
      for (const [grup, gorev] of Object.entries(G)) for (const m of (r.juri?.[grup] || [])) {
        const k = await kisiBul(m); if (!k) continue; if (k.yeni) sayac.kisi++;
        const gorevler = k.baskan && grup === 'asli' ? [gorev, 'juri_baskani'] : [gorev];
        for (const g of gorevler) { await q('insert into juri_gorevleri(yarisma_id,kisi_id,gorev) values($1,$2,$3::juri_gorevi) on conflict do nothing', [y.id, k.id, g]); sayac.juri++; }
      }
    }
    // kazananlar
    if (!odulVar) for (const w of kaz) {
      const d = derece(w.derece);
      const etiket = [w.derece.includes('—') ? w.derece.split('—')[0].trim() : null, w.rumuz ? `Rumuz ${w.rumuz}` : null, w.sira_no ? `Sıra ${w.sira_no}` : null].filter(Boolean).join(' · ') || null;
      const ekip = (await q('insert into ekipler(yarisma_id,ekip_adi) values($1,$2) returning id', [y.id, etiket]))[0].id;
      for (const [alan, rol] of [['muellifler', 'proje_muellifi'], ['danismanlar', 'danisman'], ['yardimcilar', 'yardimci']])
        for (const m of (w[alan] || [])) { const k = await kisiBul(m); if (!k) continue; if (k.yeni) sayac.kisi++;
          await q('insert into ekip_uyeleri(ekip_id,kisi_id,rol) values($1,$2,$3::ekip_rolu) on conflict do nothing', [ekip, k.id, rol]); }
      await q('insert into katilimlar(yarisma_id,ekip_id) values($1,$2) on conflict do nothing', [y.id, ekip]);
      if (d) { await q('insert into oduller(yarisma_id,ekip_id,derece,sira) values($1,$2,$3::odul_derecesi,$4)', [y.id, ekip, d[0], d[1]]); sayac.odul++; }
      else { sayac.atlanan_derece++; yaz(`   ATLANDI (şemada karşılığı yok): "${w.derece}" — ekip/katılım eklendi, ödül satırı eklenmedi`); }
    }
    // belgeler
    let sira = 0;
    for (const b of (r.belgeler || [])) {
      const tur = BELGE_TUR[b.kategori] || 'diger';
      const driveId = (b.goruntule.match(/\/d\/([^/]+)/) || [])[1] || null;
      const n = await db.query('insert into yarisma_belgeleri(yarisma_id,tur,baslik,drive_id,url,sira) values($1,$2::belge_turu,$3,$4,$5,$6) on conflict(yarisma_id,url) do nothing',
        [y.id, tur, b.ad, driveId, b.goruntule, sira++]);
      sayac.belge += n.rowCount;
    }
    await db.query('commit');
    yaz('   YAZILDI');
  } catch (e) {
    await db.query('rollback');
    yaz('   HATA, bu yarışma geri alındı: ' + e.message);
  }
}
await db.end();
yaz('\nÖZET', YAZ ? '(yazıldı)' : '(yalnız okuma — yazmak için --yaz)', JSON.stringify(sayac));
fs.writeFileSync('ice_aktar_rapor.txt', rapor.join('\n'), 'utf8');
console.log('Rapor: ice_aktar_rapor.txt');
