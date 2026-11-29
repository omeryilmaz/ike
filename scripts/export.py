#!/usr/bin/env python3
"""data/yarismalar.jsonl + drive_klasorleri.csv + dosyalar.csv -> site için çıktı üretir.
Çıktılar: data/yarismalar.json, data/kazananlar.csv, data/juri.csv, OZET.md"""
import json, csv, os
D=os.path.join(os.path.dirname(__file__),'..','data')
recs={}
for line in open(os.path.join(D,'yarismalar.jsonl'),encoding='utf-8'):
    if line.strip():
        r=json.loads(line); recs[r['kod']]=r   # aynı kod tekrar yazılırsa sonuncusu geçerli
klas={row['kod']:row for row in csv.DictReader(open(os.path.join(D,'drive_klasorleri.csv'),encoding='utf-8'))}
dos={}
for row in csv.DictReader(open(os.path.join(D,'dosyalar.csv'),encoding='utf-8')):
    dos.setdefault(row['kod'],[]).append(row)
F='https://drive.google.com/drive/folders/'; FL='https://drive.google.com/file/d/'
out=[]
for kod in sorted(recs,reverse=True):
    r=dict(recs[kod]); k=klas.get(kod)
    if k:
        r['paylasim']={'klasor':F+k['paylasim_klasor_id'],'sartname':F+k['sartname'],'soru_yanit':F+k['soru_yanit'],'rapor':F+k['rapor'],'tutanak':F+k['tutanak']}
    r['belgeler']=[{'kategori':d['kategori'],'ad':d['dosya_adi'],'goruntule':FL+d['kopya_id']+'/view','gomme':FL+d['kopya_id']+'/preview'} for d in dos.get(kod,[])]
    out.append(r)
json.dump(out,open(os.path.join(D,'yarismalar.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
with open(os.path.join(D,'kazananlar.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['kod','yarisma','derece','sira_no','rumuz','ekip_temsilcisi_veya_muellifler','danismanlar','yardimcilar'])
    for r in out:
        for z in r.get('kazananlar') or []:
            m=z.get('muellifler') or ([z['ekip_temsilcisi']] if z.get('ekip_temsilcisi') else [])
            w.writerow([r['kod'],r['ad'],z.get('derece'),z.get('sira_no',z.get('proje_no','')),z.get('rumuz',''),'; '.join(m),'; '.join(z.get('danismanlar',[])),'; '.join(z.get('yardimcilar',[]))])
with open(os.path.join(D,'juri.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['kod','yarisma','grup','kisi'])
    for r in out:
        for g,ks in (r.get('juri') or {}).items():
            for p in ks: w.writerow([r['kod'],r['ad'],g,p])
L=['# Yarışma Arşivi Özeti','',f'Toplam işlenen yarışma: **{len(out)}** · Sonucu arşivde olan: **{sum(1 for r in out if r.get("kazananlar"))}**','']
yil=None
for r in out:
    y=r['kod'][:4]
    if y!=yil: L+=['',f'## {y}','']; yil=y
    t=r.get('takvim',{}); od=r.get('oduller',{})
    L.append(f"### {r['kod']} — {r['ad']}")
    L.append(f"- **İdare:** {r.get('idare','')}  \n- **Tür:** {r.get('tur','')}")
    L.append('- **Takvim:** '+'; '.join(f'{a}: {b}' for a,b in t.items()))
    L.append('- **Ödüller:** '+'; '.join(f'{a}: {b}' for a,b in od.items()))
    j=r.get('juri',{})
    if j.get('asli'): L.append('- **Asli jüri:** '+', '.join(j['asli']))
    if r.get('kazananlar'):
        L.append('- **Kazananlar:**')
        for z in r['kazananlar']:
            m=z.get('muellifler') or [z.get('ekip_temsilcisi','')]
            L.append(f"  - {z.get('derece')} ({z.get('rumuz','')}): {', '.join(m)}")
    else: L.append(f"- **Kazananlar:** — {r.get('kazananlar_notu','')}")
    if r.get('paylasim'): L.append(f"- **Paylaşım klasörü:** {r['paylasim']['klasor']}")
    if r.get('notlar'): L.append(f"- _Not: {r['notlar']}_")
    L.append('')
open(os.path.join(D,'..','OZET.md'),'w',encoding='utf-8').write('\n'.join(L))
print(len(out),'yarışma dışa aktarıldı')
