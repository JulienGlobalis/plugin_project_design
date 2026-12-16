#!/usr/bin/env python3
"""Keep the plugin away from the native memory of Claude Code and Codex.

The native memory of each agent (`~/.claude/`, `~/.codex/`) stays the agent's
own: no plugin script reads, writes, lists, or moves anything there. The only
tolerated path is the plugin's own installed bundle, from which Python loads
these scripts (for example `~/.claude/plugins/cache/...`); it is never read as
data either.
"""

from __future__ import annotations

import os
from pathlib import Path

NATIVE_DIRECTORIES = (".claude", ".codex")
# plugins/project-design/ (or its installed copy): scripts -> project-design
# skill -> skills -> bundle root.
PLUGIN_BUNDLE = Path(os.path.realpath(__file__)).parents[3]


class NativeMemoryError(ValueError):
    """Raised when a target lies inside an agent's native memory folders."""


def native_roots() -> list[Path]:
    home = Path(os.path.realpath(Path.home()))
    return [home / name for name in NATIVE_DIRECTORIES]


def _inside(path: Path, parent: Path) -> bool:
    return path == parent or parent in path.parents


def is_native(path: Path) -> bool:
    """True when the real path lies in a native folder, outside this bundle."""
    real = Path(os.path.realpath(path))
    if _inside(real, PLUGIN_BUNDLE):
        return False
    return any(_inside(real, native) for native in native_roots())


def check_not_native(path: Path) -> None:
    if is_native(path):
        raise NativeMemoryError(
            "the native memory of Claude Code or Codex is never accessed by the "
            f"plugin: {path}"
        )
