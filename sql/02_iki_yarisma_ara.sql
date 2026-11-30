-- YALNIZ OKUR. 2022002 (Ankara 100. Yıl Anıtı) ve 2022005 (Yeşil Alanlarda Sanat) sitede başka adla var mı?
select id, arsiv_no, yil, ad
from yarismalar
where ad ilike '%100%yıl%' or ad ilike '%100%yil%' or ad ilike '%anıt%' or ad ilike '%yeşil alan%' or ad ilike '%sanat%'
   or arsiv_no in ('2022002','2022005','2022014')
order by yil desc nulls last, ad;
