#!/usr/bin/env python3
"""Check that each soft level cap in src/caps.c is the top level of the big fights it leads up to.

The soft cap (include/config/caps.h) cuts Exp. once a Pokemon reaches the cap; each cap should be the
highest level among the big fights before the next badge (gym leader, rival, villain leaders), then the Champion's, then the Champion's phase 2 rerun
(the Champion's top level plus ELITE_FOUR_PHASE_2_LEVEL_BOOST). Run it after changing a leader's team.

Usage:
    python3 tools/difficulty/check_level_caps.py      exit 1 if a cap does not match
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
CAPS_PATH: Path = REPO_ROOT / "src/caps.c"
TRAINERS_PATH: Path = REPO_ROOT / "src/data/trainers.party"
CATCH_THEM_ALL_CONSTANTS_PATH: Path = REPO_ROOT / "include/constants/catch_them_all.h"
# Cap flag -> the big fights before that badge (or title): a cap holds until its flag is set, and it is the
# highest level among these fights. Patterns are regular expressions over trainer constants.
FIGHTS_FOR_CAP_FLAG: dict[str, list[str]] = {
    "FLAG_BADGE01_GET": ["TRAINER_ROXANNE_1", r"TRAINER_(MAY|BRENDAN)_ROUTE_103_\w+"],
    "FLAG_BADGE02_GET": ["TRAINER_BRAWLY_1", r"TRAINER_(MAY|BRENDAN)_RUSTBORO_\w+"],
    "FLAG_BADGE03_GET": ["TRAINER_WATTSON_1", r"TRAINER_(MAY|BRENDAN)_ROUTE_110_\w+", "TRAINER_WALLY_MAUVILLE"],
    "FLAG_BADGE04_GET": ["TRAINER_FLANNERY_1", "TRAINER_TABITHA_MT_CHIMNEY", "TRAINER_MAXIE_MT_CHIMNEY"],
    "FLAG_BADGE05_GET": ["TRAINER_NORMAN_1"],
    "FLAG_BADGE06_GET": ["TRAINER_WINONA_1", r"TRAINER_(MAY|BRENDAN)_ROUTE_119_\w+", "TRAINER_SHELLY_WEATHER_INSTITUTE"],
    "FLAG_BADGE07_GET": ["TRAINER_TATE_AND_LIZA_1", r"TRAINER_(MAY|BRENDAN)_LILYCOVE_\w+", "TRAINER_MATT",
                         "TRAINER_TABITHA_MAGMA_HIDEOUT", "TRAINER_MAXIE_MAGMA_HIDEOUT"],
    "FLAG_BADGE08_GET": ["TRAINER_JUAN_1", "TRAINER_TABITHA_MOSSDEEP", "TRAINER_MAXIE_MOSSDEEP",
                         "TRAINER_SHELLY_SEAFLOOR_CAVERN", "TRAINER_ARCHIE"],
    "FLAG_IS_CHAMPION": ["TRAINER_WALLACE", "TRAINER_WALLY_VR_1", "TRAINER_SIDNEY", "TRAINER_PHOEBE", "TRAINER_GLACIA", "TRAINER_DRAKE"],
    "FLAG_LEGENDS_PHASE_2": ["TRAINER_WALLACE"],
}


def top_levels_by_trainer(party_text: str) -> dict[str, int]:
    """The highest Pokemon level on each trainer's team in a .party file."""
    top_levels: dict[str, int] = {}
    current_trainer: str = ""
    for line in party_text.splitlines():
        header_match: re.Match[str] | None = re.match(r"=== (TRAINER_\w+) ===", line)
        if header_match:
            current_trainer = header_match.group(1)
            continue
        level_match: re.Match[str] | None = re.match(r"Level: (\d+)$", line)
        if level_match and current_trainer:
            top_levels[current_trainer] = max(top_levels.get(current_trainer, 0), int(level_match.group(1)))
    return top_levels


def read_caps(caps_text: str, phase_2_boost: int) -> list[tuple[str, int]]:
    """The (flag, cap) pairs of sLevelCapFlagMap; "N + ELITE_FOUR_PHASE_2_LEVEL_BOOST" is evaluated."""
    table_match: re.Match[str] | None = re.search(r"sLevelCapFlagMap\[\]\[2\]\s*=\s*\{(.*?)\};", caps_text, re.DOTALL)
    if not table_match:
        raise ValueError("sLevelCapFlagMap not found in src/caps.c")
    caps: list[tuple[str, int]] = []
    for flag, value in re.findall(r"\{(FLAG_\w+),\s*([^}]+)\}", table_match.group(1)):
        terms: list[str] = value.replace("ELITE_FOUR_PHASE_2_LEVEL_BOOST", str(phase_2_boost)).split("+")
        caps.append((flag, sum(int(term) for term in terms)))
    return caps


def main() -> int:
    """Compare every cap with its fight's top level and report mismatches."""
    boost_match: re.Match[str] | None = re.search(r"#define ELITE_FOUR_PHASE_2_LEVEL_BOOST (\d+)", CATCH_THEM_ALL_CONSTANTS_PATH.read_text())
    phase_2_boost: int = int(boost_match.group(1)) if boost_match else 0
    top_levels: dict[str, int] = top_levels_by_trainer(TRAINERS_PATH.read_text())
    mismatches: list[str] = []
    for flag, cap in read_caps(CAPS_PATH.read_text(), phase_2_boost):
        patterns: list[str] | None = FIGHTS_FOR_CAP_FLAG.get(flag)
        if patterns is None:
            mismatches.append(f"{flag}: no fights known for this cap")
            continue
        fights: list[str] = [trainer for trainer in top_levels if any(re.fullmatch(pattern, trainer) for pattern in patterns)]
        hardest_fight: str = max(fights, key=lambda trainer: top_levels[trainer])
        expected: int = top_levels[hardest_fight] + (phase_2_boost if flag == "FLAG_LEGENDS_PHASE_2" else 0)
        status: str = "ok" if cap == expected else "MISMATCH"
        print(f"{flag:22} cap {cap:3}  top level {expected:3} ({hardest_fight})  {status}")
        if cap != expected:
            mismatches.append(flag)
    if mismatches:
        print(f"{len(mismatches)} cap(s) do not match: update sLevelCapFlagMap in src/caps.c")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
