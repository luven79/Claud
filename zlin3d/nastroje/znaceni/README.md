# Vodorovné značení
- `carm.py zapis` – čáry a šipky mimo vozovku se oříznou nebo vyřadí. Jednotka v `zlin_znaceni.json` je 1/20 m.

## r65: čáry na rozšířených vozovkách
`znac65.py` + `zsloz65.py` hledají i v plochách `av`; `zpridat.py` přidá jen to, co ještě nakreslené není, a narovná roztřesené čáry (vždy ze zálohy). `zcmp.py out.png x0 z0 x1 z1 px/m` = ortofoto / surové / výsledné čáry pod sebou.
