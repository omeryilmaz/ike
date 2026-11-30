-- YALNIZ OKUR. Sitedeki 2019 ve sonrası yarışmaların listesi (eşleştirme için). Sonucu Export > CSV ile indirip gönder.
select y.id, y.arsiv_no, y.yil, y.ad,
  (select count(*) from juri_gorevleri g where g.yarisma_id=y.id) as juri,
  (select count(*) from oduller o where o.yarisma_id=y.id) as odul,
  (select count(*) from yarisma_belgeleri b where b.yarisma_id=y.id) as belge,
  (select count(*) from yarisma_takvimi t where t.yarisma_id=y.id) as takvim
from yarismalar y
where coalesce(y.yil, left(y.arsiv_no,4)::int) >= 2019
order by y.arsiv_no, y.id;
