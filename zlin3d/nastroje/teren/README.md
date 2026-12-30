# Terén, ulice a hřiště – výpočet a kontrola celého města

Výšky jsou z laseru ČÚZK (DMR 5G). Skripty čekají stažená data v pracovní složce (cesta `S` na začátku souborů).

## Výpočet
1. `rds.js`, `plo.js` – výpis všech cest a hřišť z modelu (`rds2.txt`, `plo.txt`).
2. `pas.py` – hladký podélný profil každé cesty, příčný spád nejvýš 1–2 %. Kde by cesta chtěla násep přes půl metru, platí laser.
3. `vse.sh` (s `PAS=1` i krok 2) spustí:
   - `teren5.py` – které buňky 10 m potřebují jemnější síť 5 m,
   - `plochy.py` – hřiště jako vodorovná plocha, parkoviště jako hladká plocha,
   - `resit.py` – společné vyrovnání všech bodů terénu; původní buňky u zdí se nemění,
   - `teren5z.py` – zápis `zlin_teren5.png`, `zlin_vysky.png`, `zlin_zapad_vysky.png`, `zlin_zdi.*`.

## Kontrola (`mer.sh SOUBOR PŘÍPONA test…`, `DEV="iPhone 13"` = mobilní režim, `DATA=složka` = jiná data)
| test | co měří | vyhodnocení |
|---|---|---|
| `vlna` | zvlnění cest na 16 m | `vlnap.py` |
| `pric` | příčný sklon cest | `pricp.py` |
| `ter` | terén u stěn domů proti laseru | `terp.py` |
| `okna`, `sklo` | okna, dveře a výlohy pod zemí (musí být 0) | `okp.py` |
| `rov` | rovinnost hřišť a parkovišť | `rovp.py` |

Po měření zastavit `stop2.sh`.

`deska.py` porovná hřiště a parkoviště s povrchovým laserem (DMP): najde ta, která leží na střeše garáže, plošině nebo mladším násypu, a zapíše jejich výšku pro `teren5.py`. Plošiny se zdí jsou v `resit.py` (`PLOS`).
Zaparkovaná auta: `../autadup.py` (překryvy), `../autap.js` + `../autap.py` (auta stojící přes hranu zdi nebo srázu).

## r60: auta, dvory, parkoviště a vršky zdí
- `kolot.sh` = celý přepočet terénu (`vse.sh`: `zemni.py` → `pas.py` → `teren5.py` → `plochy.py` → `resit.py`) + měření náklonu všech aut (`auts.js`, `autsp.py`).
- `zemni.py`: výška dvorů a parkovišť z DSM (DMR je pod domy a u nich jen dopočítaný), roviny stání, podložky pod auty.
- `resit.py` → `zed(...,'auto')`: vršek i spodek každé opěrné zdi je hladká linie (medián + vyhlazení podél zdi).
- `zdp.js` + `zdpp.py`: kontrola zvlnění zdí a vodorovnosti hřišť v celém městě.
- `autap2.js` + `autap2.py`: přesun aut ze svahu na nejbližší rovné místo do 3 m (indexy platí jen pro data, ze kterých se měřilo).

## r62
- `ploter.py` dělá z každého parkoviště jednu hladkou plochu, `resit.py` uzly uvnitř položí přímo na ni; body ulice mají přednost jen na vozovce.
- `prk5.py` měří prohnutí parkovišť, `auts.js` + `autsp.py` auta ve svahu, `pricd.py` místa, kde se zhoršil příčný sklon.
- Auta a mobiliář se při startu usadí na nakreslený povrch (`carSettle`, `furSettle`), ne na terén pod ním.

## Cesty přes svislý skok, schody
- `cesopr.py` – cesty z mapy, které vedou pod zem (garáže) nebo skrz zeď: smazat nebo zkrátit po vjezd.
- `rampa.py` – výšky vyhloubených ramp a paty zdi před `teren5.py` (mění `t5/Gz.npy`).
- `pata.js` – místa, kde laser po 2 m rozmazal patu zdi do hrbolu.
- Schodiště kreslí `schody()` v `index.html`: stupně po 16 cm podle terénu, nikdy šikmý pás.

## r64 – krátké hrboly
- `retez.sh` – celý výpočet: `rampa.py` → `predm.py` → `pas.py` → `smir.py` → `teren5.py` → `ploter.py` → `resit.py`.
- `pas.py` – profily cest; body musí být hustší než síť terénu (v jemných buňkách po 1 m), jinak se mezi nimi terén vlní.
- `smir.py` – dotýkající se cesty dostanou stejnou výšku. Posun má mez asi 35 cm: bez ní se v řetězu sousedních cest sčítal až na 1,7 m.
- `rampa.py`, `predm.py` – jámy a schody vzniklé dřívějšími úpravami se vrátí na laser.
- `vlnk.js` + `vlnkp.py` – krátké hrboly na 4 m (bez mostovek); `spor.py` – kde si cíle odporují; `cel.js` – jemné buňky chybějící na telefonu (musí být 0).
- `zaplr.py` – ruční záplaty po 1 m proti laseru a na jejich okraji (roh u podchodu na Čepkově byl o 0,8 m níž než silnice).

## r66 – jedna plocha, rovný příčný řez, okraje ručních záplat
- `konec.sh` – poslední část výpočtu (`teren5.py` → `ploter.py` → `slouc.py` → `resit.py` → sestavení); po změně cest nejdřív `retez.sh`.
- `slouc.py` – všechna překrývající se zadání (cesty, dvory, parkoviště) se sloučí do jedné hladké plochy po 1 m (`F.npy`). Hlídá příčnou rovinu cest (nejvýš 1,2 %)
  a rovinu pod stojícími auty (napříč 3 %, podélně 8 %) – bez toho sloučení zvedlo podíl nakloněných chodníků na dvojnásobek.
- `pas.py` – chodník vedle ulice bere její výšku opravenou o sklon (dřív schod po 2 m); dlouhé úseky, kde se profil vzdálil od laseru, se k němu vrací.
- `zapok.py`, `okr.js`, `okraj.py` – okraj ruční záplaty se napojí na výšku okolí. Kontrola: schod nejvýš 0,25 m (byl až 3,2 m – roztržený chodník u nadjezdu Gahurovy).
  Buňky těsně u záplat se nesmí zjemňovat (`jemne66.py` je vynechá), jinak se okraj znovu rozejde.
- `jemne66.py` – kde nestačí síť po 2 m; `prkl.py` – odkud je příčný sklon (cíl, nebo síť); `mer66.sh` – měření hrbolů.
- Terén u řeky se zjemňuje jen v pásu cest a ne do 32 m od mostů (trhliny).

## r76
`tbter.py` (jedna hladká plocha celé šířky třídy T. Bati a začátku Štefánikovy) → `resit.py` → `zdbar.py` → `zaplt.py` (ruční záplata u náměstí Práce: chodník, pata zdi, schody a trávník u parkovacího domu; spustit po každém přepočtu). `prkr.sh` = příčný řez vykreslenou geometrií, `prdif.py` = příčné sklony proti minulé verzi.

## Výšky všech cest proti laseru (r80)
`uh.js` vypíše výšku terénu v ose každé cesty po 5 m, `uhp.py uh.txt` ji porovná s laserem (`t5/F.npy`, počátek x = −7260, z = −6800) a sečte místa s rozdílem nad 0,6 m. V pořádku: polovina do 2 cm, 99 % do 0,63 m; zbytek jsou hlavně mosty a podchody.
`uhf.py`, `cu.py`: ulice ovlivněné srovnanými podstavami (`FLATS` v `index.html`) – stadion Letná a Kudlovská nádrž nesmějí zvedat okolní ulice.

## r89 – podezřelé uzly terénu
`uz.js` + `uz.py`: okraj jemné buňky, který se od laseru liší o víc než vnitřek (většina jsou skutečné zdi a násypy, projít ručně). Opraveno jen (695, −1335) parkoviště za opěrnou zdí a (−4997, 2410) dvůr nad příjezdem (`ZR89` v `index.html`).
