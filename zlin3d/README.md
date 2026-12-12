# Zlín 3D

Procházitelný 3D model centra Zlína v prohlížeči (Three.js).

- `index.html` – prohlížeč (chůze WASD + myš, let F, mapa M, přenos na místa)
- `zlin.json` – předpřipravená data (budovy, cesty, voda, zeleň) v metrech od náměstí Míru
- `fetch_overture.py` – stažení dat z Overture Maps (S3, výřez podle bbox) do parquet
- `build_data.py` – převod parquet → `zlin.json` (3. argument: složka s daty širšího okolí pro zeleň, vodu a stromy)
- `zlin_dem.png` – výšková mřížka 751 × 621 bodů po 10 m (R·256+G−32768 = decimetry vůči náměstí Míru, počátek x=-3500, z=-3000)
- `build_regional.py` – regionální autobusové linky z autobusového nádraží (GTFS CIS JŘ) pro `build_mhd.py`
- `build_mhd.py` – jízdní řády MHD DSZO a regionálních linek → `zlin_mhd.json`
- `build_terrain.py` – výpočet `zlin_dem.png` z AWS Terrain Tiles (terrarium, zoom 14, dlaždice x 8993–8998, y 5609–5612)

Spuštění lokálně: `python3 -m http.server` v této složce a otevřít http://localhost:8000.

Data: © přispěvatelé OpenStreetMap (ODbL), Overture Maps. Terén: Terrain Tiles (Mapzen/AWS; SRTM, EU-DEM © Copernicus a další), vyhlazený. Výšky budov bez údaje jsou odhadnuté.
