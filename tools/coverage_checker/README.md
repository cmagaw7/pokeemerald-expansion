# Coverage checker

Reports how many of the 1,025 National Dex species one Emerald save can obtain, and why each missing one is missing.

```
python3 tools/coverage_checker/coverage_checker.py                          # baseline rules
python3 tools/coverage_checker/coverage_checker.py --allow-trade-evolutions # count trade evolutions
python3 tools/coverage_checker/coverage_checker.py --include-event-maps     # count event-ticket islands
python3 tools/coverage_checker/coverage_checker.py --starter pikachu        # the starter this save picks (default Emolga)
python3 tools/coverage_checker/coverage_checker.py --json report.json       # full detail as JSON
```

Exit code is 0 only at 1,025 / 1,025, so it can gate a build or CI step.

## What counts as a source

- Wild tables in `src/data/wild_encounters.json` (Hoenn maps only; Kanto maps belong to the FRLG build)
- Feebas tiles and TV mass outbreaks
- `givemon`, `giveegg`, `setwildbattle`, `seteventmon` in Hoenn map scripts
- The chosen starter only (`--starter`); the other two count only if they have another source
- In-game trades (`src/data/trade.h`), the Latias/Latios roamer
- Evolution, when the method and its conditions can be met, including Hoenn location evolutions (Leafeon in Petalburg Woods, Magnezone in New Mauville)
- Breeding: earlier stages of any breedable family member (genderless and male-only species need Ditto)

Species built by macros (Scatterbug, Flabébé, Minior, Unown...) are expanded, and aliases such as `SPECIES_SHELLOS` resolve to their entry (`SPECIES_SHELLOS_WEST`).

## Item supply

Evolutions use up their item (key items such as the Scrolls excepted), so the checker counts copies:

- One copy each: an item ball or hidden item in a `map.json`, and an item a script gives (one per script file, since a gift's branches repeat the command but a flag lets it run once)
- Unlimited: marts, the Battle Frontier exchange, items held by catchable wild Pokemon, and Pickup's table when a wild Pokemon has Pickup (Moon and Sun Stones)
- The Route 124 treasure hunter: one stone per shard of its color

Evolutions that need no limited item go first; then limited items are handed out one per evolution, in National Dex order. With 3 Water Stones, Poliwrath, Cloyster and Starmie evolve and Vaporeon is reported as "only 3 in game, used by ...". The report lists every limited item that was used up.

The 1% list names species you can get only from a 1% wild slot, or by breeding a later stage: the checker reruns without 1% slots and without breeding, and reports what drops out. Armaldo is 1% but Anorith is 30%, so evolving is a better route and it is not listed; Bergmite has no earlier stage, so it is.

## Known simplifications

- Repeatable script gifts (daily or tide-based) count as one copy. Items stolen from trainers are not counted.
- Which species gets a contested item is the checker's choice; only the count matters.
- Move, friendship, time, weather and stat conditions count as satisfiable.
- Both Latias and Latios count, though a save gets only one roamer.

`data/` holds PokeAPI's `pokemon_species.csv` and `pokemon_species_names.csv` (names and legendary flags for the report).
