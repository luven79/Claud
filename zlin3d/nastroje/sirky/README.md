
## Chodníky a okraje silnic (r61)
- Chodník u obrubníku se kreslí jen tam, kde ho dokládá ortofoto: `zlin_sirky.json`, klíč `o` (`{ulice:[strana,od,do,…]}`). Výběr: `chov1.py` → `chov2.py` → `chovk.py`/`chovw.py` (náhledy) → `chovz.py` → `chovw2.py`.
- `celek.sh JMENO` změří celé město (`svrch.js`, `svrl.py`, `rez.py`): dva chodníky vedle sebe, úzké proužky, chodník nebo tráva ve vozovce. Spouštět po každé změně cest a chodníků.
- `../povrch/krajnice.py mesto|zapad zapis`: tráva a dlažba do 7 m od silnice z ortofota; koruny stromů se neposuzují.
- `../teren/mosty.js`: kde terén čouhá nad mostovku.
