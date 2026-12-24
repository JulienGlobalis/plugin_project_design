#!/usr/bin/env python3
"""Safely initialize the project-design delivery and source workspaces."""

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


class WorkspaceError(ValueError):
    """Raised when a workspace target is unsafe or unusable."""


def emit(status: str, **values: object) -> None:
    print(json.dumps({"status": status, **values}, sort_keys=True))


def find_project_root(start: Path) -> Path | None:
    """Walk up to the nearest `.project-design/` or `_project-design/` folder,
    else to the Git root.

    Only directory names are checked: no subprocess and no file is read, so
    the same project resolves identically on every workstation.
    """
    start = start.resolve()
    candidates = [start, *start.parents]
    for directory in candidates:
        if (directory / ".project-design").is_dir() or (
            directory / "_project-design"
        ).is_dir():
            return directory
    for directory in candidates:
        if (directory / ".git").exists():
            return directory
    return None


def resolve_project_root(value: str | None) -> Path:
    if value is None:
        found = find_project_root(Path.cwd())
        if found is None:
            raise WorkspaceError(
                "no .project-design/ or _project-design/ folder or Git repository found above the "
                "current directory; pass --project-root"
            )
        root = found
    else:
        root = Path(value).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise WorkspaceError("project root must be an existing directory")
    if root == Path(root.anchor) or root == Path.home().resolve():
        raise WorkspaceError("filesystem root and home directory are not valid targets")
    from memory_guard import NativeMemoryError, check_not_native

    try:
        check_not_native(root)
    except NativeMemoryError as error:
        raise WorkspaceError(str(error)) from error
    return root


def has_user_content(directory: Path) -> bool:
    """True when the folder holds something other than ignored system entries."""
    from source_sync import is_ignored

    if not directory.is_dir() or directory.is_symlink():
        return False
    for path in directory.rglob("*"):
        if not is_ignored(path.relative_to(directory)):
            return True
    return False


def initialize_workspace(
    root: Path, dry_run: bool = False, sources: bool = True, use_existing: bool = False
) -> dict[str, object]:
    """Create the workspace, `documents/` and, by default, the `sources/` tree.

    A 2.0.0 start first needs the user's agreement to use an existing non-empty
    `sources/` or `documents/`; a 1.0.0 project keeps its old names and rules.
    """
    # Imported here because source_workspace reuses this module's helpers.
    import project_paths
    from source_workspace import initialize_source_workspace

    lay = project_paths.layout(root)
    workspace = root / lay.workspace
    documents = root / (
        f"{lay.workspace}/{project_paths.DOCUMENTS}" if lay.legacy else project_paths.DOCUMENTS
    )
    for target in (workspace, documents):
        if target.exists() and not target.is_dir():
            raise WorkspaceError(f"target exists and is not a directory: {target}")
    if not lay.legacy and not workspace.exists() and not use_existing:
        for name in (project_paths.SOURCES, project_paths.DOCUMENTS):
            if has_user_content(root / name):
                raise WorkspaceError(
                    f"{name}/ already holds files: ask the user whether to use it as it is, "
                    "then repeat the command with --use-existing"
                )
    if sources:
        # Validate the source targets before creating anything.
        initialize_source_workspace(root, dry_run=True)

    existed = workspace.is_dir() and documents.is_dir()
    source_result = None
    if not dry_run:
        workspace.mkdir(parents=True, exist_ok=True)
        documents.mkdir(parents=True, exist_ok=True)
    if sources:
        source_result = initialize_source_workspace(root, dry_run=dry_run)
        existed = existed and source_result["result"] == "existing"
    sources_layout = None
    if sources and not lay.legacy:
        import source_intake

        if dry_run:
            sources_layout = source_intake.layout_status(root)["layout"]
        else:
            ensured = source_intake.ensure_layout(root)
            sources_layout = ensured["layout"]
            existed = existed and not ensured["created"]
    result: dict[str, object] = {
        "sources_layout": sources_layout,
        "status": "dry-run" if dry_run else ("existing" if existed else "created"),
        "project_root": str(root),
        "workspace": str(workspace),
        "documents": str(documents),
    }
    if source_result is not None:
        result["sources"] = source_result
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create .project-design, its documents directory, and sources."
    )
    parser.add_argument(
        "--project-root",
        help="defaults to the nearest folder holding .project-design/ (or _project-design/), else the Git root",
    )
    parser.add_argument("--confirmed", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--use-existing",
        action="store_true",
        help="the user agreed to use an existing non-empty sources/ or documents/ as it is",
    )
    args = parser.parse_args()

    if not args.confirmed:
        emit("error", error="explicit user confirmation is required")
        return 2
    try:
        root = resolve_project_root(args.project_root)
        result = initialize_workspace(root, args.dry_run, use_existing=args.use_existing)
    except WorkspaceError as error:
        emit("error", error=str(error))
        return 2
    emit(**result)
    return 0


if __name__ == "__main__":
    # Run through the importable module so WorkspaceError raised by
    # source_workspace is the same class as the one caught by main().
    import init_workspace

    raise SystemExit(init_workspace.main())
