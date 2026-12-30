# Nemovitosti ve městě (Agentura Zvonek, Euro Reality Zlín, BEN Reality, Machala Reality)
- `zvonek.py SLOŽKA stahni`, pak `zvonek.py SLOŽKA zpracuj "29. 12. 2026"` → `zlin3d/zlin_nemovitosti.json` (prázdná složka = čerstvé stažení, 1 stránka za sekundu; `stahni` opakovat, dokud nedoběhne).
- Ukládají se jen údaje a odkaz, žádné fotky, texty ani jména makléřů. Prodané a rezervované nabídky se vyřazují podle „Stav zakázky“, stejná nemovitost vyvěšená dvakrát se sloučí.
- Poloha je jen ulice: v modelu se rozsvítí celá (`cesty`, `sviti` v `nem.js`, i na mapce). Dům se rozsvítí jen tehdy, když ho nabídka jmenuje a mapa ho zná (`PR` v `zvonek.py`, půdorys + výška střechy z laseru). Dům se neodhaduje. Nabídka bez ulice je jen v seznamu.
- **Vypínač na přání uživatele:** `prepnout.py vyp` / `prepnout.py zap`, pak vydat jen `zlin_nemovitosti.json`.
- `nem.js`, `nem.css` = zdroj kódu vloženého do `index.html`.
- Vlastní shader musí mít `logdepthbuf` (model má logaritmickou hloubku), jinak světlo zmizí za terénem.
- **Další realitky:** po `zvonek.py zpracuj` vždy spustit `dalsi.py JINÁ_SLOŽKA zpracuj "30. 12. 2026"` (zvonek.py soubor přepíše celý). Čísla realitek jsou v klíči `a`, u nabídky poslední položka (1 Euro, 2 BEN, 3 Machala).
- Dům se rozsvítí, jen když inzerát uvádí číslo a RÚIAN ho na té ulici zná (půdorys z RÚIAN, střecha z DMP). U pozemku se číslo nebere. Rezervované, pronajaté a teprve připravované nabídky a inzeráty BEN s obrázkem starším než rok se vynechávají.
