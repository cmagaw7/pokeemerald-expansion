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
    * Items: Hoenn map items, gifts and marts, shared Emerald scripts, and
      items held by catchable wild Pokemon (taken with Thief or Covet)
    * Breeding at the Day Care (earlier stages of any breedable family member)

Run from the repo root:
    python3 tools/coverage_checker/coverage_checker.py
    python3 tools/coverage_checker/coverage_checker.py --allow-trade-evolutions
"""

from __future__ import annotations

import argparse
import csv
import json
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

# Shared scripts that are not Emerald item sources: the debug menu and FireRed-only scripts (*_frlg.inc).
EXCLUDED_SHARED_SCRIPT_NAMES: tuple[str, ...] = ("debug.inc",)

SCRIPT_SPECIES_PATTERN: re.Pattern[str] = re.compile(
    r"^\s*(givemon|giveegg|setwildbattle|seteventmon)\s+(SPECIES_\w+)", re.MULTILINE
)
ITEM_SOURCE_PATTERN: re.Pattern[str] = re.compile(
    r"^\s*(?:giveitem|finditem|additem|giveitem_msg|\.2byte)\s+(ITEM_\w+)", re.MULTILINE
)
SPECIES_BLOCK_PATTERN: re.Pattern[str] = re.compile(r"^\s*\[(SPECIES_\w+)\]\s*=", re.MULTILINE)


@dataclass
class Evolution:
    """One evolution entry: method, its parameter, the target and any conditions."""

    method: str
    parameter: str
    target_species: str
    conditions: list[tuple[str, str]] = field(default_factory=list)


@dataclass
class SpeciesInfo:
    """The fields of one species entry that coverage depends on."""

    species_constant: str
    national_dex_number: int
    egg_groups: list[str]
    gender_ratio: str
    evolutions: list[Evolution]
    wild_held_items: list[str] = field(default_factory=list)


@dataclass
class SourceRecord:
    """Why a species is obtainable: the first source found and its detail."""

    kind: str
    detail: str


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
    conditions: list[tuple[str, str]] = []
    conditions_index: int = entry_text.find("CONDITIONS(")
    head: str = entry_text
    if conditions_index != -1:
        head = entry_text[:conditions_index]
        conditions_text: str = extract_balanced(entry_text, conditions_index + len("CONDITIONS"))
        for condition_text in split_top_level_braces(conditions_text):
            parts: list[str] = [part.strip() for part in condition_text.split(",")]
            conditions.append((parts[0], parts[1] if len(parts) > 1 else ""))
    parts: list[str] = [part.strip() for part in head.split(",") if part.strip()]
    if len(parts) < 3:
        return None
    return Evolution(method=parts[0], parameter=parts[1], target_species=parts[2], conditions=conditions)


def parse_species_info(repo_root: Path, dex_numbers: dict[str, int]) -> dict[str, SpeciesInfo]:
    """Parse every species entry in the gen_*_families.h files."""
    species_by_constant: dict[str, SpeciesInfo] = {}
    for header_path in sorted((repo_root / "src/data/pokemon/species_info").glob("gen_*_families.h")):
        text: str = header_path.read_text()
        block_starts: list[re.Match[str]] = list(SPECIES_BLOCK_PATTERN.finditer(text))
        for block_index, block_match in enumerate(block_starts):
            block_end: int = block_starts[block_index + 1].start() if block_index + 1 < len(block_starts) else len(text)
            block: str = text[block_match.end() : block_end]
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
                        evolutions.append(evolution)
            wild_held_items: list[str] = re.findall(r"\.item(?:Common|Rare)\s*=\s*(ITEM_\w+)", block)
            species_constant: str = block_match.group(1)
            species_by_constant[species_constant] = SpeciesInfo(
                species_constant=species_constant,
                national_dex_number=dex_numbers.get(dex_match.group(1), 0),
                egg_groups=egg_groups,
                gender_ratio=gender_match.group(1).strip() if gender_match else "",
                evolutions=evolutions,
                wild_held_items=wild_held_items,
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


def collect_obtainable_items(repo_root: Path, hoenn_maps: dict[str, Path]) -> set[str]:
    """Collect items the player can get: map item balls, hidden items, gifts and marts."""
    items: set[str] = set()
    for map_folder in hoenn_maps.values():
        map_json_text: str = (map_folder / "map.json").read_text()
        items.update(re.findall(r"\"(ITEM_\w+)\"", map_json_text))
        for script_path in list(map_folder.glob("*.inc")) + list(map_folder.glob("*.pory")):
            items.update(ITEM_SOURCE_PATTERN.findall(script_path.read_text()))
    for script_path in (repo_root / "data/scripts").glob("*.inc"):
        if script_path.stem.endswith("_frlg") or script_path.name in EXCLUDED_SHARED_SCRIPT_NAMES:
            continue
        items.update(ITEM_SOURCE_PATTERN.findall(script_path.read_text()))
    items.discard("ITEM_NONE")
    return items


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


def collect_script_sources(repo_root: Path, hoenn_maps: dict[str, Path], include_event_maps: bool) -> dict[str, SourceRecord]:
    """Find gift, egg and static encounter species in Hoenn map scripts."""
    sources: dict[str, SourceRecord] = {}
    for map_id, map_folder in hoenn_maps.items():
        is_event_map: bool = map_folder.name.startswith(EVENT_TICKET_MAP_PREFIXES)
        if is_event_map and not include_event_maps:
            continue
        for script_path in list(map_folder.glob("*.inc")) + list(map_folder.glob("*.pory")):
            for command, species_constant in SCRIPT_SPECIES_PATTERN.findall(script_path.read_text()):
                kind: str = "event ticket" if is_event_map else ("gift" if command in ("givemon", "giveegg") else "static")
                sources.setdefault(species_constant, SourceRecord(kind=kind, detail=f"{command} in {map_folder.name}"))
    for species_constant, trade_id in collect_hoenn_trades(repo_root, hoenn_maps).items():
        sources.setdefault(species_constant, SourceRecord(kind="in-game trade", detail=trade_id))
    for species_constant in re.findall(r"TryAddRoamer\((SPECIES_\w+)", (repo_root / "src/roamer.c").read_text()):
        sources.setdefault(species_constant, SourceRecord(kind="roamer", detail="src/roamer.c"))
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


def is_condition_met(condition: tuple[str, str], obtained: set[str], items: set[str], used_triggers: set[str]) -> bool:
    """Decide whether one evolution condition can be satisfied in Hoenn."""
    condition_name, value = condition
    if condition_name == "IF_REGION":
        return value == "REGION_HOENN"
    if condition_name == "IF_NOT_REGION":
        return value != "REGION_HOENN"
    if condition_name in ("IF_HOLD_ITEM", "IF_BAG_ITEM_COUNT"):
        return value in items
    if condition_name in ("IF_SPECIES_IN_PARTY", "IF_TRADE_PARTNER_SPECIES"):
        return value in obtained
    if condition_name in ("IF_IN_MAPSEC", "IF_IN_MAP"):
        return False  # location evolutions need a Hoenn map assigned first
    return True  # time, weather, friendship, moves, gender, stats: satisfiable by play


def blocking_reason(evolution: Evolution, items: set[str], used_triggers: set[str], allow_trade: bool) -> str | None:
    """Return why an evolution method itself is blocked, or None if usable."""
    if evolution.method == "EVO_NONE":
        return "not an evolution"
    if evolution.method == "EVO_TRADE" and not allow_trade:
        return "needs trade"
    if evolution.method == "EVO_ITEM" and evolution.parameter not in items:
        return f"item {evolution.parameter} not obtainable"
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


def run_fixed_point(
    species_by_constant: dict[str, SpeciesInfo],
    seed_sources: dict[str, SourceRecord],
    items: set[str],
    used_triggers: set[str],
    allow_trade: bool,
) -> tuple[dict[str, SourceRecord], dict[str, list[str]]]:
    """Grow the obtained set through evolution and breeding until it stops changing.

    Returns the obtained species with their source, plus blocked reasons for
    species reachable only through an unusable evolution.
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

    obtained: dict[str, SourceRecord] = dict(seed_sources)
    blocked: dict[str, list[str]] = {}
    changed: bool = True
    while changed:
        changed = False
        for species_constant in list(obtained):
            species: SpeciesInfo | None = species_by_constant.get(species_constant)
            if species is None:
                continue
            for evolution in species.evolutions:
                if evolution.target_species in obtained:
                    continue
                reason: str | None = blocking_reason(evolution, items, used_triggers, allow_trade)
                unmet: list[tuple[str, str]] = [c for c in evolution.conditions if not is_condition_met(c, set(obtained), items, used_triggers)]
                if reason is None and not unmet:
                    obtained[evolution.target_species] = SourceRecord(kind="evolution", detail=f"{evolution.method} from {species_constant}")
                    changed = True
                elif reason != "not an evolution":
                    blocked.setdefault(evolution.target_species, []).append(
                        reason or "condition " + ", ".join(f"{name} {value}" for name, value in unmet)
                    )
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
    return obtained, blocked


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


def main() -> int:
    """Run the checker and print the report; exit 1 if coverage is incomplete."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path("."), help="expansion repo root")
    parser.add_argument("--pokeapi", type=Path, default=Path(__file__).parent / "data", help="folder with PokeAPI CSVs")
    parser.add_argument("--allow-trade-evolutions", action="store_true", help="count trade evolutions (trade NPC or self-trade)")
    parser.add_argument("--include-event-maps", action="store_true", help="count event-ticket islands (Birth Island, Navel Rock, ...)")
    parser.add_argument("--json", type=Path, help="also write the full result as JSON here")
    arguments: argparse.Namespace = parser.parse_args()

    repo_root: Path = arguments.repo.resolve()
    dex_numbers: dict[str, int] = parse_national_dex_numbers(repo_root)
    species_by_constant: dict[str, SpeciesInfo] = parse_species_info(repo_root, dex_numbers)
    hoenn_maps: dict[str, Path] = load_hoenn_maps(repo_root)
    items: set[str] = collect_obtainable_items(repo_root, hoenn_maps)
    used_triggers: set[str] = set(re.findall(r"EVO_TRIGGER_\w+", "".join(p.read_text() for p in (repo_root / "data").rglob("*.inc"))))
    wild_best: dict[str, tuple[int, str]] = wild_rate_lookup(repo_root, hoenn_maps)

    holder_by_wild_held_item: dict[str, str] = collect_wild_held_items(species_by_constant, set(wild_best))
    wild_held_only_items: list[str] = sorted(set(holder_by_wild_held_item) - items)
    items.update(holder_by_wild_held_item)

    seed_sources: dict[str, SourceRecord] = {
        species_constant: SourceRecord(kind="wild", detail=f"{rate}% {location}")
        for species_constant, (rate, location) in wild_best.items()
    }
    for species_constant, record in collect_script_sources(repo_root, hoenn_maps, arguments.include_event_maps).items():
        seed_sources.setdefault(species_constant, record)

    obtained, blocked = run_fixed_point(species_by_constant, seed_sources, items, used_triggers, arguments.allow_trade_evolutions)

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
    rare_only: list[str] = [
        f"{names.get(species_by_constant[c].national_dex_number, c)} ({wild_best[c][0]}% {wild_best[c][1]})"
        for c, record in obtained.items()
        if record.kind == "wild" and c in wild_best and wild_best[c][0] <= 1 and c in species_by_constant
    ]

    def label(dex_number: int) -> str:
        tag: str = " [mythical]" if dex_number in mythical else (" [legendary]" if dex_number in legendary else "")
        return f"#{dex_number:04d} {names.get(dex_number, '?')}{tag}"

    print(f"Obtainable: {len(dex_source)} / 1025")
    print("By first source found: " + ", ".join(f"{kind} {count}" for kind, count in sorted(count_by_kind.items(), key=lambda kv: -kv[1])))
    print(f"Options: trade evolutions {'on' if arguments.allow_trade_evolutions else 'off'}, event-ticket islands {'on' if arguments.include_event_maps else 'off'}")
    print(f"\nBlocked by an evolution requirement ({len(dex_blocked)}):")
    for dex_number in sorted(dex_blocked):
        print(f"  {label(dex_number)}: {'; '.join(sorted(dex_blocked[dex_number]))}")
    no_source: list[int] = [dex for dex in missing if dex not in dex_blocked]
    print(f"\nNo source at all ({len(no_source)}):")
    print("  " + ", ".join(label(dex) for dex in no_source))
    print(f"\nOnly source is a 1% wild slot ({len(rare_only)}): " + ", ".join(sorted(rare_only)))
    print(f"\nItems whose only source is a wild Pokemon's held item ({len(wild_held_only_items)}): "
          + ", ".join(f"{item} ({holder_by_wild_held_item[item]})" for item in wild_held_only_items))

    if arguments.json:
        arguments.json.write_text(json.dumps({
            "obtainable_count": len(dex_source),
            "sources": {label(dex): vars(record) for dex, record in sorted(dex_source.items())},
            "blocked": {label(dex): sorted(reasons) for dex, reasons in sorted(dex_blocked.items())},
            "no_source": [label(dex) for dex in no_source],
            "wild_held_only_items": {item: holder_by_wild_held_item[item] for item in wild_held_only_items},
        }, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
