# Střechy a výšky budov podle laseru
1. `strev4.js` změří ve vykresleném modelu výšku nade všemi půdorysy (1 m), `strn4.py` z toho udělá `.pkl`.
2. `vys5.py` = posun a tvarová chyba každé budovy proti laseru; `strob.py ids…` = ortofoto | laser | model | rozdíl.
3. `dum5.js` vypíše půdorysy a střechy; `cleny.py` rozdělí budovy s křídly různé výšky, `cleny2.py` volnější řezy pro velké,
   `cleny3.py` ručně zadané (podle `plan2.py`), `strod.py` = náhled návrhu.
4. `casti.py` → `zlin3d/zlin_casti.json` (kromě domů v `casti_ne.json` a domů, nad které sahají koruny stromů).
5. `ykf.py` = svislé měřítko `YK` pro ručně dělané budovy (přízemí zůstává, roztáhne se zbytek).
6. `porov.py před.pkl po.pkl` – žádný dům se nesmí zhoršit.
