"""Turn the Placement table into src/data/wild_encounters.json.

The Placement table (docs/design/Placement table.md) is the source of truth for wild encounters.
Each cell lists species in slot order, most common first, separated by commas:

    Land (12):      Zigzagoon, Wurmple, Zigzagoon, ...           12 names
    Surf (5):       Tentacool, Wingull, ...                       5 names
    Fishing:        old rod 2 / good rod 3 / super rod 5          e.g. "Magikarp, Tentacool / Magikarp, ... / ..."
    Rock Smash (5): Geodude, Nosepass, ...                        5 names

"none" means the area has no table of that kind; an empty cell leaves that table as it is in the JSON.
A name is the English species name ("Mr. Mime", "Nidoran♀") or a SPECIES_ constant for a form.
Encounter rates stay as they are in the JSON. Levels are vanilla Emerald's (frozen in
tools/placement/data/vanilla_levels.json) times LEVEL_SCALE, rounded: the difficulty branch's scale.

Usage:
    python3 tools/placement/generate_encounters.py              write the JSON from the table
    python3 tools/placement/generate_encounters.py --check      exit 1 if the JSON is out of date
    python3 tools/placement/generate_encounters.py --fill-table write the JSON's species into the table
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
TABLE_PATH: Path = REPO_ROOT / "docs/design/Placement table.md"
ENCOUNTERS_PATH: Path = REPO_ROOT / "src/data/wild_encounters.json"
NAMES_PATH: Path = REPO_ROOT / "tools/coverage_checker/data/pokemon_species_names.csv"
MAIN_GROUP_LABEL: str = "gWildMonHeaders"

# Table column -> (JSON table key, slots per group). Fishing is one JSON table split into three rod groups.
COLUMN_TABLES: dict[str, tuple[str, list[int]]] = {
    "land": ("land_mons", [12]),
    "surf": ("water_mons", [5]),
    "fishing": ("fishing_mons", [2, 3, 5]),
    "rock smash": ("rock_smash_mons", [5]),
}
GROUP_SEPARATOR: str = " / "
VANILLA_LEVELS_PATH: Path = REPO_ROOT / "tools/placement/data/vanilla_levels.json"
# Every wild level is vanilla x LEVEL_SCALE (rounded), the same factor as trainers (docs/design/Design.md, Difficulty).
LEVEL_SCALE: float = 1.14


@dataclass
class TableRow:
    """One area row of the Placement table and where it sits in the file."""

    line_index: int
    cells: list[str]
    area_name: str
    map_id: str


class PlacementError(Exception):
    """A table cell that cannot be turned into encounters."""


def area_to_map_id(area_name: str) -> str:
    """Turn 'Route 101' or 'Granite Cave 1F' into MAP_ROUTE101 / MAP_GRANITE_CAVE_1F."""
    map_id: str = "MAP_" + re.sub(r"[^A-Z0-9]+", "_", area_name.upper()).strip("_")
    return re.sub(r"ROUTE_(\d)", r"ROUTE\1", map_id)


def load_species_lookup() -> tuple[dict[str, str], dict[str, str]]:
    """Return (normalised English name -> SPECIES_ constant, SPECIES_ constant -> English name) for base species."""
    pokedex_header: str = (REPO_ROOT / "include/constants/pokedex.h").read_text()
    enum_body: str = pokedex_header.split("enum NationalDexOrder", 1)[1].split("};", 1)[0]
    dex_constants: list[str] = re.findall(r"^\s*(NATIONAL_DEX_\w+)\s*,", enum_body, re.MULTILINE)
    species_header: str = (REPO_ROOT / "include/constants/species.h").read_text()
    species_constants: set[str] = set(re.findall(r"^\s*(SPECIES_\w+)\s*=", species_header, re.MULTILINE))
    english_names: dict[int, str] = {}
    for row in csv.DictReader(NAMES_PATH.open(encoding="utf-8")):
        if row["local_language_id"] == "9":
            english_names[int(row["pokemon_species_id"])] = row["name"]
    constant_by_name: dict[str, str] = {}
    name_by_constant: dict[str, str] = {}
    for dex_number, dex_constant in enumerate(dex_constants):
        species_constant: str = "SPECIES_" + dex_constant.removeprefix("NATIONAL_DEX_")
        if dex_number == 0 or species_constant not in species_constants or dex_number not in english_names:
            continue
        constant_by_name[normalise_name(english_names[dex_number])] = species_constant
        name_by_constant[species_constant] = english_names[dex_number]
    for constant in species_constants:
        constant_by_name.setdefault(normalise_name(constant), constant)
    return constant_by_name, name_by_constant


def normalise_name(name: str) -> str:
    """Case- and punctuation-insensitive key, so 'mr mime' and 'Mr. Mime' match."""
    return re.sub(r"[^a-z0-9♀♂]", "", name.lower())


def read_table() -> tuple[list[str], list[str], list[TableRow]]:
    """Read the table file: all lines, the header cells and one row per area."""
    lines: list[str] = TABLE_PATH.read_text(encoding="utf-8").splitlines()
    header: list[str] = []
    rows: list[TableRow] = []
    for line_index, line in enumerate(lines):
        if not line.startswith("| "):
            continue
        cells: list[str] = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] == "Area":
            header = cells
        elif header and not set(cells[0]) <= {"-", " "}:
            rows.append(TableRow(line_index, cells, cells[0], area_to_map_id(cells[0])))
    if not header:
        raise PlacementError("no '| Area |' header row in the Placement table")
    return lines, header, rows


def column_indexes(header: list[str]) -> dict[str, int]:
    """Find each encounter column by its header text (e.g. 'Land (12, by rate)' -> land)."""
    indexes: dict[str, int] = {}
    for index, title in enumerate(header):
        for column in COLUMN_TABLES:
            if title.lower().startswith(column):
                indexes[column] = index
    missing: list[str] = [column for column in COLUMN_TABLES if column not in indexes]
    if missing:
        raise PlacementError(f"Placement table header has no column for: {', '.join(missing)}")
    return indexes


def parse_cell(cell: str, group_sizes: list[int], constant_by_name: dict[str, str], where: str) -> list[str] | None:
    """Species constants for one cell in slot order, None for an empty cell, [] for 'none'."""
    if not cell:
        return None
    if cell.lower() == "none":
        return []
    groups: list[str] = [group.strip() for group in cell.split("/")]
    if len(groups) != len(group_sizes):
        raise PlacementError(f"{where}: expected {len(group_sizes)} groups separated by '/', found {len(groups)}")
    species: list[str] = []
    for group, size in zip(groups, group_sizes):
        names: list[str] = [name.strip() for name in group.split(",") if name.strip()]
        if len(names) != size:
            raise PlacementError(f"{where}: expected {size} species, found {len(names)} in '{group}'")
        for name in names:
            constant: str | None = constant_by_name.get(normalise_name(name))
            if constant is None:
                raise PlacementError(f"{where}: unknown species '{name}'")
            species.append(constant)
    return species


def format_cell(constants: list[str], group_sizes: list[int], name_by_constant: dict[str, str]) -> str:
    """Write species constants back as a table cell, using English names where one exists."""
    names: list[str] = [name_by_constant.get(constant, constant) for constant in constants]
    groups: list[str] = []
    start: int = 0
    for size in group_sizes:
        groups.append(", ".join(names[start : start + size]))
        start += size
    return GROUP_SEPARATOR.join(groups)


def scaled_level(vanilla_level: int) -> int:
    """A vanilla level times LEVEL_SCALE, rounded half up, kept between 1 and 100."""
    return max(1, min(100, int(vanilla_level * LEVEL_SCALE + 0.5)))


def apply_level_scale(encounters: list[dict], vanilla_levels: dict[str, dict[str, list[list[int]]]]) -> int:
    """Set every slot's levels from the frozen vanilla levels; returns how many slots changed."""
    changed_slots: int = 0
    for encounter in encounters:
        for table_key, slot_levels in vanilla_levels.get(encounter["base_label"], {}).items():
            for mon, (minimum_level, maximum_level) in zip(encounter.get(table_key, {}).get("mons", []), slot_levels):
                new_levels: tuple[int, int] = (scaled_level(minimum_level), scaled_level(maximum_level))
                if (mon["min_level"], mon["max_level"]) != new_levels:
                    mon["min_level"], mon["max_level"] = new_levels
                    changed_slots += 1
    return changed_slots


def main() -> int:
    """Generate the JSON from the table, check it, or fill the table from the JSON."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="exit 1 if wild_encounters.json does not match the table")
    mode.add_argument("--fill-table", action="store_true", help="overwrite the table's encounter cells with the JSON's species")
    arguments: argparse.Namespace = parser.parse_args()

    constant_by_name, name_by_constant = load_species_lookup()
    original_text: str = ENCOUNTERS_PATH.read_text(encoding="utf-8")
    encounters_data: dict = json.loads(original_text)
    main_group: dict = next(group for group in encounters_data["wild_encounter_groups"] if group["label"] == MAIN_GROUP_LABEL)
    # The first table per map is the one the game uses (Altering Cave's other 8 need Mystery Events).
    encounter_by_map: dict[str, dict] = {}
    for encounter in main_group["encounters"]:
        encounter_by_map.setdefault(encounter["map"], encounter)
    try:
        lines, header, rows = read_table()
        indexes: dict[str, int] = column_indexes(header)
    except PlacementError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    errors: list[str] = [f"{row.area_name}: no encounters for {row.map_id} in the JSON" for row in rows if row.map_id not in encounter_by_map]
    if errors:
        print("\n".join(f"error: {error}" for error in errors), file=sys.stderr)
        return 2

    if arguments.fill_table:
        for row in rows:
            encounter: dict = encounter_by_map[row.map_id]
            for column, (table_key, group_sizes) in COLUMN_TABLES.items():
                row.cells[indexes[column]] = (
                    format_cell([mon["species"] for mon in encounter[table_key]["mons"]], group_sizes, name_by_constant)
                    if table_key in encounter else "none"
                )
            lines[row.line_index] = "| " + " | ".join(row.cells) + " |"
        TABLE_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"filled {len(rows)} areas in {TABLE_PATH.relative_to(REPO_ROOT)}")
        return 0

    vanilla_levels: dict[str, dict[str, list[list[int]]]] = json.loads(VANILLA_LEVELS_PATH.read_text(encoding="utf-8"))
    changed_slots: int = apply_level_scale(main_group["encounters"], vanilla_levels)
    for row in rows:
        encounter = encounter_by_map[row.map_id]
        for column, (table_key, group_sizes) in COLUMN_TABLES.items():
            where: str = f"{row.area_name}, {column}"
            try:
                species: list[str] | None = parse_cell(row.cells[indexes[column]], group_sizes, constant_by_name, where)
            except PlacementError as error:
                errors.append(str(error))
                continue
            if species is None:
                continue
            if bool(species) != (table_key in encounter):
                # Adding or removing a whole table needs levels and an encounter rate the table does not hold.
                errors.append(f"{where}: the table says {'none' if not species else 'species'}, the JSON {'has' if table_key in encounter else 'has no'} {table_key}")
                continue
            for mon, constant in zip(encounter.get(table_key, {}).get("mons", []), species):
                if mon["species"] != constant:
                    mon["species"] = constant
                    changed_slots += 1
    if errors:
        print("\n".join(f"error: {error}" for error in errors), file=sys.stderr)
        return 2

    new_text: str = json.dumps(encounters_data, indent=2) + "\n"
    if arguments.check:
        if new_text != original_text:
            print(f"wild_encounters.json is out of date: {changed_slots} slots differ from the Placement table. Run the generator.")
            return 1
        print("wild_encounters.json matches the Placement table")
        return 0
    ENCOUNTERS_PATH.write_text(new_text, encoding="utf-8")
    print(f"wrote {ENCOUNTERS_PATH.relative_to(REPO_ROOT)}: {changed_slots} slots changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
