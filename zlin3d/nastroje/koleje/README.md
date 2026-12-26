# Koleje
- `kolp.py`, `kolw.py` – narovnané pásy ortofota podél každé koleje; `zvl.py` – porovnání s kolejemi v ZABAGED.
- `koleje.py` – druh každé koleje po úsecích (k štěrk, t zarostlá, a zapuštěná v asfaltu, - odstraněná), odstavené vagony a auta, která detektor zaměnil s vagony; píše `koleje.json` a `zlin_auta.json` (vždy ze zálohy, nespouštět nad už opravenými daty).

## r67 – přejezdy
`vPov`, `vCho` a `PV`/`DN` v `index.html`: úsek trati pod silnicí nebo chodníkem = panely v rovině povrchu, mezera do 8 m se spojí, koleje k přejezdu klesají nejvýš 1,5 %. Trať leží na jemném terénu (`H`), ne na síti po 10 m. `uKoleje(x,z,m)` = bod blíž než m od kolejí (tam se nekreslí obrubník).
