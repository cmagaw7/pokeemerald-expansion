#!/usr/bin/env python3
"""Build the Pokedex app: one self-contained HTML file with this hack's data.

The game's data is C code full of macros and config switches, so instead of
parsing the headers directly this script runs four source files through the
ARM compiler's preprocessor (the same flags the build uses) and reads the
expanded result. That way every number matches the ROM: Gen 9 base stats, the
starter forms, Starter Emolga's moves and so on.

Usage:
    python3 tools/pokedex_app/build_pokedex.py            # writes build/pokedex/index.html
    python3 tools/pokedex_app/build_pokedex.py --output somewhere.html
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "tools/coverage_checker"))
sys.path.insert(0, str(REPO_ROOT / "tools/placement"))
import coverage_checker  # noqa: E402

TEMPLATE_PATH: Path = Path(__file__).resolve().parent / "template.html"
DEFAULT_OUTPUT_PATH: Path = REPO_ROOT / "build/pokedex/index.html"
PLACEMENT_TABLE_PATH: Path = REPO_ROOT / "docs/design/Placement table.md"
WILD_ENCOUNTERS_PATH: Path = REPO_ROOT / "src/data/wild_encounters.json"
PREPROCESSOR_FLAGS: list[str] = ["-E", "-P", "-iquote", "include", "-Wno-trigraphs", "-DMODERN=1", "-DTESTING=0", "-DEMERALD", "-std=gnu17"]
STAT_FIELDS: list[tuple[str, str]] = [
    ("baseHP", "HP"), ("baseAttack", "Atk"), ("baseDefense", "Def"),
    ("baseSpAttack", "SpA"), ("baseSpDefense", "SpD"), ("baseSpeed", "Spe"),
]
METHOD_LABELS: dict[str, str] = {
    "land_mons": "Grass / cave", "water_mons": "Surf", "rock_smash_mons": "Rock Smash",
    "old_rod": "Old Rod", "good_rod": "Good Rod", "super_rod": "Super Rod",
}
GENDER_LESS_VALUE: int = 255
STRING_LITERAL_PATTERN: re.Pattern[str] = re.compile(r'"((?:[^"\\]|\\.)*)"')


# --- Preprocessing and small C helpers ---

def preprocess(source_path: str) -> str:
    """Run one source file through arm-none-eabi-gcc -E and return the expanded text."""
    with tempfile.NamedTemporaryFile(suffix=".i") as output_file:
        command: list[str] = ["arm-none-eabi-gcc", *PREPROCESSOR_FLAGS, source_path, "-o", output_file.name]
        subprocess.run(command, cwd=REPO_ROOT, check=True)
        return Path(output_file.name).read_text(errors="replace")


def matching_brace(text: str, open_index: int) -> int:
    """Index of the brace that closes the one at open_index, skipping string literals."""
    depth: int = 0
    index: int = open_index
    in_string: bool = False
    while index < len(text):
        character: str = text[index]
        if in_string:
            if character == "\\":
                index += 1
            elif character == '"':
                in_string = False
        elif character == '"':
            in_string = True
        elif character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    raise ValueError("unbalanced braces")


def split_top_level(text: str) -> list[str]:
    """Split an initializer body at commas that are not inside brackets or strings."""
    parts: list[str] = []
    depth: int = 0
    start: int = 0
    in_string: bool = False
    index: int = 0
    while index < len(text):
        character: str = text[index]
        if in_string:
            if character == "\\":
                index += 1
            elif character == '"':
                in_string = False
        elif character == '"':
            in_string = True
        elif character in "({[":
            depth += 1
        elif character in ")}]":
            depth -= 1
        elif character == "," and depth == 0:
            parts.append(text[start:index].strip())
            start = index + 1
        index += 1
    tail: str = text[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def array_body(text: str, array_name: str) -> str:
    """Body of the initializer of a C array definition, such as gSpeciesInfo."""
    match: re.Match[str] | None = re.search(rf"\b{array_name}\s*\[[^\]]*\](?:\s*\[[^\]]*\])?\s*=\s*\{{", text)
    if match is None:
        raise ValueError(f"array {array_name} not found")
    open_index: int = match.end() - 1
    return text[open_index + 1 : matching_brace(text, open_index)]


def indexed_entries(body: str) -> dict[str, str]:
    """Map '[KEY] = {...}' entries of an array body to their brace contents."""
    entries: dict[str, str] = {}
    for part in split_top_level(body):
        match: re.Match[str] | None = re.match(r"\[(\w+)\]\s*=\s*\{(.*)\}\s*$", part, re.DOTALL)
        if match:
            entries[match.group(1)] = match.group(2)
    return entries


def designated_fields(body: str) -> dict[str, str]:
    """Map '.field = value' parts of a struct initializer to their raw value text."""
    fields: dict[str, str] = {}
    for part in split_top_level(body):
        match: re.Match[str] | None = re.match(r"\.(\w+)\s*=\s*(.*)$", part, re.DOTALL)
        if match:
            fields[match.group(1)] = match.group(2).strip()
    return fields


def string_value(raw_value: str) -> str:
    """Join the string literals in a value such as _("Pika") or COMPOUND_STRING("a\\n" "b")."""
    literals: list[str] = STRING_LITERAL_PATTERN.findall(raw_value)
    text: str = "".join(literals)
    text = text.replace("\\n", " ").replace("\\p", " ").replace("\\l", " ").replace('\\"', '"')
    text = text.replace("{PKMN}", "Pokémon").replace("{POKEBLOCK}", "Pokéblock")
    text = re.sub(r"\{[A-Z_ ]+\}", "", text)
    return re.sub(r"\s+", " ", text).strip()


def first_string_value(raw_value: str) -> str:
    """The first string literal in a value (item names repeat theirs inside a length check)."""
    literals: list[str] = STRING_LITERAL_PATTERN.findall(raw_value)
    return literals[0] if literals else ""


class ExpressionEvaluator:
    """Evaluate the integer C expressions the preprocessor leaves, e.g. '8 >= 5 ? 90 : 95'."""

    TOKEN_PATTERN: re.Pattern[str] = re.compile(r"\s*(0[xX][0-9a-fA-F]+|\d+\.\d+|\d+|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%()<>!~?:&|^])")
    BINARY_PRECEDENCE: dict[str, int] = {
        "||": 1, "&&": 2, "|": 3, "^": 4, "&": 5, "==": 6, "!=": 6, "<": 7, "<=": 7, ">": 7, ">=": 7,
        "<<": 8, ">>": 8, "+": 9, "-": 9, "*": 10, "/": 10, "%": 10,
    }

    def __init__(self, expression: str) -> None:
        """Tokenize the expression; unknown words make it unevaluable."""
        self.tokens: list[str] = []
        position: int = 0
        cleaned: str = re.sub(r"\b(\d+)[uUlL]+\b", r"\1", expression.strip())
        while position < len(cleaned):
            match: re.Match[str] | None = self.TOKEN_PATTERN.match(cleaned, position)
            if match is None:
                if cleaned[position:].strip() == "":
                    break
                raise ValueError(f"cannot evaluate {expression!r}")
            self.tokens.append(match.group(1))
            position = match.end()
        self.index: int = 0

    def peek(self) -> str | None:
        """The next token, or None at the end."""
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def take(self) -> str:
        """Consume and return the next token."""
        token: str = self.tokens[self.index]
        self.index += 1
        return token

    def evaluate(self) -> float:
        """Evaluate the whole expression."""
        value: float = self.ternary()
        if self.peek() is not None:
            raise ValueError("trailing tokens")
        return value

    def ternary(self) -> float:
        """condition ? a : b, right-associative."""
        condition: float = self.binary(1)
        if self.peek() == "?":
            self.take()
            when_true: float = self.ternary()
            if self.take() != ":":
                raise ValueError("expected ':'")
            when_false: float = self.ternary()
            return when_true if condition else when_false
        return condition

    def binary(self, minimum_precedence: int) -> float:
        """Binary operators by precedence climbing."""
        left: float = self.unary()
        while True:
            operator: str | None = self.peek()
            if operator not in self.BINARY_PRECEDENCE or self.BINARY_PRECEDENCE[operator] < minimum_precedence:
                return left
            self.take()
            right: float = self.binary(self.BINARY_PRECEDENCE[operator] + 1)
            left = self.apply(operator, left, right)

    @staticmethod
    def apply(operator: str, left: float, right: float) -> float:
        """Apply one binary operator with C integer semantics where it matters."""
        if operator == "/":
            return int(left / right) if isinstance(left, int) and isinstance(right, int) else left / right
        operations: dict = {
            "||": lambda a, b: int(bool(a) or bool(b)), "&&": lambda a, b: int(bool(a) and bool(b)),
            "|": lambda a, b: int(a) | int(b), "^": lambda a, b: int(a) ^ int(b), "&": lambda a, b: int(a) & int(b),
            "==": lambda a, b: int(a == b), "!=": lambda a, b: int(a != b), "<": lambda a, b: int(a < b),
            "<=": lambda a, b: int(a <= b), ">": lambda a, b: int(a > b), ">=": lambda a, b: int(a >= b),
            "<<": lambda a, b: int(a) << int(b), ">>": lambda a, b: int(a) >> int(b), "+": lambda a, b: a + b,
            "-": lambda a, b: a - b, "*": lambda a, b: a * b, "%": lambda a, b: int(a) % int(b),
        }
        return operations[operator](left, right)

    def unary(self) -> float:
        """Unary minus, not, complement, parentheses and numbers."""
        token: str = self.take()
        if token == "-":
            return -self.unary()
        if token == "+":
            return self.unary()
        if token == "!":
            return int(not self.unary())
        if token == "~":
            return ~int(self.unary())
        if token == "(":
            value: float = self.ternary()
            if self.take() != ")":
                raise ValueError("expected ')'")
            return value
        if token.lower().startswith("0x"):
            return int(token, 16)
        return float(token) if "." in token else int(token)


def number_value(raw_value: str, default: int = 0) -> int:
    """Evaluate an integer field, or return the default if it is not a plain expression."""
    try:
        return int(ExpressionEvaluator(raw_value).evaluate())
    except (ValueError, IndexError, ZeroDivisionError):
        return default


def choice_value(raw_value: str) -> str:
    """Resolve a config choice between constants, e.g. '8 >= 1 ? TYPE_DARK : TYPE_NORMAL' -> 'TYPE_DARK'."""
    text: str = raw_value.strip()
    while text.startswith("(") and text.endswith(")"):
        text = text[1:-1].strip()
    match: re.Match[str] | None = re.match(r"^(.+?)\s*\?\s*(\w+)\s*:\s*(.+)$", text, re.DOTALL)
    if match is None:
        return text
    return choice_value(match.group(2) if number_value(match.group(1)) else match.group(3))


def braced_choices(raw_value: str) -> list[str]:
    """Constants in a braced list, each config choice resolved: '{ TYPE_ELECTRIC, (8 >= 1 ? TYPE_STEEL : ...) }'."""
    inner: str = raw_value.strip()
    if inner.startswith("{") and inner.endswith("}"):
        inner = inner[1:-1]
    return [choice_value(part) for part in split_top_level(inner) if part]


def pretty_constant(constant: str, prefix: str) -> str:
    """Turn ITEM_THUNDER_STONE into 'Thunder Stone' when no name table has it."""
    words: str = constant.removeprefix(prefix).replace("_", " ").lower()
    return " ".join(word.capitalize() for word in words.split())


# --- Data extraction ---

@dataclass
class GameText:
    """Name tables read from the preprocessed sources."""

    move_names: dict[str, str]
    item_names: dict[str, str]
    ability_names: dict[str, str]
    type_names: dict[str, str]


def read_types(battle_main_text: str) -> tuple[list[str], dict[str, str], dict[str, dict[str, float]]]:
    """Type order, display names and the effectiveness chart (attacker -> defender -> multiplier)."""
    enum_match: re.Match[str] | None = re.search(r"enum __attribute__\(\(packed\)\) Type\s*\{(.*?)\}", battle_main_text, re.DOTALL)
    if enum_match is None:
        raise ValueError("enum Type not found")
    type_order: list[str] = [part.split("=")[0].strip() for part in split_top_level(enum_match.group(1)) if part.strip().startswith("TYPE_")]
    type_order = [name for name in type_order if name not in ("NUMBER_OF_MON_TYPES",)]
    type_names: dict[str, str] = {}
    for type_constant, body in indexed_entries(array_body(battle_main_text, "gTypesInfo")).items():
        type_names[type_constant] = string_value(designated_fields(body).get("name", "")) or pretty_constant(type_constant, "TYPE_")
    chart: dict[str, dict[str, float]] = {}
    chart_body: str = array_body(battle_main_text, "gTypeEffectivenessTable")
    for part in split_top_level(chart_body):
        match: re.Match[str] | None = re.match(r"\[(\w+)\]\s*=\s*\{(.*)\}\s*$", part, re.DOTALL)
        if not match:
            continue
        multipliers: list[float] = [float(value) for value in re.findall(r"\(\(([\d.]+)\) \* 4096", match.group(2))]
        chart[match.group(1)] = dict(zip(type_order, multipliers))
    return type_order, type_names, chart


def read_moves(move_text: str, type_names: dict[str, str]) -> dict[str, dict]:
    """Every move's name, type, category, power, accuracy, PP, priority and description."""
    moves: dict[str, dict] = {}
    categories: dict[str, str] = {"DAMAGE_CATEGORY_PHYSICAL": "Physical", "DAMAGE_CATEGORY_SPECIAL": "Special", "DAMAGE_CATEGORY_STATUS": "Status"}
    for move_constant, body in indexed_entries(array_body(move_text, "gMovesInfo")).items():
        fields: dict[str, str] = designated_fields(body)
        name: str = string_value(fields.get("name", ""))
        if not name or move_constant in ("MOVE_NONE",):
            continue
        moves[move_constant] = {
            "name": name,
            "type": type_names.get(choice_value(fields.get("type", "")), ""),
            "category": categories.get(choice_value(fields.get("category", "")), ""),
            "power": number_value(fields.get("power", "0")),
            "accuracy": number_value(fields.get("accuracy", "0")),
            "pp": number_value(fields.get("pp", "0")),
            "priority": number_value(fields.get("priority", "0")),
            "description": string_value(fields.get("description", "")),
        }
    return moves


def read_abilities(pokemon_text: str) -> dict[str, dict]:
    """Every ability's name and description."""
    abilities: dict[str, dict] = {}
    for ability_constant, body in indexed_entries(array_body(pokemon_text, "gAbilitiesInfo")).items():
        fields: dict[str, str] = designated_fields(body)
        abilities[ability_constant] = {"name": string_value(fields.get("name", "")), "description": string_value(fields.get("description", ""))}
    return abilities


def read_item_names(item_text: str) -> dict[str, str]:
    """Every item's display name."""
    names: dict[str, str] = {}
    for item_constant, body in indexed_entries(array_body(item_text, "gItemsInfo")).items():
        name: str = first_string_value(designated_fields(body).get("name", ""))
        if name:
            names[item_constant] = name
    return names


def read_learnsets(pokemon_text: str) -> tuple[dict[str, list[tuple[int, str]]], dict[str, list[str]]]:
    """Level-up learnsets (symbol -> [(level, move)]) and plain move lists (teachable and egg moves)."""
    level_up: dict[str, list[tuple[int, str]]] = {}
    for match in re.finditer(r"static const struct LevelUpMove (\w+)\[\] = \{(.*?)\};", pokemon_text, re.DOTALL):
        entries: list[tuple[int, str]] = [
            (number_value(level), move) for move, level in re.findall(r"\{\s*\.move = (MOVE_\w+), \.level = ([^}]+?)\s*\}", match.group(2))
        ]
        level_up[match.group(1)] = [(level, move) for level, move in entries if move != "MOVE_UNAVAILABLE"]
    move_lists: dict[str, list[str]] = {}
    for match in re.finditer(r"static const u16 (\w+(?:Teachable|EggMove)Learnset)\[\] = \{(.*?)\};", pokemon_text, re.DOTALL):
        move_lists[match.group(1)] = [move for move in re.findall(r"MOVE_\w+", match.group(2)) if move != "MOVE_UNAVAILABLE"]
    return level_up, move_lists


def read_dex_texts(pokemon_text: str) -> dict[str, str]:
    """Shared Pokedex entries defined as named arrays (gPikachuPokedexText and similar)."""
    return {match.group(1): string_value(match.group(2))
            for match in re.finditer(r"const u8 (g\w+PokedexText)\[\] = (.*?);", pokemon_text, re.DOTALL)}


def condition_text(condition_name: str, value: str, extra: str, game_text: GameText) -> str | None:
    """Readable text for one evolution condition; None for conditions not worth showing."""
    times: dict[str, str] = {"TIME_DAY": "during the day", "TIME_NIGHT": "at night", "TIME_MORNING": "in the morning", "TIME_EVENING": "in the evening"}
    simple: dict[str, str] = {
        "IF_ATK_GT_DEF": "Attack > Defense", "IF_ATK_EQ_DEF": "Attack = Defense", "IF_ATK_LT_DEF": "Attack < Defense",
        "IF_AMPED_NATURE": "with an Amped nature", "IF_LOW_KEY_NATURE": "with a Low Key nature",
    }
    if condition_name in ("IF_NOT_REGION", "IF_PID_MODULO_100_GT", "IF_PID_MODULO_100_EQ", "IF_PID_UPPER_MODULO_10_GT", "IF_PID_UPPER_MODULO_10_LT"):
        return None
    if condition_name in simple:
        return simple[condition_name]
    if condition_name == "IF_GENDER":
        return "male only" if "MALE" in value and "FEMALE" not in value else "female only"
    if condition_name == "IF_TIME":
        return times.get(value, pretty_constant(value, "TIME_").lower())
    if condition_name == "IF_NOT_TIME":
        return "not " + times.get(value, pretty_constant(value, "TIME_").lower())
    if condition_name == "IF_MIN_FRIENDSHIP":
        return "high friendship"
    if condition_name in ("IF_HOLD_ITEM",):
        return "holding " + game_text.item_names.get(value, pretty_constant(value, "ITEM_"))
    if condition_name in ("IF_KNOWS_MOVE",):
        return "knowing " + game_text.move_names.get(value, pretty_constant(value, "MOVE_"))
    if condition_name == "IF_KNOWS_MOVE_TYPE":
        return "knowing a " + game_text.type_names.get(value, pretty_constant(value, "TYPE_")) + " move"
    if condition_name == "IF_SPECIES_IN_PARTY":
        return "with " + pretty_constant(value, "SPECIES_") + " in the party"
    if condition_name == "IF_TYPE_IN_PARTY":
        return "with a " + game_text.type_names.get(value, pretty_constant(value, "TYPE_")) + " type in the party"
    if condition_name == "IF_TRADE_PARTNER_SPECIES":
        return "traded for " + pretty_constant(value, "SPECIES_")
    if condition_name == "IF_IN_MAPSEC":
        return "in " + pretty_constant(value, "MAPSEC_")
    if condition_name == "IF_IN_MAP":
        return "in " + pretty_constant(value, "MAP_")
    if condition_name == "IF_WEATHER":
        return "in " + pretty_constant(value, "WEATHER_").lower() + " weather"
    if condition_name == "IF_REGION":
        return "only in " + pretty_constant(value, "REGION_") + " (not possible in Hoenn)"
    if condition_name == "IF_BAG_ITEM_COUNT":
        return f"with {extra or '?'} {game_text.item_names.get(value, pretty_constant(value, 'ITEM_'))} in the bag"
    if condition_name.startswith("IF_MIN_") and value:
        return pretty_constant(condition_name, "IF_MIN_").lower() + f" {value}+"
    if condition_name == "IF_NATURE":
        return pretty_constant(value, "NATURE_") + " nature"
    return pretty_constant(condition_name, "IF_").lower() + (f" {pretty_constant(value, '')}" if value else "")


def read_evolutions(raw_value: str, game_text: GameText) -> list[dict]:
    """Evolutions of one species as {target, text} from its expanded EVOLUTION(...) list."""
    evolutions: list[dict] = []
    open_index: int = raw_value.find("{")
    if open_index == -1:
        return evolutions
    body: str = raw_value[open_index + 1 : matching_brace(raw_value, open_index)]
    for entry in split_top_level(body):
        inner_match: re.Match[str] | None = re.match(r"\{(.*)\}$", entry.strip(), re.DOTALL)
        if not inner_match:
            continue
        parts: list[str] = split_top_level(inner_match.group(1))
        if len(parts) < 3 or not parts[2].startswith("SPECIES_"):
            continue
        method, parameter, target = parts[0], parts[1], parts[2]
        conditions: list[tuple[str, str, str]] = []
        if len(parts) > 3:
            for condition_match in re.finditer(r"\{(IF_\w+)(?:,\s*([^,}]+))?(?:,\s*([^,}]+))?\}", parts[3]):
                conditions.append((condition_match.group(1), (condition_match.group(2) or "").strip(), (condition_match.group(3) or "").strip()))
        if method == "EVO_LEVEL":
            level: int = number_value(parameter)
            text: str = f"Level {level}" if level > 1 else "Level up"
        elif method == "EVO_ITEM":
            text = "Use " + game_text.item_names.get(parameter, pretty_constant(parameter, "ITEM_"))
        elif method == "EVO_TRADE":
            text = "Trade"
        elif method == "EVO_SCRIPT_TRIGGER":
            text = "Special trigger (" + pretty_constant(parameter, "EVO_TRIGGER_") + ")"
        elif method == "EVO_LEVEL_BATTLE_ONLY":
            text = f"Level {number_value(parameter)} in battle"
        elif method == "EVO_BATTLE_END":
            text = "After a battle"
        elif method == "EVO_SPLIT_FROM_EVO":
            text = "Appears when another evolution happens"
        elif method == "EVO_NONE":
            continue
        else:
            text = pretty_constant(method, "EVO_")
        details: list[str] = [detail for detail in (condition_text(*condition, game_text) for condition in conditions) if detail]
        if details:
            text += ", " + ", ".join(details)
        evolutions.append({"target": target, "text": text})
    return evolutions


def female_percent(gender_value: int) -> float | None:
    """Female share from a gender ratio byte (PERCENT_FEMALE(x) stores x * 255 / 100); None if genderless."""
    if gender_value == GENDER_LESS_VALUE:
        return None
    if gender_value >= 254:
        return 100.0
    return round(gender_value * 100 / 255 * 2) / 2


def read_species(pokemon_text: str, game_text: GameText, abilities: dict[str, dict], dex_numbers: dict[str, int]) -> dict[str, dict]:
    """Every species entry with a National Dex number, as the app shows it."""
    level_up, move_lists = read_learnsets(pokemon_text)
    dex_texts: dict[str, str] = read_dex_texts(pokemon_text)
    growth_names: dict[str, str] = {
        "GROWTH_MEDIUM_FAST": "Medium Fast", "GROWTH_ERRATIC": "Erratic", "GROWTH_FLUCTUATING": "Fluctuating",
        "GROWTH_MEDIUM_SLOW": "Medium Slow", "GROWTH_FAST": "Fast", "GROWTH_SLOW": "Slow",
    }
    species: dict[str, dict] = {}
    for species_constant, body in indexed_entries(array_body(pokemon_text, "gSpeciesInfo")).items():
        fields: dict[str, str] = designated_fields(body)
        dex_number: int = dex_numbers.get(fields.get("natDexNum", ""), 0)
        if dex_number == 0 or species_constant == "SPECIES_EGG":
            continue
        types: list[str] = []
        for type_constant in braced_choices(fields.get("types", "")):
            if game_text.type_names.get(type_constant) and game_text.type_names[type_constant] not in types:
                types.append(game_text.type_names[type_constant])
        ability_constants: list[str] = braced_choices(fields.get("abilities", ""))
        ability_list: list[dict] = []
        for slot_index, ability_constant in enumerate(ability_constants):
            if ability_constant == "ABILITY_NONE" or ability_constant not in abilities:
                continue
            entry: dict = {**abilities[ability_constant], "hidden": slot_index == 2}
            if entry not in ability_list:
                ability_list.append(entry)
        description_raw: str = fields.get("description", "")
        description: str = dex_texts.get(description_raw.strip(), "") or string_value(description_raw)
        gender_value: int = number_value(fields.get("genderRatio", "0"))
        egg_groups: list[str] = sorted({pretty_constant(group, "EGG_GROUP_") for group in braced_choices(fields.get("eggGroups", "")) if group.startswith("EGG_GROUP_")})
        held_items: list[str] = [
            f"{game_text.item_names.get(fields[key], pretty_constant(fields[key], 'ITEM_'))} ({label})"
            for key, label in (("itemCommon", "50%"), ("itemRare", "5%")) if key in fields and fields[key] != "ITEM_NONE"
        ]
        flags: list[str] = [name for name in ("isMegaEvolution", "isPrimalReversion", "isGigantamax", "isTotem", "isUltraBurst", "isTeraForm")
                            if number_value(fields.get(name, "0"))]
        species[species_constant] = {
            "id": species_constant,
            "dex": dex_number,
            "name": string_value(fields.get("speciesName", "")),
            "category": string_value(fields.get("categoryName", "")),
            "types": types,
            "stats": [number_value(fields.get(field_name, "0")) for field_name, _ in STAT_FIELDS],
            "abilities": ability_list,
            "catchRate": number_value(fields.get("catchRate", "0")),
            "genderFemalePercent": female_percent(gender_value),
            "eggGroups": egg_groups,
            "growth": growth_names.get(choice_value(fields.get("growthRate", "")), choice_value(fields.get("growthRate", ""))),
            "heightMeters": number_value(fields.get("height", "0")) / 10,
            "weightKilograms": number_value(fields.get("weight", "0")) / 10,
            "description": description,
            "heldItems": held_items,
            "battleOnly": bool(flags),
            "legendary": bool(number_value(fields.get("isLegendary", "0")) or number_value(fields.get("isMythical", "0"))
                              or number_value(fields.get("isUltraBeast", "0")) or number_value(fields.get("isParadox", "0"))),
            "cannotBeTraded": bool(number_value(fields.get("cannotBeTraded", "0"))),
            "levelUp": level_up.get(fields.get("levelUpLearnset", ""), []),
            "teachable": move_lists.get(fields.get("teachableLearnset", ""), []),
            "eggMoves": move_lists.get(fields.get("eggMoveLearnset", ""), []),
            "evolutions": read_evolutions(fields.get("evolutions", ""), game_text) if "evolutions" in fields else [],
        }
    return species


def read_areas(species_constants: set[str]) -> list[dict]:
    """Every Hoenn wild area from the Placement table, with its tables from wild_encounters.json."""
    from place_families import area_to_map_id  # the placer's own area-name -> map id rule

    area_rows: list[tuple[str, str, str]] = []
    for line in PLACEMENT_TABLE_PATH.read_text().splitlines():
        if line.startswith("| ") and not line.startswith(("| Area", "| ---")):
            cells: list[str] = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                area_rows.append((cells[0], cells[1], area_to_map_id(cells[0])))
    wild_data: dict = json.loads(WILD_ENCOUNTERS_PATH.read_text())
    group: dict = next(group for group in wild_data["wild_encounter_groups"] if group.get("label") == "gWildMonHeaders")
    rates_by_type: dict[str, list[int]] = {field_info["type"]: field_info["encounter_rates"] for field_info in group["fields"]}
    fishing_groups: dict[str, list[int]] = next(field_info for field_info in group["fields"] if field_info["type"] == "fishing_mons")["groups"]
    encounters_by_map: dict[str, dict] = {encounter["map"]: encounter for encounter in group["encounters"] if "map" in encounter}
    areas: list[dict] = []
    for area_name, unlock, map_id in area_rows:
        encounter: dict | None = encounters_by_map.get(map_id)
        if encounter is None:
            continue
        tables: list[dict] = []
        for table_type, rates in rates_by_type.items():
            if table_type not in encounter:
                continue
            slot_groups: dict[str, list[int]] = fishing_groups if table_type == "fishing_mons" else {table_type: list(range(len(rates)))}
            for group_name, slot_indexes in slot_groups.items():
                slots: list[dict] = []
                for slot_index in slot_indexes:
                    mon: dict = encounter[table_type]["mons"][slot_index]
                    slots.append({"species": mon["species"] if mon["species"] in species_constants else mon["species"],
                                  "rate": rates[slot_index], "minLevel": mon["min_level"], "maxLevel": mon["max_level"]})
                tables.append({"method": METHOD_LABELS.get(group_name, group_name), "slots": slots})
        areas.append({"name": area_name, "unlock": unlock, "map": map_id, "tables": tables})
    return areas


LEGENDS_SOURCE_PATH: Path = REPO_ROOT / "src/catch_them_all_legends.c"
PHASE_2_TEXT: str = "Phase 2 (beat the Champion again after all eight first gym rematches)"
LEGEND_CONDITION_TEXTS: dict[str, str] = {
    "LEGEND_ALWAYS": "",
    "LEGEND_AFTER_REGIS": " Shows up once Regirock, Regice and Registeel are caught.",
    "LEGEND_AFTER_REGIGIGAS": " Shows up once Regigigas is caught.",
    "LEGEND_AFTER_FORCES": " Shows up once Tornadus, Thundurus and Enamorus are caught.",
    "LEGEND_AFTER_LOYAL_THREE": " Shows up once Okidogi, Munkidori and Fezandipiti are caught.",
}
GIFT_TRAINER_NAMES: dict[str, str] = {
    "TRAINER_ROXANNE_2": "Roxanne", "TRAINER_BRAWLY_2": "Brawly", "TRAINER_WATTSON_2": "Wattson",
    "TRAINER_FLANNERY_2": "Flannery", "TRAINER_NORMAN_2": "Norman", "TRAINER_WINONA_2": "Winona",
    "TRAINER_TATE_AND_LIZA_2": "Tate & Liza", "TRAINER_JUAN_2": "Juan",
}
EXTRA_GIFT_TEXTS: dict[str, str] = {
    "SPECIES_POIPOLE": f"{PHASE_2_TEXT}: the scientist in the Mossdeep Space Center gives one at level 40 after your first Ultra Wormhole.",
    "SPECIES_KUBFU": f"{PHASE_2_TEXT}: the black belt in Dewford Town gives two at level 10, and evolves them with either scroll.",
}


def map_display_name(map_folder_name: str) -> str:
    """Turn a map folder name such as SealedChamber_InnerRoom into "Sealed Chamber Inner Room"."""
    spaced: str = re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", map_folder_name.replace("_", " "))
    return spaced.replace("Mt ", "Mt. ")


def c_table_body(source_text: str, table_name: str) -> str:
    """The text between the braces of a C table such as sRoamerWaves."""
    match: re.Match[str] | None = re.search(rf"\b{table_name}\b[^=;]*=\s*\{{(.*?)\}};", source_text, re.DOTALL)
    return match.group(1) if match else ""


def read_special_encounters(species_names: dict[str, str]) -> dict[str, str]:
    """How to get each legendary, mythical, Ultra Beast and paradox Pokemon this hack adds, keyed by species constant.

    Reads the tables in src/catch_them_all_legends.c and the maps' object events, so the text follows the game.
    """
    source_text: str = LEGENDS_SOURCE_PATH.read_text()
    name_of = lambda constant: species_names.get(constant, constant.replace("SPECIES_", "").title())  # noqa: E731
    texts: dict[str, str] = {}

    for wave_number, wave_text in enumerate(re.findall(r"\{\s*\{([^}]*)\}", c_table_body(source_text, "sRoamerWaves")), start=1):
        wave_species: list[str] = [constant for constant in re.findall(r"SPECIES_\w+", wave_text) if constant != "SPECIES_NONE"]
        for constant in wave_species:
            others: list[str] = [name_of(other) for other in wave_species if other != constant]
            land_only: str = " Land routes only." if constant in ("SPECIES_RAIKOU", "SPECIES_ENTEI") else ""
            texts[constant] = (f"{PHASE_2_TEXT}: roams Hoenn in roamer wave {wave_number} with {', '.join(others)}, level 50. "
                               f"The next wave starts once the whole wave is caught; a knocked-out roamer heals and keeps roaming.{land_only}")

    for gift_kind, gift_value, constant in re.findall(r"\{\s*(GIFT_\w+),\s*(\w+),\s*(SPECIES_\w+)", c_table_body(source_text, "sMythicalGifts")):
        if constant == "SPECIES_NONE":
            continue
        if gift_kind == "GIFT_DEX_COUNT":
            reason: str = f"once you have caught {gift_value} species"
        elif gift_value == "TRAINER_WALLACE":
            reason = "after you beat Wallace's rematch"
        elif gift_kind == "GIFT_TRAINER":
            reason = f"after you beat {GIFT_TRAINER_NAMES.get(gift_value, gift_value)}'s first gym rematch"
        else:
            reason = "once phase 2 opens"
        egg: str = " as an Egg" if constant == "SPECIES_MANAPHY" else ""
        texts[constant] = f"Gift{egg} from the deliveryman upstairs in any Pokemon Center, {reason}."

    rift_routes: list[str] = [map_display_name(route.replace("MAP_", "").title().replace("_", ""))
                              for route in re.findall(r"\{\s*(MAP_ROUTE\d+),", source_text)]
    route_list: str = ", ".join(route.replace("Route ", "") for route in rift_routes)
    rift_where: str = f"one at a time on Routes {route_list}; it moves after each battle, and the Space Center scientist says where"
    for constant in re.findall(r"SPECIES_\w+", c_table_body(source_text, "sUltraBeasts")):
        texts[constant] = f"{PHASE_2_TEXT}: Ultra Wormhole, {rift_where}. Level 60."
    for constant in re.findall(r"SPECIES_\w+", c_table_body(source_text, "sParadoxPokemon")):
        texts[constant] = f"{PHASE_2_TEXT}: time rift, {rift_where}. Level 60."
    texts["SPECIES_NECROZMA"] = f"{PHASE_2_TEXT}: Ultra Wormhole once every Ultra Beast is caught, level 70."
    texts["SPECIES_COSMOG"] = f"{PHASE_2_TEXT}: the Ultra Wormhole after Necrozma gives two Cosmog at level 5."
    for constant in ("SPECIES_KORAIDON", "SPECIES_MIRAIDON"):
        texts[constant] = f"{PHASE_2_TEXT}: time rift once every paradox Pokemon is caught, level 70."
    texts["SPECIES_TERAPAGOS"] = f"{PHASE_2_TEXT}: time rift once Koraidon and Miraidon are caught, level 70."

    conditions: dict[str, str] = dict(re.findall(r"\{\s*(SPECIES_\w+),\s*FLAG_\w+,\s*(LEGEND_\w+)\s*\}", c_table_body(source_text, "sStaticLegends")))
    for map_json_path in sorted((REPO_ROOT / "data/maps").glob("*/map.json")):
        for object_event in json.loads(map_json_path.read_text()).get("object_events", []):
            if object_event.get("script") != "CatchThemAll_EventScript_StaticLegend":
                continue
            graphics_match: re.Match[str] | None = re.search(r"OBJ_EVENT_GFX_SPECIES\((\w+)\)", object_event.get("graphics_id", ""))
            if graphics_match:
                constant = "SPECIES_" + graphics_match.group(1)
                texts[constant] = (f"{PHASE_2_TEXT}: stands in {map_display_name(map_json_path.parent.name)}, level 70. "
                                   f"Stays until caught.{LEGEND_CONDITION_TEXTS.get(conditions.get(constant, ''), '')}")
    texts.update(EXTRA_GIFT_TEXTS)
    return texts


def read_coverage(work_folder: Path) -> dict:
    """Run the coverage checker and keep what the app's Debug tab shows.

    The checker exits with 1 while species are still missing, so only a missing report is an error.
    """
    json_path: Path = work_folder / "coverage.json"
    subprocess.run([sys.executable, str(REPO_ROOT / "tools/coverage_checker/coverage_checker.py"), "--json", str(json_path)],
                   cwd=REPO_ROOT, check=False, stdout=subprocess.DEVNULL)
    if not json_path.exists():
        raise RuntimeError("the coverage checker wrote no report")
    return json.loads(json_path.read_text())


def main() -> int:
    """Read the game data, build the payload and write the HTML file."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH, help="where to write the HTML file")
    arguments: argparse.Namespace = parser.parse_args()

    pokemon_text: str = preprocess("src/pokemon.c")
    battle_main_text: str = preprocess("src/battle_main.c")
    move_text: str = preprocess("src/move.c")
    item_text: str = preprocess("src/item.c")

    type_order, type_names, chart = read_types(battle_main_text)
    moves: dict[str, dict] = read_moves(move_text, type_names)
    abilities: dict[str, dict] = read_abilities(pokemon_text)
    game_text: GameText = GameText(
        move_names={constant: move["name"] for constant, move in moves.items()},
        item_names=read_item_names(item_text),
        ability_names={constant: ability["name"] for constant, ability in abilities.items()},
        type_names=type_names,
    )
    dex_numbers: dict[str, int] = coverage_checker.parse_national_dex_numbers(REPO_ROOT)
    species: dict[str, dict] = read_species(pokemon_text, game_text, abilities, dex_numbers)
    areas: list[dict] = read_areas(set(species))
    special_encounters: dict[str, str] = read_special_encounters({constant: entry["name"] for constant, entry in species.items()})
    for constant, how_to_get in special_encounters.items():
        # Some constants are aliases of a first form (SPECIES_GIRATINA is SPECIES_GIRATINA_ALTERED), so fall back to that form.
        target: str | None = constant if constant in species else next((form for form in species if form.startswith(constant + "_")), None)
        if target:
            species[target]["howToGet"] = how_to_get
    with tempfile.TemporaryDirectory() as work_folder:
        coverage: dict = read_coverage(Path(work_folder))

    playable_types: list[str] = [type_names[name] for name in type_order if name not in ("TYPE_NONE", "TYPE_MYSTERY", "TYPE_STELLAR")]
    type_chart: dict[str, dict[str, float]] = {
        type_names[attacker]: {type_names[defender]: value for defender, value in row.items() if type_names.get(defender) in playable_types}
        for attacker, row in chart.items() if type_names.get(attacker) in playable_types
    }
    used_moves: set[str] = set()
    for entry in species.values():
        used_moves.update(move for _, move in entry["levelUp"])
        used_moves.update(entry["teachable"])
        used_moves.update(entry["eggMoves"])
    payload: dict = {
        "types": playable_types,
        "typeChart": type_chart,
        "species": list(species.values()),
        "moves": {constant: move for constant, move in moves.items() if constant in used_moves},
        "areas": areas,
        "coverage": coverage,
    }
    html: str = TEMPLATE_PATH.read_text().replace("/*__POKEDEX_DATA__*/null", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(html)
    print(f"wrote {arguments.output}: {len(species)} species entries, {len(payload['moves'])} moves, {len(areas)} areas, "
          f"{len(html) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
