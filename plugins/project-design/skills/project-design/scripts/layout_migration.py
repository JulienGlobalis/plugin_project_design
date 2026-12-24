#!/usr/bin/env python3
"""Migrate a project-design 1.0.0 project to the 2.0.0 layout.

Plugin 1.0.0 kept its working files, workflow state, memory, managed source
copies and generated documents in `_project-design/` (documents in
`_project-design/documents/`) and the user's sources in `_sources/`. Plugin
2.0.0 uses a hidden `.project-design/`, a visible `sources/` and
`documents/<deliverable>/`.

`migrate-layout --check` describes the migration and writes nothing;
`migrate-layout --confirmed` performs it, after the user agreed. Every
blocking condition is checked before the first change. Nothing is ever
deleted or overwritten: a file whose target is taken stays where it is and is
listed, and only folders left empty are removed. Every rewrite only changes
values that still carry an old name, so running the command again after an
interruption finishes the job.

Every folder the run lists and every file it reads or writes goes through
`project_memory.guarded` before anything is read: a symbolic link that leads
into the native memory of Claude Code or Codex, out of the project or into a
source folder stops the run, `--check` included. A link that stays in the
project is followed, and its real file is rewritten in place, so the link
stays a link.
"""

from __future__ import annotations

import argparse
import contextlib
import copy
from dataclasses import dataclass, field, replace
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable
import unicodedata

# Isolated mode (python3 -I) drops the script directory from sys.path: add it
# back so the sibling modules of this directory stay importable.
SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import project_memory  # noqa: E402
import project_paths  # noqa: E402
import source_intake  # noqa: E402
import source_sync  # noqa: E402
import workflow  # noqa: E402
from document_state import document_titles  # noqa: E402
from init_workspace import WorkspaceError, has_user_content, resolve_project_root  # noqa: E402
from plugin_version import MEMORY_FORMAT, parse_version  # noqa: E402
from project_paths import (  # noqa: E402
    DELIVERABLES, DOCUMENTS, LEGACY_SOURCES, LEGACY_WORKSPACE, SOURCE_FOLDERS, SOURCES,
    WORKSPACE, Layout,
)
from source_sync import ManagedWriter  # noqa: E402

MIGRATED_MINIMUM = "2.0.0"
LOCK = "plugin.lock"
CANVAS_PATH = f"{WORKSPACE}/project-canvas.md"
CURRENT = Layout(False, WORKSPACE, SOURCES)
OLD_PREFIXES = ((LEGACY_WORKSPACE, WORKSPACE), (LEGACY_SOURCES, SOURCES))
# Whole folder names only: `my_sources/` or `notes_project-design/` stay as they are.
FOLDER_RULES = (
    (re.compile(r"(?<![\w.-])_project-design(?=/|`)"), WORKSPACE),
    (re.compile(r"(?<![\w.-])_sources(?=/|`)"), SOURCES),
)
# A line naming an old folder, reported to the user and never rewritten.
OLD_NAME = re.compile(r"(?<![\w.-])_(?:project-design|sources)(?![\w-]|\.\w)")
# The `.gitignore` rules that exclude the 1.0.0 source folder, and their 2.0.0 form.
GITIGNORE_FAMILY = {
    rule: rule.replace(LEGACY_SOURCES, SOURCES)
    for rule in sorted(source_sync.gitignore_rules(Layout(True, LEGACY_WORKSPACE, LEGACY_SOURCES)))
}
COPIES = f"sources/{source_sync.COPIES}"
# Under each workspace name, checked before anything is read: the folders the
# run lists (each before the files below it), then the files it reads or writes.
GUARDED_FOLDERS = ("memory", "memory/journal", "sources", COPIES)
GUARDED_FILES = (
    *(f"{deliverable}.md" for deliverable in DELIVERABLES), LOCK, workflow.STATE_NAME,
    "memory/memoire.md", "memory/decisions.md",
    f"sources/{source_sync.INDEX_JSON}", f"sources/{source_sync.INDEX_MD}",
)
# The folders whose files are read: (name, recursive).
LISTED_FOLDERS = ((COPIES, True), ("memory/journal", False))


class MigrationError(WorkspaceError):
    """Raised when a confirmed migration stops halfway; `done` lists what was done."""

    def __init__(self, message: str, done: list[str]) -> None:
        super().__init__(message)
        self.done = done


def emit(status: str, **values: object) -> None:
    print(json.dumps({"status": status, **values}, ensure_ascii=False, sort_keys=True))


# --------------------------------------------------------------------------
# Small helpers


def nfc(value: str) -> str:
    return unicodedata.normalize("NFC", value)


def relative(root: Path, path: Path) -> str:
    return nfc(path.relative_to(root).as_posix())


def real_file(path: Path) -> bool:
    return path.is_file() and not path.is_symlink()


def real_dir(path: Path) -> bool:
    return path.is_dir() and not path.is_symlink()


def renamed(value: str) -> str:
    """A project-relative path with its old leading folder name replaced."""
    for old, new in OLD_PREFIXES:
        if value == old or value.startswith(old + "/"):
            return new + value[len(old):]
    return value


def carries_old_name(text: str) -> bool:
    return any(pattern.search(text) for pattern, _ in FOLDER_RULES)


def rewrite_text(text: str, targets: dict[str, str]) -> str:
    """Moved documents first (old path -> new path), then the folder names."""
    for old in sorted(targets, key=len, reverse=True):
        pattern = re.compile(r"(?<![\w.-])" + re.escape(old) + r"(?![\w-]|\.\w)")
        text = pattern.sub(lambda match, new=targets[old]: new, text)
    for pattern, new in FOLDER_RULES:
        text = pattern.sub(lambda match, new=new: new, text)
    return text


def read_raw(root: Path, path: Path) -> str:
    """Read UTF-8 text keeping its line endings, once `project_memory.guarded` agreed."""
    project_memory.guarded(root, path)
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            return handle.read()
    except UnicodeDecodeError as error:
        raise WorkspaceError(
            f"{relative(root, path)} is not UTF-8 text ({error}): convert it, then run migrate-layout again"
        ) from error


def same_content(first: Path, second: Path) -> bool:
    if first.stat().st_size != second.stat().st_size:
        return False
    with first.open("rb") as left, second.open("rb") as right:
        while True:
            chunk = left.read(1024 * 1024)
            if chunk != right.read(1024 * 1024):
                return False
            if not chunk:
                return True


def files_in(directory: Path, recursive: bool) -> list[Path]:
    """The files of a folder, a link to a file or to the folder followed; a
    linked subfolder is not entered."""
    if not directory.is_dir():
        return []
    paths = directory.rglob("*") if recursive else directory.iterdir()
    return sorted(path for path in paths if path.is_file())


def check_links(root: Path) -> None:
    """Refuse symbolic links on the folders the migration renames or fills."""
    names = [
        LEGACY_WORKSPACE, WORKSPACE, LEGACY_SOURCES, SOURCES, DOCUMENTS,
        f"{LEGACY_WORKSPACE}/{DOCUMENTS}", f"{WORKSPACE}/{DOCUMENTS}",
        *(f"{DOCUMENTS}/{deliverable}" for deliverable in DELIVERABLES),
    ]
    for name in names:
        if (root / name).is_symlink():
            raise WorkspaceError(
                f"{name} is a symbolic link: replace it with a real folder, then run migrate-layout again"
            )


def guard_workspace(root: Path) -> None:
    """Pass every folder the run lists and every file it reads or writes, in
    both workspace names, through `project_memory.guarded` before anything is
    read: a link into the native memory, out of the project or into a source
    folder stops the run. A link that stays in the project is followed."""
    for workspace in (LEGACY_WORKSPACE, WORKSPACE):
        base = root / workspace
        if not real_dir(base):
            continue
        for name in (*GUARDED_FOLDERS, *GUARDED_FILES):
            path = base / name
            if not os.path.lexists(path):
                continue
            project_memory.guarded(root, path)
            if not path.exists():
                # Writing there would replace the link with a regular file.
                raise WorkspaceError(
                    f"{relative(root, path)} is a broken symbolic link: repair or remove it, "
                    "then run migrate-layout again"
                )
        for name, recursive in LISTED_FOLDERS:
            for path in files_in(base / name, recursive):
                project_memory.guarded(root, path)


# --------------------------------------------------------------------------
# Plan


@dataclass
class Merge:
    """Entries of an old folder brought into its new folder."""

    moves: list[tuple[Path, Path]] = field(default_factory=list)
    identical: list[tuple[Path, Path]] = field(default_factory=list)
    conflicts: list[tuple[Path, Path]] = field(default_factory=list)


def plan_merge(source: Path, target: Path, merge: Merge, skip: frozenset[str] = frozenset()) -> None:
    """Move each entry whose target is free; list the others; never overwrite."""
    for entry in sorted(source.iterdir(), key=lambda item: item.name):
        if entry.name in skip:
            continue
        destination = target / entry.name
        if not os.path.lexists(destination):
            merge.moves.append((entry, destination))
        elif real_dir(entry) and real_dir(destination):
            plan_merge(entry, destination, merge)
        elif real_file(entry) and real_file(destination) and same_content(entry, destination):
            merge.identical.append((entry, destination))
        else:
            merge.conflicts.append((entry, destination))


@dataclass
class Plan:
    root: Path
    layout_before: str
    use_existing: bool
    blocked: list[dict] = field(default_factory=list)
    workspace_rename: bool = False
    workspace_merge: Merge = field(default_factory=Merge)
    sources_rename: bool = False
    sources_merge: Merge = field(default_factory=Merge)
    titles: dict[str, str] = field(default_factory=dict)
    # Document moves: (path at the time of the move, target).
    documents: list[tuple[Path, Path]] = field(default_factory=list)
    document_moves: list[dict] = field(default_factory=list)
    document_identical: list[dict] = field(default_factory=list)
    document_conflicts: list[dict] = field(default_factory=list)
    unclassified: list[str] = field(default_factory=list)
    # Old text path of each moved document -> its new path.
    text_targets: dict[str, str] = field(default_factory=dict)
    # (file written, its path once migrated as shown to the user, new text).
    writes: list[tuple[Path, Path, str]] = field(default_factory=list)
    state: dict | None = None
    state_target: Path | None = None
    state_write: Path | None = None
    lock_before: str | None = None
    lock_after: str | None = None
    lock_text: str | None = None
    lock_target: Path | None = None
    blocks: list[dict] = field(default_factory=list)
    block_writes: list[tuple[Path, str]] = field(default_factory=list)
    gitignore: list[dict] = field(default_factory=list)
    gitignore_text: str | None = None
    mentions: list[dict] = field(default_factory=list)

    @property
    def legacy(self) -> bool:
        return self.layout_before == "legacy"

    def block(self, reason: str, path: str) -> None:
        item = {"reason": reason, "path": path}
        if item not in self.blocked:
            self.blocked.append(item)

    def real_target(self, current: Path) -> Path:
        """The real file behind `current` once the workspace step is done:
        writing there keeps a symbolic link a link."""
        real = Path(os.path.realpath(current))
        return self.after_workspace(real) or real

    def write(self, shown: Path, text: str, current: Path | None = None) -> None:
        """Plan the new text of `shown`, its path once migrated; an existing file
        (`current`) is written through its real path."""
        self.writes.append((shown if current is None else self.real_target(current), shown, text))

    def workspace_moves(self) -> list[tuple[Path, Path]]:
        if self.workspace_rename:
            return [(self.root / LEGACY_WORKSPACE, self.root / WORKSPACE)]
        return self.workspace_merge.moves

    def after_workspace(self, path: Path) -> Path | None:
        """Where a file of `_project-design/` lies once the workspace step is done."""
        for source, target in self.workspace_moves():
            if path == source or source in path.parents:
                return target / path.relative_to(source)
        return None

    def effective(self, name: str) -> tuple[Path, Path] | None:
        """(current path, path after migration) of the file `.project-design/<name>`;
        a link (checked by `guard_workspace`) is followed."""
        target = self.root / WORKSPACE / name
        if target.is_file():
            return target, target
        old = self.root / LEGACY_WORKSPACE / name
        if old.is_file() and self.after_workspace(old) is not None:
            return old, target
        return None

    def effective_files(self, name: str, recursive: bool) -> list[tuple[Path, Path]]:
        """(current path, path after migration) of the files under `.project-design/<name>/`."""
        found: dict[Path, Path] = {path: path for path in files_in(self.root / WORKSPACE / name, recursive)}
        for path in files_in(self.root / LEGACY_WORKSPACE / name, recursive):
            moved = self.after_workspace(path)
            if moved is not None and moved not in found:
                found[moved] = path
        return [(current, target) for target, current in sorted(found.items())]

    def document_path(self, value: str) -> str:
        """New path of a path under the old documents folder, else `renamed`."""
        for prefix in (f"{LEGACY_WORKSPACE}/{DOCUMENTS}/", f"{WORKSPACE}/{DOCUMENTS}/"):
            if value.startswith(prefix):
                first, _, rest = value[len(prefix):].partition("/")
                deliverable = project_paths.deliverable_of(first, self.titles)
                parts = [DOCUMENTS, *([deliverable] if deliverable else []), first]
                return "/".join(parts) + (f"/{rest}" if rest else "")
        return renamed(value)

    def all_moves(self) -> list[tuple[Path, Path]]:
        return self.workspace_merge.moves + self.documents + self.sources_merge.moves

    def empties_an_old_folder(self) -> bool:
        """True when an old folder keeps no file once the planned moves are done."""
        movers = [source for source, _ in self.all_moves()]
        for folder in (self.root / LEGACY_WORKSPACE, self.root / LEGACY_SOURCES, self.root / WORKSPACE / DOCUMENTS):
            if real_dir(folder) and all(
                any(path == source or source in path.parents for source in movers)
                for path in folder.rglob("*") if not real_dir(path)
            ):
                return True
        return False

    def has_changes(self, include_lock: bool) -> bool:
        return bool(
            self.workspace_rename or self.workspace_merge.moves or self.sources_rename
            or self.sources_merge.moves or self.documents or self.writes or self.state is not None
            or self.block_writes or self.gitignore_text is not None or self.empties_an_old_folder()
            or (include_lock and self.lock_text is not None)
        )

    def add_mentions(self, name: str, text: str, skip: tuple[int, int] | None = None) -> None:
        offset = 0
        for number, line in enumerate(text.split("\n"), start=1):
            start, end = offset, offset + len(line)
            offset = end + 1
            if skip is not None and start < skip[1] and end > skip[0]:
                continue
            if OLD_NAME.search(line):
                self.mentions.append({"file": name, "line": number})

    def mention_file(self, name: str, path: Path) -> None:
        try:
            project_memory.guarded(self.root, path)
            if not path.is_file():
                return
            text = read_raw(self.root, path)
        except (ValueError, OSError):
            # Outside the project, in the native memory or not UTF-8: nothing to report.
            return
        self.add_mentions(name, text)

    # ----------------------------------------------------------------------
    # Result

    def pairs(self, items: list[tuple[Path, Path]], first: str, second: str) -> list[dict]:
        return [{first: relative(self.root, a), second: relative(self.root, b)} for a, b in items]

    def result(self, nothing_to_do: bool, documents: list[str], sources_layout: str | None) -> dict[str, Any]:
        renames = []
        if self.workspace_rename:
            renames.append({"from": LEGACY_WORKSPACE, "to": WORKSPACE})
        if self.sources_rename:
            renames.append({"from": LEGACY_SOURCES, "to": SOURCES})
        rewrites = [relative(self.root, shown) for _, shown, _ in self.writes]
        if self.state is not None and self.state_target is not None:
            rewrites.append(relative(self.root, self.state_target))
        return {
            "layout_before": self.layout_before,
            "nothing_to_do": nothing_to_do,
            "blocked": [],
            "renames": renames,
            "moves": (
                self.pairs(self.workspace_merge.moves, "from", "to") + self.document_moves
                + self.pairs(self.sources_merge.moves, "from", "to")
            ),
            "identical": (
                self.pairs(self.workspace_merge.identical, "path", "same_as") + self.document_identical
                + self.pairs(self.sources_merge.identical, "path", "same_as")
            ),
            "conflicts": (
                self.pairs(self.workspace_merge.conflicts, "path", "target") + self.document_conflicts
                + self.pairs(self.sources_merge.conflicts, "path", "target")
            ),
            "unclassified": self.unclassified,
            "rewrites": sorted(rewrites),
            "gitignore": self.gitignore,
            "blocks": self.blocks,
            "mentions": sorted(self.mentions, key=lambda item: (item["file"], item["line"])),
            "lock": {"before": self.lock_before, "after": self.lock_after},
            "documents_to_generate": documents,
            "sources_layout": sources_layout,
        }

    def predicted_documents(self) -> list[str]:
        planned = {relative(self.root, target).casefold() for _, target in self.documents}
        missing = []
        for deliverable in DELIVERABLES:
            if self.effective(f"{deliverable}.md") is None:
                continue
            target = f"{DOCUMENTS}/{deliverable}/{deliverable}.md"
            if (self.root / target).is_file() or target.casefold() in planned:
                continue
            missing.append(deliverable)
        return missing

    def predicted_sources_layout(self) -> str:
        """`source_intake.layout_status` layout once the source folders are joined."""
        folders = [self.root / SOURCES] if real_dir(self.root / SOURCES) else []
        if self.sources_rename or self.sources_merge.moves:
            folders.append(self.root / LEGACY_SOURCES)
        names: set[str] = set()
        has_files = False
        for folder in folders:
            names.update(entry.name.casefold() for entry in source_intake.real_directories(folder))
            has_files = has_files or any(
                real_file(path) and not source_sync.is_ignored(path.relative_to(folder))
                for path in folder.rglob("*")
            )
        present = [name in names for name in SOURCE_FOLDERS]
        if all(present):
            return "ok"
        if has_files and not any(present):
            return "legacy"
        return "missing"


def empty_result(layout_before: str, nothing_to_do: bool) -> dict[str, Any]:
    return {
        "layout_before": layout_before,
        "nothing_to_do": nothing_to_do,
        "blocked": [],
        "renames": [],
        "moves": [],
        "identical": [],
        "conflicts": [],
        "unclassified": [],
        "rewrites": [],
        "gitignore": [],
        "blocks": [],
        "mentions": [],
        "lock": {"before": None, "after": None},
        "documents_to_generate": [],
        "sources_layout": None,
    }


def current_minimum(root: Path) -> str | None:
    """The lock minimum as it is now, for a blocked result; None when unreadable."""
    path = root / project_paths.layout(root).workspace / LOCK
    try:
        text = project_memory.read_text(root, path)
        value = json.loads(text).get("minimum_plugin_version") if text is not None else None
    except (ValueError, OSError, AttributeError):
        return None
    return None if value is None else str(value)


# --------------------------------------------------------------------------
# Planning steps (read only)


def plan_folders(plan: Plan) -> None:
    """Step 1: the two folder pairs, and the conditions that block a 1.0.0 project."""
    root = plan.root
    new_sources, old_sources = root / SOURCES, root / LEGACY_SOURCES
    documents = root / DOCUMENTS
    if plan.legacy:
        # A file where a folder is expected is never used; an existing non-empty
        # folder is used only after the user agreed (`use_existing`).
        if os.path.lexists(root / WORKSPACE):
            plan.block("target-exists", WORKSPACE)
        else:
            plan.workspace_rename = True
        if os.path.lexists(new_sources) and not real_dir(new_sources):
            plan.block("target-exists", SOURCES)
        elif has_user_content(new_sources) and not plan.use_existing:
            plan.block("sources-not-empty", SOURCES)
        if os.path.lexists(documents) and not real_dir(documents):
            plan.block("target-exists", DOCUMENTS)
        elif has_user_content(documents) and not plan.use_existing:
            plan.block("documents-not-empty", DOCUMENTS)
    elif real_dir(root / LEGACY_WORKSPACE):
        # The old documents folder is filed by the document step, not merged.
        plan_merge(root / LEGACY_WORKSPACE, root / WORKSPACE, plan.workspace_merge, frozenset({DOCUMENTS}))
    if plan.blocked or not real_dir(old_sources):
        return
    if not os.path.lexists(new_sources) or (real_dir(new_sources) and not any(new_sources.iterdir())):
        # Absent, or an empty folder that the renamed folder replaces.
        plan.sources_rename = True
    elif real_dir(new_sources):
        plan_merge(old_sources, new_sources, plan.sources_merge)
    else:
        plan.block("target-exists", SOURCES)


def plan_documents(plan: Plan) -> None:
    """Step 2: file the old generated documents into `documents/<deliverable>/`."""
    root = plan.root
    plan.titles = document_titles(root)
    if plan.legacy:
        # The workspace is renamed first: the documents move from there.
        folders = [(root / LEGACY_WORKSPACE / DOCUMENTS, root / WORKSPACE / DOCUMENTS)]
    else:
        folders = [(root / name / DOCUMENTS,) * 2 for name in (WORKSPACE, LEGACY_WORKSPACE)]
    claimed: dict[str, Path] = {}
    for folder, moved_folder in folders:
        if not real_dir(folder):
            continue
        for entry in sorted(folder.iterdir(), key=lambda item: item.name):
            if source_sync.is_ignored(Path(entry.name)):
                continue
            name = nfc(entry.name)
            deliverable = project_paths.deliverable_of(name, plan.titles)
            parts = [DOCUMENTS, *([deliverable] if deliverable else [])]
            for depth in range(1, len(parts) + 1):
                parent = root.joinpath(*parts[:depth])
                if os.path.lexists(parent) and not real_dir(parent):
                    plan.block("target-exists", "/".join(parts[:depth]))
            target = root.joinpath(*parts, entry.name)
            target_name = "/".join([*parts, name])
            source_name = relative(root, entry)
            key = target_name.casefold()
            if os.path.lexists(target) or key in claimed:
                if plan.legacy:
                    plan.block("document-exists", target_name)
                    continue
                twin = target if os.path.lexists(target) else claimed[key]
                if real_file(entry) and real_file(twin) and same_content(entry, twin):
                    plan.document_identical.append({"path": source_name, "same_as": target_name})
                else:
                    plan.document_conflicts.append({"path": source_name, "target": target_name})
                continue
            claimed[key] = entry
            plan.documents.append((moved_folder / entry.name, target))
            plan.document_moves.append({"from": source_name, "to": target_name})
            if deliverable is None:
                plan.unclassified.append(target_name)
            for workspace in (LEGACY_WORKSPACE, WORKSPACE):
                for variant in {name, entry.name}:
                    plan.text_targets[f"{workspace}/{DOCUMENTS}/{variant}"] = target_name


def plan_lock(plan: Plan) -> None:
    """Step 7: create the lock, or raise its minimum to 2.0.0; never lower it."""
    root = plan.root
    located = plan.effective(LOCK)
    lock = None
    plan.lock_target = root / WORKSPACE / LOCK
    if located is not None:
        paths = replace(project_memory.memory_paths(root), lock=relative(root, located[0]))
        lock = project_memory.read_lock(root, paths)
        plan.lock_target = plan.real_target(located[0])
    if lock is None:
        plan.lock_after = MIGRATED_MINIMUM
        plan.lock_text = project_memory.render_lock(
            {"memory_format": MEMORY_FORMAT, "minimum_plugin_version": MIGRATED_MINIMUM}
        )
        return
    name = relative(root, located[0])
    try:
        memory_format = int(lock.get("memory_format", MEMORY_FORMAT))
    except (TypeError, ValueError) as error:
        raise WorkspaceError(
            f"{name} holds an invalid memory_format: correct it, then run migrate-layout again"
        ) from error
    if memory_format > MEMORY_FORMAT:
        raise WorkspaceError(
            "the project memory uses a newer format than this plugin supports: update the plugin first"
        )
    minimum = lock.get("minimum_plugin_version")
    plan.lock_before = None if minimum is None else str(minimum)
    try:
        lower = minimum is None or parse_version(str(minimum)) < parse_version(MIGRATED_MINIMUM)
    except ValueError as error:
        raise WorkspaceError(
            f"{name} holds an invalid minimum_plugin_version ({minimum}): correct it, then run migrate-layout again"
        ) from error
    if lower:
        plan.lock_after = MIGRATED_MINIMUM
        plan.lock_text = project_memory.render_lock({**lock, "minimum_plugin_version": MIGRATED_MINIMUM})
    else:
        plan.lock_after = plan.lock_before


def plan_index(plan: Plan) -> None:
    """Step 3: paths of `index.json`, then `index.md` rendered again."""
    root = plan.root
    located = plan.effective(f"sources/{source_sync.INDEX_JSON}")
    if located is None:
        return
    current, target = located
    project_memory.guarded(root, current)
    workspace = current.relative_to(root).parts[0]
    try:
        index = source_sync.load_index(root, Layout(workspace == LEGACY_WORKSPACE, workspace, SOURCES))
        changed = False
        for entry in index["sources"]:
            path = renamed(entry["path"])
            previous = [renamed(value) for value in entry.get("previous_paths") or []]
            markdown = entry.get("markdown") or {}
            copy_path = markdown.get("path")
            if isinstance(copy_path, str) and renamed(copy_path) != copy_path:
                markdown["path"] = renamed(copy_path)
                changed = True
            if path != entry["path"] or previous != list(entry.get("previous_paths") or []):
                entry["path"], entry["previous_paths"] = path, previous
                changed = True
        text = source_sync.serialize_index(index) if changed else None
        old_rendered = plan.effective(f"sources/{source_sync.INDEX_MD}")
        previous_text = read_raw(root, old_rendered[0]) if old_rendered else None
        rendered = None
        if changed or (previous_text is not None and carries_old_name(previous_text)):
            rendered = source_sync.render_index(index, CURRENT)
    except (KeyError, TypeError, AttributeError) as error:
        raise WorkspaceError(
            f"{relative(root, current)} is malformed ({error!r}): restore it, then run migrate-layout again"
        ) from error
    if text is not None:
        plan.write(target, text, current)
    if rendered is not None and rendered != previous_text:
        if old_rendered is None:
            plan.write(target.parent / source_sync.INDEX_MD, rendered)
        else:
            plan.write(old_rendered[1], rendered, old_rendered[0])


def plan_copies(plan: Plan) -> None:
    """Step 3: the `source_path` of every Markdown copy header."""
    for current, target in plan.effective_files(COPIES, recursive=True):
        if current.suffix != ".md":
            continue
        project_memory.guarded(plan.root, current)
        try:
            parsed = source_sync.parse_copy(current.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            continue
        if parsed is None:
            continue
        header, body = parsed
        source_path = header.get("source_path")
        if isinstance(source_path, str) and renamed(source_path) != source_path:
            header["source_path"] = renamed(source_path)
            plan.write(target, source_sync.compose_copy(header, body), current)


def plan_state(plan: Plan) -> None:
    """Step 3: the paths of the workflow state, read as plain JSON."""
    root = plan.root
    located = plan.effective(workflow.STATE_NAME)
    if located is None:
        return
    current, target = located
    project_memory.guarded(root, current)
    try:
        state = json.loads(current.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise WorkspaceError(
            f"{relative(root, current)} is unreadable ({error}): restore it, then run migrate-layout again"
        ) from error
    if not isinstance(state, dict) or not isinstance(state.get("history", []), list):
        raise WorkspaceError(
            f"{relative(root, current)} must hold a JSON object whose history is a list: restore it, "
            "then run migrate-layout again"
        )
    new = copy.deepcopy(state)
    recorded = state.get("project_root")
    bases = [root] + ([Path(recorded)] if isinstance(recorded, str) and recorded else [])

    def migrate(value: Any, mapper: Callable[[str], str]) -> Any:
        if not isinstance(value, str) or not value:
            return value
        candidate = value
        if Path(value).is_absolute():
            for base in bases:
                portable = workflow.portable_path(base, value)
                if portable != value:
                    candidate = portable
                    break
        mapped = mapper(candidate)
        return mapped if mapped != candidate else value

    delivery = new.get("delivery")
    if isinstance(delivery, dict):
        if "markdown_path" in delivery:
            delivery["markdown_path"] = migrate(delivery["markdown_path"], renamed)
        if delivery.get("template_mode") == "local" and "template_reference" in delivery:
            delivery["template_reference"] = migrate(delivery["template_reference"], plan.document_path)
    document = new.get("document")
    if isinstance(document, dict) and "file" in document:
        document["file"] = migrate(document["file"], plan.document_path)
    sources = new.get("source_workspace")
    if isinstance(sources, dict) and "path" in sources:
        sources["path"] = migrate(sources["path"], renamed)
    framing = new.get("framing")
    if isinstance(framing, dict) and isinstance(framing.get("canvas_path"), str):
        # Versions before 2.0.0 stored an absolute path, with the user name, in this versioned file.
        value = framing["canvas_path"]
        if value != CANVAS_PATH and (Path(value).is_absolute() or renamed(value) != value):
            framing["canvas_path"] = CANVAS_PATH
    if new != state:
        plan.state, plan.state_target = new, target
        plan.state_write = plan.real_target(current)


def plan_texts(plan: Plan) -> None:
    """Step 3: the three working files and `memory/memoire.md`."""
    for name in [f"{deliverable}.md" for deliverable in DELIVERABLES] + ["memory/memoire.md"]:
        located = plan.effective(name)
        if located is None:
            continue
        current, target = located
        text = read_raw(plan.root, current)
        new = rewrite_text(text, plan.text_targets)
        if new != text:
            plan.write(target, new, current)


def replace_block(text: str, agent: str) -> tuple[str, str, tuple[int, int] | None]:
    """Return (status, new text, block span in the new text)."""
    try:
        located = project_memory.find_block(text)
    except project_memory.ProjectMemoryError:
        return "modified", text, None
    if located is None:
        return "absent", text, None
    start, end = located
    if text[end - 1:end] != "\n" and text[end:end + 2] == "\r\n":
        end += 2
    segment = text[start:end]
    normalized = segment.replace("\r\n", "\n")

    def same(expected: str) -> bool:
        return normalized == expected or normalized + "\n" == expected

    languages = list(project_memory.LABELS)
    if any(same(project_memory.block_text(language, agent)) for language in languages):
        return "current", text, (start, end)
    for language in languages:
        if any(same(known) for known in project_memory.recognised_block_texts(language, agent)):
            new_segment = project_memory.block_text(language, agent)
            if not normalized.endswith("\n"):
                new_segment = new_segment[:-1]
            if "\r\n" in segment:
                new_segment = new_segment.replace("\n", "\r\n")
            return "updated", text[:start] + new_segment + text[end:], (start, start + len(new_segment))
    return "modified", text, (start, end)


def plan_blocks(plan: Plan) -> None:
    """Step 4: the memory loading block of CLAUDE.md and AGENTS.md, and their other mentions."""
    root = plan.root
    for agent, name in project_memory.INSTRUCTION_FILES.items():
        path = project_memory.guarded(root, root / name)
        if not path.is_file():
            plan.blocks.append({"file": name, "status": "missing_file"})
            continue
        text = read_raw(root, path)
        status, new, span = replace_block(text, agent)
        plan.blocks.append({"file": name, "status": status})
        if new != text:
            # Through its real path: a symbolic link stays a link.
            plan.block_writes.append((Path(os.path.realpath(path)), new))
        plan.add_mentions(name, new, span)


def plan_gitignore(plan: Plan) -> None:
    """Step 5: the `/_sources/` rule family becomes the same form with `sources`."""
    root = plan.root
    path = project_memory.guarded(root, root / ".gitignore")
    if not path.is_file():
        return
    lines = read_raw(root, path).split("\n")
    changed = False
    for position, line in enumerate(lines):
        content = line[:-1] if line.endswith("\r") else line
        rule = content.strip()
        if rule in GITIGNORE_FAMILY:
            lines[position] = line.replace(rule, GITIGNORE_FAMILY[rule], 1)
            plan.gitignore.append({"from": rule, "to": GITIGNORE_FAMILY[rule]})
            changed = True
        elif OLD_NAME.search(content):
            plan.mentions.append({"file": ".gitignore", "line": position + 1})
    if changed:
        plan.gitignore_text = "\n".join(lines)


def plan_mentions(plan: Plan) -> None:
    """Step 6: files never rewritten whose lines still name an old folder."""
    root = plan.root
    plan.mention_file("README.md", root / "README.md")
    located = plan.effective("memory/decisions.md")
    if located is not None:
        plan.mention_file(relative(root, located[1]), located[0])
    for current, target in plan.effective_files("memory/journal", recursive=False):
        if current.suffix == ".md":
            plan.mention_file(relative(root, target), current)


# --------------------------------------------------------------------------
# Writes


def move(source: Path, target: Path) -> None:
    """Rename without ever replacing an existing entry."""
    if os.path.lexists(target):
        raise FileExistsError(f"{target} appeared during the migration")
    target.parent.mkdir(parents=True, exist_ok=True)
    os.rename(source, target)


def prune(folder: Path) -> None:
    """Remove the folders left empty below `folder`, then `folder`; never a file."""
    if not real_dir(folder):
        return
    directories = [path for path in folder.rglob("*") if real_dir(path)]
    for directory in sorted(directories, key=lambda path: len(path.parts), reverse=True):
        with contextlib.suppress(OSError):
            directory.rmdir()
    with contextlib.suppress(OSError):
        folder.rmdir()


def apply(plan: Plan) -> list[str]:
    """Perform the plan; the source folder is renamed last, so an interrupted
    run leaves `_sources/` behind and the project stays marked as mixed."""
    root = plan.root
    writer = ManagedWriter(root)
    done: list[str] = []
    try:
        if plan.workspace_rename:
            os.rename(root / LEGACY_WORKSPACE, root / WORKSPACE)
            done.append(f"renamed {LEGACY_WORKSPACE}/ to {WORKSPACE}/")
        for source, target in plan.workspace_merge.moves:
            move(source, target)
            done.append(f"moved {relative(root, source)} to {relative(root, target)}")
        if plan.lock_text is not None and plan.lock_target is not None:
            writer.write_text(project_memory.guarded(root, plan.lock_target), plan.lock_text)
            done.append(f"set minimum_plugin_version {plan.lock_after} in {WORKSPACE}/{LOCK}")
        for destination, shown, text in plan.writes:
            writer.write_text(project_memory.guarded(root, destination), text)
            done.append(f"rewrote {relative(root, shown)}")
        if plan.state is not None and plan.state_write is not None:
            plan.state.setdefault("history", [])
            workflow.append_event(plan.state, "layout_migrated")
            destination = project_memory.guarded(root, plan.state_write)
            if destination == workflow.state_path(root):
                workflow.save_state(root, plan.state)
            else:
                # A link: its real file is written in place, in the format of save_state.
                plan.state["updated_at"] = workflow.now()
                writer.write_text(
                    destination, json.dumps(plan.state, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
                )
            done.append(f"rewrote {WORKSPACE}/{workflow.STATE_NAME}")
        for target, text in plan.block_writes:
            writer.write_text(project_memory.guarded(root, target), text)
            done.append(f"updated the memory block of {relative(root, target)}")
        if plan.gitignore_text is not None:
            gitignore = Path(os.path.realpath(project_memory.guarded(root, root / ".gitignore")))
            writer.write_text(project_memory.guarded(root, gitignore), plan.gitignore_text)
            done.append("updated .gitignore")
        for source, target in plan.documents:
            writer.check(source)
            writer.check(target)
            move(source, target)
            done.append(f"moved {relative(root, source)} to {relative(root, target)}")
        for folder in (root / WORKSPACE / DOCUMENTS, root / LEGACY_WORKSPACE):
            prune(folder)
        # The user's source folder: renamed or merged with os.rename only.
        if plan.sources_rename:
            if real_dir(root / SOURCES):
                (root / SOURCES).rmdir()  # empty: fails, and stops the run, otherwise
            os.rename(root / LEGACY_SOURCES, root / SOURCES)
            done.append(f"renamed {LEGACY_SOURCES}/ to {SOURCES}/")
        for source, target in plan.sources_merge.moves:
            move(source, target)
            done.append(f"moved {relative(root, source)} to {relative(root, target)}")
        prune(root / LEGACY_SOURCES)
    except (OSError, ValueError) as error:
        raise MigrationError(
            f"the migration stopped: {error}; nothing was deleted, run migrate-layout --confirmed "
            "again to finish it",
            done,
        ) from error
    return done


def documents_to_generate(root: Path) -> list[str]:
    return [
        deliverable for deliverable in DELIVERABLES
        if (root / WORKSPACE / f"{deliverable}.md").is_file()
        and not (root / DOCUMENTS / deliverable / f"{deliverable}.md").is_file()
    ]


def migrate_layout(root: Path, confirmed: bool, use_existing: bool = False) -> dict[str, Any]:
    """Plan the migration (`confirmed=False`) or perform it.

    `use_existing` is the user's agreement to use, in a 1.0.0 project, an
    existing non-empty `sources/` (the old sources are merged into it, its own
    files untouched) or `documents/` (the documents are filed into it).
    """
    root = root.resolve()
    before = project_paths.detect(root)
    if before == "none":
        return empty_result(before, nothing_to_do=True)
    check_links(root)
    guard_workspace(root)
    plan = Plan(root, before, use_existing)
    plan_folders(plan)
    if not plan.blocked:
        plan_documents(plan)
    if plan.blocked:
        result = empty_result(before, nothing_to_do=False)
        minimum = current_minimum(root)
        result.update(blocked=plan.blocked, lock={"before": minimum, "after": minimum})
        return result
    plan_lock(plan)
    plan_index(plan)
    plan_copies(plan)
    plan_state(plan)
    plan_texts(plan)
    plan_blocks(plan)
    plan_gitignore(plan)
    plan_mentions(plan)
    # A migrated project only raises its lock when something else is left to finish.
    pending = plan.has_changes(include_lock=before != "current")
    if not pending:
        plan.lock_text, plan.lock_after = None, plan.lock_before
        return plan.result(True, documents_to_generate(root), source_intake.layout_status(root)["layout"])
    if not confirmed:
        return plan.result(False, plan.predicted_documents(), plan.predicted_sources_layout())
    apply(plan)
    return plan.result(False, documents_to_generate(root), source_intake.layout_status(root)["layout"])


# --------------------------------------------------------------------------
# Command line


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Migrate a project-design 1.0.0 layout (_project-design/, _sources/) to 2.0.0."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser(
        "migrate-layout", help="rename the 1.0.0 folders, file the documents and update the paths"
    )
    command.add_argument("--check", action="store_true", help="describe the migration and write nothing")
    command.add_argument(
        "--confirmed", action="store_true", help="perform the migration the user agreed to after --check"
    )
    command.add_argument(
        "--use-existing", action="store_true",
        help="the user agreed to use an existing non-empty sources/ or documents/ as it is",
    )
    command.add_argument(
        "--project-root",
        help="defaults to the nearest folder holding .project-design/ (or _project-design/), else the Git root",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if not args.check and not args.confirmed:
            raise WorkspaceError(
                "explicit user confirmation is required: run --check, show the result to the user, "
                "then rerun with --confirmed"
            )
        root = resolve_project_root(args.project_root)
        result = migrate_layout(root, confirmed=not args.check, use_existing=args.use_existing)
    except MigrationError as error:
        emit("error", error=str(error), done=error.done)
        return 2
    except (ValueError, OSError) as error:
        emit("error", error=str(error))
        return 2
    emit("ok", **result)
    return 0


if __name__ == "__main__":
    # Run through the importable module so the exception classes raised by
    # the sibling modules are the ones caught by main().
    import layout_migration

    raise SystemExit(layout_migration.main())
