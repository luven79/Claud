# r73: poloha ortofota a osy všech ulic
**Ortofoto se čte bez posunu.** Oprava −0,75 / +0,35 m platí jen pro laser (DMR, DMP). Do r72 byla omylem i u ortofota, takže všechno odečtené ze snímku leželo asi 0,7 m východně a 0,3 m severně.
Ověření: `posorto.py` (okraje budov RÚIAN proti snímku), `posov.py` (osy ulic z OSM a ZABAGED), `posdat.py`, `posdat2.py` (vlastní data). Správně vychází do 0,1–0,2 m.

Pořadí (skripty běží v pracovní složce, vstupy `hi/`, `dl4.npy`, `cst.txt`, `rds2.txt`):
1. `orto73.py` opraví uložené dlaždice, `posun73.py zapis` posune odečtená data (jednou, vychází ze zálohy; znovu nespouštět).
2. `osy73m.py` → `osy73a.py`: okraje zpevněné plochy po 1 m u všech cest (asi 50 s).
3. `osy73f.py`: nová osa a šířka po úsecích 50 m; `osy73r.py` vybere podezřelé a nakreslí pruhy, `osy73w.py out.jpg id:t0` pruh jedné cesty (žlutá = model, fialová = měření, azurová = návrh).
4. Ruční kontrola pruhů: seznamy `NE` (nebrat) a `MAN` (ručně odečtené okraje) v `osy73z.py`. Nejčastější omyl měření: do vozovky se započítá chodník ze stejně šedé dlažby.
5. `osy73z.py zapis` (klíč `ox` a vstup terénu; šířka může být pole, každý úsek jinou), `pp73.py zapis` (hrany stání) → přepočet terénu → `sirky/celek.sh u` + `tri73.py u` → `maska73.sh` (hranice trávy) → kontroly.
`zbyt73.py` = zbylé odchylky os proti snímku.
