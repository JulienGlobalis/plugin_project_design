#!/usr/bin/env python3
"""Create and maintain the project source workspace."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse
import sys

# Isolated mode (python3 -I) drops the script directory from sys.path: add it
# back so the sibling modules of this directory stay importable.
SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

from init_workspace import WorkspaceError, resolve_project_root


INDEX_HEADER = """# Source Index

This inventory records the project sources made available to project-design.
Original sources remain authoritative and are never modified by this workspace.

| Added at | Kind | Reference | Original location | SHA-256 |
| --- | --- | --- | --- | --- |
"""

LINKS_HEADER = """# Source Links

Remote sources are referenced here and are not exported automatically.

"""


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def emit(status: str, **values: object) -> None:
    print(json.dumps({"status": status, **values}, ensure_ascii=False, sort_keys=True))


INDEX_NAME = "source-index.md"
LINKS_NAME = "links.md"
LEGACY_DOCUMENTS = "documents"
DEPOSITED_ORIGIN = "unknown: deposited directly in _sources"


def source_paths(root: Path) -> tuple[Path, Path, Path]:
    """Return _sources and its two managed files.

    The user organizes _sources freely: no subdirectory is imposed and every
    document in the directory tree is considered.
    """
    workspace = root / "_sources"
    return workspace, workspace / INDEX_NAME, workspace / LINKS_NAME


def ensure_gitignore(root: Path, dry_run: bool = False) -> bool:
    path = root / ".gitignore"
    if path.is_symlink():
        raise WorkspaceError(".gitignore must not be a symbolic link")
    if path.exists() and not path.is_file():
        raise WorkspaceError(".gitignore exists and is not a file")
    rule = "/_sources/"
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if rule in {line.strip() for line in existing.splitlines()}:
        return False
    if not dry_run:
        prefix = "" if not existing or existing.endswith("\n") else "\n"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"{prefix}{rule}\n")
    return True


def initialize_source_workspace(root: Path, dry_run: bool = False) -> dict[str, object]:
    workspace, index, links = source_paths(root)
    for target in (workspace, index, links):
        if target.is_symlink():
            raise WorkspaceError(f"source workspace target must not be a symbolic link: {target}")
    if workspace.exists() and not workspace.is_dir():
        raise WorkspaceError(f"target exists and is not a directory: {workspace}")
    for target in (index, links):
        if target.exists() and not target.is_file():
            raise WorkspaceError(f"target exists and is not a file: {target}")

    existed = all(target.exists() for target in (workspace, index, links))
    gitignore_updated = ensure_gitignore(root, dry_run=dry_run)
    if not dry_run:
        workspace.mkdir(parents=True, exist_ok=True)
        if not index.exists():
            index.write_text(INDEX_HEADER, encoding="utf-8")
        if not links.exists():
            links.write_text(LINKS_HEADER, encoding="utf-8")
    return {
        "workspace": str(workspace),
        "index": str(index),
        "links": str(links),
        "gitignore_updated": gitignore_updated,
        "result": "dry-run" if dry_run else ("existing" if existed else "created"),
    }


def require_initialized(root: Path) -> tuple[Path, Path, Path]:
    paths = source_paths(root)
    if not all(target.exists() for target in paths):
        raise WorkspaceError("_sources is not initialized")
    return paths


def escape_table(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def append_index(index: Path, kind: str, reference: str, origin: str, digest: str = "-") -> None:
    row = "| {} | {} | {} | {} | {} |\n".format(
        now(), kind, escape_table(reference), escape_table(origin), digest
    )
    with index.open("a", encoding="utf-8") as handle:
        handle.write(row)


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def resolve_subdirectory(workspace: Path, value: str | None) -> Path:
    """Resolve an optional user-chosen folder inside _sources."""
    if not value:
        return workspace
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise WorkspaceError("subdirectory must be a relative path inside _sources")
    target = workspace / relative
    for parent in [target, *target.parents]:
        if parent == workspace:
            break
        if parent.is_symlink():
            raise WorkspaceError(f"subdirectory must not contain a symbolic link: {parent}")
    if target.exists() and not target.is_dir():
        raise WorkspaceError(f"target exists and is not a directory: {target}")
    return target


def add_local_file(
    root: Path, source_value: str, confirmed: bool, subdirectory: str | None = None
) -> dict[str, str]:
    if not confirmed:
        raise WorkspaceError("explicit confirmation is required before copying a local source")
    workspace, index, _ = require_initialized(root)
    source = Path(source_value).expanduser().resolve()
    if not source.is_file():
        raise WorkspaceError("local source must be an existing file")
    folder = resolve_subdirectory(workspace, subdirectory)
    destination = folder / source.name
    if folder == workspace and source.name in {INDEX_NAME, LINKS_NAME}:
        raise WorkspaceError(f"{source.name} is reserved in _sources")
    if destination.exists():
        raise WorkspaceError(f"destination already exists and will not be overwritten: {destination}")
    digest = sha256(source)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    reference = escape_table(destination.relative_to(workspace).as_posix())
    append_index(index, "local-copy", reference, str(source), digest)
    return {"source": str(source), "destination": str(destination), "sha256": digest}


def is_source_document(workspace: Path, path: Path) -> bool:
    relative = path.relative_to(workspace)
    if any(part.startswith(".") for part in relative.parts):
        return False
    if relative.as_posix() in {INDEX_NAME, LINKS_NAME}:
        return False
    return path.is_file() and not path.is_symlink()


def index_documents(root: Path) -> dict[str, object]:
    """Index every document in _sources and its subdirectories, unchanged."""
    workspace, index, _ = require_initialized(root)
    content = index.read_text(encoding="utf-8")
    indexed = []
    for path in sorted(workspace.rglob("*")):
        if not is_source_document(workspace, path):
            continue
        relative = path.relative_to(workspace)
        reference = escape_table(relative.as_posix())
        known = {reference}
        if relative.parts[0] == LEGACY_DOCUMENTS and len(relative.parts) > 1:
            # Rows written before 2026-11-10 were relative to _sources/documents.
            known.add(escape_table(Path(*relative.parts[1:]).as_posix()))
        if any(f"| {value} |" in content for value in known):
            continue
        append_index(index, "deposited-file", reference, DEPOSITED_ORIGIN, sha256(path))
        indexed.append(reference)
    return {"indexed": indexed}


def add_remote_link(root: Path, label: str, url: str) -> dict[str, str]:
    _, index, links = require_initialized(root)
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc not in {
        "drive.google.com", "docs.google.com", "sheets.google.com", "slides.google.com"
    }:
        raise WorkspaceError("remote source must be a Google Drive, Docs, Sheets, or Slides URL")
    safe_label = label.replace("\n", " ").replace("[", "").replace("]", "").strip()
    if not safe_label:
        raise WorkspaceError("remote source label is required")
    with links.open("a", encoding="utf-8") as handle:
        handle.write(f"- [{safe_label}]({url})\n")
    append_index(index, "remote-link", safe_label, url)
    return {"label": safe_label, "url": url}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def command(name: str) -> argparse.ArgumentParser:
        child = subparsers.add_parser(name)
        child.add_argument("--project-root", required=True)
        return child

    init_parser = command("init")
    init_parser.add_argument("--confirmed", action="store_true")
    init_parser.add_argument("--dry-run", action="store_true")
    local_parser = command("add-local")
    local_parser.add_argument("--source", required=True)
    local_parser.add_argument("--confirmed-copy", action="store_true")
    local_parser.add_argument(
        "--subdirectory", help="optional folder inside _sources chosen by the user"
    )
    command("index-documents")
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
        elif args.command == "add-local":
            result = add_local_file(
                root, args.source, args.confirmed_copy, args.subdirectory
            )
        elif args.command == "index-documents":
            result = index_documents(root)
        else:
            result = add_remote_link(root, args.label, args.url)
        emit("ok", **result)
        return 0
    except (WorkspaceError, OSError) as error:
        emit("error", error=str(error))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
