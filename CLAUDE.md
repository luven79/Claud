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

## Výšky – VŽDY podle laserového měření ČÚZK, nikdy odhadem (uživatel to nechce opakovat)
- **DMR 5G** = holý terén, **DMP 1G / dmp** = povrch včetně mostů, budov a stromů
  (`https://ags.cuzk.gov.cz/arcgis2/rest/services/{dmr5g,dmp1g,dmp}/ImageServer/exportImage`, vždy `adjustAspectRatio=false`; postup v `zlin3d/build_vysky.py`).
- **Každý most, nadjezd a podjezd**: výšku a šířku mostovky změř po celé délce z DMP, světlou výšku pod ním z DMR. Průchod musí být výrazně vyšší než člověk (nadjezd Gahurovy je nad řekou ~12,5 m nad hladinou).
- **Skok terénu (víc než asi 1 m výšky na 1 m délky) = opěrná zeď, ne šikmá tráva.** Udělej svislou zeď, nahoře i dole rovnou plochu, zábradlí a schody podle mapy.
- **Parkoviště, ulice, chodníky, auta a zastávky stojí na rovném** ve skutečné výšce; co je nahoře (silnice, zastávka na nadjezdu), nesmí spadnout do svahu.
- **Výšku budov** ověř rozdílem DMP − DMR.
  Ověř **vykreslenou** střechu každého domu, i ručně dělaného (nástroje v `zlin3d/nastroje/`); budovy s více výškami rozděl na části.
  Fotka často ukáže jen spodek nebo část domu – když se počet pater z fotky a laser rozcházejí, platí laser.
- **Budova, která v laseru nemá střechu**, nestojí (zbouraná, podzemní garáž, kurt, bazén) – nekresli ji, pokud na ortofotu není stavba nebo ji RÚIAN nemá jako novou.
- **Ortofoto ČÚZK** (`arcgis1/rest/services/ORTOFOTO/MapServer/export`, vždy v EPSG:3857) = zdroj pro povrchy, počet pruhů, zálivy, chodníky, zeleň a pro to, co už nestojí. Nové stavby a demolice poznáš i z rozdílu `dmp` − `dmp1g`.
- **Půdorysy, druh stavby, podlaží, čísla popisná a jména ulic = RÚIAN; silnice, cesty, zdi, mosty, živé ploty = ZABAGED**
  (`https://ags.cuzk.gov.cz/arcgis/rest/services/{RUIAN,ZABAGED_POLOHOPIS}/MapServer/<vrstva>/query`, postup v `zlin3d/build_domy.py`). Sedí na model na centimetry – nejdřív se dívej sem, neodhaduj.
- **O 0,75 m na západ a 0,35 m na jih je posunutý jen laser (DMR, DMP), ortofoto se čte BEZ posunu** (do r72 byla oprava omylem i u něj a všechno odečtené ze snímku leželo 0,8 m vedle). Než se ze snímku začne číst, ověř polohu proti RÚIAN a osám ulic (`nastroje/posun73/posorto.py`, `posov.py`). Čtvercový výřez ortofota server roztáhne o 0,7 %. Střechy jsou na ortofotu nakloněné asi 2 m na východ a 1 m na jih.
- Terén pod ulicemi se prokládá pro **všechny** ulice (i pojmenované a doplněné ze ZABAGED), aby byly napříč rovné; příčný sklon ulic hlídej (90 % pod 3,5 %).
- Hřiště a parkoviště musí být rovina (síť po 10 m je křiví) a zdi ze ZABAGED se přichytí na skok v laseru – krok `zdi` v `zlin3d/build_domy.py`.
- **Hřiště (kurty, fotbalová, u školek a škol) jsou VŽDY vodorovná** v laserové výšce; svah začíná až za jejich okrajem (uživatel 24. 12. 2026). Parkoviště je hladká plocha beze vln.
- **Ulice, příjezdy a chodníky nesmí být zvlněné ani napříč šikmé** – jeden hladký podélný profil z laseru, křižovatky na sebe navazují. Nic (okna, výlohy, dveře, ploty, auta) nesmí být pod zemí a žádný terén nesmí prorazit vozovkou. Kontroluje se u **každé** budovy a ulice v celém městě, i v mobilním režimu (`zlin3d/nastroje/teren/`), nečeká se, až chybu najde uživatel.
- DMR je starší než dálnice D49 – její násypy a mosty se berou z DMP.
- Po každé větší změně domů spusť `zlin3d/nastroje/strechy/` (vykreslená střecha proti laseru, celé město). Strojovny a nástavby jen podle laseru, ne vymyšlené.
- Fotky z letadla zachytí zaparkovaná auta a autobusy – ostrůvky trávy nebo hlíny uvnitř asfaltu ověř (`nastroje/ostr.py`). Skládky zeminy nejsou domy (`nastroje/hromady.py`).
- Baťovský domek nemusí mít plochou střechu – skoro 400 jich má valbu nebo sedlo (hlavně Lesní čtvrť); rozhoduje laser a ortofoto.
- **Vodorovné značení** (čáry, přechody, šipky, červený povrch) a tvar kruhových objezdů se berou z ortofota (`zlin3d/nastroje/znaceni/`, `objz.py`), neodhadují se.
- **Šířka ulic a chodníky** se berou z ortofota (`zlin3d/zlin_sirky.json`, `nastroje/sirky/`) – většina ulic v zástavbě chodník nemá, nepřidávat ho automaticky. **Barva střechy** se odečítá jen z osluněné části (`nastroje/strechy/barv.py`).
- **Tvar a výška střech** (složené půdorysy, valby, pulty, přístavky) jsou z laseru v `zlin3d/zlin_strechy.json`; po změně domů změř model po metru (`nastroje/strechy/strev3.js` → `strpo3.py`) a žádný dům se nesmí zhoršit. Poloviny dvojdomku můžou být různě vysoké.
- **Budovy s křídly různé výšky** (školy, haly, paneláky s nízkým přístavkem) jsou rozdělené podle laseru v `zlin3d/zlin_casti.json`; ručně dělané budovy mají svislé měřítko `YK` v `index.html`. Postup v `nastroje/strechy/README.md`.
- **Zahrady a dvory**: co je tráva a co dlažba, rozhoduje podrobné ortofoto (0,5 m) i ve stínu (`nastroje/povrch/zar.py`); tráva sahá až k domu, dlážděný dvůr jen tam, kde je vidět.
- Když uživatel najde chybu jednoho typu, projdi stejným způsobem **celé město**, ne jen to jedno místo.

- **Žádné šedé krabice bez oken**: haly, garáže i přístavky mají vrata, okna, sokl a barvu (`HALP`, `halaW` v `index.html`). Po každé změně dat ověř, že ručně dělanou budovu nezakryl kvádr z registru.
- **Terén pod domy a hned u nich je v DMR jen dopočítaný** – dvůr u domu měř z DSM (`nastroje/teren/zem.py`, `zemni.py`). Parkoviště a stání jsou hladké roviny, auta nesmí stát ve svahu.
- **Opěrná zeď jen tam, kde je vidět na ortofotu nebo fotce** a laser má svislý skok; travnatý svah, keře a živý plot zeď není (kontrola `nastroje/teren/zdov.py`).
- Laser a ortofoto ukazují jen shora: fasády dělej podle **fotek z ulice** (uživatelovy, Panoramax, Commons), a kde fotka není, řekni to.
- **Chodníky mají obrubník a povrch z dlaždic**, ne hladký šedý pruh. Obrubníky má každá ulice, i na telefonu. Parkovací pruhy se nevymýšlejí – jen kde jsou na ortofotu.
- **Vršek opěrné zdi je hladká linie**, ne vlny po metrech (kontrola `nastroje/teren/zdp.js`).
- Po přepočtu terénu znovu srovnej výšky domů (`nastroje/strechy/vyk63.py`).
- **Chodník u obrubníku jen tam, kde ho dokazuje ortofoto** (`zlin_sirky.json`, klíč `o`), nikdy automaticky. Nesmí být dva chodníky vedle sebe, tráva na chodníku ani ve vozovce, chodník přesahující do silnice; vozovka navazuje na most bez mezery a most má jen svůj chodník. Po změně cest spusť `nastroje/sirky/celek.sh` (celé město).
- **Stromy nikdy na chodníku, parkovišti, v mostě ani blíž než 1,2 m od vozovky** (výjimka: široká dlážděná plocha, tam mřížka se zeminou) – `nastroje/sirky/strf.py`.
- **Auta stojí všemi koly na nakresleném povrchu** (kola musí být vidět) a lavičky, koše i kontejnery taky. Auto u kraje ulice stojí ve vozovce nebo v pruhu stání, ne napůl na trávě (`nastroje/sirky/pruhy.py`).
- **Parkoviště je jedna hladká plocha**; než řekneš, že je v pořádku, podívej se na ně z výšky očí, nestačí číslo.
- **Bazény, terasy a lávky**: hladina a dlažba vodorovné podle laseru, žádné zdi ani cesty skrz; lávka má skutečnou osu (i oblouk) a šířku.
- **Schody se kreslí jako skutečné stupně**, nikdy jako šikmý chodník (`schody()` v `index.html`); strmý konec pěšiny (nad asi 30 %) jsou schody.
- **Pata opěrné zdi je rovná**: laser po 2 m ji rozmaže do hrbolu, výšku ber 2–5 m před zdí (`nastroje/teren/pata.js`). Cesta z mapy, která vede pod zem nebo skrz zeď, končí u vjezdu.
- **Koleje podle ortofota** (štěrk / zarostlá / zapuštěná v asfaltu / odstraněná, `nastroje/koleje/`); vagony nejsou auta.
- Bez fotky z ulice nevymýšlej detaily fasád a zdí (okna, spáry, vrata) a řekni, že ověřený je jen pohled shora.
- Po změně terénu porovnej s vydanou verzí: vlny do 4 m, příčný sklon, auta a parkoviště (`nastroje/teren/kolo.sh`), trhliny (`trh.js`).
- **Dotýkající se cesty mají stejnou výšku**, ale žádná neodejde od laseru víc než asi 35 cm (`nastroje/teren/smir.py`); ruční záplaty terénu hlídej i na okraji (`zaplr.py`).
- **Osy a šířky cest podle ortofota** jsou v klíči `ox` (`zlin_sirky.json`); po změně přenést do výpočtu terénu (`nastroje/sirky/oxrds.py`) a přepočítat. Nová zóna terénu musí být i ve `FINE` (telefon).
- **Pod autem musí být zpevněná plocha** – stín domu na asfaltu není tráva (`nastroje/sirky/autt.py`).

- **Vozovka sahá až po skutečný okraj asfaltu** (odbočovací pruhy, zálivy; klíč `av`, `nastroje/sirky/asfo.py`); žádná čára nesmí ležet na trávě nebo béžové ploše a v rozšířené vozovce nesmí nic stát (lampy, značky, přístřešky).
- **Střecha bez stěn (čerpací stanice, velký přístřešek, altán) není krabice** – kreslí se na sloupech (`nastroje/pristresky/`).
- **Každou ručně dělanou stavbu (podchod, zeď, konec mostu) si před vydáním prohlédni zblízka z výšky očí**, ne jen shora.
- **Okraj každé ruční záplaty terénu musí navazovat na okolí** (`nastroje/teren/okraj.py`, schod nejvýš 0,25 m) – uživatel našel roztržený chodník u nadjezdu.
- **Vyhlazení hrbolů nesmí zhoršit příčný sklon ani auta**: po každém přepočtu terénu porovnej s vydanou verzí hrboly, příčný sklon, auta, trhliny i terén u domů zároveň.
- **Chodník v trávě nesmí stát na svislém boku** – i na telefonu plynule přechází do trávy; vyšlapaná pěšina se kreslí jako pěšina (`path`), ne jako dlážděný chodník.

- **Auto jen tam, kde je na ortofotu opravdu vidět** (ne stín, keř, kontejner, prázdné stání), přesně v poloze a natočení z ortofota (`nastroje/auta/`). Chodník nesmí vést skrz řadu stojících aut – přeloží se za ni.
- **Pás mezi obrubníkem a chodníkem je v jedné rovině s nimi**, obrubník nesmí mít zezadu holý svislý bok. **Přes koleje nevede obrubník**; přejezd má panely přes celou šířku silnice i chodníků a kolejnice jsou v rovině povrchu.

- **Auta v celém městě hledá síť na ortofotu** (`nastroje/auta/carnet.py` → `auta69.py`); po každém kole zkontrolovat list výřezů. Řada aut u obrubníku = pruh stání a chodník je až za ním (`sirky/pruh69.py`). Auto v prudké ulici kopíruje spád ulice, rovnou plošku dostane jen mimo vozovku.
- **Řada aut mimo nakreslenou plochu znamená chybějící ulici nebo parkoviště** (tak se našla chybějící část Hradské) – ověřit na ortofotu a doplnit.
- **Dlaždice ortofota `hi/` mají 2000 × 2014 px na 250 m** – řádky a sloupce vždy přepočítat zvlášť, jinak vše vyjde až o 1,75 m jižněji.
- **Výchozí šířce ulice (6 m) nevěř**: šířku a osu změř na narovnaném pruhu ortofota (`nastroje/sirky/osy68.py`). Po rozšíření ulice posuň i chodník, stání, značení a stromy, ať obrubník nevede středem chodníku.
- **Mezi obrubníkem a chodníkem nesmí zůstat tenký proužek trávy**, který na ortofotu není (`nastroje/povrch/pasky*.py`).
- **PBR povrchy a barevné ladění** (`pbr`, `ladit` v `index.html`): po každé změně porovnat den, večer i noc na telefonu i počítači; přepínače `?nopbr`, `?nograd`. Reliéf nesmí přebít kreslené cihly a dlaždice.
- Po přepočtu terénu projdi strmá auta (`nastroje/auta/strmaut.py`): posunout na rovinu, nebo vyřadit; skutečný svah nechat.
- **Cesty pod mosty** (cyklostezky, podchody) si prohlédni z výšky očí; mají mít výšku podle laseru DMP a povrch chodníku, ne tmavou jámu.
- **Střecha sleduje skutečný půdorys**, nikdy opsaný obdélník: nesmí trčet za zdi, vznášet se nad nimi ani chybět (`box` víko nekreslí). Po každé změně domů zkontroluj **celé město** (`nastroje/strechy/presah.js`, `kryt.js`, `strev4.js`).
- **Ručně dělané domy mají i dvorní křídla a nástavby podle laseru** (`OREZ`, `NADS` v `index.html`, `nastroje/strechy/orez.py`); stěny musí dosáhnout až k laserovému okapu. Druhé kolo dělení domů je v `zlin_casti.json` za značkou `0`.
- Racková 14509 (bílý dům s červeným soklem u křižovatky) stojí na půdorysu RÚIAN 18037, ne v zahradě vedle.
- **Hranice trávy a zpevněných ploch se bere z ortofota po 0,5 m** (`zlin_trava.png`, `nastroje/povrch/maska72.py`), ne z čtverečků po 2 m; hliněný záhon není beton a malý ostrůvek trávy mezi auty je stín. Po změně aut nebo cest masku přepočítat (`maska72.py`, `hrexp.py zapis`).
- **Osy a šířky všech ulic** se měří na snímku po metru (`nastroje/posun73/`); podezřelé výsledky projít na narovnaných pruzích – do vozovky se nesmí započítat chodník ze stejně šedé dlažby. **Každá čára značení musí být na snímku vidět** (`znaceni/cary73.py`, šířka do 0,5 m); vyjetá kolej, trolej ani obrubník není čára. U přechodu patří příčná čára.
- **Hluboký stín na ortofotu si před rozhodnutím zesvětli** (`nastroje/povrch/svet.py`) – schovávají se v něm celé dvory a stovky aut.
- **Skutečné modely** (chodci, dodávky, kola, listí, kůra) jsou v `zlin_lide.*`, `zlin_vozy.json`, `zlin_listi.webp`, `zlin_kura.webp` (postup v `nastroje/modely/`, licence v `LICENCE_MODELY.md`); jen volné licence, bez log a skutečných osob, vždy se záložní jednoduchou verzí. Chodidla se nesmějí zabořit ani klouzat (délka kroku je v souboru).
- **Reliéf povrchů** (normály) se počítá v `pbr` i pro kreslené spáry, cihly a římsy; vzor musí v dálce plynule zmizet, jinak zrní. **Objemový vzduch** (opar v údolí, paprsky, světlo kolem lamp) kontrolovat ráno, v poledne, večer i v noci – v poledne má být sotva znatelný a nesmí zakrýt město.
- **Auto na ortofotu uprostřed jízdního pruhu jede, neparkuje** – do modelu nepatří (uživatel 28. 12. 2026: auta rozházená po třídě T. Bati). Parkuje jen auto v pruhu stání, na stání, ve dvoře nebo v řadě u obrubníku; tmavý flek vedle světlé dodávky nebo střechy je stín. Naopak řady aut v hlubokém stínu domů se nesmí vynechat (`nastroje/auta/ps*.py`).
- **Dlouhou ulici narovnej do pruhu** (`nastroje/znaceni/tb1.py`) a čáry, šipky, přechody, zálivy i obrubníky zapiš v souřadnicích podél osy – ne po kouskách z dlaždic, jinak jsou trhané a zubaté.
- **Přístřešek ani sloupek zastávky nesmí stát ve vozovce** a u zastávky, která má přístřešek v mapě, se nekreslí druhý (`zeSil` v `index.html`, kontrola `nastroje/pristresky/zastavky75.js`).
- **Parkovací dům ani střecha s parkovištěm nesmí být prázdná krabice**: paluby ve výškách z laseru, auta a čáry stání podle ortofota, trávník nad podzemní garáží je trávník (ne asfalt až k chodníku). Uživatel 28. 12. 2026: šedá budova u třídy T. Bati (1401) = parkovací dům.
- **Jedoucí auta a autobusy stojí koly na nakresleném povrchu** (`nastroje/auta/kola.js`). Široká ulice má po celé šířce jednu hladkou plochu z laseru (`nastroje/teren/tbter.py`).
- Číslování domů se nesmí posunout (část dat je vázaná na čísla dílů) – po změně porovnat podle polohy (`nastroje/strechy/zhorp.py`).
- **Náměstí a předprostory jsou jedna souvislá dlážděná plocha** (klíč `pl` v `zlin_sirky.json`), nikdy překládané pruhy chodníků – jinak vzniknou šedé desky a schody (uživatel 28. 12. 2026: „Toto je nějaké divné“, náměstí Práce).
- **Čísla budov musí být na telefonu i počítači stejná**: vynechaná stavba se nahradí prázdným místem (`b[1]=99`), jinak se ruční opravy uplatní na cizím domě (`nastroje/stromy_vysky/malp.py`).
- **Kůlna nebo chata pod korunou stromu nesmí mít výšku stromu** (klíč `nz`, `nastroje/stromy_vysky/`); laser tam vidí jen korunu.
- Stíny ve dne nesmí být skoro černé; po změně světla porovnat ráno, večer a noc na telefonu i počítači (`nastroje/svetla.sh`).
- Před vyřazením stromu se podívej na ortofoto – řada stromů na dláždění náměstí Práce je skutečná.
- **Barva země je z ortofota** (`zlin_barvy.webp`, `nastroje/povrch/barv*.py`); hřiště mají vlastní materiál `groadh` bez dlaždic. Stání na parkovišti jen tam, kde jsou čáry na snímku vidět.
- **Zahrada ve stínu je tráva nebo záhon, ne dlažba**: rozhoduje i druh pozemku z RÚIAN (`parr.npy`), dlažba musí být na snímku vidět jako světlá a neutrální plocha nebo pruh před skutečnými vraty (`nastroje/povrch/maska78.py`). Změnu masky vždy prohlédnout v místech s největším rozdílem (`lsk.py`, `mda.py`) – světlá hlína (pole, staveniště) nesmí zezelenat.
- **Živé ploty** jsou z hřebene v laseru a ortofota (`nastroje/zive_ploty/`), po výpočtu projít očima.
- **Čísla dílů domů nad 24000 se v běžícím modelu liší od seznamu v souborech** – opravu jednotlivé budovy vázat na polohu, ne na číslo.
- Dům z registru, který nemá střechu v laseru ani na ortofotu, nahradit tím, co tam je (příklad: 2080 u haly Novesta).
- **Po každé změně domů porovnat půdorysy z registru a laser se vším, co je nakreslené** (`nastroje/strechy/chyu.py`) – žádná část budovy nesmí chybět; při dělení podle výšek musí díly pokrýt celý půdorys. Dvůr domu není křídlo (laser 0–1 m).
- **Čáry hřišť, branky, přechody, šrafy a zastávkové cikcaky jen podle ortofota** (`nastroje/znaceni/`), nic se nevymýšlí; značení patří i na mosty. **Keře a stromy v zahradách** jen tam, kde je ukazuje laser i snímek (`nastroje/zelen/`).
- Pás mezi silnicí a tratí je zelený; skleněný altán, pergola a vodní hřiště nejsou domy.
- **Konec lávky nesmí ležet ve vozovce** (uživatel 29. 12. 2026: Tyršovo nábřeží): mostovka končí tam, kde na ortofotu, nájezd se kreslí tak, jak skutečně vede (třeba podél silnice). Kontrola všech lávek `nastroje/lavky/lavk.js`.
- **Tyršovo nábřeží**: jednosměrka směrem k Čepkovu (na západ), u řeky chodník a protisměrný pruh pro kola; mezi OC Čepkov a s ≈ 160 m obousměrná cyklostezka oddělená čárou. U každé ulice podél řeky ověřit, jestli světlý pruh u kraje není chodník.
- **Šířka cyklostezek** je z ortofota (`nastroje/sirky/ces80.py`, většinou 3–5 m, ne 2,2 m). Malá hřiště (pod 14 × 8 m) se nesmí vynechat.
- **Srovnaná plocha (stadion, nádrž, hřiště) nesmí přetéct do ulice ani ji zakrýt betonovou deskou** (uživatel 29. 12. 2026: stadion Letná). Po změně podstav porovnat výšky všech cest s laserem (`nastroje/teren/uh.js`, `uhp.py`).
- **Nemovitosti (Agentura Zvonek)** mají vypínač: když uživatel napíše, ať je schovám nebo vrátím, spustit `zlin3d/nastroje/nemovitosti/prepnout.py vyp|zap` a vydat jen `zlin_nemovitosti.json` (uživatel 29. 12. 2026). Nikdy fotky, texty ani jména makléřů; u nabídky se rozsvítí **celá ulice**, a jen když nabídka budovu jmenuje, rozsvítí se **ten dům** (uživatel 29. 12. 2026: „není jasné, kde to přesně je“, „buď rozsviť dům nebo ulici“). Konkrétní dům nikdy neodhadovat, číslo Zvonek neuvádí. U ceny hlídat jednotku (za měsíc / za m² měsíčně / za m² ročně). Další tři realitky (Euro Reality Zlín, BEN Reality, Machala Reality; uživatel 30. 12. 2026) přidává `nemovitosti/dalsi.py` vždy až po `zvonek.py`; dům se rozsvítí jen podle čísla v inzerátu ověřeného v RÚIAN. **Sreality ne**: robots.txt zakazuje automatické čtení (ověřeno 30. 12. 2026), přidat jen se souhlasem Seznamu nebo s daty přímo od realitky.
- **Řeka Dřevnice**: šířka hladiny je z břehové čáry ZABAGED (klíč `re`), výška hladiny z laseru (`rh`, napříč vodorovná, po proudu jen klesá) a jezy mají skutečný spád (`jz`) – vše v `zlin_sirky.json`, postup `nastroje/reka/` (`bre.py`, `jez.py`, `hlad.py`). Hladina se nikdy neodvozuje od terénu. Z vody nesmí růst tráva a po změně ověřit cesty a mosty (`ces.js`).
- **Čáry stání** jsou z ortofota (`zlin_znaceni.json`, klíč `s`) se změřenou výškou povrchu – po změně povrchů nebo parkovišť znovu `cary83.js` → `znaceni/stan83z.py zapis`. Zeleň, ostrůvky a červená dlažba parkovišť jsou v klíčích `pe`, `pi`, `pc`, `pb` (`parkoviste/parw.py`).
- **Cesty mimo ulice** mají terén po 5 m z laseru (`teren/pes83.py`); srovnaná plocha vedle ulice potřebuje buňky po 2 m nebo 1 m, jinak ulici nakloní (Na Požáře u nádrže). Pořadí: `nadrz83.py` → `dvur84.py`.
- **„Dlažba“ ve stínu bez ostré hrany je tráva** – po `maska78.py` vždy i `skv5.py`, `masr.py` a `hrexp.py zapis`.
- `roofPoly` bere druhý obrys jako **díru**; oddělené části ručně dělané budovy se kreslí po jedné (kostel na Jižních Svazích byl bez střechy křídla).
- **Auto v trávě nebo uvnitř domu** po každé změně zkontrolovat na výřezech (`nastroje/auta/autz84.py`, `autl84.py`) – síť si plete auta se solárními panely, skleníky a kůlnami.

- **Potok se kreslí jen tam, kde ho má ZABAGED na povrchu nebo kde je v laseru úzké koryto** (klíč `po` v `zlin_sirky.json`, `nastroje/reka/cis.py`); potok přes trávník bez koryta je chyba.
- **Bazény** jsou z ortofota (`zlin_zahrady.json`, klíč `b`, `nastroje/bazeny/`) – po výpočtu projít výřezy očima (plachta, skleník, solár ani skluzavka není bazén); v bazénu neroste strom.
- **Náměstí Míru je bez vánočního stromku, stánků a zaparkovaných aut** (uživatel 30. 12. 2026).
- Klíč `pe` v `zlin_sirky.json` = **asfaltové části** parkoviště (ne zelené ostrůvky), `pt` = stromy na parkovištích; před přidáním nového klíče ověřit, že je volný. Parkoviště se stromy bez ostrůvků hledá `nastroje/parkoviste/ostrv.py`.

- **Panelák nesmí mít slepou stěnu, kde ve skutečnosti jsou okna** (uživatel 30. 12. 2026, Nad Stráněmi): slepý barevný štít je jen krátká strana podlouhlého domu nebo stěna, která je slepá na ortofotu – nikdy podle délky kusu zalomené stěny. Ortofoto je šikmé a u řady domů ukazuje celou stěnu (barva, pásy oken, lodžie, i strana vchodu). Každý panelák má vchod, dveře a chodníček k nim podle ortofota. Po změně fasád spustit `nastroje/panelaky/slep.js` + `por.py` na celé město.

- **Čerpací stanice nesmí být dům ani hala** (uživatel 30. 12. 2026: „Tady má být benzinka“, ORLEN u Středové): zastřešení na sloupech s ostrůvky a stojany, vedle prosklená prodejna, v noci světla pod střechou. Seznam je v ZABAGED (vrstva 35), popis a postup v `nastroje/cerpacky/`. Značku psát jen ověřenou; bílá nádrž na plyn není auto.

- **Ručně dělaná budova se nesmí po změně dat ztratit** (uživatel 30. 12. 2026: „Tady bylo Roko motor a tys to předělal na špatný dům“): po každé změně domů spustit kontroly z `nastroje/vzhled/` (ruční styly, styl proti způsobu využití z RÚIAN, snímky). Přístavek haly, školy nebo baťovské budovy není žlutý rodinný domek.
- **Dveře nikdy nevisí ve vzduchu** (uživatel 30. 12. 2026: „dveře ve výšce, nejsou tam terasy?“): dům ve svahu má vchod od ulice, výš jsou jen balkonové dveře s balkonem, jinak k nim vedou skutečné schody; vrata garáže jsou v úrovni příjezdu. Kontrola `nastroje/vzhled/dvere.py` na celé město.
- **Baťovský domek jen podle RÚIAN** (rok dokončení do 1949, čtvrť): řadovky z 80.–90. let, dřevěné dvojdomky, nové vily a bytovky jím nejsou (`nastroje/vzhled/`, `rada0.json`, `rada1.json`).
- **Auta stojí rovně a rovnoběžně** (uživatel 30. 12. 2026: „Tady je dost šikmé stání“, Lešetín V): auto podél ulice má směr ulice, auto v řadě směr řady, všechna kola na stejné ploše – nikdy jedním bokem na chodníku nebo obrubníku. Náklon do strany nejvýš asi 11 %, kontrola celého města `nastroje/auta/tl.js` + `tl.py`. Pruh stání sahá až k rohu, jak je na ortofotu, a oblouk obrubníku před ním netrčí do ulice.
- Auta před Roko-Motorem (Sokolská) stojí **kolmo**, ne šikmo – směr stání vždy podle ortofota.

## Další pravidla
- Upravuj jen to, co víš jistě podle fotek. Nevymýšlej.
- Kontroluj si práci sám – „nemůžu tě pořád opravovat“. Nespěchej, pracuj kvalitně.
- Uživatel nechce průběžné reporty; pracuj soustavně.
- Pořadí (uživatel 24. 12. 2026): Fryšták, Racková, Prštné, Louky a Malenovice jsou hotové. Teď **„pokračuj dál ulici po ulici ve Zlíně“** – porovnávat shora ortofoto a model po dlaždicích a opravovat rozdíly. Západ (x −7260 až −3500) je v souborech `zlin3d/zlin_zapad*`.

## Známá fakta (ověřená uživatelem)
- **Budova 34 (Vavrečkova, svit34) zůstává v modelu ve stavu po požáru 7/2026** (portrét, ohořelá fasáda, sutiny), i když se má bourat nebo už nestojí. Obecné budovy z registru na jejím místě a kolem ní se nekreslí.
  Půdorys podle laseru je skoro čtverec 80 × 74 m (střed asi −800, 209); dvůr má dvě rovné úrovně oddělené zdí. Fotky z ulice k ní veřejně nejsou dostupné, jen uživatelovy.
- Racková čp. 45 (budova 14264): JZ část půdorysu = hasičská zbrojnice (přízemní, žlutá, 3 hnědá vrata do dlážděného dvora na JZ, věž = čtvercový výstupek na V straně); SV část = obecní úřad (bílá dvoupatrová, plochá střecha).
- Racková čp. 230 (budova 14471): bílý přízemní bungalov, antracitová tašková střecha, pletivo na betonových deskách, nezpevněná cesta.
- Racková čp. 55 (budova 14266, naproti OÚ přes silnici, u kontejnerů): stará zbrojnice – žlutá patrová budova se čtvercovou věží (jehlanová střecha, stožár); ve věži hnědá vrata. 14267 vedle = krémový přízemní dům s tmavou sedlovou střechou.
- Štefánikova: od náměstí Práce po Osvoboditelů jednosměrná na východ, 3 pruhy (před nám. T. G. Masaryka 4); dál na východ obousměrná.
