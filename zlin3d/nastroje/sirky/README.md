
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

## r68: skutečné šířky a osy ulic na narovnaných pruzích
- **Dlaždice `hi/` jsou 2000 × 2014 px na 250 × 250 m**: řádky a sloupce mají jiné měřítko. Starší výřez (`autg_f.vyr`) bral obě stejně a na jihu dlaždice byl až o 1,75 m vedle; opraveno (`auta/opr67.py` vrátil auta, stání a chodníky z r67).
- `uzke.py` (kde je ulice v modelu užší než asfalt) → `osy68.py` (okraje odečtené na narovnaných pruzích, tabulky `T`, `AV`, `E`) → `osy68.json`. Pořadí zápisu: `osy68.py zapis` → `auta/opr67.py` → `pp68.py` → `chodp68.py zapis` → `chodr68.py` → `ciste68.py` → přepočet terénu.
- `chodp68.py` odsune chodníky u obrubníku za okraj rozšířené vozovky; kontrola `chpn.py` (pruhy podél chodníků na ortofotu).
- Značení po posunu ulic: `znaceni/znac68.py` → `zsloz68.py` → `zpridat68.py` → `zrucne.py` (ručně odečtené šipky a stopčáry); kontrola `zpas.py`.
- `povrch/pasky.py` → `pasky2.py` → `pasky4.py`: proužky trávy do 1,3 m mezi zpevněnými plochami, které na ortofotu nejsou.
- Třída **11 = asfalt** v `zlin_povrch.png` (`povrch/asfm.py` → `asfn.py` → `stinz.py` → `stinb.py` → `asfw.py`).
- Cyklostezka pod mostem Dlouhé = `CYK` v `index.html` (osa ortofoto, výška DMP `teren/cyk.py`); podchody pod Gahurovou = `PRU` (ZABAGED, výška laser; vzhled a výška portálů odhad, fotka není).
