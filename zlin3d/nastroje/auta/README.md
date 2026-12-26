# Auta podle ortofota (r67)

- `autg*.py` – výřezy ortofota s obrysem auta z modelu; podle nich byly ručně vyřazené stíny, živé ploty, kontejnery, střechy, hroby a prázdná stání (14 685 → 9 880 aut).
- `autsn.py`, `autpo.py`, `autpo2.py` – přesná poloha auta podle hran na ortofotu, `autkl*.py` – rozlišení auto / není auto.
- `autrov.py` – natočení aut podle osy ulice a sousedů, posun z obrubníku na volnou plochu.
- `autch.py sv/X` – která auta stojí na chodníku, obrubníku nebo terénu (mapa povrchů z `sirky/celek.sh`).
- `chcar.py` → `chcar2.py` → `chcarz.py zapis` – chodník vedený skrz řadu aut se přeloží za ni (klíč `ox`) a vedle vozovky vznikne pruh stání (`pp`).
  `rdsc.py` přenese nové osy do výpočtu terénu. Zápis je jednorázový, nespouštět znovu na už opravených datech.
- `sikm.py` – auta na sklonu nad 15 % na ortofotu; `ploter.py` (teren/) jim pod koly zadá rovnou plošku (`auts_nak.npy`, po změně aut sestavit znovu z `auts.js`).
