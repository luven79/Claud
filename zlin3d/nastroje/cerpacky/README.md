# Čerpací stanice (r87)
Důvod: uživatel 30. 12. 2026 „Tady má být benzinka“ – zastřešení stojanů u Středové se kreslilo jako patrový dům, na jiných stanicích jako uzavřená hala.

1. `st.py` – seznam stanic ze ZABAGED (vrstva 35), `dump.js` – co je na jejich místě v modelu, `vys.py` – výšky střech z laseru.
2. `spec.py` → `spec.json` – popis stanic: obrys a výška zastřešení, lem, ostrůvky a stojany, prodejna, mycí linka, totem, nádrže na plyn (vysvětlení klíčů je v souboru). Data jsou vložená v `index.html` jako `CERPY`.
3. V `index.html`: `cerpDily()` najde budovu podle polohy (ne podle čísla), `cStrecha` kreslí zastřešení na sloupech, `cProdej` prodejnu, `cOstr` ostrůvek se stojany, `cNadrz` nádrž; svítidla pod střechou svítí v noci.
4. `fit.py` – poloha sloupů, oken a totemu AVIA Fryšták spočítaná z fotek Panoramaxu (jediná stanice s volnou fotkou z ulice).

Z laseru a ortofota: obrysy, výšky, pruhy střech, totemy, nádrže. **Odhad:** ostrůvky pod střechou, výlohy a dveře prodejen (kromě AVIA). Značky jsou podle veřejných seznamů; kde značka není ověřená, žádný nápis není.
Bílé nádrže na plyn si hledání aut pletlo s dodávkami (9 falešných aut odstraněno).
