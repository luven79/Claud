# Střechy a výšky budov podle laseru
1. `strev4.js` změří ve vykresleném modelu výšku nade všemi půdorysy (1 m), `strn4.py` z toho udělá `.pkl`.
2. `vys5.py` = posun a tvarová chyba každé budovy proti laseru; `strob.py ids…` = ortofoto | laser | model | rozdíl.
3. `dum5.js` vypíše půdorysy a střechy; `cleny.py` rozdělí budovy s křídly různé výšky, `cleny2.py` volnější řezy pro velké,
   `cleny3.py` ručně zadané (podle `plan2.py`), `strod.py` = náhled návrhu.
4. `casti.py` → `zlin3d/zlin_casti.json` (kromě domů v `casti_ne.json` a domů, nad které sahají koruny stromů).
5. `ykf.py` = svislé měřítko `YK` pro ručně dělané budovy (přízemí zůstává, roztáhne se zbytek).
6. `porov.py před.pkl po.pkl` – žádný dům se nesmí zhoršit.

## Střechy ručně dělaných budov proti ortofotu
- `strl.py a b` – list výřezů ortofota (budovy a..b podle plochy) s obrysem a solárními poli, `rc.js` vypíše jejich barvu střechy.
- `recto.py x z úhel šířka výška out.png` – výřez otočený do osy budovy s mřížkou 10 m, z něj se odečítají světlíky, vzduchotechnika a panely.
- Střechy vysokých budov jsou na ortofotu posunuté (náklon snímku, až 5 m); posun najde `../solary/solh.py` přiložením obrysu ke hranám.
- `../solary/solh.py` jen navrhuje pole; do dat (`solz58.py`) jdou jen budovy ověřené na kontrolních listech.

## Střechy z kostry půdorysu, jehly v obrysech a strojovny (r59)
- `plo59.py` najde domy, kde model a laser nesedí; `skel.py` spočítá kostru půdorysu (hřebeny, nároží, úžlabí, i s dvorem),
  `kos59.py` k ní z laseru dopočte okap, sklon, štíty a seříznutý vrch a vezme ji jen tam, kde se chyba výrazně zmenší.
  `kosz59.py` (`plochy.py`) zapíše plochy do `zlin_doplnky.json` klíč `k`; kreslí je `kosR` v `index.html`.
- `jehl.py`: asi 2600 půdorysů mělo v obrysu nulově tenkou „jehlu“ po odečtení souseda – plochá střecha se pak přelila přes vedlejší dům.
  Čistí se při načtení (`jehly()`), klíč `jx` = domy, kterým čištění nepomohlo.
- `stroj.py`: strojovny na panelácích jen podle laseru (klíč `q`), vymyšlená krabice uprostřed střechy se už nekreslí.
- `vyk60.py`: dorovnání výšek (klíč `v`), `leszam.py`: zámek Lešná po částech (klíč `kp`), `h2` = domky schované v jiné budově.
- Kontrola: `strev4.js` → `strn4.py` → `zhor.py` (co se zlepšilo a zhoršilo, celé město).

## Po změně terénu
Po každém přepočtu terénu spusť `vyk63.py zapis` (domy, jejichž celá střecha se posunula proti laseru o víc než 0,3 m) a pak `zhor61.py`.
Čísla dílů nad 36150 se mezi verzemi posouvají – ty porovnávej podle polohy, ne podle čísla.

## r62
- `vyk66.py` (bez `zapis` jen vypíše): opakované `zapis` u domů s nejmenší výškou 1,9 m jen zvětšuje číslo bez účinku – takové domy přeskočit. Většinou v laseru vůbec nestojí → `nes.py` je ukáže na ortofotu.

## r71 – střecha sleduje skutečný půdorys
Uživatel našel dům, jehož střecha trčela daleko za zdi: šikmé střechy se kreslily nad **opsaným obdélníkem**, ne nad skutečným obrysem.
- `presah.js` → `presap.py`: střecha mimo půdorys, kterou laser nepotvrzuje, a mezera mezi zdí a střechou (celé město).
- `kryt.js` → `krytp.py`: budovy bez víka nebo jen zčásti zakryté (`box` u ručně dělaných domů kreslí jen čtyři stěny, víko ne).
- `por71.py před po`: každá změněná budova proti laseru před a po; `prof.py x z ux uz L W krok` = tabulka laserových výšek podél osy domu.
- Obecné domy s více výškami: `delk.py` → `delz.py` → `cast2z.py` (druhé kolo v `zlin_casti.json` za značkou `0`, zamítnuté v `cast2v.json`) → kontrola `cast2t.py`.
- Ručně dělané domy: `delr.py` → `orez.py` → `orezp.py` (`OREZ` = nižší dvorní křídla se seříznou, `NADS` = vyšší nástavby) → kontrola `orezt.py`.
- `vysk71.py` = posun výšky střechy ručně dělaných budov.
- Chatky pod stromy vypadají v porovnání jako chyba, laser tam vidí koruny – ověř ve `strob.py`.

## r79 – chybějící části budov
Tabulka `VYS` v `index.html` (dělení budov podle výšek z 24. 12.) u 7 budov obsahovala jen část dílů a zbytek domu nebyl vidět (vozovna, 15. budova, hala 339, domov u Broučkovy …). Kontroly střech to nenašly, protože porovnávají jen to, co je nakreslené.
- `ringy2.js` (výpis nakreslených obrysů) → `chyu.py` → `chyu.json`: co je v registru a má v laseru výšku, ale v modelu chybí; `chyo.py` = list výřezů. **Spustit po každé změně domů.** Zbylé položky v seznamu jsou ručně dělané stavby, stromy, kurty a pruh země u domu 1389.
- `chyd.py` rozřízne chybějící kus podle laseru na díly s rovnou střechou (`DOPD`, funkce `doplnDily` – přidává až na konec, čísla ostatních budov se nehýbou).
