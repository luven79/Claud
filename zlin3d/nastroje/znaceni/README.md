# Vodorovné značení
- `carm.py zapis` – čáry a šipky mimo vozovku se oříznou nebo vyřadí. Jednotka v `zlin_znaceni.json` je 1/20 m.

## r65: čáry na rozšířených vozovkách
`znac65.py` + `zsloz65.py` hledají i v plochách `av`; `zpridat.py` přidá jen to, co ještě nakreslené není, a narovná roztřesené čáry (vždy ze zálohy). `zcmp.py out.png x0 z0 x1 z1 px/m` = ortofoto / surové / výsledné čáry pod sebou.

## r73: ověření každé čáry proti ortofotu
- `cary73.py` → `sir73.py`: kontrast a šířka každé čáry na snímku. Skutečná čára je na snímku široká kolem 0,4 m, vyjetá kolej nebo trolej přes 0,5 m.
- `car73u.py zapis`: falešné čáry ven, čáry vedené po tětivě zatáčky přichytit (kontrolní listy `carl.py`).
- `bat73.py`: třída T. Bati u náměstí ručně (přechod, příčné čáry, šipky, BUS). `stop73.py` → `stl.py` → `stopz.py`: příčné čáry u přechodů po kontrole listu. Zápisy jsou jednorázové.
- `znv.py out.jpg x0,z0,w,h,16,1`: ortofoto s překreslenými čarami z modelu.

## r75 – třída Tomáše Bati (x 225 až 1790)
- `tb1.py` narovná ortofoto podél osy (s = metry po ose, o = metry napříč, + = jih), `tb2.py` kontrastní mapa čar, `tb3.py` průběhy čar, `tb4.py` rozteč a začátek čárek, `tb5.py` zapíše čáry, šipky, přechody, zálivy a osu (vychází ze zálohy z r74 – jednorázové), `tb6.py` zesvětlený narovnaný pruh, `tb7.py` zelené pásy -> `povrch/zelen75.json`.
- Šířka v `zlin_znaceni.json` (`l` i `r`) je 100 × celá šířka čáry v metrech (kreslí se na obě strany osy po polovině).

## r79 – přechody, šrafy, BUS a hřiště
- Celý postup spouští `znz.sh` (vždy od původního souboru `zn_pred_sraf.json`): šrafy `srafz.py`, `srafe.py`, zastávkové cikcaky `cikz.py`, čáry hřišť `hrzap.py`.
- Přechody hledá malá síť (`zebnet.py`, `zebf.py`), přesně zaměří `zebm.py`/`zebp.py`; kontrola `znk.py` a `lupa.py`.
- Hřiště: `hri79.js` → `hrik.py` (listy) → `hrcar.py` (skutečné čáry a kruhy) → `hrzap.py`; klíč `h` v `zlin_znaceni.json` (`null` = hřiště na snímku není).
- `kru79.py` = kruhový objezd u Cecilky; `avn.py` = obrysy vozovky (`av`) a masky trávy přes ortofoto.
