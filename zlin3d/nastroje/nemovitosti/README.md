# Nemovitosti ve městě (Agentura Zvonek)
- `zvonek.py SLOŽKA stahni`, pak `zvonek.py SLOŽKA zpracuj "29. 12. 2026"` → `zlin3d/zlin_nemovitosti.json` (prázdná složka = čerstvé stažení, 1 stránka za sekundu; `stahni` opakovat, dokud nedoběhne).
- Ukládají se jen údaje a odkaz, žádné fotky, texty ani jména makléřů. Prodané a rezervované nabídky se vyřazují podle „Stav zakázky“, stejná nemovitost vyvěšená dvakrát se sloučí.
- Poloha je jen ulice („přibližně tady“); přesná jen u budovy, kterou nabídka jmenuje a mapa ji zná (`PR`). Nabídka bez ulice je jen v seznamu.
- **Vypínač na přání uživatele:** `prepnout.py vyp` / `prepnout.py zap`, pak vydat jen `zlin_nemovitosti.json`.
- `nem.js`, `nem.css` = zdroj kódu vloženého do `index.html`.
