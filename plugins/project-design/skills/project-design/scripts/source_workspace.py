#!/usr/bin/env python3
"""Prepare the user's `sources/` folder and synchronize the plugin's index.

`sources/` (`_sources/` in a 1.0.0 project that has not migrated) belongs to
the user, who drops and organizes source documents in it freely. The plugin
only reads it: the consented start creates the empty folder when it does not
exist yet, and nothing else is ever written, moved, renamed, or deleted
there. The plugin's own files (index, readable view, and Markdown copies)
live in `.project-design/sources/` (`_project-design/sources/` in a 1.0.0
project).

Commands:
- init: create the empty `sources/` folder after consent;
- sync-sources: index `sources/` and refresh the Markdown copies
  (`--check` compares without writing anything);
- index-documents: former name of sync-sources, kept as an alias;
- add-link: record a Google Drive, Docs, Sheets, or Slides link in the index.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

# Isolated mode (python3 -I) drops the script directory from sys.path: add it
# back so the sibling modules of this directory stay importable.
SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import project_paths
from init_workspace import WorkspaceError, resolve_project_root
from source_sync import add_link, sync_sources


def emit(status: str, **values: object) -> None:
    print(json.dumps({"status": status, **values}, ensure_ascii=False, sort_keys=True))


def initialize_source_workspace(root: Path, dry_run: bool = False) -> dict[str, object]:
    """Create the empty source folder of the project layout when it is missing."""
    workspace = root / project_paths.layout(root).sources
    if workspace.is_symlink():
        raise WorkspaceError(f"source workspace target must not be a symbolic link: {workspace}")
    if workspace.exists() and not workspace.is_dir():
        raise WorkspaceError(f"target exists and is not a directory: {workspace}")
    existed = workspace.is_dir()
    if not dry_run and not existed:
        workspace.mkdir()
    return {
        "workspace": str(workspace),
        "result": "dry-run" if dry_run else ("existing" if existed else "created"),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def command(name: str) -> argparse.ArgumentParser:
        child = subparsers.add_parser(name)
        child.add_argument(
            "--project-root",
            help="defaults to the nearest folder holding .project-design/ (or _project-design/), else the Git root",
        )
        return child

    init_parser = command("init")
    init_parser.add_argument("--confirmed", action="store_true")
    init_parser.add_argument("--dry-run", action="store_true")
    for name in ("sync-sources", "index-documents"):
        sync_parser = command(name)
        sync_parser.add_argument(
            "--check", action="store_true", help="compare sources/ with the index without writing"
        )
    link_parser = command("add-link")
    link_parser.add_argument("--label", required=True)
    link_parser.add_argument("--url", required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        root = resolve_project_root(args.project_root)
        if args.command == "init":
            if not args.confirmed:
                raise WorkspaceError("explicit user confirmation is required")
            result = initialize_source_workspace(root, dry_run=args.dry_run)
        elif args.command in ("sync-sources", "index-documents"):
            result = sync_sources(root, check=args.check)
        else:
            result = add_link(root, args.label, args.url)
        emit("ok", **result)
        return 0
    except (WorkspaceError, OSError) as error:
        emit("error", error=str(error))
        return 2


if __name__ == "__main__":
    # Run through the importable module so WorkspaceError raised by the
    # sibling modules is the same class as the one caught by main().
    import source_workspace

    raise SystemExit(source_workspace.main())
