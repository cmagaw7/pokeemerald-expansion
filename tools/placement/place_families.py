"""Place every non-legendary family in the wild and write the result into the Placement table.

The rules are the Placement model in docs/design/Design.md, in short:
    * Vanilla families stay as anchors: in each table they keep their most common slot, in at most 4 areas
      spread over the game (first, last, evenly between)
    * Families with no wild spot of 4% or more get one, at the stage their level allows; then leftover slots
      become extra spots, every family up to 3 areas first, then up to 4. What is still left stays vanilla
    * Strength (base stat total) follows the unlock point and slot rarity; above 505 only in rare slots from
      Badge 8 on; types fit the area's biome; water slots take Water types only
    * One generation's starter trio before each gym, in generation order, never past the middle stage
    * Paradox Pokemon and Ultra Beasts are special encounters, not wild

It reads vanilla encounters from tools/placement/data/vanilla_wild_encounters.json (so a rerun starts from
vanilla, not from its own output) and rewrites the encounter cells of docs/design/Placement table.md.
Then run generate_encounters.py to update src/data/wild_encounters.json.

Usage:
    python3 tools/placement/place_families.py                          write the Placement table
    python3 tools/placement/place_families.py --dry-run --review-json F  only write the review data to F
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from types import ModuleType

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
VANILLA_ENCOUNTERS_PATH: Path = REPO_ROOT / "tools/placement/data/vanilla_wild_encounters.json"
UNLOCK_ORDER: list[str] = ["Start"] + [f"Badge {number}" for number in range(1, 9)] + ["Post-game"]
METHOD_MINIMUM_UNLOCK: dict[str, str] = {"old rod": "Badge 1", "surf": "Badge 5", "good rod": "Badge 5", "super rod": "Badge 6"}
WATER_METHODS: set[str] = {"surf", "old rod", "good rod", "super rod"}
MEDIAN_STRENGTH_BY_UNLOCK: dict[str, int] = {
    "Start": 230, "Badge 1": 280, "Badge 2": 320, "Badge 3": 330, "Badge 4": 335,
    "Badge 5": 360, "Badge 6": 370, "Badge 7": 380, "Badge 8": 420, "Post-game": 430,
}
STRENGTH_CEILING_BY_UNLOCK: dict[str, int] = {
    "Start": 300, "Badge 1": 405, "Badge 2": 405, "Badge 3": 505, "Badge 4": 505, "Badge 5": 505,
    "Badge 6": 505, "Badge 7": 505, "Badge 8": 505, "Post-game": 505,
}
HIGH_STRENGTH_CEILING: int = 600  # above 505: rare and very rare slots, Badge 8 and post-game only
STARTER_CEILING: int = 535
TIER_OFFSET: dict[str, int] = {"common": 0, "uncommon": 20, "rare": 80, "very rare": 130}
MINIMUM_ONLY_SOURCE_RATE: int = 4
STARTER_TRIOS: list[tuple[int, int, int]] = [
    (1, 4, 7), (152, 155, 158), (252, 255, 258), (387, 390, 393), (495, 498, 501),
    (650, 653, 656), (722, 725, 728), (810, 813, 816), (906, 909, 912),
]
# Pokedex entries that only evolve from a regional form: they come from the regional tourists.
REGIONAL_ONLY_DEX: set[int] = {862, 863, 864, 865, 866, 867, 902, 903, 904, 980}
# Paradox Pokemon and Ultra Beasts: special encounters in the legendaries milestone, not wild.
PARADOX_AND_ULTRA_BEAST_DEX: set[int] = set(range(793, 800)) | {803, 804, 805, 806} | set(range(984, 996)) | {1005, 1006, 1009, 1010, 1020, 1021, 1022, 1023}
TEMPORARY_AREA_PREFIXES: tuple[str, ...] = ("Mirage Tower",)
# Route 130 grass only exists on Mirage Island, which appears on a rare daily roll.
TEMPORARY_TABLES: set[tuple[str, str]] = {("Route 130", "land")}
# Hand-picked spots, placed before everything else and allowed past the strength ceiling.
PINNED_PLACEMENTS: dict[str, tuple[str, str]] = {"Dhelmise": ("Mt. Pyre 6F", "land"), "Skwovet": ("Route 120", "land")}
# Single slots set by hand: (area, method, slot index) -> species. 1% surprises that fit the place:
# Riolu on the first route, Dreepy in dark Granite Cave, Gible on warm Fiery Path, Goomy on rainy Route 120.
FIXED_SLOTS: dict[tuple[str, str, int], str] = {
    ("Route 101", "land", 11): "SPECIES_RIOLU",
    ("Granite Cave B2F", "land", 11): "SPECIES_DREEPY",
    ("Fiery Path", "land", 11): "SPECIES_GIBLE",
    ("Route 120", "land", 11): "SPECIES_GOOMY",
}
# Families that get no extra spots in the fill pass: Ditto stays post-game (Desert Underpass), as decided.
NO_EXTRA_SPOTS: set[str] = {"Ditto"}
# Pseudo-legendaries (three stages ending at 600, like Dragonite): rare slots only, and only from this unlock on.
PSEUDO_LEGENDARY_FINAL_STRENGTH: int = 600
PSEUDO_LEGENDARY_MAXIMUM_RATE: int = 5
PSEUDO_LEGENDARY_EARLIEST_UNLOCK: str = "Badge 6"
# Early areas lean toward early generations: score bonus for Gen 1-3 (full) and Gen 4 (half), by unlock.
EARLY_GENERATION_BONUS: dict[str, float] = {"Start": 4.0, "Badge 1": 4.0, "Badge 2": 3.0, "Badge 3": 2.0, "Badge 4": 2.0, "Badge 5": 1.0}
# Starters stop at their middle stage, so the final form is still earned by levelling.
STARTER_MAXIMUM_STAGE: int = 1
# Fill pass: most areas one new family appears in, so leftovers spread over many families.
MAXIMUM_SPOTS_PER_FAMILY: int = 4
MINIMUM_SPOTS_PER_FAMILY: int = 3  # fill pass favours families below this
POKEAPI_HABITATS: dict[str, str] = {
    "1": "cave", "2": "forest", "3": "grassland", "4": "mountain", "5": "rare",
    "6": "rough-terrain", "7": "sea", "8": "urban", "9": "waters-edge",
}
BIOME_TYPES: dict[str, set[str]] = {
    "grassland": {"NORMAL", "GRASS", "BUG", "FLYING", "ELECTRIC", "FAIRY", "FIRE"},
    "forest": {"BUG", "GRASS", "POISON", "FAIRY", "DARK"},
    "flowers": {"FAIRY", "GRASS", "BUG", "NORMAL", "PSYCHIC"},
    "rain": {"GRASS", "WATER", "BUG", "POISON", "ELECTRIC"},
    "coast": {"WATER", "FLYING", "NORMAL", "GROUND"},
    "cave": {"ROCK", "GROUND", "STEEL", "DARK", "POISON", "FIGHTING", "DRAGON"},
    "volcano": {"FIRE", "ROCK", "GROUND"},
    "ash": {"GROUND", "STEEL", "FIRE", "NORMAL"},
    "desert": {"GROUND", "ROCK", "BUG", "DRAGON"},
    "mountain": {"ROCK", "FIGHTING", "FLYING", "GROUND", "ICE"},
    "spooky": {"GHOST", "PSYCHIC", "DARK"},
    "electric": {"ELECTRIC", "STEEL"},
    "ice": {"ICE", "WATER"},
    "sky": {"DRAGON", "FLYING", "PSYCHIC"},
    "dragon": {"DRAGON", "PSYCHIC", "ROCK"},
    "safari": {"NORMAL", "GRASS", "GROUND", "BUG", "FIGHTING", "PSYCHIC", "POISON"},
    "city": {"NORMAL", "POISON", "STEEL", "ELECTRIC"},
    "sea": {"WATER"},
    "deep sea": {"WATER", "DRAGON"},
}
HABITAT_BIOMES: dict[str, set[str]] = {
    "cave": {"cave"}, "forest": {"forest", "rain"}, "grassland": {"grassland", "safari", "flowers"},
    "mountain": {"mountain", "volcano", "sky"}, "rough-terrain": {"desert", "ash", "volcano", "mountain"},
    "sea": {"sea", "deep sea"}, "urban": {"city", "electric", "spooky"}, "waters-edge": {"coast", "rain", "sea"},
}


# Level evolutions with only these conditions still happen just by levelling (gender, time, weather, stat or personality splits).
PURE_LEVEL_CONDITIONS: set[str] = {
    "IF_GENDER", "IF_TIME", "IF_NOT_TIME", "IF_WEATHER", "IF_ATK_LT_DEF", "IF_ATK_GT_DEF", "IF_ATK_EQ_DEF",
    "IF_PID_MODULO_100_GT", "IF_PID_MODULO_100_EQ", "IF_PID_UPPER_MODULO_10_GT", "IF_PID_UPPER_MODULO_10_LT",
    "IF_AMPED_NATURE", "IF_LOW_KEY_NATURE",
}
STAT_FIELDS: tuple[str, ...] = ("baseHP", "baseAttack", "baseDefense", "baseSpeed", "baseSpAttack", "baseSpDefense")


# Object-like macros from the species headers, e.g. PIKACHU_DEFENSE or JIGGLYPUFF_FAMILY_TYPES.
SIMPLE_MACROS: dict[str, str] = {}


def load_simple_macros(header_paths: list[Path]) -> None:
    """Collect '#define NAME value' lines (no parameters) so stat and type values can be expanded."""
    for header_path in header_paths:
        for macro_match in re.finditer(r"^[ \t]*#define (\w+)[ \t]+([^\n\\]+)$", header_path.read_text(), re.MULTILINE):
            SIMPLE_MACROS.setdefault(macro_match.group(1), macro_match.group(2).strip())


def modern_value(expression: str) -> str:
    """Pick the modern side of 'P_UPDATED_X >= GEN_N ? modern : old', or the expression itself."""
    expression = SIMPLE_MACROS.get(expression.strip(), expression)
    if "?" in expression and ":" in expression:
        return expression.split("?", 1)[1].split(":", 1)[0].strip()
    return expression.strip()


def read_strength(block: str) -> int | None:
    """Base stat total of a species entry or macro body, using modern stats."""
    stats: list[int] = []
    for stat_field in STAT_FIELDS:
        stat_match: re.Match[str] | None = re.search(rf"\.{stat_field}\s*=\s*([^,\n\\]+)", block)
        value: str = modern_value(stat_match.group(1)) if stat_match else ""
        if value.isdigit():
            stats.append(int(value))
    return sum(stats) if len(stats) == len(STAT_FIELDS) else None


def read_types(block: str) -> list[str]:
    """Types of a species entry or macro body, using modern types (Clefairy is Fairy)."""
    types_value_match: re.Match[str] | None = re.search(r"\.types\s*=\s*(\w+)\s*,", block)
    if types_value_match and types_value_match.group(1) in SIMPLE_MACROS:
        expanded: str = SIMPLE_MACROS[types_value_match.group(1)]
        if "MON_TYPES" not in expanded:  # brace form: { TYPE_NORMAL, TYPE_FAIRY }
            return list(dict.fromkeys(token.removeprefix("TYPE_") for token in re.findall(r"TYPE_\w+", expanded)))
        block = ".types = " + expanded
    type_match: re.Match[str] | None = re.search(r"\.types\s*=\s*MON_TYPES\(([^)]*)\)", block)
    if not type_match:
        return []
    return list(dict.fromkeys(modern_value(argument).removeprefix("TYPE_") for argument in type_match.group(1).split(",")))


def area_biomes(area_name: str) -> list[str]:
    """Biome tags for an area, from its name (hand-written rules for Hoenn)."""
    rules: list[tuple[str, list[str]]] = [
        ("Petalburg Woods", ["forest"]), ("Granite Cave", ["cave"]), ("Rusturf", ["cave"]),
        ("Fiery Path", ["volcano"]), ("Jagged Pass", ["mountain", "volcano"]), ("Meteor Falls", ["dragon", "cave"]),
        ("New Mauville", ["electric"]), ("Mirage Tower", ["desert"]), ("Abandoned Ship", ["spooky", "sea"]),
        ("Magma Hideout", ["volcano", "cave"]), ("Mt. Pyre Exterior", ["spooky", "mountain"]),
        ("Mt. Pyre Summit", ["spooky", "mountain"]), ("Mt. Pyre", ["spooky"]), ("Safari Zone", ["safari"]),
        ("Shoal Cave", ["ice", "cave"]), ("Cave Of Origin", ["cave"]), ("Seafloor Cavern", ["cave", "deep sea"]),
        ("Underwater", ["deep sea"]), ("Sky Pillar", ["sky"]), ("Victory Road", ["cave", "mountain"]),
        ("Altering Cave", ["cave"]), ("Artisan Cave", ["cave"]), ("Desert Underpass", ["desert", "cave"]),
        ("Route 101", ["grassland"]), ("Route 102", ["grassland", "forest"]), ("Route 103", ["grassland", "coast"]),
        ("Route 104", ["grassland", "forest", "coast"]), ("Route 110", ["grassland", "electric"]),
        ("Route 111", ["desert"]), ("Route 112", ["mountain"]), ("Route 113", ["ash"]),
        ("Route 114", ["grassland", "rain"]), ("Route 115", ["coast", "grassland"]), ("Route 116", ["grassland", "forest"]),
        ("Route 117", ["flowers"]), ("Route 118", ["grassland", "coast"]), ("Route 119", ["rain", "forest"]),
        ("Route 120", ["rain", "grassland"]), ("Route 121", ["grassland", "spooky"]), ("Route 123", ["flowers", "grassland"]),
    ]
    for prefix, biomes in rules:
        if area_name.startswith(prefix):
            return biomes
    if area_name.endswith(("City", "Town")):
        return ["city", "sea"]
    return ["sea"]


@dataclass
class Slot:
    """One encounter slot: where, how, how likely, and what fills it."""

    area_name: str
    map_id: str
    method: str
    slot_index: int
    rate: int
    min_level: int
    max_level: int
    unlock: str
    vanilla_species: str
    status: str = "free"  # anchor, free, new, starter, vanilla
    species: str = ""
    family: str = ""
    note: str = ""


@dataclass
class Family:
    """One evolution family with what the placer needs to know about it."""

    chain_id: str
    name: str
    generation: int
    members: list[int]
    wild_root: int
    habitats: set[str] = field(default_factory=set)
    starter_set: int = 0
    high_strength_exception: bool = False
    pseudo_legendary: bool = False


def tier_of_rate(rate: int) -> str:
    """Rarity tier of one slot by its rate."""
    if rate >= 20:
        return "common"
    if rate >= 10:
        return "uncommon"
    if rate >= 5:
        return "rare"
    return "very rare"


def later_unlock(first_unlock: str, second_unlock: str) -> str:
    """Return whichever of two unlock points comes later in the game."""
    return max(first_unlock, second_unlock, key=UNLOCK_ORDER.index)


def area_to_map_id(area_name: str) -> str:
    """Turn 'Route 101' or 'Granite Cave 1F' into MAP_ROUTE101 / MAP_GRANITE_CAVE_1F."""
    map_id: str = "MAP_" + re.sub(r"[^A-Z0-9]+", "_", area_name.upper()).strip("_")
    return re.sub(r"ROUTE_(\d)", r"ROUTE\1", map_id)


METHOD_TABLE_KEYS: dict[str, str] = {
    "land": "land_mons", "surf": "water_mons", "rock smash": "rock_smash_mons",
    "old rod": "fishing_mons", "good rod": "fishing_mons", "super rod": "fishing_mons",
}


def write_placement_table(slots: list[Slot], generate_encounters: ModuleType, display_constant: dict[str, str]) -> None:
    """Rewrite the Placement table's encounter cells from the placed slots, in slot order.

    display_constant turns a form entry (SPECIES_MINIOR_METEOR_RED) into its plain alias (SPECIES_MINIOR), which the table shows by name.
    """
    species_by_table: dict[tuple[str, str], dict[int, str]] = defaultdict(dict)
    for slot in slots:
        species_by_table[(slot.area_name, METHOD_TABLE_KEYS[slot.method])][slot.slot_index] = display_constant.get(slot.species, slot.species)
    _, name_by_constant = generate_encounters.load_species_lookup()
    lines, header, rows = generate_encounters.read_table()
    indexes: dict[str, int] = generate_encounters.column_indexes(header)
    for row in rows:
        for column, (table_key, group_sizes) in generate_encounters.COLUMN_TABLES.items():
            by_index: dict[int, str] | None = species_by_table.get((row.area_name, table_key))
            row.cells[indexes[column]] = (
                generate_encounters.format_cell([by_index[index] for index in sorted(by_index)], group_sizes, name_by_constant)
                if by_index else "none"
            )
        lines[row.line_index] = "| " + " | ".join(row.cells) + " |"
    generate_encounters.TABLE_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} areas to {generate_encounters.TABLE_PATH.relative_to(REPO_ROOT)}")


def main() -> int:
    """Place the families and write the Placement table (or only the review data)."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--land-anchor-slots", type=int, default=1, help="land slots a vanilla species keeps per table")
    parser.add_argument("--anchor-area-cap", type=int, default=4, help="most areas a vanilla family stays in (0: every area)")
    parser.add_argument("--no-fill", dest="fill_leftovers", action="store_false", help="leave leftover slots vanilla")
    parser.add_argument("--review-json", type=Path, help="also write every slot with its placement here, for review")
    parser.add_argument("--dry-run", action="store_true", help="do not change the Placement table")
    arguments: argparse.Namespace = parser.parse_args()
    repo_root: Path = REPO_ROOT
    sys.path.insert(0, str(repo_root / "tools/coverage_checker"))
    import coverage_checker  # noqa: E402
    sys.path.insert(0, str(repo_root / "tools/placement"))
    import generate_encounters  # noqa: E402

    # --- Species data from the expansion ---
    dex_numbers: dict[str, int] = coverage_checker.parse_national_dex_numbers(repo_root)
    species_by_constant: dict = coverage_checker.parse_species_info(repo_root, dex_numbers, coverage_checker.load_species_aliases(repo_root))
    canonical_by_dex: dict[int, str] = {}
    for national_dex_constant, dex_number in dex_numbers.items():
        candidate: str = "SPECIES_" + national_dex_constant.removeprefix("NATIONAL_DEX_")
        if candidate in species_by_constant:
            canonical_by_dex[dex_number] = candidate
    for constant, species in species_by_constant.items():
        canonical_by_dex.setdefault(species.national_dex_number, constant)

    strength: dict[str, int] = {}
    types: dict[str, list[str]] = {}
    entry_block: dict[str, str] = {}  # species entry constant -> its text in the species_info header
    load_simple_macros(sorted((repo_root / "src/data/pokemon/species_info").glob("gen_*_families.h")))
    for header_path in sorted((repo_root / "src/data/pokemon/species_info").glob("gen_*_families.h")):
        text: str = header_path.read_text()
        starts: list[re.Match[str]] = list(re.finditer(r"^\s*\[(SPECIES_\w+)\]\s*=", text, re.MULTILINE))
        for index, start in enumerate(starts):
            block: str = text[start.end() : starts[index + 1].start() if index + 1 < len(starts) else len(text)]
            entry_block[start.group(1)] = block
            species_strength_value: int | None = read_strength(block)
            if species_strength_value:
                strength[start.group(1)] = species_strength_value
            species_types_value: list[str] = read_types(block)
            if species_types_value:
                types[start.group(1)] = species_types_value

    # Species defined through a macro (Unown, Scatterbug, Minior, ...): follow the expansion's own aliases
    # (SPECIES_MINIOR -> SPECIES_MINIOR_METEOR -> SPECIES_MINIOR_METEOR_RED), then read the macros that entry calls.
    species_header: str = (repo_root / "include/constants/species.h").read_text()
    alias_target: dict[str, str] = dict(re.findall(r"^\s*(SPECIES_\w+)\s*=\s*(SPECIES_\w+)\s*,", species_header, re.MULTILINE))
    macro_bodies: dict[str, str] = {}
    for header_path in sorted((repo_root / "src/data/pokemon/species_info").glob("gen_*_families.h")):
        text = header_path.read_text()
        for macro_match in re.finditer(r"^#define (\w+)\(([^)]*)\)((?:.*\\\n)*.*)$", text, re.MULTILINE):
            macro_bodies[macro_match.group(1)] = macro_match.group(3)
    display_constant: dict[str, str] = {}  # entry constant -> the plain alias the table shows (SPECIES_MINIOR)
    for national_dex_constant, dex_number in dex_numbers.items():
        alias: str = "SPECIES_" + national_dex_constant.removeprefix("NATIONAL_DEX_")
        entry_constant: str = alias
        while entry_constant in alias_target:
            entry_constant = alias_target[entry_constant]
        if entry_constant not in entry_block:
            continue
        canonical_by_dex[dex_number] = entry_constant
        if alias != entry_constant:
            display_constant[entry_constant] = alias
        # The entry, the macros it calls, and the macros those call (two levels cover the expansion's headers).
        body: str = entry_block[entry_constant]
        for _ in range(2):
            body += "".join(macro_bodies.get(name, "") for name in set(re.findall(r"(\w+)\(", body)))
        if entry_constant not in strength and read_strength(body):
            strength[entry_constant] = read_strength(body) or 0
        if entry_constant not in types and read_types(body):
            types[entry_constant] = read_types(body)

    level_evolutions: dict[int, list[tuple[int, int]]] = defaultdict(list)  # dex -> [(level, target dex)]
    for dex_number, constant in canonical_by_dex.items():
        if constant not in species_by_constant:
            continue
        for evolution in species_by_constant[constant].evolutions:
            target_dex: int = species_by_constant[evolution.target_species].national_dex_number if evolution.target_species in species_by_constant else 0
            if evolution.method == "EVO_LEVEL" and evolution.parameter.isdigit() and int(evolution.parameter) >= 2 and target_dex and target_dex not in REGIONAL_ONLY_DEX:
                if all(name in PURE_LEVEL_CONDITIONS or (name == "IF_NOT_REGION") for name, *_ in evolution.conditions):
                    level_evolutions[dex_number].append((int(evolution.parameter), target_dex))

    def species_name(dex_number: int) -> str:
        """English name for a National Dex number, or its constant if PokeAPI has no name."""
        return names.get(dex_number, canonical_by_dex.get(dex_number, "?"))

    # --- PokeAPI families ---
    names, legendary, mythical = coverage_checker.load_species_names(repo_root / "tools/coverage_checker/data")
    rows: list[dict[str, str]] = list(csv.DictReader((repo_root / "tools/coverage_checker/data/pokemon_species.csv").open()))
    rows = [row for row in rows if int(row["id"]) <= 1025]
    members_by_chain: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        members_by_chain[row["evolution_chain_id"]].append(row)
    families: dict[str, Family] = {}
    special_encounters: list[str] = []
    family_of_dex: dict[int, str] = {}
    for chain_id, chain_rows in members_by_chain.items():
        member_dex: list[int] = [int(row["id"]) for row in chain_rows if int(row["id"]) not in REGIONAL_ONLY_DEX]
        if not member_dex or any(dex in legendary or dex in mythical for dex in member_dex):
            continue
        if any(dex in PARADOX_AND_ULTRA_BEAST_DEX for dex in member_dex):
            special_encounters.extend(species_name(dex) for dex in sorted(member_dex))
            continue
        root_rows: list[dict[str, str]] = [row for row in chain_rows if not row["evolves_from_species_id"]]
        root: dict[str, str] = root_rows[0] if root_rows else chain_rows[0]
        wild_root: int = int(root["id"])
        if root["is_baby"] == "1":
            children: list[dict[str, str]] = [row for row in chain_rows if row["evolves_from_species_id"] == root["id"]]
            wild_root = int(children[0]["id"])
        family: Family = Family(
            chain_id=chain_id, name=species_name(wild_root), generation=int(root["generation_id"]), members=sorted(member_dex),
            wild_root=wild_root,
            habitats={POKEAPI_HABITATS[row["habitat_id"]] for row in chain_rows if row["habitat_id"]},
            high_strength_exception=any(dex in PARADOX_AND_ULTRA_BEAST_DEX for dex in member_dex),
        )
        families[chain_id] = family
        for dex in member_dex:
            family_of_dex[dex] = chain_id
    for set_number, trio in enumerate(STARTER_TRIOS, start=1):
        for dex in trio:
            families[family_of_dex[dex]].starter_set = set_number

    def stage_at_level(family: Family, level: int) -> int:
        """Latest stage reachable by level-up from the wild root at this level (starters stop at their middle stage)."""
        current: int = family.wild_root
        stage: int = 0
        while not (family.starter_set and stage >= STARTER_MAXIMUM_STAGE):
            options: list[tuple[int, int]] = sorted(e for e in level_evolutions.get(current, []) if e[0] <= level)
            if not options:
                break
            current = options[0][1]
            stage += 1
        return current

    def strength_of(dex: int) -> int:
        """Base stat total of a species by National Dex number."""
        return strength.get(canonical_by_dex.get(dex, ""), 0)

    def types_of(dex: int) -> list[str]:
        """Types of a species by National Dex number, e.g. ['GRASS', 'POISON']."""
        return types.get(canonical_by_dex.get(dex, ""), [])

    for family in families.values():
        family.pseudo_legendary = len(family.members) >= 3 and max(strength_of(dex) for dex in family.members) == PSEUDO_LEGENDARY_FINAL_STRENGTH
    print("pseudo-legendaries:", ", ".join(sorted(f.name for f in families.values() if f.pseudo_legendary)))

    # --- Slots from vanilla encounters ---
    areas: dict[str, tuple[str, str]] = {}
    for line in (repo_root / "docs/design/Placement table.md").read_text().splitlines():
        if line.startswith("| ") and not line.startswith(("| Area", "| ---")):
            cells: list[str] = [cell.strip() for cell in line.strip().strip("|").split("|")]
            areas[area_to_map_id(cells[0])] = (cells[0], cells[1])
    group: dict = json.loads(VANILLA_ENCOUNTERS_PATH.read_text())
    rates_by_type: dict[str, list[int]] = {f["type"]: f["encounter_rates"] for f in group["fields"]}
    fishing_groups: dict[str, list[int]] = next(f for f in group["fields"] if f["type"] == "fishing_mons")["groups"]
    method_labels: dict[str, str] = {"land_mons": "land", "water_mons": "surf", "rock_smash_mons": "rock smash",
                                     "old_rod": "old rod", "good_rod": "good rod", "super_rod": "super rod"}
    slots: list[Slot] = []
    for encounter in group["encounters"]:
        if encounter["map"] not in areas:
            continue
        area_name, unlock = areas[encounter["map"]]
        for table_type, rates in rates_by_type.items():
            if table_type not in encounter:
                continue
            slot_groups: dict[str, list[int]] = fishing_groups if table_type == "fishing_mons" else {table_type: list(range(len(rates)))}
            for group_name, slot_indexes in slot_groups.items():
                method: str = method_labels[group_name]
                for slot_index in slot_indexes:
                    mon: dict = encounter[table_type]["mons"][slot_index]
                    slots.append(Slot(area_name, encounter["map"], method, slot_index, rates[slot_index], mon["min_level"], mon["max_level"],
                                      later_unlock(unlock, METHOD_MINIMUM_UNLOCK.get(method, "Start")), mon["species"]))

    # --- Anchors ---
    by_table: dict[tuple[str, str], list[Slot]] = defaultdict(list)
    for slot in slots:
        by_table[(slot.area_name, slot.method)].append(slot)
    for (area_name, method), table_slots in by_table.items():
        keep_count: int = arguments.land_anchor_slots if method == "land" else 1
        by_vanilla: dict[str, list[Slot]] = defaultdict(list)
        for slot in table_slots:
            by_vanilla[slot.vanilla_species].append(slot)
        for vanilla_species, species_slots in by_vanilla.items():
            for slot in sorted(species_slots, key=lambda s: (-s.rate, s.slot_index))[:keep_count]:
                slot.status, slot.species = "anchor", vanilla_species
                dex: int = species_by_constant[vanilla_species].national_dex_number if vanilla_species in species_by_constant else 0
                slot.family = families[family_of_dex[dex]].name if dex in family_of_dex else ""

    # Area cap: a vanilla species stays in at most N areas, spread over the game (first, last, then evenly between).
    if arguments.anchor_area_cap:
        anchored_areas: dict[str, list[str]] = defaultdict(list)
        for slot in slots:
            if slot.status == "anchor" and slot.area_name not in anchored_areas[slot.family or slot.species]:
                anchored_areas[slot.family or slot.species].append(slot.area_name)
        unlock_of_area: dict[str, int] = {}
        for slot in slots:
            unlock_of_area[slot.area_name] = min(unlock_of_area.get(slot.area_name, 99), UNLOCK_ORDER.index(slot.unlock))
        kept_areas: dict[str, set[str]] = {}
        for species, area_names in anchored_areas.items():
            ordered: list[str] = sorted(area_names, key=lambda name: unlock_of_area[name])  # stable: table order within an unlock
            cap: int = arguments.anchor_area_cap
            if len(ordered) <= cap:
                kept_areas[species] = set(ordered)
            else:
                picks: list[int] = sorted({round(index * (len(ordered) - 1) / (cap - 1)) for index in range(cap)}) if cap > 1 else [0]
                kept_areas[species] = {ordered[index] for index in picks}
        for slot in slots:
            if slot.status == "anchor" and slot.area_name not in kept_areas[slot.family or slot.species]:
                slot.status, slot.species, slot.family = "free", "", ""

    # Fixed slots: set by hand, before anything else is placed.
    for slot in slots:
        fixed_species: str | None = FIXED_SLOTS.get((slot.area_name, slot.method, slot.slot_index))
        if fixed_species:
            fixed_dex: int = species_by_constant[fixed_species].national_dex_number
            slot.status, slot.species, slot.note = "new", fixed_species, "fixed by hand"
            slot.family = families[family_of_dex[fixed_dex]].name if fixed_dex in family_of_dex else ""

    # Families' best anchored chance per table (summed over kept slots)
    best_anchor_chance: dict[str, int] = defaultdict(int)
    for (area_name, method), table_slots in by_table.items():
        chance_by_family: dict[str, int] = defaultdict(int)
        for slot in table_slots:
            if slot.status == "anchor" and slot.vanilla_species in species_by_constant:
                dex = species_by_constant[slot.vanilla_species].national_dex_number
                if dex in family_of_dex:
                    chance_by_family[family_of_dex[dex]] += slot.rate
        for chain_id, chance in chance_by_family.items():
            best_anchor_chance[chain_id] = max(best_anchor_chance[chain_id], chance)

    to_place: list[Family] = [f for f in families.values() if best_anchor_chance.get(f.chain_id, 0) < MINIMUM_ONLY_SOURCE_RATE]

    # --- Placement ---
    new_count_by_table: dict[tuple[str, str], int] = defaultdict(int)
    placed_count_by_unlock: dict[str, int] = defaultdict(int)
    free_capacity_by_unlock: dict[str, int] = defaultdict(int)
    for slot in slots:
        if slot.status == "free" and slot.rate >= MINIMUM_ONLY_SOURCE_RATE and not slot.area_name.startswith(TEMPORARY_AREA_PREFIXES) \
                and (slot.area_name, slot.method) not in TEMPORARY_TABLES:
            free_capacity_by_unlock[slot.unlock] += 1

    def evaluate(family: Family, slot: Slot, ignore_occupant: bool = False, pinned: bool = False, extra: bool = False) -> tuple[float, int, str] | None:
        """Score one family in one free slot, or None if the slot breaks a hard rule.

        ignore_occupant scores a slot another new family holds (for swaps); pinned skips the strength ceiling.
        """
        if slot.status != "free" and not (ignore_occupant and slot.status in ("new", "starter")):
            return None
        if not extra and (slot.rate < MINIMUM_ONLY_SOURCE_RATE or slot.area_name.startswith(TEMPORARY_AREA_PREFIXES)
                          or (slot.area_name, slot.method) in TEMPORARY_TABLES):
            return None  # extra spots are not a family's only source, so any rate and any area will do
        if family.starter_set and not (max(0, family.starter_set - 2) <= UNLOCK_ORDER.index(slot.unlock) <= family.starter_set - 1):
            return None  # set k: reachable before gym k, but not earlier than the window before it
        if family.pseudo_legendary and not pinned and (slot.rate > PSEUDO_LEGENDARY_MAXIMUM_RATE
                                                       or UNLOCK_ORDER.index(slot.unlock) < UNLOCK_ORDER.index(PSEUDO_LEGENDARY_EARLIEST_UNLOCK)):
            return None  # pseudo-legendaries are late, rare finds (the 1% surprises are FIXED_SLOTS)
        dex: int = stage_at_level(family, slot.min_level)
        species_types: list[str] = types_of(dex)
        species_strength: int = strength_of(dex)
        is_water: bool = "WATER" in species_types
        if slot.method in WATER_METHODS and not is_water:
            return None
        if slot.method == "rock smash" and not ({"ROCK", "GROUND", "STEEL"} & set(species_types)):
            return None
        tier: str = tier_of_rate(slot.rate)
        ceiling: int = STRENGTH_CEILING_BY_UNLOCK[slot.unlock]
        if family.starter_set:
            ceiling = STARTER_CEILING
        elif tier in ("rare", "very rare") and UNLOCK_ORDER.index(slot.unlock) >= UNLOCK_ORDER.index("Badge 8") and not extra:
            ceiling = HIGH_STRENGTH_CEILING
        if species_strength > ceiling and not pinned:
            return None
        biomes: list[str] = area_biomes(slot.area_name)
        preferred: set[str] = set().union(*(BIOME_TYPES[b] for b in biomes))
        if slot.method in WATER_METHODS:
            preferred = {"WATER"} | (BIOME_TYPES["ice"] if "ice" in biomes else set()) | (BIOME_TYPES["deep sea"] if "deep sea" in biomes else set())
        type_matches: int = len(preferred & set(species_types))
        if extra and type_matches == 0:
            return None
        score: float = 3.0 * min(type_matches, 2) - (8.0 if type_matches == 0 else 0.0)
        if any(biome in HABITAT_BIOMES.get(habitat, set()) for habitat in family.habitats for biome in biomes):
            score += 1.5
        if slot.method == "land" and is_water and not family.starter_set:
            score -= 3.0  # Water types belong in water slots unless they are amphibious enough to match the biome
        if family.generation <= 4:
            score += EARLY_GENERATION_BONUS.get(slot.unlock, 0.0) * (1.0 if family.generation <= 3 else 0.5)
        target: int = MEDIAN_STRENGTH_BY_UNLOCK[slot.unlock] + TIER_OFFSET[tier]
        score -= abs(species_strength - target) / 25.0
        score -= 1.2 * new_count_by_table[(slot.area_name, slot.method)]
        capacity: int = max(free_capacity_by_unlock[slot.unlock], 1)
        score -= 4.0 * placed_count_by_unlock[slot.unlock] / capacity
        if family.starter_set:
            score += 6.0 if UNLOCK_ORDER.index(slot.unlock) == family.starter_set - 1 else 0.0
            score -= abs(slot.rate - 5) / 2.0  # starters sit in rare slots
        return score, dex, tier

    feasible_counts: dict[str, int] = {
        family.chain_id: sum(1 for slot in slots if evaluate(family, slot) is not None) for family in to_place
    }
    order: list[Family] = sorted(to_place, key=lambda f: (0 if f.starter_set else 1, feasible_counts[f.chain_id], f.chain_id))
    placements: dict[str, dict] = {}
    unplaced: list[dict] = []
    pinned_names: set[str] = set(PINNED_PLACEMENTS)
    order = [f for f in order if f.name in pinned_names] + [f for f in order if f.name not in pinned_names]
    for family in order:
        best: tuple[float, Slot, int, str] | None = None
        pin: tuple[str, str] | None = PINNED_PLACEMENTS.get(family.name)
        for slot in slots:
            if pin and (slot.area_name, slot.method) != pin:
                continue
            result: tuple[float, int, str] | None = evaluate(family, slot, pinned=bool(pin))
            if result is not None and (best is None or result[0] > best[0]):
                best = (result[0], slot, result[1], result[2])
        if best is None:
            unplaced.append({"family": family.name, "generation": family.generation, "reason": "no slot passes the hard rules"})
            continue
        score, slot, dex, tier = best
        slot.status = "starter" if family.starter_set else "new"
        slot.species = canonical_by_dex[dex]
        slot.family = family.name
        slot.note = f"score {score:.1f}"
        new_count_by_table[(slot.area_name, slot.method)] += 1
        placed_count_by_unlock[slot.unlock] += 1
        placements[family.chain_id] = {"slot": slot, "dex": dex, "tier": tier, "score": score}

    # Swap pass: two placed families trade slots when both score better together (fixes greedy leftovers
    # such as Normal types landing in a cave because every grassland slot was taken by then).
    family_by_chain: dict[str, Family] = {family.chain_id: family for family in to_place}
    swaps: int = 0
    for _ in range(5):
        improved: bool = False
        chain_ids: list[str] = [c for c in placements if family_by_chain[c].name not in pinned_names]
        for first_index, first_chain in enumerate(chain_ids):
            for second_chain in chain_ids[first_index + 1:]:
                first, second = placements[first_chain], placements[second_chain]
                first_family, second_family = family_by_chain[first_chain], family_by_chain[second_chain]
                first_there = evaluate(first_family, second["slot"], ignore_occupant=True)
                second_there = evaluate(second_family, first["slot"], ignore_occupant=True)
                if first_there is None or second_there is None or first_there[0] + second_there[0] <= first["score"] + second["score"] + 0.5:
                    continue
                first_slot, second_slot = first["slot"], second["slot"]
                for family, slot, result in ((first_family, second_slot, first_there), (second_family, first_slot, second_there)):
                    slot.status = "starter" if family.starter_set else "new"
                    slot.species, slot.family, slot.note = canonical_by_dex[result[1]], family.name, f"score {result[0]:.1f} (swapped)"
                    placements[family.chain_id] = {"slot": slot, "dex": result[1], "tier": result[2], "score": result[0]}
                swaps += 1
                improved = True
        if not improved:
            break
    print(f"swap pass: {swaps} swaps")

    # Fill pass: leftover slots become extra spots for new families that fit the area, spreading them around.
    extra_spots: int = 0
    if arguments.fill_leftovers:
        # Every non-starter family is a candidate, vanilla ones included; count the areas each already has.
        family_by_name: dict[str, Family] = {family.name: family for family in families.values()}
        areas_of_family: dict[str, set[str]] = defaultdict(set)
        for slot in slots:
            if slot.status in ("anchor", "new", "starter") and slot.family in family_by_name:
                areas_of_family[family_by_name[slot.family].chain_id].add(slot.area_name)
        spot_count: dict[str, int] = defaultdict(int, {chain_id: len(names) for chain_id, names in areas_of_family.items()})
        candidates: list[Family] = [family for family in families.values() if not family.starter_set and family.name not in NO_EXTRA_SPOTS]
        for round_limit in (MINIMUM_SPOTS_PER_FAMILY, MAXIMUM_SPOTS_PER_FAMILY):  # everyone up to 3 first, then a 4th
            for slot in sorted((s for s in slots if s.status == "free"), key=lambda s: -s.rate):
                best_extra: tuple[float, Family, int] | None = None
                for family in candidates:
                    if slot.area_name in areas_of_family[family.chain_id] or spot_count[family.chain_id] >= round_limit:
                        continue
                    result = evaluate(family, slot, extra=True)
                    if result is None:
                        continue
                    score = result[0] - 2.5 * spot_count[family.chain_id] + (8.0 if spot_count[family.chain_id] < MINIMUM_SPOTS_PER_FAMILY else 0.0)
                    if best_extra is None or score > best_extra[0]:
                        best_extra = (score, family, result[1])
                if best_extra is None:
                    continue
                score, family, dex = best_extra
                slot.status, slot.species, slot.family, slot.note = "new", canonical_by_dex[dex], family.name, f"extra spot, score {score:.1f}"
                spot_count[family.chain_id] += 1
                areas_of_family[family.chain_id].add(slot.area_name)
                new_count_by_table[(slot.area_name, slot.method)] += 1
                extra_spots += 1
        distribution: dict[int, int] = defaultdict(int)
        for family in candidates:
            distribution[spot_count[family.chain_id]] += 1
        print("areas per family (non-starters):", dict(sorted(distribution.items())))
        short: list[str] = sorted(f"{family.name}({spot_count[family.chain_id]})" for family in candidates if spot_count[family.chain_id] < MINIMUM_SPOTS_PER_FAMILY)
        print(f"below {MINIMUM_SPOTS_PER_FAMILY}: {len(short)}:", ", ".join(short))
        print(f"fill pass: {extra_spots} extra spots; families with 2+ spots: {sum(1 for c in spot_count.values() if c >= 2)}")

    for slot in slots:
        if slot.status == "free":
            slot.status, slot.species = "vanilla", slot.vanilla_species
            dex = species_by_constant[slot.vanilla_species].national_dex_number if slot.vanilla_species in species_by_constant else 0
            slot.family = families[family_of_dex[dex]].name if dex in family_of_dex else ""

    # --- Output ---
    dex_by_constant: dict[str, int] = {constant: dex for dex, constant in canonical_by_dex.items()}

    def species_view(constant: str) -> dict:
        """What the review page shows about one species."""
        dex: int = species_by_constant[constant].national_dex_number if constant in species_by_constant else dex_by_constant.get(constant, 0)
        return {"constant": constant, "dex": dex, "name": species_name(dex), "strength": strength.get(constant, 0), "types": types.get(constant, [])}

    output: dict = {
        "model": {
            "median_strength_by_unlock": MEDIAN_STRENGTH_BY_UNLOCK, "strength_ceiling_by_unlock": STRENGTH_CEILING_BY_UNLOCK,
            "tier_offset": TIER_OFFSET, "minimum_only_source_rate": MINIMUM_ONLY_SOURCE_RATE,
        },
        "slots": [dict(asdict(slot), species_info=species_view(slot.species), tier=tier_of_rate(slot.rate), biomes=area_biomes(slot.area_name)) for slot in slots],
        "families": [
            {
                "name": family.name, "generation": family.generation, "starter_set": family.starter_set,
                "high_strength_exception": family.high_strength_exception,
                "needed_placement": family in to_place,
                "best_anchor_chance": best_anchor_chance.get(family.chain_id, 0),
                "members": [species_name(dex) for dex in family.members],
            }
            for family in sorted(families.values(), key=lambda f: f.wild_root)
        ],
        "unplaced": unplaced,
        "special_encounters": special_encounters,
        "pinned": {name: list(spot) for name, spot in PINNED_PLACEMENTS.items()},
        "unlock_order": UNLOCK_ORDER,
    }
    if arguments.review_json:
        arguments.review_json.write_text(json.dumps(output, indent=1))
    if not arguments.dry_run:
        write_placement_table(slots, generate_encounters, display_constant)
    print(f"families: {len(families)}, needed a placement: {len(to_place)}, placed: {len(placements)}, unplaced: {len(unplaced)}")
    for entry in unplaced:
        print("  unplaced:", entry)
    by_unlock: dict[str, int] = defaultdict(int)
    for placement in placements.values():
        by_unlock[placement["slot"].unlock] += 1
    print("placed by unlock:", {unlock: by_unlock.get(unlock, 0) for unlock in UNLOCK_ORDER})
    print("free capacity (>=4%) by unlock:", dict(free_capacity_by_unlock))
    return 0


if __name__ == "__main__":
    sys.exit(main())
