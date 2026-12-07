# Catch Them All: Emerald hack

Personal ROM hack on pokeemerald-expansion (Hoenn / Emerald build) where all 1,025 species are obtainable in one save, with modern battle mechanics. Not for public release.

## Design docs

The design lives in `docs/design/` (exported from the design doc):

- `Design.md`: goals, non-goals, acquisition plan, placement rules, battle config, testing, milestones
- `Placement table.md`: one row per wild area with unlock point and vanilla levels; source of truth for wild encounters
- `Item and form sources.md`: missing evolution items and the regional-tourist trades
- `Setup checklist.md`: environment setup

Read the relevant doc before starting a milestone. If a decision isn't in the docs, ask me instead of guessing, and update the doc once we decide.

## Commands

- Build: `make -j$(nproc)` produces `pokeemerald.gba`
- Engine tests: `make check`
- Coverage: `python3 tools/coverage_checker/coverage_checker.py` (add `--allow-trade-evolutions` once the trade NPC exists). Run it after any change to encounters, gifts, trades, items or evolutions, and report the new count.

## Rules

- Don't change the existing story, dialogue or regions. New NPCs, items, events and dialogue are fine when a feature needs them; add each one to the New content log in `docs/design/Design.md`.
- Build only the Emerald target. Maps tagged `REGION_KANTO` belong to the FireRed build; leave them alone.
- Prefer config switches in `include/config/` over code changes when the expansion already supports a feature.
- Wild encounters come from the placement table via the generator script; don't hand-edit `src/data/wild_encounters.json` once the generator exists.
- Tell me before running any `sudo` command, and before anything that changes save data layout (it can break existing saves).

## Workflow

- One feature per branch: `feature/<description>-CM`, bugfixes `bugfix/<description>-CM`. Branch names match the milestones in Design.md.
- Commit small but meaningful steps.
- A feature isn't done until: the ROM builds, `make check` passes, the coverage checker runs, and I've given a targeted in-game check a pass.
- I like working through logic with hints; explain the why with concrete examples, briefly.

## Code style

- C: follow the surrounding expansion code style.
- Python: docstrings on functions and classes; explicit type hints on parameters, returns and variables; descriptive, unabbreviated names.
