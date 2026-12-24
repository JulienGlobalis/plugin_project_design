#!/usr/bin/env python3
"""The only script that writes inside `sources/`, plus a read-only status of it.

`sources/` belongs to the user. This module may only create folders there,
copy in a file whose path the user gave (the original is kept) and move
something the user agreed to move into `sources/`. It never modifies,
overwrites, deletes or moves anything out of `sources/`.

Read-only operations (`status`, `find-candidates`, `meeting-folder` without
`--confirmed`, `folder_names`, `layout_status`) write nothing.
"""

from __future__ import annotations

import argparse
from datetime import date as calendar_date, datetime
import os
from pathlib import Path
import re
import shutil
import sys
import unicodedata

SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import memory_guard
import project_paths
from init_workspace import WorkspaceError, emit, resolve_project_root
from project_memory import run_git
from source_sync import is_ignored, load_index, nfc, sha256

MEETING_NAME = re.compile(r"^(\d{8})_(workshop|committee)(_([2-9]|[1-9]\d+))?$")
MEETING_TYPES = ("workshop", "committee")
CANDIDATE_SKIPPED_ROOT_DIRECTORIES = {".project-design", "_project-design", "documents"}
CANDIDATE_SKIPPED_DIRECTORIES = {
    ".git", "node_modules", "vendor", "venv", "__pycache__", "dist", "build", "target",
}
CANDIDATE_SKIPPED_ROOT_FILES = {"CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "README.md"}
MOVE_FORBIDDEN_ROOTS = {".git", ".project-design", "_project-design", "documents"}


class IntakeError(WorkspaceError):
    """Raised when an intake operation is refused."""


def sources_path(root: Path) -> Path:
    return root / project_paths.SOURCES


def project_relative(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def real_directories(directory: Path) -> list[Path]:
    if directory.is_symlink() or not directory.is_dir():
        return []
    return sorted((entry for entry in directory.iterdir() if entry.is_dir() and not entry.is_symlink()),
                  key=lambda entry: entry.name)


def match_folder(directory: Path, wanted: str) -> str | None:
    """Existing sub-directory named `wanted`, case-insensitively; exact case wins."""
    names = [entry.name for entry in real_directories(directory)]
    if wanted in names:
        return wanted
    for name in names:
        if name.casefold() == wanted.casefold():
            return name
    return None


def folder_names(root: Path) -> dict[str, str | None]:
    sources = sources_path(root)
    return {name: match_folder(sources, name) for name in project_paths.SOURCE_FOLDERS}


def passes_through_link(root: Path, path: Path) -> bool:
    """True when `path`, or a component of it below `root`, is a symbolic link."""
    if path.is_symlink():
        return True
    try:
        relative = Path(os.path.abspath(path)).relative_to(root)
    except ValueError:
        return False
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


# --------------------------------------------------------------------------
# Read-only status


def active_paths(root: Path) -> set[str]:
    index = load_index(root)
    if index is None:
        return set()
    return {nfc(entry["path"]) for entry in index["sources"] if entry.get("status") == "active"}


def source_files(root: Path) -> list[Path]:
    sources = sources_path(root)
    if not sources.is_dir() or sources.is_symlink():
        return []
    found = []
    for path in sorted(sources.rglob("*")):
        if is_ignored(path.relative_to(sources)) or path.is_symlink() or not path.is_file():
            continue
        found.append(path)
    return found


def meeting_issues(root: Path, meeting: str | None) -> list[dict]:
    if meeting is None:
        return []
    directory = sources_path(root) / meeting
    issues = []
    for entry in sorted(directory.iterdir(), key=lambda item: item.name):
        if is_ignored(Path(entry.name)) or entry.is_symlink():
            continue
        relative = project_relative(root, entry)
        if entry.is_file():
            issues.append({"path": nfc(relative), "reason": "loose-file"})
        elif entry.is_dir() and not valid_meeting_name(entry.name):
            issues.append({"path": nfc(relative), "reason": "name"})
    return issues


def valid_meeting_name(name: str) -> bool:
    match = MEETING_NAME.match(name)
    if match is None:
        return False
    try:
        datetime.strptime(match.group(1), "%Y%m%d")
    except ValueError:
        return False
    return True


def layout_status(root: Path) -> dict:
    sources = sources_path(root)
    folders = folder_names(root)
    files = source_files(root)
    if all(folders.values()):
        layout = "ok"
    elif files and not any(folders.values()):
        layout = "legacy"
    else:
        layout = "missing"
    indexed = active_paths(root)
    unindexed = sorted(
        nfc(project_relative(root, path)) for path in files
        if nfc(project_relative(root, path)) not in indexed
    )
    outside: list[str] = []
    if layout != "legacy" and sources.is_dir() and not sources.is_symlink():
        known = {name for name in folders.values() if name}
        outside = sorted(
            nfc(project_relative(root, entry)) for entry in sources.iterdir()
            if entry.name not in known and not is_ignored(Path(entry.name)) and not entry.is_symlink()
        )
    return {
        "layout": layout,
        "folders": folders,
        "unindexed": unindexed,
        "outside_folders": outside,
        "meeting_issues": meeting_issues(root, folders["meeting"]),
    }


# --------------------------------------------------------------------------
# Writer


def split_target(to: str) -> list[str]:
    if not to or to.startswith("/") or "\\" in to or re.match(r"^[A-Za-z]:", to):
        raise IntakeError(f"target must be a relative folder inside sources/: {to!r}")
    segments = to.split("/")
    if any(segment in ("", ".", "..") for segment in segments):
        raise IntakeError(f"target must not contain empty, '.' or '..' segments: {to!r}")
    if segments[0].casefold() not in project_paths.SOURCE_FOLDERS:
        raise IntakeError("target must start with init, meeting or other")
    return segments


class IntakeWriter:
    """The single way this module changes files, always inside `sources/`."""

    def __init__(self, root: Path) -> None:
        self.root = root
        if project_paths.layout(root).legacy:
            raise IntakeError(
                "this project uses the 1.0.0 layout: run migrate-layout before adding sources"
            )
        if not (root / project_paths.WORKSPACE).is_dir():
            raise IntakeError("no .project-design/ folder: run project-design first")
        self.sources = sources_path(root)
        if self.sources.is_symlink():
            raise IntakeError("sources/ is a symbolic link")

    def folder_path(self, to: str) -> Path:
        """Target directory for `to`, mapped to real folder names; nothing is created."""
        segments = split_target(to)
        current = self.sources
        real_sources = Path(os.path.realpath(self.sources))
        first = folder_names(self.root)[segments[0].casefold()] or segments[0].casefold()
        current = current / first
        for segment in segments[1:]:
            current = current / segment
        if passes_through_link(self.root, current):
            raise IntakeError(f"the target folder passes through a symbolic link: {to}")
        resolved = Path(os.path.realpath(current))
        if resolved != real_sources and real_sources not in resolved.parents:
            raise IntakeError(f"the target folder leaves sources/: {to}")
        return current

    def create(self, directory: Path) -> list[str]:
        created = []
        missing = []
        current = directory
        while current != self.sources.parent and not current.exists():
            missing.append(current)
            current = current.parent
        for path in reversed(missing):
            path.mkdir()
            created.append(project_relative(self.root, path))
        return created

    def make_dirs(self, relative: str) -> list[str]:
        return self.create(self.folder_path(relative))

    def copy_in(self, files: list[Path], to: str) -> list[dict]:
        directory = self.folder_path(to)
        results = []
        for item in files:
            results.append(self.copy_one(Path(item), directory))
        return results

    def refusal(self, item: Path) -> str | None:
        if memory_guard.is_native(item):
            return "path is in a Claude or Codex folder"
        if passes_through_link(self.root, item):
            return "symbolic link"
        if not item.is_file():
            return "not a regular file"
        return None

    def find_same_content(self, size: int, digest: str) -> Path | None:
        for path in source_files(self.root):
            if path.stat().st_size == size and sha256(path) == digest:
                return path
        return None

    def copy_one(self, item: Path, directory: Path) -> dict:
        reason = self.refusal(item)
        if reason:
            return {"file": str(item), "result": "refused", "reason": reason}
        created: Path | None = None
        try:
            stat = item.stat()
            digest = sha256(item)
            same = self.find_same_content(stat.st_size, digest)
            if same is not None:
                return {"file": str(item), "result": "already-present",
                        "same_as": nfc(project_relative(self.root, same))}
            self.create(directory)
            target = self.open_target(directory, item.name)
            with item.open("rb") as source, open(target, "xb") as handle:
                created = target
                shutil.copyfileobj(source, handle)
            os.utime(target, ns=(stat.st_atime_ns, stat.st_mtime_ns))
            if sha256(target) != digest:
                target.unlink()
                return {"file": str(item), "result": "refused", "reason": "checksum mismatch after copy"}
        except FileExistsError:
            return {"file": str(item), "result": "refused", "reason": "target appeared meanwhile"}
        except OSError as error:
            # Remove only a file this call created (exclusive creation succeeded).
            if created is not None:
                created.unlink(missing_ok=True)
            return {"file": str(item), "result": "refused",
                    "reason": f"copy failed: {error.strerror or error}"}
        return {"file": str(item), "result": "copied", "target": project_relative(self.root, target)}

    @staticmethod
    def open_target(directory: Path, name: str) -> Path:
        """First free name: `name`, then `stem (2).ext`, `stem (3).ext`…"""
        taken = {entry.name.casefold() for entry in directory.iterdir()}
        if name.casefold() not in taken:
            return directory / name
        stem, extension = os.path.splitext(name)
        number = 2
        while f"{stem} ({number}){extension}".casefold() in taken:
            number += 1
        return directory / f"{stem} ({number}){extension}"

    def move(self, path: Path, to: str) -> dict:
        source = Path(path)
        if not source.is_absolute():
            source = self.root / source
        if not os.path.lexists(source):
            raise IntakeError(f"nothing to move at {path}")
        if memory_guard.is_native(source):
            raise IntakeError("path is in a Claude or Codex folder")
        if passes_through_link(self.root, source):
            raise IntakeError(f"a symbolic link is involved: {path}")
        try:
            relative = Path(os.path.abspath(source)).relative_to(self.root)
        except ValueError:
            raise IntakeError("only something inside the project can be moved") from None
        if not relative.parts:
            raise IntakeError("the project folder itself cannot be moved")
        if relative.parts[0] in MOVE_FORBIDDEN_ROOTS or any(part.startswith(".") for part in relative.parts):
            raise IntakeError(f"this folder is managed by the plugin or hidden: {relative.as_posix()}")
        names = folder_names(self.root)
        managed = {project_paths.SOURCES} | {f"{project_paths.SOURCES}/{name}" for name in names.values() if name}
        if relative.as_posix() in managed:
            raise IntakeError(f"{relative.as_posix()} is a managed folder and cannot be moved")
        directory = self.folder_path(to)
        target = directory / source.name
        if os.path.lexists(target):
            raise IntakeError(f"the target already exists: {project_relative(self.root, target)}")
        resolved_source = Path(os.path.realpath(source))
        if resolved_source == Path(os.path.realpath(directory)) or resolved_source in Path(os.path.realpath(directory)).parents:
            raise IntakeError("a folder cannot be moved into itself")
        tracked = run_git(self.root, "ls-files", "--", relative.as_posix())
        git_tracked = bool(tracked is not None and tracked.returncode == 0 and tracked.stdout.strip())
        self.create(directory)
        try:
            os.rename(source, target)
        except OSError as error:
            raise IntakeError(f"the move failed ({error.strerror or error}); nothing was copied or deleted") from error
        return {
            "from": relative.as_posix(),
            "to": project_relative(self.root, target),
            "git_tracked": git_tracked,
        }


# --------------------------------------------------------------------------
# Operations


def ensure_layout(root: Path, answered: bool = False) -> dict:
    writer = IntakeWriter(root)
    before = layout_status(root)["layout"]
    if before == "legacy" and not answered:
        return {"layout": before, "created": []}
    created = writer.create(writer.sources)
    for name in project_paths.SOURCE_FOLDERS:
        created += writer.make_dirs(name)
    return {"layout": before, "created": created}


def meeting_folder(
    root: Path, meeting_type: str, date: str, another: bool = False, create: bool = False
) -> dict:
    if meeting_type not in MEETING_TYPES:
        raise IntakeError(f"meeting type must be one of: {', '.join(MEETING_TYPES)}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise IntakeError("date must be AAAA-MM-JJ")
    try:
        day = calendar_date.fromisoformat(date)
    except ValueError:
        raise IntakeError(f"not a real calendar date: {date}") from None
    base = f"{day:%Y%m%d}_{meeting_type}"
    meeting = folder_names(root)["meeting"] or "meeting"
    parent = sources_path(root) / meeting
    name, number = base, 1
    if another:
        while (parent / name).exists():
            number += 1
            name = f"{base}_{number}"
    exists = (parent / name).exists()
    created = False
    if create:
        created = bool(IntakeWriter(root).make_dirs(f"meeting/{name}")) and not exists
    return {"folder": f"{project_paths.SOURCES}/{meeting}/{name}", "exists": exists, "created": created}


def find_candidates(root: Path, limit: int = 20) -> list[dict]:
    indexed = active_paths(root)
    found = []
    for directory, subdirectories, names in os.walk(root):
        here = Path(directory)
        subdirectories[:] = sorted(
            name for name in subdirectories
            if name not in CANDIDATE_SKIPPED_DIRECTORIES and not name.startswith(".")
            and not (here == root and name in CANDIDATE_SKIPPED_ROOT_DIRECTORIES)
            and not (here / name).is_symlink()
        )
        for name in names:
            path = here / name
            relative = path.relative_to(root)
            if name.startswith(".") or path.is_symlink() or not path.is_file():
                continue
            if here == root and name in CANDIDATE_SKIPPED_ROOT_FILES:
                continue
            in_sources = relative.parts[0] == project_paths.SOURCES
            if in_sources and is_ignored(Path(*relative.parts[1:])):
                continue
            if not in_sources and is_ignored(Path(name)):
                continue
            key = nfc(relative.as_posix())
            if key in indexed:
                continue
            stat = path.stat()
            found.append((stat.st_mtime, key, {
                "path": key,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).date().isoformat(),
                "in_sources": in_sources,
            }))
    found.sort(key=lambda item: (-item[0], item[1]))
    return [item[2] for item in found[:max(limit, 0)]]


# --------------------------------------------------------------------------
# Command line


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Add sources to the user's sources/ folder.")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, help_text: str) -> argparse.ArgumentParser:
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("--project-root", help="defaults to the nearest folder holding .project-design/")
        return sub

    ensure = command("ensure-layout", "create sources/ and its init, meeting and other folders")
    ensure.add_argument("--answered", action="store_true",
                        help="the user answered the reorganization question")
    command("status", "read-only status of sources/")
    copy = command("copy-in", "copy files into sources/<folder>; originals are kept")
    copy.add_argument("--to", required=True)
    copy.add_argument("--file", action="append", required=True)
    copy.add_argument("--confirmed", action="store_true")
    move = command("move", "move a file or folder into sources/<folder>")
    move.add_argument("--path", required=True)
    move.add_argument("--to", required=True)
    move.add_argument("--confirmed", action="store_true")
    meeting = command("meeting-folder", "name (and optionally create) a meeting folder")
    meeting.add_argument("--type", required=True, choices=MEETING_TYPES)
    meeting.add_argument("--date", required=True)
    meeting.add_argument("--another", action="store_true")
    meeting.add_argument("--confirmed", action="store_true")
    candidates = command("find-candidates", "list project files not yet indexed")
    candidates.add_argument("--limit", type=int, default=20)
    return parser


def run(args: argparse.Namespace) -> dict:
    root = resolve_project_root(args.project_root)
    if args.command == "ensure-layout":
        return ensure_layout(root, answered=args.answered)
    if args.command == "status":
        return layout_status(root)
    if args.command == "copy-in":
        if not args.confirmed:
            raise IntakeError("explicit user confirmation is required")
        return {"results": IntakeWriter(root).copy_in([Path(item) for item in args.file], args.to)}
    if args.command == "move":
        if not args.confirmed:
            raise IntakeError("explicit user confirmation is required")
        return IntakeWriter(root).move(Path(args.path), args.to)
    if args.command == "meeting-folder":
        return meeting_folder(root, args.type, args.date, another=args.another, create=args.confirmed)
    return {"candidates": find_candidates(root, args.limit)}


def main() -> int:
    args = build_parser().parse_args()
    try:
        result = run(args)
    except WorkspaceError as error:
        emit("error", error=str(error))
        return 2
    emit("ok", **result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
