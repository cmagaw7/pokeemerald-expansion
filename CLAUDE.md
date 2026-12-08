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
- Engine tests: `make check` (slow; only for branches that touch the ROM, see "Does a branch touch the ROM?" in Design.md Testing)
- Encounters: `python3 tools/placement/generate_encounters.py` writes `src/data/wild_encounters.json` from the Placement table (`--check` to verify)
- Coverage: `python3 tools/coverage_checker/coverage_checker.py` (add `--allow-trade-evolutions` once the trade NPC exists). Run it after any change to encounters, gifts, trades, items or evolutions, and report the new count.

## Rules

- Don't change the existing story, dialogue or regions. New NPCs, items, events and dialogue are fine when a feature needs them; add each one to the New content log in `docs/design/Design.md`.
- Build only the Emerald target. Maps tagged `REGION_KANTO` belong to the FireRed build; leave them alone.
- Prefer config switches in `include/config/` over code changes when the expansion already supports a feature.
- Wild encounters come from the placement table via the generator script; don't hand-edit `src/data/wild_encounters.json` once the generator exists.
- Tell me before running any `sudo` command, and before anything that changes save data layout (it can break existing saves).
- Stay inside this repo folder (`/home/charl/repos/CatchemAll`). Don't read, list, search or change anything outside it: not other repos, not the home folder, not Windows drives under `/mnt/c`. Installed system tools (compilers, Python) are fine to run. If a task needs a file from elsewhere, ask me to copy it into the repo. `.claude/settings.json` enforces this with a hook on the file tools and a Bash sandbox; don't weaken those settings without asking.

## Workflow

- One feature per branch: `feature/<description>-CM`, bugfixes `bugfix/<description>-CM`. Branch names match the milestones in Design.md.
- Commit small but meaningful steps.
- A feature isn't done until: the ROM builds and the coverage checker runs. If the branch touches the ROM, also: `make check` passes and I've given a targeted in-game check a pass. Docs- and tool-only branches skip those two.
- I like working through logic with hints; explain the why with concrete examples, briefly.

## Code style

- C: follow the surrounding expansion code style.
- Python: docstrings on functions and classes; explicit type hints on parameters, returns and variables; descriptive, unabbreviated names.
