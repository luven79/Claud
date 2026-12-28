# Skutečné modely (r74)
- `lide.py`, `mh.py` – čtení dat MakeHuman (CC0), tvar těla, oblečení, 19 kostí; `lidebuild.py` – 12 postav, zjednodušení, atlas; `chuze.py` – chůze (24 snímků matic kostí + stání) → `zlin_lide.*`
- `vozy.py`, `glb.py` – dodávka, náklaďák, kolo → `zlin_vozy.json`
- `listi.py` – atlas listí a jehličí (rozložení jako `LEAF`) a kůra (RG normála, B jas)
- `lnahled.js`, `pohled.js` – náhledové listy; `pr96.py` – úpravy `index.html` (postavy, reliéf, objemový vzduch, stromy, vozy)
- Vypínače: `?nolide` (jednoduché postavy a vozy), `?nonor` (reliéf kreslených povrchů), `?novol` (objemový vzduch). Když se soubor nenačte, zůstane dosavadní jednoduchá verze.
- Pro web se `.bin` převádí na base64 v JSON (`zlin_lide.json`, `zlin_vozy.json`): hostitel veřejnému odkazu `.bin` nevydá.
