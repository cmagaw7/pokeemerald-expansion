#!/usr/bin/env python3
"""PreToolUse hook: block Claude's file tools from touching paths outside the project.

Claude Code pipes the tool call as JSON on stdin. If the call's path resolves
outside the allowed folders, the hook prints a "deny" decision and Claude Code
refuses the call. Calls with no path (Glob or Grep in the current folder) pass.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

PATH_KEYS: tuple[str, ...] = ("file_path", "notebook_path", "path")


def allowed_roots(project_dir: Path) -> list[Path]:
    """Return the folders Claude may use: the project, plus Claude Code's own
    per-user temp folder (tool output, scratchpad) and this project's memory folder."""
    project_slug: str = str(project_dir).replace("/", "-")
    roots: list[Path] = [
        project_dir,
        Path(f"/tmp/claude-{os.getuid()}"),
        Path.home() / ".claude" / "projects" / project_slug,
    ]
    return [root.resolve() for root in roots]


def is_inside(candidate: Path, roots: list[Path]) -> bool:
    """Return True if candidate is one of roots or sits below one of them."""
    return any(candidate == root or root in candidate.parents for root in roots)


def main() -> int:
    """Read the hook payload and deny the call if its path leaves the allowed folders."""
    payload: dict = json.load(sys.stdin)
    tool_input: dict = payload.get("tool_input") or {}
    working_dir: Path = Path(payload.get("cwd") or os.getcwd())
    project_dir: Path = Path(os.environ.get("CLAUDE_PROJECT_DIR") or working_dir).resolve()
    roots: list[Path] = allowed_roots(project_dir)

    for key in PATH_KEYS:
        raw_path: str | None = tool_input.get(key)
        if not raw_path:
            continue
        target: Path = (working_dir / Path(raw_path).expanduser()).resolve()
        if not is_inside(target, roots):
            decision: dict = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        f"{target} is outside the project folder {project_dir}. "
                        "Ask the user before using files elsewhere."
                    ),
                }
            }
            print(json.dumps(decision))
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
