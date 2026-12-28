# Stavby pod korunami stromů a stejná čísla budov na telefonu
1. `mal.sh` vypíše všechny budovy na počítači (`mal_d.txt`) a telefonu (`mal_t.txt`); `malp.py` je porovná – posun čísel musí být 0.
2. `strm.py` změří laser a ortofoto nad malými stavbami, `stromv.py` vybere podezřele vysoké v zeleni, `zrn.py` zrnitost snímku (koruna je zrnitá, střecha hladká), `malk.py` list výřezů k ruční kontrole.
3. `vyb.py` = výběr po kontrole, `nizk.py` zapíše výšky do `zlin_doplnky.json` (klíč `nz`: číslo, x, z, výška v dm). Výška pod stromem je odhad podle velikosti stavby, laser ji nevidí.
