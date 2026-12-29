# Mapa povrchů
- `puda.py`, `pudz.py`, `pudv.py` – holá půda proti trávě; `pasy.py` – zelené středové pásy, kruhové objezdy, hřbitovy; `such.py` – suchá tráva podél trati; `pasv.py` – náhledy.
- `stinp.py`, `stinq.py` – zkouška najít dlažbu ve stínu v celém městě. Nezapisovat: ve vzorku se pletou tmavé stromy a zahrady ve stínu. Spolehlivé je to jen kolem aut (`../sirky/auttz.py`).

## Hranice trávy a zpevněných ploch po 0,5 m (r72)
Pořadí: `hraall.py k n` (3 procesy; počítá `hra72.py` na každé dlaždici ortofota) → `maska72.py` → `hrexp.py zapis`.
- `hra72.py` – tráva, nebo zpevněno podle přebytku zelené; ve stínu, pod stromy, auty a nakloněnými domy rozhoduje okolí.
- `maska72.py` – úklid po celém městě: ostrůvky mezi auty, záhony (hnědá barva), proužky u obrubníků, vjezdy ke garážím, asfalt v hlubokém stínu u aut, povrch pod auty na kraji ploch, barva asfalt/beton. Platí jen v zástavbě, ne u D49.
- `hrexp.py zapis` – `zlin_trava.png` (maska jen v dlaždicích 32 m s hranicí) a mapy tříd `zlin_povrch.png`, `zlin_zapad_povrch.png`. Základem je `zaloha72/`.
- `hrv.py`, `svet.py` – náhledy: ortofoto | stará | nová mapa; zesvětlené stíny.

## r78 – barvy země a maska zeleně
`parc.py` → `parr.py` (druh pozemku z RÚIAN po 1 m) → `korun.py`, `stinz.py` (koruny a barva trávy ve stínu) → `hraall78.py k n` (dlaždice `hr78/`) → `maska78.py` (celé město, ruční plochy v `zelen78.json`) → `hrexp.py zapis`.
Kontrola: `md.py` (stará a nová maska), `hr78v.py` (snímek, rozhodnutí, maska, pozemky), `lsk.py` (největší změny). Barvy země: `barvy.py`, `barvs.py`, `barve.py` → `zlin_barvy.webp`.

## r79
- `stt79.py`, `stz79.py`, `sttv.py`: zpevněné cesty a dvory v hlubokém stínu; `maska78.py` má seznam `RUCT` (ručně ověřená tráva) a `ruct_trat.json` (zelený pás mezi Vizovickou a tratí).
