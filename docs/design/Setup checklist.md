# Setup checklist

Everything here is free. On Windows the build runs inside WSL (Ubuntu); on Linux or macOS skip step 1. The repo's INSTALL.md has the exact commands. Claude Code can do everything after step 2; run any `sudo` line yourself.

## Build environment

- [x] 1\. WSL2 + Ubuntu (Windows only): `wsl --install` in an admin PowerShell, then reboot
- [x] 2\. Claude Code installed inside Ubuntu and signed in
- [ ] 3\. Build packages: `sudo apt install build-essential binutils-arm-none-eabi gcc-arm-none-eabi libnewlib-arm-none-eabi git libpng-dev python3`
- [x] 4\. Clone (not Download Zip): `git clone https://github.com/rh-hideout/pokeemerald-expansion`
- [ ] 5\. First build: `make -j$(nproc)` produces `pokeemerald.gba`

## Tools

- [ ] mGBA (emulator, save states, local link for self-trading): mgba.io
- [ ] Porymap (map and event editor): github.com/huderlem/porymap
- [ ] VS Code + WSL extension

## Desktop shortcut

- [ ] Game folder created, e.g. `C:\Games\CatchEmAll\`
- [ ] Build step copies each new ROM there as `catchemall.gba`
- [ ] Desktop shortcut target: `"C:\Program Files\mGBA\mGBA.exe" "C:\Games\CatchEmAll\catchemall.gba"`
- [ ] Save backup habit before big changes (`catchemall.sav` sits next to the ROM)

## Data

- [ ] PokeAPI species CSV for the coverage checker: `data/v2/csv/pokemon_species.csv` in github.com/PokeAPI/pokeapi

**Not needed:** an original Emerald ROM. The expansion builds entirely from source.
