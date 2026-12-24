#!/usr/bin/env python3
"""Fingerprint registry of the generated documents (`.project-design/documents.json`).

Each business skill keeps a hidden working file; a document skill renders it
into `documents/<deliverable>/`. The registry records the SHA-256 of both after
every generation (CRLF line endings read as LF) so a hand edit of a document,
or a working file changed since, is detected before anything is regenerated.
Values typed or cleared in the Vérifié, Effort, Valeur or Priorité columns of
the backlog document are not hand edits: they are reported as pending values
for `product-backlog` to import on request (a cleared cell only while the
document is registered and not stale).

Commands: check, check-all, record, move.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import backlog_check
import project_paths
from init_workspace import WorkspaceError, resolve_project_root
from source_sync import ManagedWriter

BACKLOG = "product-backlog"
SCHEMA_VERSION = 1
TITLE_BYTES = 8192


def require_current(root: Path) -> project_paths.Layout:
    lay = project_paths.layout(root)
    if lay.legacy:
        raise WorkspaceError("this project uses the 1.0.0 layout: run migrate-layout first")
    if not (root / project_paths.WORKSPACE).is_dir():
        raise WorkspaceError("no .project-design/ folder: run project-design first")
    return lay


def check_deliverable(deliverable: str) -> None:
    if deliverable not in project_paths.DELIVERABLES:
        raise WorkspaceError(f"unknown deliverable: {deliverable}")


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def markdown_hash(path: Path) -> str:
    """SHA-256 of a Markdown file with CRLF line endings read as LF.

    Git for Windows may check `.md` files out with CRLF: the same content must
    give the same fingerprint on every workstation. The original source files
    keep their raw-byte hash (`source_sync.sha256`).
    """
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def read_registry(root: Path) -> dict:
    path = root / project_paths.WORKSPACE / project_paths.REGISTRY
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("documents", {})
    except (ValueError, AttributeError) as error:
        raise WorkspaceError(f"unreadable registry {path.name}: {error}") from error


def document_titles(root: Path) -> dict[str, str]:
    """Title of each working file found in either workspace name (first 8 KB read)."""
    lay = project_paths.layout(root)
    other = project_paths.LEGACY_WORKSPACE if lay.workspace == project_paths.WORKSPACE else project_paths.WORKSPACE
    titles: dict[str, str] = {}
    for deliverable in project_paths.DELIVERABLES:
        for workspace in (lay.workspace, other):
            path = root / workspace / f"{deliverable}.md"
            if not path.is_file():
                continue
            with path.open("rb") as handle:
                head = handle.read(TITLE_BYTES).decode("utf-8", errors="ignore")
            title = backlog_check.parse_header(head)["title"]
            if title:
                titles[deliverable] = title
            break
    return titles


def document_status(root: Path, deliverable: str) -> dict:
    lay = require_current(root)
    check_deliverable(deliverable)
    document = root / lay.document_file(deliverable)
    working = root / lay.working_file(deliverable)
    entry = read_registry(root).get(deliverable)
    status: dict = {
        "deliverable": deliverable,
        "document": lay.document_file(deliverable),
        "working_file": lay.working_file(deliverable),
        "exists": document.is_file(),
        "working_exists": working.is_file(),
        "registered": entry is not None,
        "stale": None,
        "edited": None,
        "values_pending": [],
    }
    if entry is not None:
        if working.is_file():
            status["stale"] = markdown_hash(working) != entry.get("working_sha256")
        if document.is_file():
            edited = markdown_hash(document) != entry.get("document_sha256")
            if edited and deliverable == BACKLOG:
                stripped = backlog_check.strip_user_values(document.read_text(encoding="utf-8"))
                edited = text_hash(stripped) != entry.get("content_sha256")
            status["edited"] = edited
    if deliverable == BACKLOG and document.is_file() and working.is_file():
        # A cleared cell counts only when the document was generated from the current working file.
        status["values_pending"] = backlog_check.pending_values(
            document.read_text(encoding="utf-8"), working.read_text(encoding="utf-8"),
            cleared=status["registered"] and status["stale"] is False)
    return status


def record(root: Path, deliverable: str) -> dict:
    lay = require_current(root)
    check_deliverable(deliverable)
    document = root / lay.document_file(deliverable)
    working = root / lay.working_file(deliverable)
    if not document.is_file():
        raise WorkspaceError(f"document not found: {lay.document_file(deliverable)}")
    if not working.is_file():
        raise WorkspaceError(f"working file not found: {lay.working_file(deliverable)}")
    entry = {
        "document": lay.document_file(deliverable),
        "document_sha256": markdown_hash(document),
        "working_file": lay.working_file(deliverable),
        "working_sha256": markdown_hash(working),
    }
    if deliverable == BACKLOG:
        entry["content_sha256"] = text_hash(
            backlog_check.strip_user_values(document.read_text(encoding="utf-8")))
    documents = read_registry(root)
    documents[deliverable] = entry
    payload = {"documents": documents, "schema_version": SCHEMA_VERSION}
    text = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    written = ManagedWriter(root).write_text(
        root / project_paths.WORKSPACE / project_paths.REGISTRY, text)
    return {"deliverable": deliverable, "entry": entry, "written": written}


def misplaced_documents(root: Path) -> list[dict]:
    require_current(root)
    base = root / project_paths.DOCUMENTS
    if not base.is_dir():
        return []
    titles = document_titles(root)
    found = []
    for path in sorted(base.iterdir()):
        candidates = [(path, None)]
        if path.is_dir() and path.name in project_paths.DELIVERABLES:
            candidates = [(child, path.name) for child in sorted(path.iterdir())]
        for item, folder in candidates:
            if not item.is_file() or item.name.startswith("."):
                continue
            deliverable = project_paths.deliverable_of(item.name, titles)
            if deliverable is not None and deliverable != folder:
                found.append({
                    "path": item.relative_to(root).as_posix(),
                    "deliverable": deliverable,
                    "expected": f"{project_paths.DOCUMENTS}/{deliverable}/",
                })
    return found


def move_document(root: Path, path: str, confirmed: bool) -> dict:
    require_current(root)
    if not confirmed:
        raise WorkspaceError("explicit user confirmation is required")
    for item in misplaced_documents(root):
        if item["path"] == path:
            break
    else:
        raise WorkspaceError(f"not a misplaced document: {path}")
    source = root / path
    target = root / item["expected"] / source.name
    if target.exists():
        raise WorkspaceError(f"target already exists, nothing overwritten: {target.relative_to(root).as_posix()}")
    ManagedWriter(root).move(source, target, root / project_paths.DOCUMENTS)
    return {"from": path, "to": target.relative_to(root).as_posix(), "deliverable": item["deliverable"]}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def command(name: str) -> argparse.ArgumentParser:
        child = subparsers.add_parser(name)
        child.add_argument("--project-root", help="defaults to the nearest folder holding .project-design/")
        return child

    for name in ("check", "record"):
        command(name).add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    command("check-all")
    move = command("move")
    move.add_argument("--path", required=True)
    move.add_argument("--confirmed", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        root = resolve_project_root(args.project_root)
        if args.command == "check":
            result = document_status(root, args.deliverable)
        elif args.command == "check-all":
            result = {
                "documents": [document_status(root, name) for name in project_paths.DELIVERABLES],
                "misplaced": misplaced_documents(root),
            }
        elif args.command == "record":
            result = record(root, args.deliverable)
        else:
            result = move_document(root, args.path, args.confirmed)
        print(json.dumps({"status": "ok", **result}, ensure_ascii=False, sort_keys=True))
        return 0
    except (WorkspaceError, OSError) as error:
        print(json.dumps({"status": "error", "error": str(error)}, ensure_ascii=False, sort_keys=True))
        return 2


if __name__ == "__main__":
    import document_state

    raise SystemExit(document_state.main())
