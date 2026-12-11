# Zlín 3D

Procházitelný 3D model centra Zlína v prohlížeči (Three.js).

- `index.html` – prohlížeč (chůze WASD + myš, let F, mapa M, přenos na místa)
- `zlin.json` – předpřipravená data (budovy, cesty, voda, zeleň) v metrech od náměstí Míru
- `fetch_overture.py` – stažení dat z Overture Maps (S3, výřez podle bbox) do parquet
- `build_data.py` – převod parquet → `zlin.json`

Spuštění lokálně: `python3 -m http.server` v této složce a otevřít http://localhost:8000.

Data: © přispěvatelé OpenStreetMap (ODbL), Overture Maps. Výšky budov bez údaje jsou odhadnuté, terén je rovina.
