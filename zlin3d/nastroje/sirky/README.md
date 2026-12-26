
## Chodníky a okraje silnic (r61)
- Chodník u obrubníku se kreslí jen tam, kde ho dokládá ortofoto: `zlin_sirky.json`, klíč `o` (`{ulice:[strana,od,do,…]}`). Výběr: `chov1.py` → `chov2.py` → `chovk.py`/`chovw.py` (náhledy) → `chovz.py` → `chovw2.py`.
- `celek.sh JMENO` změří celé město (`svrch.js`, `svrl.py`, `rez.py`): dva chodníky vedle sebe, úzké proužky, chodník nebo tráva ve vozovce. Spouštět po každé změně cest a chodníků.
- `../povrch/krajnice.py mesto|zapad zapis`: tráva a dlažba do 7 m od silnice z ortofota; koruny stromů se neposuzují.
- `../teren/mosty.js`: kde terén čouhá nad mostovku.

## r62
- `obrys.py` – skutečné obrysy vozovky z ortofota (klíč `v`, `pl`, `cb` v `zlin_sirky.json`).
- `pruhy.py zapis` + `pruha.py` – podélné stání: řady aut u kraje vozovky = pruh asfaltu s obrubníkem až za ním (klíč `pp`), samostatná auta se přisunou do vozovky.
- `strf.py sv/X zapis` – stromy na chodníku, parkovišti nebo do 1,2 m od vozovky se posunou na zeleň nebo vyřadí (klíče `st`, `sz`); stromy v mostech vyřazuje `mostS()` v `index.html`.

## r64
- `osa.py` obrázek ortofota s osami cest z modelu; `chodos.py`, `chodfin.py` – posunuté osy chodníků podle ortofota, `sirs.py` + `sirsv.py` + `sirsz.py` – ulice skutečně širší než v modelu. Výsledek je klíč `ox` v `zlin_sirky.json` (`[cesta, x, z, nová třída, nová šířka, [úseky]]`, prázdné úseky = smazat), čte ho `osyOrto()`.
- `oxrds.py` – tytéž osy do vstupu výpočtu terénu. **Po změně os vždy přepočítat terén.** Odkazuje na výpis cest z vydané verze před opravou.
- `dvch.py` – souvislé úseky dvou chodníků vedle sebe. Kratší než 10 m jsou skoro vždy místa, kde se dvě skutečné pěšiny sbíhají.
- `autt.py` + `auttz.py` – auta stojící v modelu na trávě: zpevněná plocha pod nimi a kolem nich podle ortofota, auta v zeleni ven.
- Deska ruční opěrné zdi (`GPS[].W`) je sama chodník; pěšina z mapy vedle ní = dvojitý chodník.
- Dlaždice `hi/` mají 2000 × 2014 px: před čtením souřadnic je převést na čtverec.

## r65: vozovka až po skutečný okraj asfaltu (klíč `av` v zlin_sirky.json)
`asfo.py` (hledání okraje v ortofotu) → `asff.py` (výběr) → `asfz.py` (zápis) → `avf.py zapis` (vyřazení trávy, stromů, mostů) → `avm65.py` (ruční pruhy, Mostní, křižovatka Lípa) → `avp.py` (výšky, součást `retez.sh`).
`asfz.py` samotné nespouštět, zahodilo by další kroky; indexy v `avf.py` platí jen pro stav hned po `asfz.py`.
`trpas.py zapis` = travnaté pásy podél ulic (vždy ze zálohy, pak znovu `nastroje/pristresky/vpr*.py`). Kontrola: `avo.js`, `avv.js` → `avr.py`; pohled `avk.py`.
`lipa.py` = plocha nad opěrnou zdí u mostu Cecilka (v DMR chybí, je to stavba).
