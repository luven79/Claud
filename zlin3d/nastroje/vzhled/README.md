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
