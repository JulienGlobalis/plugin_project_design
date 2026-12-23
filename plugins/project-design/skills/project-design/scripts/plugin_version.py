#!/usr/bin/env python3
"""Version of the installed plugin, kept equal to the manifests by a test.

It is a constant rather than a manifest read so that no script needs to open
a file of the installed bundle, which may live under `~/.claude/` or
`~/.codex/`.
"""

from __future__ import annotations

PLUGIN_VERSION = "0.15.0"
# Format of the shared project memory in _project-design/memory/. Raise it
# only with a migration in project_memory.py.
MEMORY_FORMAT = 1


def parse_version(value: str) -> tuple[int, ...]:
    """Parse `M.m.p`, ignoring a `+build` or `-pre` suffix."""
    core = value.split("+", 1)[0].split("-", 1)[0]
    try:
        return tuple(int(part) for part in core.split("."))
    except ValueError as error:
        raise ValueError(f"invalid version: {value}") from error
