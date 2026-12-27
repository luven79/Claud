# Kontrolní nástroje (výšky, hřbitovy, neexistující domy)
Pracovní složka musí obsahovat stažená data z `../build_domy.py stahni` (`dsm/`, `ort/`, `dmr2.npy`, `cuzkv/`); `PRACOVNI_SLOZKA` nahraď její cestou.
- `duch.py` → `duch2.py` → `duch3.py`: budovy, které v laseru nemají střechu; porovnání s RÚIAN, výsledek po kontrole na ortofotu.
- `srv3.js` + `q_ev.json` → `vyska.py`: výška každé budovy v modelu proti laseru.
- `hladiny.py`: rozřezání budov s více výškami (výsledek je klíč `v` v `zlin_domy.json`).
- `srv3.js` + `q_ray2.json` → `ray2.py`: skutečně vykreslená střecha ručně dělaných domů proti laseru.
- `hroby.py`: hroby na hřbitovech z ortofota. `gen40.py`, `gen40e.py`: zápis výsledků do `index.html`.

# Západ (Prštné, Louky, Malenovice), ploty, potoky a chybějící stavby
- `zapad/`: příprava západní části (`zaklad` → `zap` → `sloz` → `zapz` → `mz1`, `mz2` mosty → `zz` zdi → `balik` zapíše `zlin_zapad*`).
- `hiort.py`: podrobné ortofoto (0,125 m) po dlaždicích 250 m; `regp.py`: stažení vrstev RÚIAN a ZABAGED.
- `zahrady.py` → `zahr.py`: ploty, živé ploty, keře a bazény na hranicích pozemků, které potvrzuje ortofoto nebo laser → `zlin_zahrady.json`.
- `garaze.py`: garáže a strana s vraty; `toky.py`: otevřené a zatrubněné potoky; `mostky.py`: můstky k domům.
- `chybi.py`: stavby viditelné v laseru, které v modelu chybí; `doplnky.py`: jejich doplnění z RÚIAN a ZABAGED → `zlin_doplnky.json` (střechy dopočítá `build_domy.py`; klíč `j` = jména budov, `s` = jednosměrky z OSM).

## strechy/ – střechy celého města proti laseru
- `strev.js` (vyhodnotit v běžícím modelu) → `strev.py`: výška skutečně vykreslené střechy každého domu proti DMP; `st5.py`: jen domy, které v laseru opravdu stojí.
- **Tvary střech z laseru** (`zlin_strechy.json`): `dotaz4.js` (výpis domů z modelu) → `sloz.py` (rozklad půdorysu na obdélníky s hřebenem, valbou nebo pultem), `bezd.py` (domy bez údaje o střeše) → `slozw.py` (zápis). Domy v `sloz_ne.json` mají jednodušší střechu blíž laseru.
- **Kontrola po metru**: `strev3.js` (v běžícím modelu) → `strpo3.py` (stará × nová verze proti laseru, výpis zhoršených), `posun.py` → `vysk.py` (domy s čistě posunutou výškou → oprava). `strev.js` měří jen těžiště trojúhelníků, na šikmé střechy používej `strev3.js`.
- Klíč domu v `zlin_strechy.json` = první roh, součet souřadnic druhého rohu a počet bodů; samotný první roh nestačí (poloviny dvojdomků ho sdílejí).
- `nastavby.py`: skutečné strojovny a nástavby na plochých střechách z laseru 1 m → `NST` v `index.html` (žádné vymyšlené nástavby).
- `brk.py`: baťovské domky, které mají podle laseru i ortofota valbovou nebo sedlovou střechu.
- `strechy.py`: barva střechy v modelu proti ortofotu (zelený plech se dřív pletl se stromy).
- `zbd.py`: komíny, stožáry, jezy, kříže, nádrže ze ZABAGED → `veze.js`; `sport.js`, `malba*.py`: hřiště a barevné plochy obkreslené z ortofota.

## Doplněno (stromy, hromady, ostrůvky)
- `treesel2.py` – výběr stromů do `zlin_stromy.png`; spouští se po `build_stromy.py` (vynechá vnitřky lesů, doplní zeleň bez stromů).
- `ostr.py` – falešné ostrůvky trávy a hlíny v asfaltu (auta, autobusy na ortofotu) v `zlin_povrch.png` → asfalt.
- `hromady.py` – skládky zeminy a štěrku z laseru (síť 3 m) → `zlin_doplnky.json`, klíč `h`.
- `nreg.py`, `dreg.py`, `duch4.py`, `shed.py`, `kru.py`, `strcov.py` – stavby mimo RÚIAN, falešné „domy“ (hromady, autobusy, stromy) a kůlny vyšší, než měří laser.
- `les.py`, `hrpis.py`, `vyr.py` – okraje lesů, hřiště, výřez ortofota ve stejném záběru jako pohled shora.
- Pozor: čísla hřišť `D.g[i]` se nesmějí posunout (rozdělené kurty se přidávají na konec seznamu), jinak dostanou barvu souseda.

## Stojící auta
- `auta.py w n` – hledá stojící auta v ortofotu (natočená šablona 4,4 × 1,8 m); světlá a barevná jen z ortofota, tmavá musí potvrdit laser (laser a ortofoto jsou z jiných dnů). Výsledek po dlaždicích 250 m.
- `autas.py -zapis` – vybere věrohodná (parkoviště, okraj ulice, řady; ne v pruhu, v domě ani stín zdi) → `zlin_auta.json`: `a` auta (x, z v dm, úhel, barva), `l` čáry stání, `t` zastíněné buňky 25 m (tam zůstává náhodné obsazení), `x` známé dlaždice.
- `auta_kontrola.py soubor.png x z půlšířka` – nákres vybraných aut přes ortofoto.

## solary/ – solární panely na střechách podle ortofota
- `solb.py w n` – hledá na střechách pravidelnou mřížku rámů panelů (hlavní část), `solbz.py` totéž pro západ, `solbg.py` citlivější průchod střech, kde už panely jsou.
- `solf.py` / `solfz.py` / `solfg.py` – příznaky, `solt.py` – třídění naučené z ručně označených výřezů (`lab.json`), `solv.py od do soubor.png` – kontrolní arch výřezů.
- `solz.py` – srovná náklon střechy na snímku, ořízne na půdorys a zapíše klíč `p` do `zlin_doplnky.json`.
- `solc.py -zapis` – opraví barvu střech, kterou ztmavily panely (spustit jen jednou).
- `auta.py` a `autas.py` berou i západ (x < −3500) z `zlin_zapad_povrch.png`.
- Druhé kolo (řady s mezerami, světlá pole): `solr.py w 3` najde kandidáty, `solrt.py` je oboduje, `solra.py od do list.png` ukáže domy,
  `solro.py` uloží ruční štítky (`rlab.json`: 1 = panely, 0 = nic, 2 = panely jinde než vyznačeno), `solrl.py` přeučí třídič a kolo se opakuje.
- `solrv.py` vybere plochy, `solg.py` dohledá další řady podle barvy, `zak.py`/`zak2.py` vyřadí chybné, `solzz.py -zapis` zapíše, `solrw.py` nakreslí výsledek do ortofota.
- `solm.py`: ručně odečtené střechy a oprava barev střech odečtených ve stínu (tmavě modré). Zápisy nespouštět znovu.
- Náklon střech na ortofotu není všude stejný (Štefánikova: 1,5 m na východ a 3 m na jih při výšce 16 m) – polohu srovnat podle hran střechy a laseru.

## okoli/ – krajina za okrajem modelu (48 × 48 km)
- `okol.py` (terén DMR 5G a ortofoto), `okolp.py` (povrch DMP) – stažení dílků; `okolb.py` – `zlin_okoli.png` (výška v dm: R*256+G-32768, B = koruny lesa) a `zlin_okoli1.jpg`, `zlin_okoli2.jpg`.
- `okold.py`, `okolo.py` – domy RÚIAN, laser a barvy v pásu 1,8 km za okrajem; `okoldz.py` – `zlin_okoli_domy.json`.
- Uživatel (24. 12. 2026): okolí zatím stačí takto, dál nerozšiřovat.

## znaceni/ – vodorovné značení silnic podle ortofota
- `hich.py` – stažení chybějících dlaždic ortofota 0,125 m; `znacv.sh` – pustí `znac.py` na všechny dlaždice ve 3 procesech (asi 5 min).
- `znac.py a_b` – najde bílou barvu na vozovce (proužky, čáry, obrysy šipek); `DBG=1` uloží náhled.
- `zsloz.py [x,z,r …]` – složí z toho přechody, čáry (plné i přerušované), stopčáry a šipky → `znaceni.json`; pro zadaná místa uloží náhledy přes ortofoto. Potřebuje `cesty.json` z `dumpr.js`.
- `zpak.py` – zabalí do `zlin_znaceni.json`. V pokrytých dlaždicích model nekreslí odhadnuté bílé čáry; přechody a značky IP6 jsou jen tam, kde ve skutečnosti jsou.
- `zv.py soubor.png půlšířka px/m sloupce x z …` – zvětšené výřezy ortofota s měřítkem po 5 m.

## Objezdy a porovnání shora
- `objz.py` – rozměry, ostrůvky, šrafy a zeleň kruhových objezdů odečtené z ortofota → `OBJEZDY` v `index.html`; `obj.py` – výřezy.
- `dvoj.sh soubor.html "x z výška …"` – vlevo ortofoto, vpravo model ve stejném záběru; `ulice.py` – výřezy podél ulice.
- `strechy/strn.py`, `archn.py`, `strnz.py` – chybějící barvy střech (vzorek z ortofota → kontrolní listy → zápis, spouští se jednou).
- `strechy/strb.py`, `strs.py`, `strz.py`, `slun.py` – barvy střech z ortofota (osvětlené a stinné plochy) → klíče `r` a `n`.

## Šířky ulic, chodníky a barvy střech (r52)
- `sirky/sir.py` → příčné řezy ulic po 2 m z ortofota, `sirv.py` → levý a pravý okraj po 10 m, `sirz.py` → `zlin_sirky.json`
  (`w` = šířka ulice, `c` = po 10 m bity: 1 = vlevo chodník není, 2 = vpravo není). `osa.py` porovná osy ulic se ZABAGED.
- `strechy/stin.py` – barvy střech odečtené ve stínu znovu z osluněné části, `strechy/barv.py` – barvy všech střech proti ortofotu, `stinz.py`/`barvz.py` = kontrolní archy.
  Vstup `mrc.json` = barvy ze spuštěného modelu (pole MRC). Seznam `r` v `zlin_doplnky.json` se musí použít až po `initDem`.

## povrch/ – zahrady a dvory mezi domy
- `stmu.py`: rozlišení trávy a asfaltu ve stínu, naučené na silnicích a trávnících z mapy → `stmu.json`.
- `zar.py mesto|zapad [zapis]`: zeleň a zpevněné plochy z ortofota 0,5 m (i u zdí a ve stínu) → `zlin_povrch.png`, `zlin_zapad_povrch.png`. Vstup je vždy záloha původní mapy (`zm_povrch0.png`, `zz_povrch0.png`), aby se výsledek nehromadil. `zarv.py x z …`: ortofoto × stará × nová mapa × maska.

## r68
- `auta/mriz.py out.jpg "x z r …"` – výřez ortofota se sítí po 1 m: řady aut se odečítají rovnou v souřadnicích (`auta/autruc68.py`).
- `teren/zdbar.py` – barva plochy nad opěrnou zdí podle mapy povrchů (dlažba / asfalt / tráva); spouští se vždy po přepočtu terénu.
- `davkav.sh`, `ocima.sh` – dávkové porovnání shora a pohledy z výšky očí. Dva rendery nesmí běžet zároveň, výstup by byl starý snímek.
- `sirky/pr87.py`–`pr90.py` – úpravy `index.html` pro r68 (asfalt jako povrch, podchody, osy, cyklostezka pod mostem Dlouhé).
