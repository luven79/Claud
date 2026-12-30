# Panelové domy – okna, balkony, vchody (r86)

Chyba, kterou našel uživatel 30. 12. 2026 (Nad Stráněmi): každá stěna kratší než 15 m se kreslila jako slepý barevný štít.
Věžáky mají obvod zalomený na kusy po 4–13 m, takže zmizela okna ze všech stran (94 domů se třemi nebo čtyřmi slepými stranami).

- `slep.js` – pro každý dům podíl plochy stěn s okny a po čtyřech stranách (`plocha s okny / bez oken`); `por.py` porovná dvě měření. Žádný panelák nesmí mít tři slepé strany.
- `list.py`, `zv.py` – výřezy z ortofota; snímky jsou šikmé, u části domů je vidět celá stěna (barva štítu, pásy oken, lodžie).
- Typ 1 (21 × 26 m, `VEZT` = 1): okna na bocích, lodžie nad zapuštěným vchodem, na jihu balkony mezi oranžovými slepými rohy.
- Typ 2 (dva posunuté bloky, `VEZT` = 2): východ a západ okna a lodžie, sever a jih slepé oranžové se svislým pásem okének, dva vchody v prosklených zářezech.
- `vch.py`, `vch2.py` – listy vchodů s cestami modelu, `chod.py` – chodníčky ke vchodům odečtené z ortofota, `dv2.js` – vzdálenost dveří od nejbližší cesty.
- Skutečný počet a tvar oken je odhadnutý podle typu domu: veřejná fotka z ulice k věžákům Nad Stráněmi není.
