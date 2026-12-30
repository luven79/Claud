# Auta podle ortofota (r67)

- `autg*.py` – výřezy ortofota s obrysem auta z modelu; podle nich byly ručně vyřazené stíny, živé ploty, kontejnery, střechy, hroby a prázdná stání (14 685 → 9 880 aut).
- `autsn.py`, `autpo.py`, `autpo2.py` – přesná poloha auta podle hran na ortofotu, `autkl*.py` – rozlišení auto / není auto.
- `autrov.py` – natočení aut podle osy ulice a sousedů, posun z obrubníku na volnou plochu.
- `autch.py sv/X` – která auta stojí na chodníku, obrubníku nebo terénu (mapa povrchů z `sirky/celek.sh`).
- `chcar.py` → `chcar2.py` → `chcarz.py zapis` – chodník vedený skrz řadu aut se přeloží za ni (klíč `ox`) a vedle vozovky vznikne pruh stání (`pp`).
  `rdsc.py` přenese nové osy do výpočtu terénu. Zápis je jednorázový, nespouštět znovu na už opravených datech.
- `sikm.py` – auta na sklonu nad 15 % na ortofotu; `ploter.py` (teren/) jim pod koly zadá rovnou plošku (`auts_nak.npy`, po změně aut sestavit znovu z `auts.js`).

## Hledání chybějících aut v celém městě (r69)

- `dlz4.py` (ortofoto 4 px/m do jednoho pole) + `mas4.py` (mapa povrchů po 1 m) → `carnet.py` (malá neuronová síť v JAX, učí se na známých autech; druhé kolo `carnet.py uc` s nálezy z prvního, připraví `kolo2.py`) → `autnn.npy` (x, z, úhel, jistota).
- `auta69.py p=.4 [zapis]` – výběr zaparkovaných aut: bez střech, jízdních pruhů a překryvů; v řadě aut stačí nižší jistota, na zeleni je potřeba vyšší; úhel podle sousedů v řadě. Vždy zkontrolovat list výřezů (`arch.py`), práh nebrat jen z čísel.
- `plo69.py [zapis]` – kde auto stojí v modelu na zeleni a na ortofotu ne, dostane mapa povrchů zpevněnou plochu.
- `sirky/pruh69.py [zapis]` – řada aut u obrubníku = pruh stání (`pp`); `chodUObr()` odsune chodník za něj. `sirky/strau.py sv/X [zapis]` – stromy uvnitř aut.
- `chau.py` – ortofoto s osami cest a obrysy aut (červeně ta na chodníku).
- Rovná ploška pod autem (`auts_nak.npy`) patří jen autům mimo vozovku; auto v prudké ulici má kopírovat spád ulice, jinak v ní vznikne zlom.

## Auta v hlubokém stínu (r72)
`carstin.py` srovná stíny jasem i barvou se sluncem a pustí stejnou síť (`autst.npy`) → `autast.py` výběr → `stl.py` list výřezů k prohlédnutí → zápis. `stdv.py` – dva dvory s vlastním prahem. `atr.py` – auta, která podle masky stojí v trávě (kůlny a keře vyřadit). `strmp.py` – odsun od hrany svahu, pak `strmaut.py zapis`.

## r75 – jen skutečně zaparkovaná auta
- `ps1.py` roztřídí auta (v jízdním pruhu / osamělá / na chodníku), `ps11.py` najde jedoucí auta (na hlavní třídě souběžně do 4,5 m od okraje vozovky, v boční ulici uprostřed), `ps5.py` tmavé stíny vedle světlých dodávek a střech, `ps4.py` listy výřezů ke kontrole, `ps2.py` vyřazení. `ps12.py` a `ps13.py` jsou jednorázové zápisy (nespouštět znovu); `ps13.py` je řada šikmých stání ve stínu domů na třídě T. Bati.

`kola.js` + `kolap.py` (r76): výška kol jedoucích i stojících aut nad skutečně vykresleným povrchem.

## r89 – auta rovně a rovnoběžně („dost šikmé stání“, uživatel 30. 12. 2026)
- `sil.js` + `sil.py` + `silz.py zapis`: auta podél ulice podle osy ulice, ostatní podle směru sousedů (začíná vždy z uložené zálohy).
- `nak.js` + `nak.py`: povrch pod autem po 0,4 m napříč; `nakz.py zapis`: auto napůl na obrubníku nebo na chodníku se posune nejvýš o 0,75 m na rovnou plochu (jednorázové).
- `rad.py`, `radv.py`: auto křivě uvnitř řady + výřezy z ortofota k ověření.
- `tl.js` + `tl.py`: **výsledný náklon aut** staré a nové verze (z natočení auta; `nak.js` po načtení nevidí skryté vzdálené plochy). r88: 839 aut nad 12 % do strany, r89: 0.
- V `carSettle()` dostane auto, pod kterým je schod přes 12 cm nebo náklon přes 11 %, vlastní rovnou zpevněnou plochu; její okraj nesmí pod kola sousedního auta.
- `les.py`: Lešetín V – pruh stání až k rohu, chodník 1,3 m podle ortofota.
