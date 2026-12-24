# Zlín 3D

Procházitelný 3D model centra Zlína v prohlížeči (Three.js).

- `index.html` – prohlížeč (chůze WASD + myš, let F, mapa M, přenos na místa)
- `zlin.json` – předpřipravená data (budovy, cesty, voda, zeleň) v metrech od náměstí Míru
- `fetch_overture.py` – stažení dat z Overture Maps (S3, výřez podle bbox) do parquet
- `build_data.py` – převod parquet → `zlin.json` (3. argument: složka s daty širšího okolí pro zeleň, vodu a stromy)
- `zlin_vysky.png` – skutečné výšky z DMR 5G ČÚZK: nahoře síť 751 × 1001 bodů po 10 m (počítač), pod ní 376 × 501 po 20 m (telefon mimo zástavbu), vpravo dole výřezy po 1 m u opěrných zdí nadjezdu Gahurovy (111 × 131 a 71 × 121); R·256+G−32768 = centimetry vůči náměstí Míru, počátek x=-3500, z=-6800
- `zlin_dem.png` – původní hrubý výškopis (už se nepoužívá)
- `build_regional.py` – regionální autobusové linky z autobusového nádraží (GTFS CIS JŘ) pro `build_mhd.py`
- `build_mhd.py` – jízdní řády MHD DSZO a regionálních linek → `zlin_mhd.json`
- `build_vysky.py` – stažení DMR 5G a výpočet `zlin_vysky.png` (sítě, 8 výřezů u opěrných zdí, tabulka střech)
- `build_povrch.py` → `zlin_povrch.png` (skutečný povrch země 2 m/px: zpevněné plochy, trávníky, pole, lesní půda) a `zlin_lesy.png` (výška a tón lesů po 10 m)
- `zlin_zdi.png`, `zlin_zdi.json` (`build_domy.py zdi`) – 70 opěrných zdí (3,2 km) s jemným terénem po 1 m, 167 hřišť a parkovišť srovnaných do roviny podle laseru
- `zlin_mosty.json` (`build_domy.py mosty`) – 51 mostů, 16 lávek a dálnice D49: osy ZABAGED, výšky mostovky po 2 m a šířky z laseru; násypy D49 v terénu dělá `build_vysky.py dalnice`
- `build_domy.py` → `zlin_domy.json` (asi 9900 částí staveb, které v podkladu chyběly, a domy s přístavky: půdorysy RÚIAN/ZABAGED, výšky a střechy z laseru, barvy z ortofota), `zlin_ulice.json` (300 km chybějících ulic, cest a chodníků ze ZABAGED) a konstanta `VYS` v `index.html` (budovy s různě vysokými částmi)
- `build_stromy.py` → `zlin_stromy.png` (105 tisíc skutečných stromů: poloha, výška, koruna) a `strechy_barvy.npy` (barvy střech z ortofota)
- `build_strechy.py` → `strechy.npy` – výška okapu a tvar střechy (rovná / sedlová / valbová) každé budovy z DMP ČÚZK, seznam neexistujících budov
- `build_terrain.py` – výpočet `zlin_dem.png` z AWS Terrain Tiles (terrarium, zoom 14, dlaždice x 8993–8998, y 5609–5612) (původní)

Spuštění lokálně: `python3 -m http.server` v této složce a otevřít http://localhost:8000.

Data: © přispěvatelé OpenStreetMap (ODbL), Overture Maps. Terén: Terrain Tiles (Mapzen/AWS; SRTM, EU-DEM © Copernicus a další), vyhlazený. Výšky budov bez údaje jsou odhadnuté.

## Domy podle fotek z ulice (Fryšták, Štípa)
Zdroj fotek: [Panoramax](https://panoramax.fr), přispěvatelé, CC BY-SA 4.0. Fotky v modelu nejsou, domy jsou podle nich postavené (barvy, okna, dveře, balkony, ploty, chodníky). Nástroje v `nastroje/fotky/`:
- `zarov.py` – zpřesní polohu panoramatu podle laserového obrysu domů, `pruceli.py` + `vyrez.py` – narovnaná průčelí
- `fd.txt` – ruční přepis průčelí, `fdgen.py` → konstanta `FOTOD`; `okoli42.py` → `FOTOU` (chodníky, vjezdy, ploty)
- `odst.py -zapis` – sloučení úzkých katastrálních odřezků se sousedním domem (spuštěno jednou, znovu NEPOUŠTĚT)
- `pudo.py` – ortofoto s půdorysy, `pf.py` – fotka vedle renderu ze stejného místa
