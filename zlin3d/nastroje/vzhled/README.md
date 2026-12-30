# Vzhled budov: hlídání ručně dělaných staveb a falešných domků (r88)
Důvod: uživatel 30. 12. 2026 „Tady bylo Roko motor a tys to předělal na špatný dům“. Dělení budov podle výšek (`DOMY.c`, `zlin_casti.json`) nastaví `b[7]='house'`
a `classify` se pak k ručnímu stylu (`i===13892` → `roko`) vůbec nedostane.

Po **každé** změně domů spustit:
1. `ztr.js` – co by `classify` vrátil bez `b[7]` proti tomu, co se opravdu kreslí. Ručně dělaný styl nesmí být nahrazen stylem `house`, `plain`…
2. `sty.js` na staré a nové verzi (starou verzi rozbalit z gitu, `DATA=složka`) – zmizelé styly, jména, skryté budovy.
3. `ring.js` → `vyu.py`, `vyu2.py` – styl proti **způsobu využití z RÚIAN** (kódy: 7 rodinný dům, 6 bytový, 18 garáž, 1/12 výroba a sklad, 13 zemědělská, 5/15 občanská vybavenost, 10 obchod, 14 administrativa, 20 víceúčelová).
   Díl bez záznamu, který se dotýká haly, školy nebo baťovské budovy, je její přístavek, ne domek. Výsledek `vyud.json` je v `index.html` jako `VYU` (`vyuDily()`, hledá podle polohy).
4. `hv.sh` + `hn.py` – snímky všech ručně dělaných budov, projít očima.

Roko-Motor (`rokoDily()`, větev `st==='roko'`): půdorys, výšky dílů, střecha, solární pole, povrchy a auta jsou z laseru a ortofota; prosklené průčelí, vchod a nápis jsou typický autosalon, fotka z ulice není.
Auta před salonem stojí kolmo k průčelí (ortofoto; potvrdil uživatel), ne šikmo.

# Dveře ve výšce, řadovky a falešné baťovské domky (r89)
Uživatel 30. 12. 2026: „Toto je divný, dveře ve výšce, nejsou tam terasy?“ (řada u (−272, −594)). Laser: ulice na severu je o 6 m výš než zahrada, balkony v patře;
RÚIAN: dokončeno 1980. Nejsou to tedy baťovské domky – vchod je od ulice, do zahrady vedou francouzská okna a nad nimi je balkon.
- `bat1.py` – všechny domy kreslené jako baťovské + rok dokončení a konstrukce z RÚIAN (kód 1945 = baťovská doba, 1960/1970/1980/1990/2000 = období sčítání, 2011 jen výchozí hodnota);
  `tyd.py` – vysoké „rodinné“ domy, které jsou podle RÚIAN bytové; `rada.py` – řady a strana k ulici; `lst.py` – výřezy ortofota ke kontrole očima.
- Vstupy sestavení (nepočítat znovu z nového `ring.txt`): `rada0.json` (nebaťovské / bytovky), `rada1.json` (řadovky + azimut k ulici), `ploch.json` (výška ploché střechy z laseru), `ring_r88.txt.gz`.
- `pr112.py` – `typDily()`, `radaE()` (fasády řadovek), `schodD()` (skutečné schody od dveří na zem), vrata garáží v úrovni příjezdu.
- `dvere.py` – kontrola: práh nad zemí víc než 0,45 m jen se schody nebo balkonem, vrata nejvýš 0,7 m (před opravou 1 363 vrat, po ní 11 na prudkém svahu).
- Po změně typu domu vždy porovnat střechy s laserem (`strechy/`) – cihlový styl maskoval starou hrubou výšku.
Rozložení oken, barvy a tvar balkonů řadovek jsou odhad (fotky z ulice nejsou), výšky a strany domu jsou z laseru a ortofota.
