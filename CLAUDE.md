# Zlín 3D – pracovní pravidla (od uživatele, závazná)

Komunikace vždy česky. Model: `zlin3d/index.html` (Three.js), data `zlin3d/zlin.json`.

## Postup práce s fotkami a videi – VŽDY takto, uživatel to nechce opakovat
1. **Projdi fotku po fotce** (každou zvlášť, celou – budovu i okolí).
2. **Urči přesně místo a směr pohledu** (podle ulic, čísel popisných, terénu, okolních budov, půdorysů v datech).
   Uživatelovy nahrané fotky a videa nemají v souboru GPS (chat ji odstraní) – polohu urči z obsahu, a když si nejsi jistý, nehádej.
3. **Udělej změny v modelu** – nejen budova, ale i okolí: povrchy (dlažba / beton / asfalt / štěrk / tráva),
   chodníky a obrubníky, ploty a podezdívky, vjezdy, dvory, zeleň a živé ploty, sloupy, lampy, kontejnery, potoky, mostky.
4. **Vyrenderuj ze stejného místa a stejného směru jako fotka** a porovnej vedle sebe s fotkou.
5. Co nesedí, oprav a **porovnej znovu**, dokud to nesedí. Kontroluj i pohled shora (návaznost na okolí a celý Zlín).
6. Teprve pak commit, zátěžový test (desktop + iPhone 13) a publikace.

## Kontrola NIKDY zběžně, vždy pořádně
- Ke každé budově si udělej **zvětšený výřez z fotky/videa** (plné rozlišení) a spočítej okna, dveře, jejich velikost a polohu
  na každé viditelné stěně (štít vs. bok), střechu, komín, panely, plot, povrchy – a stejně tak výřez z renderu ze stejného místa.
- Porovnávej **prvek po prvku** (okno po okně, dveře, plocha po ploše), ne jen celkový dojem. Nic nepřidávej, co na fotce není.
- Než řekneš, že je hotovo, projdi výřez ještě jednou a odškrtej každý prvek.
- **Počet podlaží VŽDY spočítej na zvětšeném výřezu fotky** (řady oken nad přízemím + přízemí) a zapiš si ho, než nastavíš výšku.
  Nikdy neodhaduj podle celkového dojmu ani podle sousední budovy (chyba: růžový dům na Dlouhé = přízemí + 3 řady oken, ne 5 podlaží).

## Další pravidla
- Upravuj jen to, co víš jistě podle fotek. Nevymýšlej.
- Kontroluj si práci sám – „nemůžu tě pořád opravovat“. Nespěchej, pracuj kvalitně.
- Uživatel nechce průběžné reporty; pracuj soustavně.
- Pořadí: Racková (všechny ulice podle fotek a videí), pak ulice ve Zlíně.

## Známá fakta (ověřená uživatelem)
- Racková čp. 45 (budova 14264): JZ část půdorysu = hasičská zbrojnice (přízemní, žlutá, 3 hnědá vrata do dlážděného dvora na JZ, věž = čtvercový výstupek na V straně); SV část = obecní úřad (bílá dvoupatrová, plochá střecha).
- Racková čp. 230 (budova 14471): bílý přízemní bungalov, antracitová tašková střecha, pletivo na betonových deskách, nezpevněná cesta.
- Racková čp. 55 (budova 14266, naproti OÚ přes silnici, u kontejnerů): stará zbrojnice – žlutá patrová budova se čtvercovou věží (jehlanová střecha, stožár); ve věži hnědá vrata. 14267 vedle = krémový přízemní dům s tmavou sedlovou střechou.
- Štefánikova: od náměstí Práce po Osvoboditelů jednosměrná na východ, 3 pruhy (před nám. T. G. Masaryka 4); dál na východ obousměrná.
