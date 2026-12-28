# Vodorovné značení
- `carm.py zapis` – čáry a šipky mimo vozovku se oříznou nebo vyřadí. Jednotka v `zlin_znaceni.json` je 1/20 m.

## r65: čáry na rozšířených vozovkách
`znac65.py` + `zsloz65.py` hledají i v plochách `av`; `zpridat.py` přidá jen to, co ještě nakreslené není, a narovná roztřesené čáry (vždy ze zálohy). `zcmp.py out.png x0 z0 x1 z1 px/m` = ortofoto / surové / výsledné čáry pod sebou.

## r73: ověření každé čáry proti ortofotu
- `cary73.py` → `sir73.py`: kontrast a šířka každé čáry na snímku. Skutečná čára je na snímku široká kolem 0,4 m, vyjetá kolej nebo trolej přes 0,5 m.
- `car73u.py zapis`: falešné čáry ven, čáry vedené po tětivě zatáčky přichytit (kontrolní listy `carl.py`).
- `bat73.py`: třída T. Bati u náměstí ručně (přechod, příčné čáry, šipky, BUS). `stop73.py` → `stl.py` → `stopz.py`: příčné čáry u přechodů po kontrole listu. Zápisy jsou jednorázové.
- `znv.py out.jpg x0,z0,w,h,16,1`: ortofoto s překreslenými čarami z modelu.
