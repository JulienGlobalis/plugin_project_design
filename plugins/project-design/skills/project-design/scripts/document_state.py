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

Schema 2 keeps one member per format of each deliverable (Markdown always, plus the
formats the user chose); a schema 1 entry is read as its Markdown member.

Commands: check, check-all, record, refuse, rename, diff, move, set-formats.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import unicodedata

SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import backlog_check
import document_content
import project_paths
from init_workspace import WorkspaceError, resolve_project_root
from source_sync import ManagedWriter

BACKLOG = "product-backlog"
SCHEMA_VERSION = 2
MEMBERS = ("markdown", "docx", "google-docs", "xlsx", "google-sheets")
ALLOWED = {"project-canvas": ("docx", "google-docs"), "functional-design": ("docx", "google-docs"),
           "product-backlog": ("xlsx", "google-sheets", "docx", "google-docs")}
PROPOSED = {"project-canvas": ("docx", "google-docs"), "functional-design": ("docx", "google-docs"),
            "product-backlog": ("xlsx", "google-sheets")}
SNAPSHOTS = "snapshots"
SUFFIXES = {"docx": ".docx", "xlsx": ".xlsx"}
GOOGLE_LINKS = {"google-docs": "https://docs.google.com/document/",
                "google-sheets": "https://docs.google.com/spreadsheets/"}
CLIENT_MARK = " – client."
STATE_FILE = "project-design-state.json"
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


def convert_entry(entry: dict) -> dict:
    """A schema 1 entry becomes its schema 2 form (Markdown member only), in memory."""
    if "members" in entry:
        return entry
    member = {
        "location": entry.get("document"),
        "document_sha256": entry.get("document_sha256"),
        "working_sha256": entry.get("working_sha256"),
        "snapshot": None,
        "active": True,
        "refused_sha256": None,
    }
    if "content_sha256" in entry:
        member["content_sha256"] = entry["content_sha256"]
    return {"working_file": entry.get("working_file"), "members": {"markdown": member}}


def read_registry(root: Path) -> dict:
    path = root / project_paths.WORKSPACE / project_paths.REGISTRY
    if not path.is_file():
        return {}
    try:
        documents = json.loads(path.read_text(encoding="utf-8")).get("documents", {})
        converted = {name: convert_entry(entry) for name, entry in documents.items()}
        # Shape: a dict of deliverables, each with a `members` dict of dicts.
        for name, entry in converted.items():
            members = entry.get("members")
            if not isinstance(members, dict) or not all(isinstance(member, dict) for member in members.values()):
                raise TypeError(f"{name} has no members table of records")
        return converted
    except (ValueError, AttributeError, TypeError) as error:
        raise WorkspaceError(f"unreadable registry {path.name}: {error}") from error


def write_registry(root: Path, documents: dict) -> bool:
    payload = {"documents": documents, "schema_version": SCHEMA_VERSION}
    text = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    return ManagedWriter(root).write_text(
        root / project_paths.WORKSPACE / project_paths.REGISTRY, text)


def workflow_formats(root: Path) -> dict | None:
    """Canvas formats chosen in a 2.0.0 workflow state (`delivery_selected` in its history)."""
    path = root / project_paths.WORKSPACE / STATE_FILE
    if not path.is_file():
        return None
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    history = state.get("history") if isinstance(state, dict) else None
    delivery = state.get("delivery") if isinstance(state, dict) else None
    if not isinstance(delivery, dict) or not isinstance(history, list):
        return None
    if not any(isinstance(item, dict) and item.get("event") == "delivery_selected" for item in history):
        return None
    chosen = ["markdown"]
    if delivery.get("additional_format") in ("docx", "google-docs"):
        chosen.append(delivery["additional_format"])
    template = None
    if delivery.get("template_mode"):
        template = {"mode": delivery["template_mode"], "reference": delivery.get("template_reference")}
    return {"formats": chosen, "source": "workflow-state", "template": template}


def formats(root: Path, deliverable: str) -> dict:
    check_deliverable(deliverable)
    entry = read_registry(root).get(deliverable)
    if entry is not None and entry.get("formats") is not None:
        return {"formats": list(entry["formats"]), "source": "registry", "template": None}
    if deliverable == "project-canvas":
        found = workflow_formats(root)
        if found is not None:
            return found
    return {"formats": None, "source": None, "template": None}


def set_formats(root: Path, deliverable: str, chosen: list[str]) -> dict:
    lay = require_current(root)
    check_deliverable(deliverable)
    for name in chosen:
        if name not in ALLOWED[deliverable]:
            raise WorkspaceError(f"format not available for {deliverable}: {name}")
    wanted = ["markdown", *[name for name in MEMBERS if name in chosen]]
    documents = read_registry(root)
    entry = documents.setdefault(deliverable, {"working_file": lay.working_file(deliverable), "members": {}})
    entry["formats"] = wanted
    for name, member in entry["members"].items():
        member["active"] = name in wanted
    write_registry(root, documents)
    return {"deliverable": deliverable, "formats": wanted}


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


def fill_hashes(status: dict, deliverable: str, markdown: dict | None, document: Path, working: Path) -> None:
    """Fill `stale`, `edited` and `values_pending` of `document_status` (may raise OSError)."""
    if markdown is not None:
        if working.is_file():
            status["stale"] = markdown_hash(working) != markdown.get("working_sha256")
        if document.is_file():
            edited = markdown_hash(document) != markdown.get("document_sha256")
            if edited and deliverable == BACKLOG:
                stripped = backlog_check.strip_user_values(document.read_text(encoding="utf-8"))
                edited = text_hash(stripped) != markdown.get("content_sha256")
            status["edited"] = edited
    if deliverable == BACKLOG and document.is_file() and working.is_file():
        # A cleared cell counts only when the document was generated from the current working file.
        status["values_pending"] = backlog_check.pending_values(
            document.read_text(encoding="utf-8"), working.read_text(encoding="utf-8"),
            cleared=status["registered"] and status["stale"] is False)


def document_status(root: Path, deliverable: str) -> dict:
    lay = require_current(root)
    check_deliverable(deliverable)
    document = root / lay.document_file(deliverable)
    working = root / lay.working_file(deliverable)
    entry = read_registry(root).get(deliverable)
    markdown = (entry or {}).get("members", {}).get("markdown")
    status: dict = {
        "deliverable": deliverable,
        "document": lay.document_file(deliverable),
        "working_file": lay.working_file(deliverable),
        "exists": document.is_file(),
        "working_exists": working.is_file(),
        "registered": markdown is not None,
        "formats": formats(root, deliverable)["formats"],
        "stale": None,
        "edited": None,
        "values_pending": [],
        "members": member_status(root, deliverable),
        "unadopted": unadopted_documents(root, deliverable),
    }
    try:
        fill_hashes(status, deliverable, markdown, document, working)
    except (OSError, UnicodeDecodeError):
        status.update({"edited": None, "values_pending": []})
    return status


def bytes_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def current_hash(member: str, path: Path) -> str:
    return markdown_hash(path) if member == "markdown" else bytes_hash(path.read_bytes())


def snapshot_path(deliverable: str, member: str) -> str:
    return f"{project_paths.WORKSPACE}/{SNAPSHOTS}/{deliverable}/{member}.md"


def location_problem(lay: project_paths.Layout, deliverable: str, member: str, location) -> str | None:
    """Why a local member location is not acceptable, or None: relative POSIX path under `documents/<d>/`."""
    if not isinstance(location, str) or not location:
        return f"{member} needs a location relative to the project root, with / separators"
    path = PurePosixPath(location)
    if "\\" in location or ":" in path.parts[0] or path.is_absolute() or any(part in (".", "..") for part in path.parts):
        return f"{member} needs a location relative to the project root, with / separators"
    prefix = PurePosixPath(lay.document_dir(deliverable)).parts
    if path.parts[:len(prefix)] != prefix or len(path.parts) == len(prefix):
        return f"{member} location must be under {lay.document_dir(deliverable)}/: {location}"
    suffix = ".md" if member == "markdown" else SUFFIXES[member]
    if path.suffix.lower() != suffix:
        return f"{member} location must end with {suffix}: {location}"
    if member == "markdown" and location != lay.document_file(deliverable):
        return f"markdown location must be {lay.document_file(deliverable)}: {location}"
    return None


def inside(root: Path, path: Path) -> bool:
    """True when `path`, links resolved, stays inside the project root."""
    real_root = root.resolve()
    real = path.resolve()
    return real == real_root or real_root in real.parents


def member_file(root: Path, location: str) -> Path:
    """A local member file to record: never a symbolic link, never resolving outside the project."""
    path = root / location
    if path.is_symlink():
        raise WorkspaceError(f"symbolic link refused: {location}")
    if not inside(root, path):
        raise WorkspaceError(f"location resolves outside the project: {location}")
    return path


def local_location(root: Path, lay: project_paths.Layout, deliverable: str, member: str,
                   location: str | None) -> str:
    """A Word or Excel location to record: acceptable (see `location_problem`) and an existing file."""
    problem = location_problem(lay, deliverable, member, location)
    if problem:
        raise WorkspaceError(problem)
    if not member_file(root, location).is_file():
        raise WorkspaceError(f"document not found: {location}")
    return PurePosixPath(location).as_posix()


def snapshot_target(root: Path, deliverable: str, member: str) -> Path:
    """Where to write a snapshot: refused when its folders are links or resolve outside the project."""
    base = root / project_paths.WORKSPACE / SNAPSHOTS
    for folder in (base, base / deliverable):
        if folder.is_symlink():
            raise WorkspaceError(f"snapshot folder is a symbolic link: {folder.relative_to(root).as_posix()}")
        if not inside(root, folder):
            raise WorkspaceError(f"snapshot folder resolves outside the project: "
                                 f"{folder.relative_to(root).as_posix()}")
    return root / snapshot_path(deliverable, member)


def snapshot_file(root: Path, deliverable: str, member: str, recorded: dict) -> Path | None:
    """The snapshot, read only from its computed path; the registry value says whether one was recorded."""
    computed = snapshot_path(deliverable, member)
    if recorded.get("snapshot") != computed:
        return None
    path = root / computed
    return path if path.is_file() and not path.is_symlink() else None


def record(root: Path, deliverable: str, member: str = "markdown", location: str | None = None,
           revision: str | None = None, content: bytes | None = None) -> dict:
    lay = require_current(root)
    check_deliverable(deliverable)
    if member not in MEMBERS:
        raise WorkspaceError(f"unknown member: {member}")
    working = root / lay.working_file(deliverable)
    if not working.is_file():
        raise WorkspaceError(f"working file not found: {lay.working_file(deliverable)}")
    if member != "markdown" and member not in (formats(root, deliverable)["formats"] or []):
        raise WorkspaceError("format not chosen: run set-formats first")
    entry_member = {"document_sha256": None, "working_sha256": markdown_hash(working), "active": True,
                    "refused_sha256": None, "refused_revision": None, "revision": revision}
    if member == "markdown":
        location = lay.document_file(deliverable)
        document = member_file(root, location)
        if not document.is_file():
            raise WorkspaceError(f"document not found: {location}")
        data = document.read_bytes()
        entry_member["document_sha256"] = markdown_hash(document)
        entry_member["revision"] = None
        if deliverable == BACKLOG:
            entry_member["content_sha256"] = text_hash(
                backlog_check.strip_user_values(document.read_text(encoding="utf-8")))
    elif member in SUFFIXES:
        location = local_location(root, lay, deliverable, member, location)
        data = (root / location).read_bytes()
        entry_member["document_sha256"] = bytes_hash(data)
        entry_member["revision"] = None
    else:
        if not location or not location.startswith(GOOGLE_LINKS[member]):
            raise WorkspaceError(f"{member} needs a native Google link starting {GOOGLE_LINKS[member]}")
        if content is None:
            raise WorkspaceError(f"{member} needs its content as the connector read it")
        data = content
    try:
        text = document_content.member_markdown(member, data)
    except document_content.DocumentContentError as error:
        raise WorkspaceError(f"unreadable {member} content: {error}") from error
    snapshot = snapshot_path(deliverable, member)
    ManagedWriter(root).write_text(snapshot_target(root, deliverable, member), text)
    entry_member.update({"location": location, "snapshot": snapshot})
    documents = read_registry(root)
    entry = documents.setdefault(deliverable, {"members": {}})
    entry["working_file"] = lay.working_file(deliverable)
    entry["members"][member] = entry_member
    written = write_registry(root, documents)
    return {"deliverable": deliverable, "member": member, "entry": entry, "written": written}


def member_status(root: Path, deliverable: str) -> dict[str, dict]:
    lay = require_current(root)
    check_deliverable(deliverable)
    entry = read_registry(root).get(deliverable) or {"members": {}}
    working = root / lay.working_file(deliverable)
    try:
        working_hash = markdown_hash(working) if working.is_file() else None
    except OSError:
        working_hash = None
    result: dict[str, dict] = {}
    for name, member in entry["members"].items():
        local = name not in GOOGLE_LINKS
        stale = None if working_hash is None else working_hash != member.get("working_sha256")
        info = {
            "location": member.get("location"),
            "active": member.get("active", True),
            "exists": None,
            "stale": None if local else stale,  # a local member is late only when its file exists
            "edited": None,
            "refused": member.get("refused_revision") is not None,
            "refused_revision": member.get("refused_revision") if not local else None,
            "revision": member.get("revision") if not local else None,
            "snapshot": member.get("snapshot"),
        }
        result[name] = info
        if not local:
            continue
        info["refused"] = False
        if location_problem(lay, deliverable, name, member.get("location")):
            info.update({"exists": False, "error": "invalid location"})
            continue
        path = root / member["location"]
        info["exists"] = path.is_file()
        if not info["exists"]:
            continue
        info["stale"] = stale
        try:
            digest = current_hash(name, path)
            edited = digest != member.get("document_sha256")
            if edited and deliverable == BACKLOG and name == "markdown":
                stripped = backlog_check.strip_user_values(path.read_text(encoding="utf-8"))
                edited = text_hash(stripped) != member.get("content_sha256")
        except (OSError, UnicodeDecodeError) as error:
            info["error"] = f"unreadable: {error}"
            continue
        info["edited"] = edited
        info["refused"] = member.get("refused_sha256") is not None and digest == member["refused_sha256"]
    return result


def registered_member(root: Path, deliverable: str, member: str) -> tuple[dict, dict, dict]:
    documents = read_registry(root)
    found = documents.get(deliverable, {}).get("members", {}).get(member)
    if found is None:
        raise WorkspaceError(f"no {member} member recorded for {deliverable}")
    if member not in GOOGLE_LINKS and location_problem(
            project_paths.layout(root), deliverable, member, found.get("location")):
        raise WorkspaceError(f"invalid location in the registry: {found.get('location')}")
    return documents, documents[deliverable], found


def refuse(root: Path, deliverable: str, member: str, revision: str | None = None,
           confirmed: bool = False) -> dict:
    require_current(root)
    check_deliverable(deliverable)
    if not confirmed:
        raise WorkspaceError("explicit user confirmation is required")
    documents, _, found = registered_member(root, deliverable, member)
    if member in GOOGLE_LINKS:
        if not revision:
            raise WorkspaceError("a Google member is refused at a revision: give --revision")
        found["refused_revision"] = revision
    else:
        path = root / found["location"]
        if not path.is_file():
            raise WorkspaceError(f"document not found: {found['location']}")
        found["refused_sha256"] = current_hash(member, path)
    write_registry(root, documents)
    return {"deliverable": deliverable, "member": member, "refused_sha256": found.get("refused_sha256"),
            "refused_revision": found.get("refused_revision")}


def rename_member(root: Path, deliverable: str, member: str, name: str, confirmed: bool = False) -> dict:
    require_current(root)
    check_deliverable(deliverable)
    if member == "markdown":
        raise WorkspaceError("the Markdown document keeps its name: its path is fixed by the layout")
    if member in GOOGLE_LINKS:
        raise WorkspaceError("rename it through its connector; its link stays the same")
    if not confirmed:
        raise WorkspaceError("explicit user confirmation is required")
    documents, _, found = registered_member(root, deliverable, member)
    if (not name or "/" in name or "\\" in name or name in (".", "..")
            or not name.lower().endswith(SUFFIXES.get(member, "\0"))):
        raise WorkspaceError(f"name must be a bare file name ending with {SUFFIXES.get(member)}: {name}")
    source = root / found["location"]
    if not source.is_file():
        raise WorkspaceError(f"document not found: {found['location']}")
    target = source.with_name(name)
    if target.exists():
        raise WorkspaceError(f"target already exists, nothing overwritten: {target.relative_to(root).as_posix()}")
    ManagedWriter(root).move(source, target, root / project_paths.DOCUMENTS)
    found["location"] = target.relative_to(root).as_posix()
    write_registry(root, documents)
    return {"deliverable": deliverable, "member": member, "from": source.relative_to(root).as_posix(),
            "to": found["location"]}


def workflow_google_docs_link(root: Path) -> str | None:
    path = root / project_paths.WORKSPACE / STATE_FILE
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        url = state["document"]["url"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return url if isinstance(url, str) and url else None


def unadopted_documents(root: Path, deliverable: str) -> list[str]:
    """Word and Excel files of `documents/<d>/` no member records, plus a Canvas link not yet recorded."""
    lay = require_current(root)
    check_deliverable(deliverable)
    members = (read_registry(root).get(deliverable) or {"members": {}})["members"]
    known = {member.get("location") for member in members.values()}
    folder = root / lay.document_dir(deliverable)
    found = []
    if folder.is_dir():
        for path in sorted(folder.iterdir()):
            name = path.name
            if (not path.is_file() or name.startswith((".", "~$")) or CLIENT_MARK in name
                    or path.suffix.lower() not in (".docx", ".xlsx")):
                continue
            relative = path.relative_to(root).as_posix()
            if relative not in known:
                found.append(relative)
    if deliverable == "project-canvas" and "google-docs" not in members:
        link = workflow_google_docs_link(root)
        if link:
            found.append(link)
    return found


def working_text(root: Path, lay, deliverable: str) -> str | None:
    """The backlog working file's text when it is a regular, in-project, UTF-8 file; otherwise None."""
    if deliverable != BACKLOG:
        return None
    path = root / lay.working_file(deliverable)
    try:
        if path.is_symlink() or not path.is_file():
            return None
        path.resolve().relative_to(root.resolve())
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError, ValueError):
        return None


def diff(root: Path, deliverable: str, google_docs: bytes | None = None,
         google_sheets: bytes | None = None, google_docs_revision: str | None = None,
         google_sheets_revision: str | None = None) -> dict:
    lay = require_current(root)
    check_deliverable(deliverable)
    given = {"google-docs": google_docs, "google-sheets": google_sheets}
    current_revisions = {"google-docs": google_docs_revision, "google-sheets": google_sheets_revision}
    working = working_text(root, lay, deliverable)
    entry = read_registry(root).get(deliverable) or {"members": {}}
    members: dict[str, dict] = {}
    per_member: dict[str, list[dict]] = {}
    for name, member in entry["members"].items():
        if not member.get("active", True):
            continue
        info: dict = {"location": member.get("location"), "refused": False}
        data = None
        if name in GOOGLE_LINKS:
            if given[name] is None:
                continue
            refused_at = member.get("refused_revision")
            info["refused_revision"] = refused_at
            info["revision"] = member.get("revision")
            # With the connector's current revision, refused only while it is the refused one.
            if current_revisions[name] is None:
                info["refused"] = refused_at is not None
            else:
                info["refused"] = refused_at is not None and current_revisions[name] == refused_at
            data = given[name]
        elif location_problem(lay, deliverable, name, member.get("location")):
            info["error"] = "invalid location"
        else:
            path = root / member["location"]
            if path.is_symlink():
                info["error"] = "unreadable: symbolic link"
            elif not path.is_file():
                info["error"] = "missing"
            else:
                try:
                    digest = current_hash(name, path)
                    refused_at = member.get("refused_sha256")
                    info["refused"] = refused_at is not None and digest == refused_at
                    if digest == member.get("document_sha256"):
                        info["differences"] = []
                    else:
                        data = path.read_bytes()
                except OSError as error:
                    info["error"] = f"unreadable: {error}"
        if data is not None:
            snapshot = snapshot_file(root, deliverable, name, member)
            if snapshot is None:
                info["error"] = "no-snapshot"
            else:
                try:
                    current = document_content.member_markdown(name, data)
                    info["differences"] = document_content.differences(
                        deliverable, snapshot.read_text(encoding="utf-8"), current, working)
                except (document_content.DocumentContentError, OSError, UnicodeDecodeError) as error:
                    info["error"] = f"unreadable: {error}"
        members[name] = info
        if "differences" in info and not info["refused"]:  # a refused member stays out of elements
            per_member[name] = info["differences"]
    return {"deliverable": deliverable, "members": members,
            "elements": document_content.merge_members(deliverable, per_member)}


def misplaced_documents(root: Path) -> list[dict]:
    require_current(root)
    base = root / project_paths.DOCUMENTS
    if not base.is_dir():
        return []
    titles = document_titles(root)
    recorded = {unicodedata.normalize("NFC", str(member.get("location")))
                for entry in read_registry(root).values() for member in entry["members"].values()}
    found = []
    for path in sorted(base.iterdir()):
        candidates = [(path, None)]
        if path.is_dir() and path.name in project_paths.DELIVERABLES:
            candidates = [(child, path.name) for child in sorted(path.iterdir())]
        for item, folder in candidates:
            if not item.is_file() or item.name.startswith("."):
                continue
            if unicodedata.normalize("NFC", item.relative_to(root).as_posix()) in recorded:
                continue
            if folder is not None and project_paths.title_matches(item.name, titles.get(folder, "")):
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


def read_input(source: str | None) -> bytes | None:
    if source is None:
        return None
    return sys.stdin.buffer.read() if source == "-" else Path(source).read_bytes()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def command(name: str) -> argparse.ArgumentParser:
        child = subparsers.add_parser(name)
        child.add_argument("--project-root", help="defaults to the nearest folder holding .project-design/")
        return child

    command("check").add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    recorded = command("record")
    recorded.add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    recorded.add_argument("--member", default="markdown", choices=MEMBERS)
    recorded.add_argument("--location")
    recorded.add_argument("--revision")
    recorded.add_argument("--content", help="path of the content a Google connector returned, or - for stdin")
    refused = command("refuse")
    refused.add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    refused.add_argument("--member", required=True, choices=MEMBERS)
    refused.add_argument("--revision")
    refused.add_argument("--confirmed", action="store_true")
    renamed = command("rename")
    renamed.add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    renamed.add_argument("--member", required=True, choices=MEMBERS)
    renamed.add_argument("--to", required=True)
    renamed.add_argument("--confirmed", action="store_true")
    compared = command("diff")
    compared.add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    compared.add_argument("--google-docs", help="path of the Google Docs content, or - for stdin")
    compared.add_argument("--google-sheets", help="path of the Google Sheets values (JSON), or - for stdin")
    compared.add_argument("--google-docs-revision", help="the connector's current Google Docs revision")
    compared.add_argument("--google-sheets-revision", help="the connector's current Google Sheets revision")
    command("check-all")
    chosen = command("set-formats")
    chosen.add_argument("--deliverable", required=True, choices=project_paths.DELIVERABLES)
    chosen.add_argument("--formats", required=True, help="none, or a comma-separated list of formats")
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
            result = record(root, args.deliverable, args.member, args.location, args.revision,
                            read_input(args.content))
        elif args.command == "refuse":
            result = refuse(root, args.deliverable, args.member, args.revision, args.confirmed)
        elif args.command == "rename":
            result = rename_member(root, args.deliverable, args.member, args.to, args.confirmed)
        elif args.command == "diff":
            if args.google_docs == "-" and args.google_sheets == "-":
                raise WorkspaceError("only one input can be read from stdin")
            result = diff(root, args.deliverable, read_input(args.google_docs), read_input(args.google_sheets),
                          args.google_docs_revision, args.google_sheets_revision)
        elif args.command == "set-formats":
            names = [] if args.formats == "none" else [n.strip() for n in args.formats.split(",") if n.strip()]
            result = set_formats(root, args.deliverable, names)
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
