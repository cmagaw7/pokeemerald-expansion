# Pokedex app

A cheat-sheet Pokedex for this hack, as one HTML file that opens in any browser (laptop or phone). It is built from the repo's own data, so it matches the ROM: every species and form, their types, type matchups, base stats, abilities, evolutions, level-up / TM and tutor / egg moves, and every Hoenn wild area's encounter table with rates and levels. A Debug tab shows the coverage checker's results.

## Build

```bash
python3 tools/pokedex_app/build_pokedex.py
```

This writes `build/pokedex/index.html` (about 3 MB; `build/` is not committed). Rebuild after changing species, moves, learnsets or encounters. `--output path.html` writes somewhere else.

Needs `arm-none-eabi-gcc` (the same compiler the ROM build uses) and Python 3.

## How it works

The game data is C with macros and config switches (`P_UPDATED_TYPES`, `B_UPDATED_MOVE_DATA`...). Instead of parsing headers, `build_pokedex.py` runs `src/pokemon.c`, `src/move.c`, `src/battle_main.c` and `src/item.c` through the preprocessor with the build's flags, then reads the expanded arrays (`gSpeciesInfo`, `gMovesInfo`, `gAbilitiesInfo`, `gItemsInfo`, `gTypesInfo`, `gTypeEffectivenessTable` and the learnsets). Config-dependent values are left as small C expressions such as `8 >= 5 ? 90 : 95`, which the script evaluates.

Wild areas come from `src/data/wild_encounters.json`, named and ordered by `docs/design/Placement table.md`. The page itself is `template.html`; the script puts the data into it.

## Using it

- **Pokémon**: search by name or number, filter by type; tick Forms to list regional forms, Megas and the starter forms too. Each page shows what hits it hard, which defense is weaker (so physical or special), abilities, the evolution family with methods, where it and its family are in the wild, and its moves. Legendaries, mythicals, Ultra Beasts and paradox Pokémon also get a "How to get it" line (which phase, where they stand or roam, who gives them), read from `src/catch_them_all_legends.c` and the maps
- **Areas**: every wild area in game order; search an area or a Pokémon name. Each area page lists every slot with its rate and levels
- **Types**: pick one or two types to see their weaknesses and resistances
- **Debug**: coverage count, blocked and missing species, families only found at 1%, families not in the wild, limited evolution items

Links are plain `#names` (`#p-emolga-starter`, `#a-granite-cave-b2f`), so a page can be bookmarked.
