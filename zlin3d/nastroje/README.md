# Kontrolní nástroje (výšky, hřbitovy, neexistující domy)
Pracovní složka musí obsahovat stažená data z `../build_domy.py stahni` (`dsm/`, `ort/`, `dmr2.npy`, `cuzkv/`); `PRACOVNI_SLOZKA` nahraď její cestou.
- `duch.py` → `duch2.py` → `duch3.py`: budovy, které v laseru nemají střechu; porovnání s RÚIAN, výsledek po kontrole na ortofotu.
- `srv3.js` + `q_ev.json` → `vyska.py`: výška každé budovy v modelu proti laseru.
- `hladiny.py`: rozřezání budov s více výškami (výsledek je klíč `v` v `zlin_domy.json`).
- `srv3.js` + `q_ray2.json` → `ray2.py`: skutečně vykreslená střecha ručně dělaných domů proti laseru.
- `hroby.py`: hroby na hřbitovech z ortofota. `gen40.py`, `gen40e.py`: zápis výsledků do `index.html`.
