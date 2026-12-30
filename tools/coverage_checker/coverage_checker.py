"""Coverage checker for the Catch Them All Emerald hack.

Reads the pokeemerald-expansion source tree and reports which of the 1,025
National Dex species a player can obtain in one Emerald (Hoenn) save.

Sources it understands:
    * Wild encounters in src/data/wild_encounters.json (Hoenn maps only)
    * Gift, egg and static encounters in Hoenn map scripts
      (givemon, giveegg, setwildbattle, seteventmon)
    * In-game trades in src/data/trade.h that a Hoenn map script runs
    * The Latias / Latios roamer
    * Evolution data in src/data/pokemon/species_info/*.h
    * Items: Hoenn map items, gifts and marts, shared Emerald scripts, the
      Route 124 shard trader, Pickup, and items held by catchable wild Pokemon
      (taken with Thief or Covet). Item balls, hidden items and one-time gifts
      are counted, so two species cannot share one Dawn Stone
    * Breeding at the Day Care (earlier stages of any breedable family member)

Species defined through a macro (Scatterbug, Minior, Unown...) are expanded,
and aliases such as SPECIES_SHELLOS resolve to their entry (SPECIES_SHELLOS_WEST).

Run from the repo root:
    python3 tools/coverage_checker/coverage_checker.py
    python3 tools/coverage_checker/coverage_checker.py --allow-trade-evolutions
    python3 tools/coverage_checker/coverage_checker.py --starter PIKACHU
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Maps reachable only with a Mystery Gift event ticket in vanilla Emerald.
EVENT_TICKET_MAP_PREFIXES: tuple[str, ...] = (
    "BirthIsland",
    "FarawayIsland",
    "NavelRock",
    "SouthernIsland",
)

# Ship flags that open each event island, as a Hoenn map script sets them (Catch Them All: the Lilycove
# Harbor sailor gives the tickets). Mystery Gift scripts under data/scripts don't count.
EVENT_MAP_SHIP_FLAGS: dict[str, str] = {
    "BirthIsland": "FLAG_ENABLE_SHIP_BIRTH_ISLAND",
    "FarawayIsland": "FLAG_ENABLE_SHIP_FARAWAY_ISLAND",
    "NavelRock": "FLAG_ENABLE_SHIP_NAVEL_ROCK",
    "SouthernIsland": "FLAG_ENABLE_SHIP_SOUTHERN_ISLAND",
}

# Catch Them All legendary tables in src/catch_them_all_legends.c and what each gives.
LEGEND_TABLES: dict[str, tuple[str, str]] = {
    "sRoamerWaves": ("roamer", "roamer wave in phase 2"),
    "sMythicalGifts": ("gift", "Pokemon Center deliveryman"),
    "sUltraBeasts": ("static", "Ultra Wormhole"),
    "sParadoxPokemon": ("static", "time rift"),
    "sWormholeFinale": ("static", "Ultra Wormhole, after every Ultra Beast"),
    "sWormholeGifts": ("gift", "Ultra Wormhole, after Necrozma"),
    "sTimeRiftFinale": ("static", "time rift, after every paradox Pokemon"),
    "sTimeRiftLast": ("static", "time rift, after Koraidon and Miraidon"),
    "sStaticLegends": ("static", "phase 2 legendary encounter"),
}

# Shared scripts that are not Emerald item sources: the debug menu and FireRed-only scripts (*_frlg.inc).
EXCLUDED_SHARED_SCRIPT_NAMES: tuple[str, ...] = ("debug.inc",)

SCRIPT_SPECIES_PATTERN: re.Pattern[str] = re.compile(
    r"^\s*(givemon|giveegg|setwildbattle|seteventmon)\s+(SPECIES_\w+)", re.MULTILINE
)
SPECIES_BLOCK_PATTERN: re.Pattern[str] = re.compile(r"^\s*\[(SPECIES_\w+)\]\s*=", re.MULTILINE)
# "#define NAME(params) body" or "#define NAME body", with backslash-continued lines. Indented
# definitions count too: egg groups are set that way inside an #if (BERGMITE_EGG_GROUPS).
MACRO_DEFINITION_PATTERN: re.Pattern[str] = re.compile(r"^[ \t]*#define\s+(\w+)(\([^)]*\))?[ \t]*((?:.*\\\n)*.*)$", re.MULTILINE)
# Single-use item sources: an item ball or hidden item in map.json, or a gift in a script.
FINITE_SCRIPT_ITEM_PATTERN: re.Pattern[str] = re.compile(r"^\s*(?:giveitem|finditem|additem|giveitem_msg)\s+(ITEM_\w+)", re.MULTILINE)
# Renewable sources: mart lists and the Battle Frontier exchange (paid in BP, which keeps coming).
UNLIMITED_SCRIPT_ITEM_PATTERN: re.Pattern[str] = re.compile(r"^\s*(?:\.2byte|setitemandprice)\s+(ITEM_\w+)", re.MULTILINE)
# The Route 124 treasure hunter trades one shard for one stone, as often as you have shards.
SHARD_TRADE_PATTERN: re.Pattern[str] = re.compile(r"setvar VAR_0x8008, (ITEM_\w+_SHARD)\s+setvar VAR_0x8009, (ITEM_\w+)")
UNLIMITED: float = math.inf
STARTER_NAMES: tuple[str, ...] = ("EMOLGA", "EEVEE", "PIKACHU")
DEFAULT_STARTER: str = "EMOLGA"  # Design.md, Starter choices: "My pick: Emolga"


@dataclass
class Evolution:
    """One evolution entry: method, its parameter, the target and any conditions."""

    method: str
    parameter: str
    target_species: str
    conditions: list[tuple[str, str, str]] = field(default_factory=list)


@dataclass
class SpeciesInfo:
    """The fields of one species entry that coverage depends on."""

    species_constant: str
    national_dex_number: int
    egg_groups: list[str]
    gender_ratio: str
    evolutions: list[Evolution]
    wild_held_items: list[str] = field(default_factory=list)
    abilities: list[str] = field(default_factory=list)


@dataclass
class SourceRecord:
    """Why a species is obtainable: the first source found and its detail."""

    kind: str
    detail: str


@dataclass
class ItemSupply:
    """How many copies of an item one save can get (UNLIMITED for renewable sources), and from where."""

    count: float = 0
    sources: list[str] = field(default_factory=list)

    def add(self, amount: float, source: str) -> None:
        """Add copies from one source."""
        self.count += amount
        self.sources.append(source if amount in (1, UNLIMITED) else f"{source} x{int(amount)}")


def parse_national_dex_numbers(repo_root: Path) -> dict[str, int]:
    """Map NATIONAL_DEX_* constant names to their numbers from the enum order."""
    pokedex_header: str = (repo_root / "include/constants/pokedex.h").read_text()
    enum_body: str = pokedex_header.split("enum NationalDexOrder", 1)[1].split("};", 1)[0]
    names: list[str] = re.findall(r"^\s*(NATIONAL_DEX_\w+)\s*,", enum_body, re.MULTILINE)
    return {name: index for index, name in enumerate(names)}


def extract_balanced(text: str, start_index: int) -> str:
    """Return the text inside the parenthesis that opens at start_index."""
    depth: int = 0
    for index in range(start_index, len(text)):
        character: str = text[index]
        if character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth == 0:
                return text[start_index + 1 : index]
    return text[start_index + 1 :]


def split_top_level_braces(text: str) -> list[str]:
    """Split 'EVOLUTION(...)' contents into its top-level {...} entries."""
    entries: list[str] = []
    depth: int = 0
    entry_start: int = -1
    for index, character in enumerate(text):
        if character == "{":
            if depth == 0:
                entry_start = index + 1
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                entries.append(text[entry_start:index])
    return entries


def parse_evolution_entry(entry_text: str) -> Evolution | None:
    """Parse one '{EVO_X, param, SPECIES_Y, CONDITIONS(...)}' entry."""
    conditions: list[tuple[str, str, str]] = []
    conditions_index: int = entry_text.find("CONDITIONS(")
    head: str = entry_text
    if conditions_index != -1:
        head = entry_text[:conditions_index]
        conditions_text: str = extract_balanced(entry_text, conditions_index + len("CONDITIONS"))
        for condition_text in split_top_level_braces(conditions_text):
            parts: list[str] = [part.strip() for part in condition_text.split(",")]
            conditions.append((parts[0], parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else ""))
    parts: list[str] = [part.strip() for part in head.split(",") if part.strip()]
    if len(parts) < 3:
        return None
    return Evolution(method=parts[0], parameter=parts[1], target_species=parts[2], conditions=conditions)


def load_species_aliases(repo_root: Path) -> dict[str, str]:
    """Map alias constants to the species entry they name, following chains.

    Example: SPECIES_MINIOR = SPECIES_MINIOR_METEOR = SPECIES_MINIOR_METEOR_RED, so
    wild_encounters.json's SPECIES_MINIOR is the [SPECIES_MINIOR_METEOR_RED] entry.
    """
    species_header: str = (repo_root / "include/constants/species.h").read_text()
    alias_target: dict[str, str] = dict(re.findall(r"^\s*(SPECIES_\w+)\s*=\s*(SPECIES_\w+)\s*,", species_header, re.MULTILINE))
    resolved: dict[str, str] = {}
    for alias in alias_target:
        target: str = alias
        while target in alias_target:
            target = alias_target[target]
        resolved[alias] = target
    return resolved


def canonical_species(species_constant: str, aliases: dict[str, str]) -> str:
    """Return the entry constant for a species name that may be an alias."""
    return aliases.get(species_constant, species_constant)


def load_macros(header_paths: list[Path]) -> dict[str, tuple[list[str] | None, str]]:
    """Collect macros from the species headers: parameters (None for object-like) and body.

    Examples: SCATTERBUG_SPECIES_INFO(evolution) builds each Scatterbug form's entry;
    MOTHIM_SPECIES_INFO (no parameters) is the whole Mothim entry.
    """
    macros: dict[str, tuple[list[str] | None, str]] = {}
    for header_path in header_paths:
        for macro_match in MACRO_DEFINITION_PATTERN.finditer(header_path.read_text()):
            parameters: list[str] | None = None
            if macro_match.group(2) is not None:
                parameters = [parameter.strip() for parameter in macro_match.group(2)[1:-1].split(",") if parameter.strip()]
            body: str = macro_match.group(3).replace("\\\n", "\n")
            if body.strip():
                # Keep the first definition: in "#if P_UPDATED_EGG_GROUPS >= GEN_8 ... #else ..." that is
                # the branch the config (GEN_LATEST) selects.
                macros.setdefault(macro_match.group(1), (parameters, body))
    return macros


def split_top_level_commas(text: str) -> list[str]:
    """Split macro arguments at commas outside parentheses and braces."""
    arguments: list[str] = []
    depth: int = 0
    current: list[str] = []
    for character in text:
        if character in "({":
            depth += 1
        elif character in ")}":
            depth -= 1
        if character == "," and depth == 0:
            arguments.append("".join(current).strip())
            current = []
        else:
            current.append(character)
    arguments.append("".join(current).strip())
    return arguments


def expand_macros(text: str, macros: dict[str, tuple[list[str] | None, str]], depth: int = 0) -> str:
    """Expand the given macros in text, nested ones included.

    Handles parameter substitution and token pasting (SPECIES_SPEWPA_##evolution
    with evolution = ICY_SNOW becomes SPECIES_SPEWPA_ICY_SNOW), which is all the
    species headers use.
    """
    if depth > 8 or not macros:
        return text
    name_pattern: re.Pattern[str] = re.compile(r"\b(" + "|".join(re.escape(name) for name in sorted(macros, key=len, reverse=True)) + r")\b")
    result: list[str] = []
    position: int = 0
    while True:
        name_match: re.Match[str] | None = name_pattern.search(text, position)
        if name_match is None:
            result.append(text[position:])
            break
        result.append(text[position : name_match.start()])
        parameters, body = macros[name_match.group(1)]
        if parameters is None:
            result.append(expand_macros(body, macros, depth + 1))
            position = name_match.end()
            continue
        call_match: re.Match[str] | None = re.compile(r"\s*\(").match(text, name_match.end())
        if call_match is None:  # a function-like macro's name without a call: leave it
            result.append(name_match.group(1))
            position = name_match.end()
            continue
        open_index: int = call_match.end() - 1
        arguments_text: str = extract_balanced(text, open_index)
        expanded: str = body
        for parameter, argument in zip(parameters, split_top_level_commas(arguments_text)):
            expanded = re.sub(r"\b" + re.escape(parameter) + r"\b", lambda _match, value=argument: value, expanded)
        expanded = re.sub(r"\s*##\s*", "", expanded)
        result.append(expand_macros(expanded, macros, depth + 1))
        position = open_index + len(arguments_text) + 2
    return "".join(result)


def parse_species_info(repo_root: Path, dex_numbers: dict[str, int], aliases: dict[str, str]) -> dict[str, SpeciesInfo]:
    """Parse every species entry in the gen_*_families.h files, macro-built entries included."""
    species_by_constant: dict[str, SpeciesInfo] = {}
    header_paths: list[Path] = sorted((repo_root / "src/data/pokemon/species_info").glob("gen_*_families.h"))
    macros: dict[str, tuple[list[str] | None, str]] = load_macros(header_paths)
    for header_path in header_paths:
        text: str = header_path.read_text()
        block_starts: list[re.Match[str]] = list(SPECIES_BLOCK_PATTERN.finditer(text))
        for block_index, block_match in enumerate(block_starts):
            block_end: int = block_starts[block_index + 1].start() if block_index + 1 < len(block_starts) else len(text)
            block: str = text[block_match.end() : block_end]
            block = block.split("\n#define", 1)[0]  # stop before the next macro definition
            block = expand_macros(block, macros)
            dex_match: re.Match[str] | None = re.search(r"\.natDexNum\s*=\s*(NATIONAL_DEX_\w+)", block)
            if dex_match is None:
                continue
            egg_groups: list[str] = re.findall(r"EGG_GROUP_\w+", block.split(".eggGroups", 1)[1].split("\n", 1)[0]) if ".eggGroups" in block else []
            gender_match: re.Match[str] | None = re.search(r"\.genderRatio\s*=\s*([^,\n]+)", block)
            evolutions: list[Evolution] = []
            evolution_index: int = block.find(".evolutions = EVOLUTION(")
            if evolution_index != -1:
                evolution_text: str = extract_balanced(block, evolution_index + len(".evolutions = EVOLUTION"))
                for entry_text in split_top_level_braces(evolution_text):
                    evolution: Evolution | None = parse_evolution_entry(entry_text)
                    if evolution is not None:
                        evolution.target_species = canonical_species(evolution.target_species, aliases)
                        evolution.conditions = [
                            (name, canonical_species(value, aliases), extra) for name, value, extra in evolution.conditions
                        ]
                        evolutions.append(evolution)
            wild_held_items: list[str] = re.findall(r"\.item(?:Common|Rare)\s*=\s*(ITEM_\w+)", block)
            abilities_match: re.Match[str] | None = re.search(r"\.abilities\s*=\s*\{([^}]*)\}", block)
            abilities: list[str] = re.findall(r"ABILITY_\w+", abilities_match.group(1)) if abilities_match else []
            species_constant: str = block_match.group(1)
            species_by_constant[species_constant] = SpeciesInfo(
                species_constant=species_constant,
                national_dex_number=dex_numbers.get(dex_match.group(1), 0),
                egg_groups=egg_groups,
                gender_ratio=gender_match.group(1).strip() if gender_match else "",
                evolutions=evolutions,
                wild_held_items=wild_held_items,
                abilities=abilities,
            )
    return species_by_constant


def load_hoenn_maps(repo_root: Path) -> dict[str, Path]:
    """Map MAP_* ids of Hoenn-region maps to their folders (Kanto maps are FRLG-only)."""
    hoenn_maps: dict[str, Path] = {}
    for map_json_path in (repo_root / "data/maps").glob("*/map.json"):
        map_data: dict = json.loads(map_json_path.read_text())
        if map_data.get("region", "REGION_HOENN") == "REGION_HOENN":
            hoenn_maps[map_data["id"]] = map_json_path.parent
    return hoenn_maps


def collect_item_supply(repo_root: Path, hoenn_maps: dict[str, Path], include_event_maps: bool) -> dict[str, ItemSupply]:
    """Count how many copies of each item one save can get.

    Finite: each item ball or hidden item in a map.json is one copy; each item a
    script gives (giveitem, finditem...) is one copy per script file, since gift
    scripts repeat the command in their branches but a flag lets it run once
    (the Space Center's Sun Stone appears twice but is one gift).
    Unlimited: marts and the Battle Frontier exchange.
    The Route 124 shard trader adds one stone per shard of its color.
    """
    supply: dict[str, ItemSupply] = {}

    def add(item_constant: str, amount: float, source: str) -> None:
        if item_constant != "ITEM_NONE":
            supply.setdefault(item_constant, ItemSupply()).add(amount, source)

    script_texts: list[tuple[str, str]] = []
    for map_folder in hoenn_maps.values():
        if map_folder.name.startswith(EVENT_TICKET_MAP_PREFIXES) and not include_event_maps:
            continue
        map_data: dict = json.loads((map_folder / "map.json").read_text())
        for object_event in map_data.get("object_events", []):
            item_constant: str = str(object_event.get("trainer_sight_or_berry_tree_id", ""))
            if item_constant.startswith("ITEM_"):
                add(item_constant, 1, f"item ball in {map_folder.name}")
        for background_event in map_data.get("bg_events", []):
            item_constant = str(background_event.get("item", ""))
            if item_constant.startswith("ITEM_"):
                add(item_constant, 1, f"hidden item in {map_folder.name}")
        for script_path in list(map_folder.glob("*.inc")) + list(map_folder.glob("*.pory")):
            script_texts.append((map_folder.name, script_path.read_text()))
    for script_path in (repo_root / "data/scripts").glob("*.inc"):
        if script_path.stem.endswith("_frlg") or script_path.name in EXCLUDED_SHARED_SCRIPT_NAMES:
            continue
        script_texts.append((f"data/scripts/{script_path.name}", script_path.read_text()))

    shard_trades: list[tuple[str, str]] = []
    for source_name, script_text in script_texts:
        for item_constant in sorted(set(FINITE_SCRIPT_ITEM_PATTERN.findall(script_text))):
            add(item_constant, 1, f"gift in {source_name}")
        for item_constant in sorted(set(UNLIMITED_SCRIPT_ITEM_PATTERN.findall(script_text))):
            add(item_constant, UNLIMITED, f"shop in {source_name}")
        shard_trades.extend(SHARD_TRADE_PATTERN.findall(script_text))
    for shard_constant, stone_constant in shard_trades:
        shard_count: float = supply[shard_constant].count if shard_constant in supply else 0
        if shard_count:
            add(stone_constant, shard_count, f"shard trade ({shard_constant}) on Route 124")
    return supply


def load_pickup_items(repo_root: Path) -> list[str]:
    """Items the Pickup ability can find after battles (sPickupTable)."""
    battle_text: str = (repo_root / "src/battle_script_commands.c").read_text()
    table_start: int = battle_text.find("sPickupTable[]")
    if table_start == -1:
        return []
    table_text: str = battle_text[table_start : battle_text.index("};", table_start)]
    return re.findall(r"\{\s*(ITEM_\w+)", table_text)


def load_key_items(repo_root: Path) -> set[str]:
    """Items in the Key Items pocket: an evolution uses them without using them up (Scroll of Darkness)."""
    items_text: str = (repo_root / "src/data/items.h").read_text()
    key_items: set[str] = set()
    item_matches: list[re.Match[str]] = list(re.finditer(r"^\s*\[(ITEM_\w+)\]\s*=", items_text, re.MULTILINE))
    for item_index, item_match in enumerate(item_matches):
        entry_end: int = item_matches[item_index + 1].start() if item_index + 1 < len(item_matches) else len(items_text)
        if ".pocket = POCKET_KEY_ITEMS" in items_text[item_match.end() : entry_end]:
            key_items.add(item_match.group(1))
    return key_items


def collect_wild_held_items(species_by_constant: dict[str, SpeciesInfo], wild_species: set[str]) -> dict[str, str]:
    """Map each item a catchable wild Pokemon can hold to one species that holds it.

    Example: wild Skarmory on Route 113 can hold a Metal Coat, so the Metal Coat counts
    as obtainable (by catching one or using Thief) even with no item ball for it.
    """
    holder_by_item: dict[str, str] = {}
    for species_constant in sorted(wild_species):
        species: SpeciesInfo | None = species_by_constant.get(species_constant)
        if species is None:
            continue
        for item_constant in species.wild_held_items:
            if item_constant != "ITEM_NONE":
                holder_by_item.setdefault(item_constant, species_constant)
    return holder_by_item


def drop_firered_branches(text: str) -> str:
    """Keep only the Emerald side of '#if defined(FIRERED) ... #else ... #endif' blocks."""
    kept_lines: list[str] = []
    in_firered_branch: bool = False
    for line in text.splitlines():
        stripped_line: str = line.strip()
        if stripped_line.startswith("#if defined(FIRERED)"):
            in_firered_branch = True
            continue
        if in_firered_branch and stripped_line.startswith(("#else", "#endif")):
            in_firered_branch = False
            continue
        if not in_firered_branch:
            kept_lines.append(line)
    return "\n".join(kept_lines)


def collect_hoenn_trades(repo_root: Path, hoenn_maps: dict[str, Path]) -> dict[str, str]:
    """Map each species received in an in-game trade to its trade id, for trades a Hoenn map runs.

    src/data/trade.h holds both games' trades; only the ones a Hoenn map script
    names (for example INGAME_TRADE_MEOWTH at the Battle Frontier) exist in Emerald.
    """
    trades_used_in_hoenn: set[str] = set()
    for map_folder in hoenn_maps.values():
        for script_path in list(map_folder.glob("*.inc")) + list(map_folder.glob("*.pory")):
            trades_used_in_hoenn.update(re.findall(r"\bINGAME_TRADE_\w+", script_path.read_text()))
    trade_text: str = drop_firered_branches((repo_root / "src/data/trade.h").read_text())
    trade_table_start: int = trade_text.index("sIngameTrades[]")
    trade_table_text: str = trade_text[trade_table_start : trade_text.index("\n};", trade_table_start)]
    trade_matches: list[re.Match[str]] = list(re.finditer(r"\[(INGAME_TRADE_\w+)\]\s*=", trade_table_text))
    trade_id_by_species: dict[str, str] = {}
    for trade_index, trade_match in enumerate(trade_matches):
        trade_id: str = trade_match.group(1)
        if trade_id not in trades_used_in_hoenn:
            continue
        entry_end: int = trade_matches[trade_index + 1].start() if trade_index + 1 < len(trade_matches) else len(trade_table_text)
        entry_text: str = trade_table_text[trade_match.end() : entry_end]
        species_match: re.Match[str] | None = re.search(r"\.species\s*=\s*(SPECIES_\w+)", entry_text)
        if species_match is not None:
            trade_id_by_species.setdefault(species_match.group(1), trade_id)
    return trade_id_by_species


def wild_rate_lookup(repo_root: Path, hoenn_maps: dict[str, Path]) -> dict[str, tuple[int, str]]:
    """Return each wild species' best slot rate (percent) and where it occurs."""
    wild_data: dict = json.loads((repo_root / "src/data/wild_encounters.json").read_text())
    group: dict = next(group for group in wild_data["wild_encounter_groups"] if group["label"] == "gWildMonHeaders")
    rates_by_type: dict[str, list[int]] = {field_data["type"]: field_data["encounter_rates"] for field_data in group["fields"]}
    best: dict[str, tuple[int, str]] = {}
    for encounter in group["encounters"]:
        if encounter["map"] not in hoenn_maps:
            continue
        for table_type, rates in rates_by_type.items():
            if table_type not in encounter:
                continue
            for slot_index, mon in enumerate(encounter[table_type]["mons"]):
                species_constant: str = mon["species"]
                rate: int = rates[slot_index]
                location: str = f"{encounter['map']} {table_type}"
                if species_constant not in best or rate > best[species_constant][0]:
                    best[species_constant] = (rate, location)
    return best


def find_ticket_opened_event_maps(hoenn_maps: dict[str, Path]) -> set[str]:
    """Event island prefixes whose ship flag a non-event Hoenn map script sets (so a ticket is given in game)."""
    opened_prefixes: set[str] = set()
    for map_folder in hoenn_maps.values():
        if map_folder.name.startswith(EVENT_TICKET_MAP_PREFIXES):
            continue
        for script_path in list(map_folder.glob("*.inc")) + list(map_folder.glob("*.pory")):
            script_text: str = script_path.read_text()
            for prefix, ship_flag in EVENT_MAP_SHIP_FLAGS.items():
                if re.search(rf"^\s*setflag\s+{ship_flag}\b", script_text, re.MULTILINE):
                    opened_prefixes.add(prefix)
    return opened_prefixes


def collect_legend_table_sources(repo_root: Path) -> dict[str, SourceRecord]:
    """Species from the Catch Them All roamer waves, mythical gifts and rift tables."""
    sources: dict[str, SourceRecord] = {}
    legends_path: Path = repo_root / "src/catch_them_all_legends.c"
    if not legends_path.exists():
        return sources
    legends_text: str = legends_path.read_text()
    for table_name, (kind, detail) in LEGEND_TABLES.items():
        table_match: re.Match[str] | None = re.search(rf"\b{table_name}\b[^=;]*=\s*\{{(.*?)\}};", legends_text, re.DOTALL)
        if table_match is None:
            continue
        for species_constant in re.findall(r"SPECIES_\w+", table_match.group(1)):
            if species_constant not in ("SPECIES_NONE", "SPECIES_EGG"):
                sources.setdefault(species_constant, SourceRecord(kind=kind, detail=detail))
    return sources


def collect_script_sources(repo_root: Path, hoenn_maps: dict[str, Path], include_event_maps: bool) -> dict[str, SourceRecord]:
    """Find gift, egg and static encounter species in Hoenn map scripts."""
    sources: dict[str, SourceRecord] = {}
    opened_event_maps: set[str] = find_ticket_opened_event_maps(hoenn_maps)
    for map_id, map_folder in hoenn_maps.items():
        is_event_map: bool = map_folder.name.startswith(EVENT_TICKET_MAP_PREFIXES)
        if is_event_map and not include_event_maps and not map_folder.name.startswith(tuple(opened_event_maps)):
            continue
        for script_path in list(map_folder.glob("*.inc")) + list(map_folder.glob("*.pory")):
            for command, species_constant in SCRIPT_SPECIES_PATTERN.findall(script_path.read_text()):
                kind: str = "event ticket" if is_event_map else ("gift" if command in ("givemon", "giveegg") else "static")
                sources.setdefault(species_constant, SourceRecord(kind=kind, detail=f"{command} in {map_folder.name}"))
    for species_constant, trade_id in collect_hoenn_trades(repo_root, hoenn_maps).items():
        sources.setdefault(species_constant, SourceRecord(kind="in-game trade", detail=trade_id))
    # The Lati roamer is one of two by the player's choice; the other is on Southern Island, so count only one here.
    lati_roamers: list[str] = re.findall(r"TryAddRoamer\((SPECIES_\w+)", (repo_root / "src/roamer.c").read_text())
    if lati_roamers:
        sources.setdefault(lati_roamers[0], SourceRecord(kind="roamer", detail="src/roamer.c (Latias or Latios)"))
    for species_constant, record in collect_legend_table_sources(repo_root).items():
        sources.setdefault(species_constant, record)
    # Starter choice: the Emerald side of each "IS_FRLG ? kanto : hoenn" define.
    starter_text: str = (repo_root / "src/starter_choose.c").read_text()
    for species_constant in re.findall(r"IS_FRLG \? SPECIES_\w+\s*:\s*(SPECIES_\w+)", starter_text):
        sources.setdefault(species_constant, SourceRecord(kind="gift", detail="starter choice"))
    # Feebas lives on special Route 119 fishing tiles, coded outside the JSON tables.
    for species_constant in re.findall(r"gWildFeebas\s*=\s*\{[^}]*?(SPECIES_\w+)", (repo_root / "src/wild_encounter.c").read_text()):
        sources.setdefault(species_constant, SourceRecord(kind="wild", detail="Route 119 Feebas tiles"))
    # TV-announced mass outbreaks.
    outbreak_path: Path = repo_root / "src/mass_outbreak.c"
    if outbreak_path.exists():
        for species_constant in set(re.findall(r"SPECIES_\w+", outbreak_path.read_text())):
            sources.setdefault(species_constant, SourceRecord(kind="wild", detail="mass outbreak"))
    return sources


REGIONAL_TOURIST_PATTERN: re.Pattern[str] = re.compile(r"\{\s*(TOURIST_\w+),\s*(SPECIES_\w+),\s*(SPECIES_\w+)\s*\}")


def add_regional_tourist_changes(repo_root: Path, species_by_constant: dict[str, SpeciesInfo], aliases: dict[str, str]) -> int:
    """Add the Lilycove Harbor tourists' form changes as extra evolutions; return how many were added.

    Example: the Galar tourist turns the player's own Meowth into Galarian Meowth, so
    SPECIES_MEOWTH gains a "REGIONAL_TOURIST" evolution to SPECIES_MEOWTH_GALAR.
    """
    trades_path: Path = repo_root / "src" / "catch_them_all_trades.c"
    if not trades_path.exists():
        return 0
    added: int = 0
    for tourist, from_species, to_species in REGIONAL_TOURIST_PATTERN.findall(trades_path.read_text()):
        source: SpeciesInfo | None = species_by_constant.get(canonical_species(from_species, aliases))
        if source is None:
            continue
        source.evolutions.append(Evolution(method="REGIONAL_TOURIST", parameter=tourist, target_species=canonical_species(to_species, aliases)))
        added += 1
    return added


def load_hoenn_locations(hoenn_maps: dict[str, Path]) -> set[str]:
    """MAP_* ids and MAPSEC_* sections of Hoenn maps, for location evolutions.

    Example: Leafeon evolves in MAP_PETALBURG_WOODS, Magnezone in MAPSEC_NEW_MAUVILLE.
    """
    locations: set[str] = set(hoenn_maps)
    for map_folder in hoenn_maps.values():
        map_data: dict = json.loads((map_folder / "map.json").read_text())
        if map_data.get("region_map_section"):
            locations.add(map_data["region_map_section"])
    return locations


def is_condition_met(condition: tuple[str, str, str], obtained: set[str], hoenn_locations: set[str]) -> bool:
    """Decide whether one non-item evolution condition can be satisfied in Hoenn.

    Item conditions (IF_HOLD_ITEM, IF_BAG_ITEM_COUNT) are handled by item_costs.
    """
    condition_name, value, _extra = condition
    if condition_name == "IF_REGION":
        return value == "REGION_HOENN"
    if condition_name == "IF_NOT_REGION":
        return value != "REGION_HOENN"
    if condition_name in ("IF_SPECIES_IN_PARTY", "IF_TRADE_PARTNER_SPECIES"):
        return value in obtained
    if condition_name in ("IF_IN_MAPSEC", "IF_IN_MAP"):
        return value in hoenn_locations  # a Kanto or other-region location does not count
    return True  # time, weather, friendship, moves, gender, stats: satisfiable by play


def item_costs(evolution: Evolution) -> list[tuple[str, int]]:
    """Items an evolution needs, with how many copies.

    Example: Dusclops holding a Reaper Cloth needs 1; Gimmighoul needs 999 Gimmighoul Coins in the bag.
    """
    costs: list[tuple[str, int]] = []
    if evolution.method == "EVO_ITEM":
        costs.append((evolution.parameter, 1))
    for condition_name, value, extra in evolution.conditions:
        if condition_name == "IF_HOLD_ITEM":
            costs.append((value, 1))
        elif condition_name == "IF_BAG_ITEM_COUNT":
            costs.append((value, int(extra) if extra.isdigit() else 1))
    return costs


def blocking_reason(evolution: Evolution, used_triggers: set[str], allow_trade: bool) -> str | None:
    """Return why an evolution method itself is blocked (items aside), or None if usable."""
    if evolution.method == "EVO_NONE":
        return "not an evolution"
    if evolution.method == "EVO_TRADE" and not allow_trade:
        return "needs trade"
    if evolution.method == "EVO_SCRIPT_TRIGGER" and evolution.parameter not in used_triggers:
        return f"script trigger {evolution.parameter} not placed"
    return None


def can_breed(species: SpeciesInfo, ditto_obtained: bool) -> bool:
    """Whether a species can produce an egg at the Day Care."""
    if not species.egg_groups or "EGG_GROUP_NO_EGGS_DISCOVERED" in species.egg_groups:
        return False
    if "EGG_GROUP_DITTO" in species.egg_groups:
        return False
    needs_ditto: bool = species.gender_ratio in ("MON_GENDERLESS", "MON_MALE")
    return ditto_obtained or not needs_ditto


@dataclass
class FixedPointResult:
    """Outcome of growing the obtained set: sources, blocked reasons and how limited items were spent."""

    obtained: dict[str, SourceRecord]
    blocked: dict[str, list[str]]
    item_uses: dict[str, list[str]]


def run_fixed_point(
    species_by_constant: dict[str, SpeciesInfo],
    seed_sources: dict[str, SourceRecord],
    supply: dict[str, ItemSupply],
    key_items: set[str],
    used_triggers: set[str],
    hoenn_locations: set[str],
    allow_trade: bool,
) -> FixedPointResult:
    """Grow the obtained set through evolution and breeding until it stops changing.

    Limited items are spent last and one copy per evolution: first everything
    reachable without them (unlimited items, breeding, other routes), then one
    limited-item evolution at a time. Example: with one Dawn Stone, Gallade
    evolves and Froslass is reported as blocked ("all 1 used").
    """
    pre_evolution: dict[str, str] = {}
    for species in species_by_constant.values():
        for evolution in species.evolutions:
            if evolution.method != "EVO_NONE":
                pre_evolution.setdefault(evolution.target_species, species.species_constant)

    def family_root(species_constant: str) -> str:
        while species_constant in pre_evolution:
            species_constant = pre_evolution[species_constant]
        return species_constant

    remaining: dict[str, float] = {item_constant: item_supply.count for item_constant, item_supply in supply.items()}
    item_uses: dict[str, list[str]] = {}
    obtained: dict[str, SourceRecord] = dict(seed_sources)

    def spendable_costs(evolution: Evolution) -> list[tuple[str, int]]:
        """Costs that use up a limited item (key items and unlimited items cost nothing)."""
        return [
            (item_constant, amount) for item_constant, amount in item_costs(evolution)
            if item_constant not in key_items and remaining.get(item_constant, 0) != UNLIMITED
        ]

    def is_usable(evolution: Evolution) -> bool:
        """Method allowed, conditions met and enough of every item left."""
        if blocking_reason(evolution, used_triggers, allow_trade) is not None:
            return False
        if not all(is_condition_met(condition, set(obtained), hoenn_locations) for condition in evolution.conditions):
            return False
        return all(remaining.get(item_constant, 0) >= (amount if item_constant not in key_items else 1)
                   for item_constant, amount in item_costs(evolution))

    def grow_without_limited_items() -> None:
        changed: bool = True
        while changed:
            changed = False
            for species_constant in list(obtained):
                species: SpeciesInfo | None = species_by_constant.get(species_constant)
                if species is None:
                    continue
                for evolution in species.evolutions:
                    if evolution.target_species in obtained or spendable_costs(evolution) or not is_usable(evolution):
                        continue
                    obtained[evolution.target_species] = SourceRecord(kind="evolution", detail=f"{evolution.method} from {species_constant}")
                    changed = True
                ditto_obtained: bool = "SPECIES_DITTO" in obtained
                if can_breed(species, ditto_obtained):
                    offspring: list[str] = []
                    current: str = species_constant
                    while current in pre_evolution:
                        current = pre_evolution[current]
                        offspring.append(current)
                    root: str = family_root(species_constant)
                    if root == "SPECIES_NIDORAN_F":
                        offspring.append("SPECIES_NIDORAN_M")
                    if root == "SPECIES_ILLUMISE":
                        offspring.append("SPECIES_VOLBEAT")
                    if root == "SPECIES_VOLBEAT":
                        offspring.append("SPECIES_ILLUMISE")
                    for offspring_constant in offspring:
                        if offspring_constant not in obtained:
                            obtained[offspring_constant] = SourceRecord(kind="breeding", detail=f"egg from {species_constant}")
                            changed = True
                if species_constant == "SPECIES_MANAPHY" and "SPECIES_PHIONE" not in obtained:
                    obtained["SPECIES_PHIONE"] = SourceRecord(kind="breeding", detail="egg from SPECIES_MANAPHY")
                    changed = True

    while True:
        grow_without_limited_items()
        # Hand out limited items in National Dex order, so the report is stable.
        candidates: list[tuple[int, str, str, Evolution]] = []
        for species_constant in obtained:
            species = species_by_constant.get(species_constant)
            if species is None:
                continue
            for evolution in species.evolutions:
                if evolution.target_species not in obtained and spendable_costs(evolution) and is_usable(evolution):
                    target: SpeciesInfo | None = species_by_constant.get(evolution.target_species)
                    candidates.append((target.national_dex_number if target else 0, evolution.target_species, species_constant, evolution))
        if not candidates:
            break
        _dex_number, _target_constant, species_constant, evolution = min(candidates, key=lambda candidate: candidate[:3])
        for item_constant, amount in spendable_costs(evolution):
            remaining[item_constant] -= amount
            item_uses.setdefault(item_constant, []).append(evolution.target_species)
        obtained[evolution.target_species] = SourceRecord(kind="evolution", detail=f"{evolution.method} from {species_constant}")

    blocked: dict[str, list[str]] = {}
    for species_constant in obtained:
        species = species_by_constant.get(species_constant)
        if species is None:
            continue
        for evolution in species.evolutions:
            if evolution.target_species in obtained:
                continue
            reasons: list[str] = []
            method_reason: str | None = blocking_reason(evolution, used_triggers, allow_trade)
            if method_reason == "not an evolution":
                continue
            if method_reason is not None:
                reasons.append(method_reason)
            for item_constant, amount in item_costs(evolution):
                total: float = supply[item_constant].count if item_constant in supply else 0
                if total == 0:
                    reasons.append(f"item {item_constant} not obtainable")
                elif item_constant not in key_items and remaining.get(item_constant, 0) < amount:
                    used_by: list[str] = item_uses.get(item_constant, [])
                    detail: str = f", used by {', '.join(used_by)}" if used_by else ""
                    reasons.append(f"item {item_constant}: only {int(total)} in game, needs {amount}{detail}")
            unmet: list[tuple[str, str, str]] = [condition for condition in evolution.conditions if not is_condition_met(condition, set(obtained), hoenn_locations)]
            if unmet:
                reasons.append("condition " + ", ".join(f"{name} {value}" for name, value, _extra in unmet))
            blocked.setdefault(evolution.target_species, []).append("; ".join(dict.fromkeys(reasons)) or "unknown")
    return FixedPointResult(obtained=obtained, blocked=blocked, item_uses=item_uses)


def load_species_names(pokeapi_folder: Path) -> tuple[dict[int, str], set[int], set[int]]:
    """Load English names and legendary / mythical dex numbers from PokeAPI CSVs."""
    names: dict[int, str] = {}
    legendary: set[int] = set()
    mythical: set[int] = set()
    names_path: Path = pokeapi_folder / "pokemon_species_names.csv"
    if names_path.exists():
        for row in csv.DictReader(names_path.open()):
            if row["local_language_id"] == "9":
                names[int(row["pokemon_species_id"])] = row["name"]
    species_path: Path = pokeapi_folder / "pokemon_species.csv"
    if species_path.exists():
        for row in csv.DictReader(species_path.open()):
            dex_number: int = int(row["id"])
            if row["is_legendary"] == "1":
                legendary.add(dex_number)
            if row["is_mythical"] == "1":
                mythical.add(dex_number)
    return names, legendary, mythical


GIMMIGHOUL_FORMS: tuple[str, ...] = ("SPECIES_GIMMIGHOUL", "SPECIES_GIMMIGHOUL_CHEST", "SPECIES_GIMMIGHOUL_ROAMING")


def main() -> int:
    """Run the checker and print the report; exit 1 if coverage is incomplete."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path("."), help="expansion repo root")
    parser.add_argument("--pokeapi", type=Path, default=Path(__file__).parent / "data", help="folder with PokeAPI CSVs")
    parser.add_argument("--allow-trade-evolutions", action="store_true", help="count trade evolutions (trade NPC or self-trade)")
    parser.add_argument("--include-event-maps", action="store_true", help="count event-ticket islands (Birth Island, Navel Rock, ...)")
    parser.add_argument("--starter", default=DEFAULT_STARTER, type=str.upper, choices=STARTER_NAMES,
                        help=f"the starter this save picks; the other two count only if they have another source (default {DEFAULT_STARTER})")
    parser.add_argument("--json", type=Path, help="also write the full result as JSON here")
    arguments: argparse.Namespace = parser.parse_args()

    repo_root: Path = arguments.repo.resolve()
    dex_numbers: dict[str, int] = parse_national_dex_numbers(repo_root)
    aliases: dict[str, str] = load_species_aliases(repo_root)
    species_by_constant: dict[str, SpeciesInfo] = parse_species_info(repo_root, dex_numbers, aliases)
    hoenn_maps: dict[str, Path] = load_hoenn_maps(repo_root)
    supply: dict[str, ItemSupply] = collect_item_supply(repo_root, hoenn_maps, arguments.include_event_maps)
    key_items: set[str] = load_key_items(repo_root)
    used_triggers: set[str] = set(re.findall(r"EVO_TRIGGER_\w+", "".join(p.read_text() for p in (repo_root / "data").rglob("*.inc"))))

    # Wild data names aliases (SPECIES_SHELLOS); keep each entry's best slot.
    wild_best: dict[str, tuple[int, str]] = {}
    for species_constant, (rate, location) in wild_rate_lookup(repo_root, hoenn_maps).items():
        entry_constant: str = canonical_species(species_constant, aliases)
        if entry_constant not in wild_best or rate > wild_best[entry_constant][0]:
            wild_best[entry_constant] = (rate, location)

    # Renewable items: held by catchable wild Pokemon, or found by a wild Pokemon with Pickup.
    holder_by_wild_held_item: dict[str, str] = collect_wild_held_items(species_by_constant, set(wild_best))
    wild_held_only_items: list[str] = sorted(item for item in holder_by_wild_held_item if item not in supply)
    for item_constant, holder in holder_by_wild_held_item.items():
        supply.setdefault(item_constant, ItemSupply()).add(UNLIMITED, f"held by wild {holder}")
    # Catch Them All: every wild Gimmighoul beaten or caught drops coins (src/battle_setup.c).
    gimmighoul_forms: list[str] = [form for form in GIMMIGHOUL_FORMS if form in wild_best]
    if gimmighoul_forms:
        supply.setdefault("ITEM_GIMMIGHOUL_COIN", ItemSupply()).add(UNLIMITED, f"dropped by wild {gimmighoul_forms[0]}")
    pickup_holders: list[str] = sorted(
        species_constant for species_constant in wild_best
        if species_constant in species_by_constant and "ABILITY_PICKUP" in species_by_constant[species_constant].abilities
    )
    if pickup_holders:
        for item_constant in load_pickup_items(repo_root):
            supply.setdefault(item_constant, ItemSupply()).add(UNLIMITED, f"Pickup ({pickup_holders[0]})")

    seed_sources: dict[str, SourceRecord] = {
        species_constant: SourceRecord(kind="wild", detail=f"{rate}% {location}")
        for species_constant, (rate, location) in wild_best.items()
    }
    chosen_starter: str = f"SPECIES_{arguments.starter}"
    for species_constant, record in collect_script_sources(repo_root, hoenn_maps, arguments.include_event_maps).items():
        if record.detail == "starter choice" and species_constant not in (chosen_starter, f"{chosen_starter}_STARTER"):
            continue  # one save gets one starter
        seed_sources.setdefault(canonical_species(species_constant, aliases), record)

    add_regional_tourist_changes(repo_root, species_by_constant, aliases)
    result: FixedPointResult = run_fixed_point(
        species_by_constant, seed_sources, supply, key_items, used_triggers, load_hoenn_locations(hoenn_maps),
        arguments.allow_trade_evolutions,
    )
    obtained: dict[str, SourceRecord] = result.obtained
    blocked: dict[str, list[str]] = result.blocked

    names, legendary, mythical = load_species_names(arguments.pokeapi)
    dex_source: dict[int, SourceRecord] = {}
    for species_constant, record in obtained.items():
        species: SpeciesInfo | None = species_by_constant.get(species_constant)
        if species and 1 <= species.national_dex_number <= 1025:
            dex_source.setdefault(species.national_dex_number, record)
    dex_blocked: dict[int, set[str]] = {}
    for species_constant, reasons in blocked.items():
        species = species_by_constant.get(species_constant)
        if species and species.national_dex_number not in dex_source:
            dex_blocked.setdefault(species.national_dex_number, set()).update(reasons)

    missing: list[int] = [dex for dex in range(1, 1026) if dex not in dex_source]
    count_by_kind: dict[str, int] = {}
    for record in dex_source.values():
        count_by_kind[record.kind] = count_by_kind.get(record.kind, 0) + 1
    # A 1% hunt: rerun without the 1% slots; what drops out has no other route. Evolving and breeding
    # both count: Armaldo is 1% but Anorith is 30%, and Riolu is 1% but breeding a 5% Lucario works.
    hunt_free_seeds: dict[str, SourceRecord] = {
        species_constant: record for species_constant, record in seed_sources.items()
        if not (record.kind == "wild" and species_constant in wild_best and wild_best[species_constant][0] <= 1)
    }
    hunt_free: FixedPointResult = run_fixed_point(
        species_by_constant, hunt_free_seeds, supply, key_items, used_triggers, load_hoenn_locations(hoenn_maps),
        arguments.allow_trade_evolutions,
    )
    rare_only: list[str] = [
        f"{names.get(species_by_constant[c].national_dex_number, c)} ({wild_best[c][0]}% {wild_best[c][1]})"
        for c in obtained
        if c in wild_best and wild_best[c][0] <= 1 and c not in hunt_free.obtained and c in species_by_constant
    ]

    def label(dex_number: int) -> str:
        tag: str = " [mythical]" if dex_number in mythical else (" [legendary]" if dex_number in legendary else "")
        return f"#{dex_number:04d} {names.get(dex_number, '?')}{tag}"

    print(f"Obtainable: {len(dex_source)} / 1025")
    print("By first source found: " + ", ".join(f"{kind} {count}" for kind, count in sorted(count_by_kind.items(), key=lambda kv: -kv[1])))
    print(f"Options: trade evolutions {'on' if arguments.allow_trade_evolutions else 'off'}, "
          f"event-ticket islands {'on' if arguments.include_event_maps else 'off'}, starter {arguments.starter.title()}")
    print(f"\nBlocked by an evolution requirement ({len(dex_blocked)}):")
    for dex_number in sorted(dex_blocked):
        print(f"  {label(dex_number)}: {' OR '.join(sorted(dex_blocked[dex_number]))}")
    no_source: list[int] = [dex for dex in missing if dex not in dex_blocked]
    print(f"\nNo source at all ({len(no_source)}):")
    print("  " + ", ".join(label(dex) for dex in no_source))
    print(f"\nOnly source is a 1% wild slot ({len(rare_only)}): " + ", ".join(sorted(rare_only)))
    limited_items: list[str] = sorted(
        item_constant for item_constant in result.item_uses if supply[item_constant].count != UNLIMITED
    )
    print(f"\nLimited evolution items used ({len(limited_items)}):")
    for item_constant in limited_items:
        uses: list[str] = result.item_uses[item_constant]
        print(f"  {item_constant}: {len(uses)} of {int(supply[item_constant].count)} used by {', '.join(uses)}"
              f" (from {'; '.join(supply[item_constant].sources)})")
    print(f"\nItems whose only source is a wild Pokemon's held item ({len(wild_held_only_items)}): "
          + ", ".join(f"{item} ({holder_by_wild_held_item[item]})" for item in wild_held_only_items))

    if arguments.json:
        arguments.json.write_text(json.dumps({
            "obtainable_count": len(dex_source),
            "sources": {label(dex): vars(record) for dex, record in sorted(dex_source.items())},
            "blocked": {label(dex): sorted(reasons) for dex, reasons in sorted(dex_blocked.items())},
            "no_source": [label(dex) for dex in no_source],
            "wild_held_only_items": {item: holder_by_wild_held_item[item] for item in wild_held_only_items},
            "limited_item_uses": {
                item_constant: {"supply": int(supply[item_constant].count), "used_by": result.item_uses[item_constant],
                                "sources": supply[item_constant].sources}
                for item_constant in limited_items
            },
        }, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
