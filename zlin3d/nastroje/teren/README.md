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
