# Přístavky, části budov a šikmé střechy (r45)
- `chst0.py` společný základ (laser, terén, registry; proměnnou `c` nepřepisovat – je to mezipaměť dlaždic)
- `chybi.py` → `chvse.py` → `chf.py` → `pridej.py`: stavby, které jsou v laseru a na ortofotu, ale ne v modelu → `zlin_doplnky.json`
- `viceur.py` → `deleni2.py` → `zapdel.py`: ploché budovy s více výškami rozdělené na části → `zlin_domy.json` (`v`); domy ze seznamu `VYS` v index.html vynechat
- `sikme.py` → `sikzap.py`: střechy v laseru šikmé, v modelu rovné; `kontdel.py` kontrola obrysů (překryv, chybějící plocha)
- `svah.py` domy s odkrytým suterénem; `chsh*.py` listy výřezů z ortofota
