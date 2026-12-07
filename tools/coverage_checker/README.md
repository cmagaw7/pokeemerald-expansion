# Coverage checker

Reports how many of the 1,025 National Dex species one Emerald save can obtain, and why each missing one is missing.

```
python3 tools/coverage_checker/coverage_checker.py                          # baseline rules
python3 tools/coverage_checker/coverage_checker.py --allow-trade-evolutions # count trade evolutions
python3 tools/coverage_checker/coverage_checker.py --include-event-maps     # count event-ticket islands
python3 tools/coverage_checker/coverage_checker.py --json report.json       # full detail as JSON
```

Exit code is 0 only at 1,025 / 1,025, so it can gate a build or CI step.

## What counts as a source

- Wild tables in `src/data/wild_encounters.json` (Hoenn maps only; Kanto maps belong to the FRLG build)
- Feebas tiles and TV mass outbreaks
- `givemon`, `giveegg`, `setwildbattle`, `seteventmon` in Hoenn map scripts
- Starter choice, in-game trades (`src/data/trade.h`), the Latias/Latios roamer
- Evolution, when the method and its conditions can be met (items must appear in a map, script or mart)
- Breeding: earlier stages of any breedable family member (genderless and male-only species need Ditto)

## Known simplifications

- Item availability = the item appears in a Hoenn map's item balls, hidden items, gift scripts or marts.
- Location evolutions (`IF_IN_MAP`, `IF_IN_MAPSEC`) count as blocked until a Hoenn map is assigned.
- Move, friendship, time, weather and stat conditions count as satisfiable.
- Both Latias and Latios count, though a save gets only one roamer.

`data/` holds PokeAPI's `pokemon_species.csv` and `pokemon_species_names.csv` (names and legendary flags for the report).
