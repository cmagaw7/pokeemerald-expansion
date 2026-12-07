#!/usr/bin/env bash
# Build the ROM and open it in mGBA for Windows.
# Usage: ./play.sh            (build + launch)
#        ./play.sh --no-build (launch the last build)
# Override the emulator location with MGBA_EXE=/mnt/c/path/to/mGBA.exe
set -euo pipefail

cd "$(dirname "$0")"

MGBA_EXE="${MGBA_EXE:-/mnt/c/Program Files/mGBA/mGBA.exe}"

if [[ ! -x "$MGBA_EXE" ]]; then
    echo "mGBA not found at: $MGBA_EXE"
    echo "Install it on Windows (https://mgba.io/downloads.html, or 'winget install JeffreyPfau.mGBA'),"
    echo "or set MGBA_EXE to where mGBA.exe lives."
    exit 1
fi

if [[ "${1:-}" != "--no-build" ]]; then
    make -j"$(nproc)"
fi

# mGBA is a Windows program, so hand it the Windows (\\wsl.localhost\...) path to the ROM.
# The .sav file is written next to the ROM, in this folder.
"$MGBA_EXE" "$(wslpath -w pokeemerald.gba)" >/dev/null 2>&1 &
disown
echo "Launched mGBA."
