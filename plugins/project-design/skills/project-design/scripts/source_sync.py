#!/usr/bin/env python3
"""Synchronize the plugin-managed source index with the user's `sources/`.

`sources/` (`_sources/` in a 1.0.0 project that has not migrated) belongs to
the user: this module only reads it. Every write goes through `ManagedWriter`,
which refuses any target inside `sources/` or `_sources/`. The plugin keeps
its own files in `.project-design/sources/` (`_project-design/sources/` in a
1.0.0 project):

- `index.json`: the authoritative index, one entry per source path;
- `index.md`: a readable view generated from `index.json`;
- `md/`: Markdown copies mirroring the `sources/` tree.

All recorded paths are POSIX paths relative to the project root.
"""

from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
from urllib.parse import urlparse

SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import project_paths
from init_workspace import WorkspaceError
from project_paths import Layout
import source_convert
from source_convert import ConversionError

INDEX_JSON = "index.json"
INDEX_MD = "index.md"
COPIES = "md"
LEGACY_INDEX = "source-index.md"
LEGACY_LINKS = "links.md"
LEGACY_DOCUMENTS = "documents"
INDEX_SCHEMA = 1
IGNORED_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
PROJECT_FILES_TO_CHECK = ("README.md", "CLAUDE.md", "AGENTS.md", ".gitattributes")
GOOGLE_HOSTS = {"drive.google.com", "docs.google.com", "sheets.google.com", "slides.google.com"}

UP_TO_DATE = "up_to_date"
STALE = "stale"
FAILED = "failed"
OCR_NEEDED = "ocr_needed"
NOT_APPLICABLE = "not_applicable"


def gitignore_rules(lay: Layout) -> set[str]:
    name = lay.sources
    return {f"/{name}/", f"/{name}", f"{name}/", name, f"/{name}/*", f"{name}/*"}


class SourceWriteError(WorkspaceError):
    """Raised when a write would land inside the user's source folder."""


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def nfc(value: str) -> str:
    return unicodedata.normalize("NFC", value)


def id_number(identifier: str) -> int:
    return int(identifier.split("-", 1)[1])


# --------------------------------------------------------------------------
# Write guard


class ManagedWriter:
    """The single way this module changes files: never inside the source folders.

    Both folder names are refused in every project, whatever its layout.
    """

    def __init__(self, root: Path) -> None:
        self.root = root
        self.forbidden = tuple(
            (root / name).resolve()
            for name in (project_paths.SOURCES, project_paths.LEGACY_SOURCES)
        )

    def check(self, path: Path) -> None:
        real = path.resolve()
        for forbidden in self.forbidden:
            if real == forbidden or forbidden in real.parents:
                raise SourceWriteError(
                    f"writing inside {forbidden.name}/ is forbidden: {path}"
                )

    def write_text(self, path: Path, text: str) -> bool:
        """Write atomically; return False when the content is already there."""
        self.check(path)
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            return False
        self.check(path.parent)
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".part")
        try:
            with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
            os.replace(temporary, path)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise
        return True

    def remove(self, path: Path, stop: Path) -> None:
        self.check(path)
        if path.is_file():
            path.unlink()
        self.prune(path.parent, stop)

    def move(self, source: Path, target: Path, stop: Path) -> None:
        self.check(source)
        self.check(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, target)
        self.prune(source.parent, stop)

    def prune(self, directory: Path, stop: Path) -> None:
        while directory != stop and stop in directory.parents:
            self.check(directory)
            try:
                directory.rmdir()
            except OSError:
                return
            directory = directory.parent


def guarded_write_text(root: Path, path: Path, text: str) -> bool:
    """Public entry point used by tests and helpers to write a managed file."""
    return ManagedWriter(root).write_text(path, text)


# --------------------------------------------------------------------------
# Paths


def managed_dir(root: Path) -> Path:
    return root / project_paths.layout(root).managed_sources


def copy_path(source_path: str, lay: Layout) -> str:
    relative = source_path[len(lay.sources) + 1:]
    return f"{lay.managed_sources}/{COPIES}/{relative}.md"


def is_ignored(relative: Path) -> bool:
    name = relative.name
    if any(part.startswith(".") for part in relative.parts):
        return True
    if name in IGNORED_NAMES or name.startswith("~$"):
        return True
    if name.startswith("~") and name.lower().endswith(".tmp"):
        return True
    return len(relative.parts) == 1 and name in {LEGACY_INDEX, LEGACY_LINKS}


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def scan(root: Path, lay: Layout) -> tuple[dict[str, dict], list[str]]:
    """Return {project-relative path: {disk, sha256, size}} and skipped links."""
    workspace = root / lay.sources
    files: dict[str, dict] = {}
    skipped: list[str] = []
    for path in sorted(workspace.rglob("*")):
        relative = path.relative_to(workspace)
        if is_ignored(relative):
            continue
        key = nfc(f"{lay.sources}/{relative.as_posix()}")
        if path.is_symlink():
            skipped.append(key)
            continue
        if not path.is_file():
            continue
        files[key] = {"disk": path, "sha256": sha256(path), "size": path.stat().st_size}
    return dict(sorted(files.items())), skipped


# --------------------------------------------------------------------------
# Index


def empty_index() -> dict:
    return {"schema_version": INDEX_SCHEMA, "sources": [], "links": []}


def load_index(root: Path, lay: Layout | None = None) -> dict | None:
    lay = lay or project_paths.layout(root)
    path = root / lay.managed_sources / INDEX_JSON
    if not path.is_file():
        return None
    try:
        index = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise WorkspaceError(
            f"{lay.managed_sources}/{INDEX_JSON} is unreadable ({error}); after a Git conflict, "
            "restore one side of the file and run sync-sources again"
        ) from error
    if index.get("schema_version") != INDEX_SCHEMA:
        raise WorkspaceError(f"unsupported source index schema: {index.get('schema_version')}")
    index.setdefault("sources", [])
    index.setdefault("links", [])
    return index


def canonical_entry(entry: dict) -> dict:
    markdown = entry.get("markdown") or {}
    return {
        "id": entry["id"],
        "path": entry["path"],
        "previous_paths": list(entry.get("previous_paths") or []),
        "sha256": entry["sha256"],
        "kind": entry["kind"],
        "size": entry["size"],
        "first_indexed_at": entry["first_indexed_at"],
        "deleted_at": entry.get("deleted_at"),
        "status": entry["status"],
        "duplicate_of": entry.get("duplicate_of"),
        "markdown": {
            "path": markdown.get("path"),
            "state": markdown.get("state", NOT_APPLICABLE),
            "error": markdown.get("error"),
        },
    }


def serialize_index(index: dict) -> str:
    sources = sorted(index["sources"], key=lambda entry: (entry["path"], id_number(entry["id"])))
    links = sorted(index["links"], key=lambda link: id_number(link["id"]))
    document = {
        "schema_version": INDEX_SCHEMA,
        "sources": [canonical_entry(entry) for entry in sources],
        "links": [
            {"id": link["id"], "label": link["label"], "url": link["url"], "added_at": link.get("added_at")}
            for link in links
        ],
    }
    return json.dumps(document, ensure_ascii=False, indent=2) + "\n"


def next_id(index: dict) -> str:
    numbers = [id_number(item["id"]) for item in index["sources"] + index["links"]]
    return f"SRC-{max(numbers, default=0) + 1:03d}"


STATE_LABELS = {
    UP_TO_DATE: "à jour",
    STALE: "à régénérer",
    FAILED: "échec",
    OCR_NEEDED: "OCR nécessaire",
    NOT_APPLICABLE: "non applicable",
}


def md_cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def human_size(size: int) -> str:
    if size < 1024:
        return f"{size} o"
    if size < 1024 * 1024:
        return f"{size / 1024:.0f} Ko"
    return f"{size / (1024 * 1024):.1f} Mo"


def render_index(index: dict, lay: Layout) -> str:
    lines = [
        "# Index des sources",
        "",
        "Vue générée par `sync-sources` depuis `index.json` : ne pas modifier à la main.",
        f"Les originaux sont dans `{lay.sources}/`, qui appartient à l'utilisateur ; les copies",
        f"Markdown sont dans `{lay.managed_sources}/md/`. Toujours citer l'original.",
        "",
        "| ID | Source | Type | Taille | SHA-256 | Indexée le | Statut | Copie Markdown | Conversion |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    sources = sorted(index["sources"], key=lambda entry: (entry["path"], id_number(entry["id"])))
    for entry in sources:
        status = "actif" if entry["status"] == "active" else f"supprimé le {entry['deleted_at']}"
        if entry.get("duplicate_of"):
            status += f", doublon de {entry['duplicate_of']}"
        markdown = entry["markdown"]
        if markdown.get("path") == entry["path"]:
            copy_label = "lire l'original"
        elif markdown.get("path"):
            copy_label = f"`{markdown['path']}`"
        else:
            copy_label = "—"
        state = STATE_LABELS.get(markdown.get("state"), markdown.get("state", ""))
        if markdown.get("error"):
            state += f" : {markdown['error']}"
        lines.append("| " + " | ".join(md_cell(value) for value in (
            entry["id"], f"`{entry['path']}`", entry["kind"], human_size(entry["size"]),
            entry["sha256"][:12], entry["first_indexed_at"], status, copy_label, state,
        )) + " |")
    moved = [entry for entry in sources if entry.get("previous_paths")]
    if moved:
        lines += ["", "## Anciens chemins", "", "| ID | Anciens chemins |", "|---|---|"]
        for entry in moved:
            paths = "<br>".join(f"`{md_cell(path)}`" for path in entry["previous_paths"])
            lines.append(f"| {entry['id']} | {paths} |")
    if index["links"]:
        lines += ["", "## Liens", "", "| ID | Libellé | URL | Ajouté le |", "|---|---|---|---|"]
        for link in sorted(index["links"], key=lambda item: id_number(item["id"])):
            lines.append("| " + " | ".join(md_cell(value) for value in (
                link["id"], link["label"], link["url"], link.get("added_at") or "",
            )) + " |")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# Markdown copies


def render_copy(entry: dict, conversion: source_convert.Conversion, converted_at: str) -> str:
    header = {
        "source_path": entry["path"],
        "source_sha256": entry["sha256"],
        "source_id": entry["id"],
        "converted_at": converted_at,
        "converter": conversion.converter,
        "pages": conversion.pages,
    }
    return compose_copy(header, conversion.body)


def compose_copy(header: dict, body: str) -> str:
    lines = ["---"] + [f"{key}: {json.dumps(value, ensure_ascii=False)}" for key, value in header.items()]
    lines += [
        "---",
        "",
        "<!-- Copie générée par project-design (sync-sources) : ne pas modifier."
        " Citer l'original indiqué par source_path. -->",
        "",
    ]
    return "\n".join(lines) + "\n" + body


def parse_copy(text: str) -> tuple[dict, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    header = {}
    for line in text[4:end].splitlines():
        key, _, value = line.partition(": ")
        try:
            header[key] = json.loads(value)
        except json.JSONDecodeError:
            return None
    body = text[end + 5:]
    marker = body.find("-->\n")
    if body.lstrip().startswith("<!-- Copie générée") and marker >= 0:
        body = body[marker + 4:].lstrip("\n")
    return header, body


def retarget_copy(text: str, entry: dict) -> str | None:
    parsed = parse_copy(text)
    if parsed is None:
        return None
    header, body = parsed
    header["source_path"] = entry["path"]
    header["source_id"] = entry["id"]
    return compose_copy(header, body)


def copy_is_valid(root: Path, entry: dict) -> bool:
    path = root / entry["markdown"]["path"]
    if not path.is_file():
        return False
    parsed = parse_copy(path.read_text(encoding="utf-8"))
    return (
        parsed is not None
        and parsed[0].get("source_sha256") == entry["sha256"]
        and parsed[0].get("source_path") == entry["path"]
    )


def needs_copy(root: Path, entry: dict) -> bool:
    if entry["status"] != "active" or entry["kind"] not in source_convert.CONVERTIBLE_KINDS:
        return False
    state = entry["markdown"].get("state")
    if state in (STALE, FAILED):
        return True
    if state == UP_TO_DATE:
        return not copy_is_valid(root, entry)
    return False


def initial_markdown(entry: dict) -> dict:
    kind = entry["kind"]
    if kind in source_convert.CONVERTIBLE_KINDS:
        return {"path": None, "state": STALE, "error": None}
    if kind in source_convert.DIRECT_KINDS:
        return {"path": entry["path"], "state": NOT_APPLICABLE, "error": None}
    return {"path": None, "state": NOT_APPLICABLE, "error": None}


# --------------------------------------------------------------------------
# Legacy migration


def split_row(line: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", line.strip())[1:-1]
    return [value.strip().replace("\\|", "|") for value in cells]


def normalize_timestamp(value: str) -> str | None:
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_legacy(root: Path, lay: Layout) -> tuple[list[dict], list[dict]]:
    """Return the legacy file rows and links of `<sources>/source-index.md`."""
    workspace = root / lay.sources
    rows, links = [], []
    legacy_index = workspace / LEGACY_INDEX
    if legacy_index.is_file():
        for line in legacy_index.read_text(encoding="utf-8").splitlines():
            if not line.startswith("| ") or line.startswith("| Added at") or line.startswith("| ---"):
                continue
            cells = split_row(line)
            if len(cells) != 5:
                continue
            added_at, kind, reference, origin, digest = cells
            added = normalize_timestamp(added_at)
            if kind == "remote-link":
                links.append({"label": reference, "url": origin, "added_at": added})
                continue
            paths = [nfc(f"{lay.sources}/{reference}")]
            if origin.rstrip("/").endswith(f"{lay.sources}/{LEGACY_DOCUMENTS}"):
                paths.insert(0, nfc(f"{lay.sources}/{LEGACY_DOCUMENTS}/{reference}"))
            rows.append({
                "added_at": added,
                "paths": paths,
                "sha256": digest if re.fullmatch(r"[0-9a-f]{64}", digest) else None,
            })
    legacy_links = workspace / LEGACY_LINKS
    if legacy_links.is_file():
        for match in re.finditer(r"^- \[([^\]]*)\]\((\S+)\)\s*$", legacy_links.read_text(encoding="utf-8"), re.MULTILINE):
            links.append({"label": match.group(1), "url": match.group(2), "added_at": None})
    return rows, links


def migrate_legacy(
    root: Path, lay: Layout, scanned: dict[str, dict], timestamp: str
) -> tuple[dict, dict]:
    """Build a first index from the legacy `<sources>/source-index.md`."""
    rows, legacy_links = read_legacy(root, lay)
    groups: dict[str, dict] = {}
    by_path: dict[str, str | None] = {}
    for row in rows:
        if row["sha256"]:
            group = groups.setdefault(row["sha256"], {"added": row["added_at"], "paths": []})
            if row["added_at"] and (group["added"] is None or row["added_at"] < group["added"]):
                group["added"] = row["added_at"]
            for path in row["paths"]:
                if path not in group["paths"]:
                    group["paths"].append(path)
        else:
            for path in row["paths"]:
                by_path.setdefault(path, row["added_at"])
    drafts = []
    claimed: set[str] = set()
    obsolete = 0
    for digest, group in sorted(groups.items(), key=lambda item: (item[1]["added"] or "", item[0])):
        current = [path for path, info in scanned.items() if info["sha256"] == digest]
        added = group["added"] or timestamp
        if current:
            stale_paths = [path for path in group["paths"] if path not in current]
            obsolete += len(stale_paths)
            for position, path in enumerate(current):
                claimed.add(path)
                drafts.append({
                    "path": path, "sha256": digest, "size": scanned[path]["size"],
                    "first_indexed_at": added, "status": "active", "deleted_at": None,
                    "previous_paths": stale_paths if position == 0 else [],
                })
        else:
            last = group["paths"][-1]
            drafts.append({
                "path": last, "sha256": digest, "size": 0, "first_indexed_at": added,
                "status": "deleted", "deleted_at": timestamp,
                "previous_paths": [path for path in group["paths"] if path != last],
            })
    for path, added in sorted(by_path.items()):
        if path in scanned and path not in claimed:
            claimed.add(path)
            drafts.append({
                "path": path, "sha256": scanned[path]["sha256"], "size": scanned[path]["size"],
                "first_indexed_at": added or timestamp, "status": "active",
                "deleted_at": None, "previous_paths": [],
            })
    index = empty_index()
    drafts.sort(key=lambda draft: (draft["first_indexed_at"], draft["path"]))
    for number, draft in enumerate(drafts, start=1):
        entry = {"id": f"SRC-{number:03d}", "kind": source_convert.source_kind(draft["path"]),
                 "duplicate_of": None, **draft}
        entry["markdown"] = initial_markdown(entry)
        if entry["status"] == "deleted":
            entry["markdown"] = {"path": None, "state": NOT_APPLICABLE, "error": None}
        index["sources"].append(entry)
    seen_urls = set()
    for link in sorted(legacy_links, key=lambda item: item["added_at"] is None):
        if link["url"] in seen_urls:
            continue
        seen_urls.add(link["url"])
        index["links"].append({"id": next_id(index), **link})
    report = {
        "legacy_rows": len(rows),
        "entries": len(index["sources"]),
        "obsolete_paths": obsolete,
        "deleted": sum(1 for entry in index["sources"] if entry["status"] == "deleted"),
        "links": len(index["links"]),
    }
    return index, report


# --------------------------------------------------------------------------
# Synchronization


def classify(index: dict, scanned: dict[str, dict], timestamp: str, lay: Layout) -> dict:
    """Update the index in memory and return the changes, without any write."""
    changes = {key: [] for key in ("new", "modified", "moved", "deleted", "restored", "unchanged")}
    removed_copies: list[str] = []
    moved_copies: list[tuple[str, str]] = []
    active = {entry["path"]: entry for entry in index["sources"] if entry["status"] == "active"}
    for path, info in scanned.items():
        entry = active.get(path)
        if entry is None:
            continue
        if entry["sha256"] == info["sha256"]:
            changes["unchanged"].append(path)
            continue
        entry.update(sha256=info["sha256"], size=info["size"])
        if entry["kind"] in source_convert.CONVERTIBLE_KINDS:
            entry["markdown"]["state"] = STALE
        changes["modified"].append(path)
    missing = [entry for path, entry in sorted(active.items()) if path not in scanned]
    fresh = [path for path in scanned if path not in active]
    unclaimed: dict[str, list[str]] = {}
    for path in fresh:
        unclaimed.setdefault(scanned[path]["sha256"], []).append(path)
    still_missing = []
    for entry in missing:
        candidates = unclaimed.get(entry["sha256"])
        if not candidates:
            still_missing.append(entry)
            continue
        target = candidates.pop(0)
        previous = entry["path"]
        old_copy = entry["markdown"].get("path")
        if previous not in entry["previous_paths"]:
            entry["previous_paths"].append(previous)
        if target in entry["previous_paths"]:
            entry["previous_paths"].remove(target)
        entry["path"] = target
        old_kind, entry["kind"] = entry["kind"], source_convert.source_kind(target)
        if old_kind != entry["kind"]:
            if old_copy and old_copy != previous:
                removed_copies.append(old_copy)
            entry["markdown"] = initial_markdown(entry)
        elif entry["kind"] in source_convert.CONVERTIBLE_KINDS and old_copy:
            entry["markdown"]["path"] = copy_path(target, lay)
            moved_copies.append((old_copy, entry["markdown"]["path"]))
        else:
            entry["markdown"] = initial_markdown(entry) | (
                {"state": entry["markdown"]["state"], "error": entry["markdown"]["error"]}
                if entry["kind"] in source_convert.CONVERTIBLE_KINDS else {}
            )
        changes["moved"].append({"from": previous, "to": target})
    remaining = [path for paths in unclaimed.values() for path in paths]
    deleted_by_sha: dict[str, dict] = {}
    for entry in sorted(index["sources"], key=lambda item: id_number(item["id"])):
        if entry["status"] == "deleted":
            deleted_by_sha.setdefault(entry["sha256"], entry)
    for path in sorted(remaining):
        info = scanned[path]
        revived = deleted_by_sha.pop(info["sha256"], None)
        if revived is not None:
            if revived["path"] != path:
                if revived["path"] not in revived["previous_paths"]:
                    revived["previous_paths"].append(revived["path"])
                if path in revived["previous_paths"]:
                    revived["previous_paths"].remove(path)
            revived.update(path=path, size=info["size"], status="active", deleted_at=None,
                           kind=source_convert.source_kind(path))
            revived["markdown"] = initial_markdown(revived)
            changes["restored"].append(path)
            continue
        entry = {
            "id": next_id(index), "path": path, "previous_paths": [], "sha256": info["sha256"],
            "kind": source_convert.source_kind(path), "size": info["size"],
            "first_indexed_at": timestamp, "deleted_at": None, "status": "active",
            "duplicate_of": None,
        }
        entry["markdown"] = initial_markdown(entry)
        index["sources"].append(entry)
        changes["new"].append(path)
    for entry in still_missing:
        copy = entry["markdown"].get("path")
        if copy and copy != entry["path"]:
            removed_copies.append(copy)
        entry.update(status="deleted", deleted_at=timestamp, duplicate_of=None)
        entry["markdown"] = {"path": None, "state": NOT_APPLICABLE, "error": None}
        changes["deleted"].append(entry["path"])
    groups: dict[str, list[dict]] = {}
    for entry in index["sources"]:
        if entry["status"] == "active":
            groups.setdefault(entry["sha256"], []).append(entry)
        else:
            entry["duplicate_of"] = None
    duplicates = []
    for members in groups.values():
        members.sort(key=lambda item: id_number(item["id"]))
        members[0]["duplicate_of"] = None
        for member in members[1:]:
            member["duplicate_of"] = members[0]["id"]
            duplicates.append({"path": member["path"], "duplicate_of": members[0]["id"]})
    changes["duplicates"] = sorted(duplicates, key=lambda item: item["path"])
    changes["removed_copies"] = removed_copies
    changes["moved_copies"] = moved_copies
    return changes


def produce_copies(root: Path, lay: Layout, index: dict, scanned: dict[str, dict],
                   writer: ManagedWriter, timestamp: str) -> None:
    stop = root / lay.managed_sources / COPIES
    bodies: dict[str, tuple[source_convert.Conversion, str]] = {}
    pending = [entry for entry in index["sources"] if needs_copy(root, entry)]
    pending.sort(key=lambda entry: (entry["duplicate_of"] is not None, id_number(entry["id"])))
    for entry in pending:
        target_path = copy_path(entry["path"], lay)
        target = root / target_path
        cached = bodies.get(entry["sha256"]) or reusable_copy(root, index, entry)
        if cached is not None:
            conversion, converted_at = cached
        else:
            try:
                conversion = source_convert.convert(scanned[entry["path"]]["disk"], entry["kind"])
            except ConversionError as error:
                message = str(error).splitlines()[0][:300]
                previous = entry["markdown"].get("path")
                if previous and (root / previous).is_file():
                    writer.remove(root / previous, stop)
                entry["markdown"] = {"path": None, "state": FAILED, "error": message}
                continue
            converted_at = timestamp
            bodies[entry["sha256"]] = (conversion, converted_at)
        if conversion.ocr_needed:
            if (root / target_path).is_file():
                writer.remove(root / target_path, stop)
            entry["markdown"] = {"path": None, "state": OCR_NEEDED, "error": None}
            continue
        writer.write_text(target, render_copy(entry, conversion, converted_at))
        entry["markdown"] = {"path": target_path, "state": UP_TO_DATE, "error": None}


def reusable_copy(root: Path, index: dict, entry: dict) -> tuple[source_convert.Conversion, str] | None:
    """Reuse a valid copy of identical content instead of converting again."""
    for other in index["sources"]:
        if other is entry or other["status"] != "active" or other["sha256"] != entry["sha256"]:
            continue
        if other["markdown"].get("state") != UP_TO_DATE or not copy_is_valid(root, other):
            continue
        parsed = parse_copy((root / other["markdown"]["path"]).read_text(encoding="utf-8"))
        if parsed is None:
            continue
        header, body = parsed
        conversion = source_convert.Conversion(body, header.get("converter", ""), header.get("pages"))
        return conversion, header.get("converted_at", "")
    return None


def apply_copy_changes(root: Path, lay: Layout, index: dict, changes: dict,
                       writer: ManagedWriter) -> None:
    stop = root / lay.managed_sources / COPIES
    for old, new in changes["moved_copies"]:
        source, target = root / old, root / new
        if not source.is_file() or target.exists():
            continue
        writer.move(source, target, stop)
        entry = next(item for item in index["sources"] if item["markdown"].get("path") == new)
        updated = retarget_copy(target.read_text(encoding="utf-8"), entry)
        if updated is not None:
            writer.write_text(target, updated)
    for old in changes["removed_copies"]:
        writer.remove(root / old, stop)


def collect_warnings(root: Path, lay: Layout, skipped: list[str]) -> list[str]:
    warnings = []
    gitignore = root / ".gitignore"
    if gitignore.is_file():
        rules = {line.strip() for line in gitignore.read_text(encoding="utf-8").splitlines()}
        if rules & gitignore_rules(lay):
            warnings.append(
                f".gitignore excludes {lay.sources}/: the originals are not shared through Git; "
                "remove that rule yourself if the originals must be versioned"
            )
    for name in (LEGACY_INDEX, LEGACY_LINKS):
        if (root / lay.sources / name).is_file():
            warnings.append(
                f"legacy file {lay.sources}/{name} is no longer used: its content is in "
                f"{lay.managed_sources}/{INDEX_JSON}; remove it yourself "
                f"(the plugin never writes in {lay.sources}/)"
            )
    for name in PROJECT_FILES_TO_CHECK:
        path = root / name
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            if f"{lay.sources}/{LEGACY_INDEX}" in text or f"{lay.sources}/{LEGACY_LINKS}" in text or "source-index.md" in text:
                warnings.append(
                    f"{name} still mentions the legacy source index: point it to {lay.managed_sources}/{INDEX_MD}"
                )
    for path in skipped:
        warnings.append(f"symbolic link not indexed: {path}")
    return warnings


def summary(changes: dict, index: dict) -> dict:
    active = [entry for entry in index["sources"] if entry["status"] == "active"]
    return {
        "new": len(changes["new"]),
        "modified": len(changes["modified"]),
        "moved": len(changes["moved"]),
        "deleted": len(changes["deleted"]),
        "restored": len(changes["restored"]),
        "unchanged": len(changes["unchanged"]),
        "duplicates": len(changes["duplicates"]),
        "failed": sum(1 for entry in active if entry["markdown"]["state"] == FAILED),
        "ocr_needed": sum(1 for entry in active if entry["markdown"]["state"] == OCR_NEEDED),
        "active": len(active),
    }


def require_sources(root: Path, lay: Layout) -> None:
    workspace = root / lay.sources
    if workspace.is_symlink():
        raise WorkspaceError(f"{lay.sources} must not be a symbolic link")
    if not workspace.is_dir():
        raise WorkspaceError(
            f"{lay.sources}/ is missing in this copy of the project: nothing is synchronized, "
            "so that no source is wrongly marked as deleted"
        )


def sync_sources(root: Path, check: bool = False) -> dict:
    """Synchronize the managed source folder with the user's source folder."""
    lay = project_paths.layout(root)
    require_sources(root, lay)
    timestamp = now()
    scanned, skipped = scan(root, lay)
    index = load_index(root, lay)
    migration = None
    if index is None:
        if (root / lay.sources / LEGACY_INDEX).is_file() or (root / lay.sources / LEGACY_LINKS).is_file():
            index, migration = migrate_legacy(root, lay, scanned, timestamp)
        else:
            index = empty_index()
        initialized = False
    else:
        initialized = True
    working = copy.deepcopy(index)
    changes = classify(working, scanned, timestamp, lay)
    stale = sorted(entry["path"] for entry in working["sources"] if needs_copy(root, entry))
    result: dict = {
        "index": f"{lay.managed_sources}/{INDEX_JSON}",
        "warnings": collect_warnings(root, lay, skipped),
    }
    if migration is not None:
        result["migration"] = migration
    public_changes = {
        key: changes[key] for key in ("new", "modified", "moved", "deleted", "restored", "duplicates")
    }
    if check:
        result.update(
            mode="check",
            in_sync=initialized and not any(public_changes[key] for key in public_changes if key != "duplicates")
            and not stale,
            initialized=initialized,
            summary=summary(changes, working),
            changes=public_changes,
            copies_to_regenerate=stale,
        )
        return result
    writer = ManagedWriter(root)
    apply_copy_changes(root, lay, working, changes, writer)
    produce_copies(root, lay, working, scanned, writer, timestamp)
    directory = root / lay.managed_sources
    writer.write_text(directory / INDEX_JSON, serialize_index(working))
    writer.write_text(directory / INDEX_MD, render_index(working, lay))
    failed = [
        {"path": entry["path"], "error": entry["markdown"]["error"]}
        for entry in sorted(working["sources"], key=lambda item: item["path"])
        if entry["status"] == "active" and entry["markdown"]["state"] == FAILED
    ]
    ocr = sorted(
        entry["path"] for entry in working["sources"]
        if entry["status"] == "active" and entry["markdown"]["state"] == OCR_NEEDED
    )
    public_changes.update(failed=failed, ocr_needed=ocr)
    result.update(mode="sync", summary=summary(changes, working), changes=public_changes)
    return result


def add_link(root: Path, label: str, url: str) -> dict:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc not in GOOGLE_HOSTS:
        raise WorkspaceError("remote source must be a Google Drive, Docs, Sheets, or Slides URL")
    safe_label = label.replace("\n", " ").replace("|", "/").strip()
    if not safe_label:
        raise WorkspaceError("remote source label is required")
    lay = project_paths.layout(root)
    index = load_index(root, lay)
    if index is None:
        if (root / lay.sources / LEGACY_INDEX).is_file() or (root / lay.sources / LEGACY_LINKS).is_file():
            raise WorkspaceError("run sync-sources first to migrate the legacy source index")
        index = empty_index()
    for link in index["links"]:
        if link["url"] == url:
            return {"id": link["id"], "label": link["label"], "url": url, "result": "existing"}
    link = {"id": next_id(index), "label": safe_label, "url": url, "added_at": now()}
    index["links"].append(link)
    writer = ManagedWriter(root)
    directory = root / lay.managed_sources
    writer.write_text(directory / INDEX_JSON, serialize_index(index))
    writer.write_text(directory / INDEX_MD, render_index(index, lay))
    return {"id": link["id"], "label": safe_label, "url": url, "result": "added"}
