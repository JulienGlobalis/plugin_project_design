#!/usr/bin/env python3
"""Shared project memory of project-design, versioned with the project.

The memory lives in `<workspace>/memory/` (`.project-design/`, or `_project-design/`
in a project created with 1.0.0 and not migrated yet):

    memoire.md     context, vocabulary, common instructions, project state
    decisions.md   decision register (DEC-nnn), never erased
    journal/       one file per day and per author: AAAA-MM-JJ-<author>.md

It complements the native memory of Claude Code and Codex and never touches
it: no command reads, writes, or lists `~/.claude/` or `~/.codex/`. Every
writing command accepts `--check`, which returns the diff without writing,
and otherwise requires `--confirmed`, given only after the user validated
that diff. Recorded paths are relative to the project root, in POSIX form;
the author is a slug of `git config user.name`, never an e-mail address.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date, datetime
import difflib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any
import unicodedata

# Isolated mode (python3 -I) drops the script directory from sys.path: add it
# back so the sibling modules of this directory stay importable.
SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import project_paths  # noqa: E402
from init_workspace import WorkspaceError, resolve_project_root  # noqa: E402
from memory_guard import NativeMemoryError, check_not_native  # noqa: E402
from plugin_version import MEMORY_FORMAT, PLUGIN_VERSION, parse_version  # noqa: E402



@dataclass(frozen=True)
class MemoryPaths:
    """Project-relative POSIX paths of the memory files, for one layout."""

    workspace: str
    memory: str
    memory_file: str
    decisions_file: str
    journal: str
    lock: str
    state: str


def memory_paths(root: Path) -> MemoryPaths:
    workspace = project_paths.layout(root).workspace
    memory = f"{workspace}/memory"
    return MemoryPaths(
        workspace=workspace,
        memory=memory,
        memory_file=f"{memory}/memoire.md",
        decisions_file=f"{memory}/decisions.md",
        journal=f"{memory}/journal",
        lock=f"{workspace}/plugin.lock",
        state=f"{workspace}/project-design-state.json",
    )


INSTRUCTION_FILES = {"claude": "CLAUDE.md", "codex": "AGENTS.md"}

MEMORY_LINE_LIMIT = 200
MEMORY_BYTE_LIMIT = 16 * 1024
BLOCK_START = "<!-- project-design:memory:start -->"
BLOCK_END = "<!-- project-design:memory:end -->"
DECISION_ID = re.compile(r"^DEC-(\d{3,})$")
NEW_TOKEN = re.compile(r"\bNEW-(\d+)\b")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_PATTERN = re.compile(r"^\d{2}:\d{2}$")
JOURNAL_NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z0-9-]+)\.md$")
JOURNAL_KEYS = {"date", "time", "author", "request", "result", "files", "decisions"}

LABELS: dict[str, dict[str, Any]] = {
    "fr": {
        "memory_title": "# Mémoire du projet",
        "memory_intro": [
            "<!-- Mémoire de projet partagée par Git, gérée par le plugin project-design. -->",
            "<!-- Une phrase par ligne. Elle renvoie aux livrables au lieu de les recopier. -->",
        ],
        "sections": [
            "Projet",
            "Acteurs",
            "Vocabulaire",
            "Sources",
            "État et décisions structurantes",
            "Consignes de travail communes",
            "Règles de rédaction des livrables",
        ],
        "todo": "À compléter.",
        "canvas_link": "Project Canvas : [project-canvas.md](../project-canvas.md).",
        "sources_link": "Index des sources : [index.md](../sources/index.md).",
        "decisions_link": "Registre des décisions : [decisions.md](decisions.md).",
        "decisions_title": "# Registre des décisions",
        "decisions_intro": [
            "<!-- Géré par le plugin project-design. Une ligne par décision, jamais effacée. -->",
            "<!-- Une décision qui change est marquée « remplacée » et reliée à la nouvelle. -->",
        ],
        "columns": ["ID", "Date", "Décision", "Portée", "Décideur", "Source", "Statut", "Remplacée par"],
        "statuses": {"active": "active", "superseded": "remplacée", "abandoned": "abandonnée"},
        "journal_title": "# Journal du {date} — {author}",
        "fields": {
            "request": "Demande",
            "result": "Résultat",
            "files": "Fichiers",
            "decisions": "Décisions",
        },
        "colon": " : ",
        "block_title": "## Mémoire de projet (project-design)",
        "claude_load": ["@{workspace}/memory/memoire.md"],
        "codex_load": [
            "Au début de chaque session, lis `{workspace}/memory/memoire.md` avant toute tâche sur ce projet.",
        ],
        "rules": [
            "- Cette mémoire de projet est partagée par Git entre les chefs de projet : contexte, vocabulaire, consignes communes, décisions (`{workspace}/memory/decisions.md`) et journal (`{workspace}/memory/journal/`).",
            "- Les faits du projet partagés avec l'équipe vivent dans cette mémoire du dépôt ; ta mémoire locale de Claude Code ou de Codex continue de fonctionner comme d'habitude.",
            "- En cas de contradiction sur un fait du projet, la mémoire de projet fait foi : signale l'écart au lieu de trancher.",
            "- La mémoire de projet se tient à jour aux étapes validées : le journal est noté seul, les décisions et faits à retenir sont enregistrés avec l'accord de l'étape ; un fait appris en conversation attend la prochaine étape validée.",
        ],
    },
    "en": {
        "memory_title": "# Project memory",
        "memory_intro": [
            "<!-- Project memory shared through Git, managed by the project-design plugin. -->",
            "<!-- One sentence per line. It points to the deliverables instead of copying them. -->",
        ],
        "sections": [
            "Project",
            "Actors",
            "Vocabulary",
            "Sources",
            "State and structuring decisions",
            "Common working instructions",
            "Deliverable writing rules",
        ],
        "todo": "To be completed.",
        "canvas_link": "Project Canvas: [project-canvas.md](../project-canvas.md).",
        "sources_link": "Source index: [index.md](../sources/index.md).",
        "decisions_link": "Decision register: [decisions.md](decisions.md).",
        "decisions_title": "# Decision register",
        "decisions_intro": [
            "<!-- Managed by the project-design plugin. One row per decision, never erased. -->",
            "<!-- A decision that changes is marked superseded and linked to the new one. -->",
        ],
        "columns": ["ID", "Date", "Decision", "Scope", "Decider", "Source", "Status", "Superseded by"],
        "statuses": {"active": "active", "superseded": "superseded", "abandoned": "abandoned"},
        "journal_title": "# Journal of {date} — {author}",
        "fields": {
            "request": "Request",
            "result": "Result",
            "files": "Files",
            "decisions": "Decisions",
        },
        "colon": ": ",
        "block_title": "## Project memory (project-design)",
        "claude_load": ["@{workspace}/memory/memoire.md"],
        "codex_load": [
            "At the start of every session, read `{workspace}/memory/memoire.md` before any task on this project.",
        ],
        "rules": [
            "- This project memory is shared through Git between project managers: context, vocabulary, common instructions, decisions (`{workspace}/memory/decisions.md`), and journal (`{workspace}/memory/journal/`).",
            "- Project facts shared with the team live in this repository memory; your local Claude Code or Codex memory keeps working as usual.",
            "- When a project fact contradicts the native memory, the project memory prevails: report the gap instead of settling it.",
            "- The project memory keeps itself up to date at validated steps: the journal is written on its own, decisions and facts to remember are saved with the step's agreement; a fact learned in conversation waits for the next validated step.",
        ],
    },
}

# Rules lines of the block written by every release from 0.8.0 to 2.1.0, kept so that
# such a block is recognised as the plugin's own (outdated) and not as hand-edited.
PREVIOUS_RULES: dict[str, list[str]] = {
    "fr": [
        "- Cette mémoire de projet est partagée par Git entre les chefs de projet : contexte, vocabulaire, consignes communes, décisions (`{workspace}/memory/decisions.md`) et journal (`{workspace}/memory/journal/`).",
        "- Elle s'ajoute à ta mémoire native, qui garde les préférences personnelles et les informations propres au poste.",
        "- Une information de projet partagée va dans la mémoire de projet ; la mémoire native peut y renvoyer, sans la recopier.",
        "- En cas de contradiction sur un fait du projet, la mémoire de projet fait foi : signale l'écart au lieu de trancher.",
        "- La mémoire de projet ne change qu'après validation de l'utilisateur, avec le skill `project-memory`.",
    ],
    "en": [
        "- This project memory is shared through Git between project managers: context, vocabulary, common instructions, decisions (`{workspace}/memory/decisions.md`), and journal (`{workspace}/memory/journal/`).",
        "- It complements your native memory, which keeps personal preferences and workstation-specific information.",
        "- Shared project information goes into the project memory; the native memory may point to it without copying it.",
        "- When a project fact contradicts the native memory, the project memory prevails: report the gap instead of settling it.",
        "- The project memory changes only after the user validates it, with the `project-memory` skill.",
    ],
}

STATUS_LOOKUP = {
    label: key
    for labels in LABELS.values()
    for key, label in labels["statuses"].items()
}


class ProjectMemoryError(WorkspaceError):
    """Raised when a memory command cannot run safely."""


def emit(status: str, **values: object) -> None:
    print(json.dumps({"status": status, **values}, ensure_ascii=False, sort_keys=True))


# --- Files -----------------------------------------------------------------


def relative(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def guarded(root: Path, path: Path) -> Path:
    """Refuse targets outside the project, in a source folder, or in native memory."""
    from source_sync import ManagedWriter, SourceWriteError

    check_not_native(path)
    real = Path(os.path.realpath(path))
    if real != root and root not in real.parents:
        raise ProjectMemoryError(f"target lies outside the project: {path}")
    try:
        ManagedWriter(root).check(path)
    except SourceWriteError as error:
        raise ProjectMemoryError(str(error)) from error
    return path


def read_text(root: Path, path: Path) -> str | None:
    guarded(root, path)
    return path.read_text(encoding="utf-8") if path.is_file() else None


def read_input(path: Path) -> str:
    check_not_native(path)
    return path.read_text(encoding="utf-8")


class Changes:
    """Pending file contents, shown as a diff before any write."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.files: dict[str, tuple[str | None, str]] = {}

    def get(self, name: str) -> str | None:
        if name in self.files:
            return self.files[name][1]
        return read_text(self.root, self.root / name)

    def set(self, name: str, text: str) -> None:
        before = self.files[name][0] if name in self.files else read_text(
            self.root, self.root / name
        )
        self.files[name] = (before, text)

    def summary(self) -> list[dict[str, str]]:
        result = []
        for name, (before, after) in sorted(self.files.items()):
            action = "created" if before is None else (
                "unchanged" if before == after else "updated"
            )
            result.append({"path": name, "action": action})
        return result

    def diff(self) -> str:
        chunks = []
        for name, (before, after) in sorted(self.files.items()):
            if before == after:
                continue
            chunks.extend(
                difflib.unified_diff(
                    (before or "").splitlines(keepends=True),
                    after.splitlines(keepends=True),
                    fromfile="/dev/null" if before is None else f"a/{name}",
                    tofile=f"b/{name}",
                )
            )
        return "".join(chunks)

    def write(self) -> None:
        from source_sync import ManagedWriter

        writer = ManagedWriter(self.root)
        for name, (before, after) in sorted(self.files.items()):
            if before != after:
                writer.write_text(guarded(self.root, self.root / name), after)

    def finish(self, check: bool, confirmed: bool, **extra: object) -> dict[str, object]:
        if not check and not confirmed:
            raise ProjectMemoryError(
                "explicit user confirmation is required: show the --check diff, "
                "then rerun with --confirmed"
            )
        if not check:
            self.write()
        return {
            "mode": "check" if check else "written",
            "changes": self.summary(),
            "diff": self.diff(),
            **extra,
        }


# --- Lock and versions -----------------------------------------------------


def read_lock(root: Path, paths: MemoryPaths) -> dict[str, Any] | None:
    text = read_text(root, root / paths.lock)
    if text is None:
        return None
    try:
        lock = json.loads(text)
    except json.JSONDecodeError as error:
        raise ProjectMemoryError(f"{paths.lock} is unreadable: {error}") from error
    if not isinstance(lock, dict):
        raise ProjectMemoryError(f"{paths.lock} must hold a JSON object")
    return lock


def render_lock(lock: dict[str, Any]) -> str:
    return json.dumps(lock, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def lock_warnings(root: Path) -> list[str]:
    paths = memory_paths(root)
    try:
        lock = read_lock(root, paths)
    except ProjectMemoryError as error:
        return [str(error)]
    if lock is None:
        return []
    warnings = []
    minimum = str(lock.get("minimum_plugin_version", "0"))
    try:
        if parse_version(minimum) > parse_version(PLUGIN_VERSION):
            warnings.append(
                f"this workstation runs project-design {PLUGIN_VERSION}, but the project "
                f"requires at least {minimum} ({paths.lock}): update the plugin first"
            )
    except ValueError:
        warnings.append(f"{paths.lock} holds an invalid minimum_plugin_version: {minimum}")
    if int(lock.get("memory_format", MEMORY_FORMAT)) > MEMORY_FORMAT:
        warnings.append(
            "the project memory uses a newer format than this plugin supports: "
            "update the plugin before changing the memory"
        )
    return warnings


def require_supported_format(root: Path, paths: MemoryPaths) -> None:
    lock = read_lock(root, paths)
    if lock and int(lock.get("memory_format", MEMORY_FORMAT)) > MEMORY_FORMAT:
        raise ProjectMemoryError(
            "the project memory uses a newer format than this plugin supports: "
            "update the plugin before changing it"
        )


def memory_initialized(root: Path) -> bool:
    paths = memory_paths(root)
    return (root / paths.memory_file).is_file() and (root / paths.decisions_file).is_file()


# --- Language and templates ------------------------------------------------


def detect_language(root: Path, paths: MemoryPaths) -> str:
    text = read_text(root, root / paths.decisions_file) or read_text(root, root / paths.memory_file) or ""
    for language, labels in LABELS.items():
        if labels["decisions_title"] in text or labels["memory_title"] in text:
            return language
    return "fr"


def memory_template(root: Path, language: str, paths: MemoryPaths) -> str:
    labels = LABELS[language]
    lines = [labels["memory_title"], "", *labels["memory_intro"]]
    for index, section in enumerate(labels["sections"]):
        lines += ["", f"## {section}", ""]
        body = []
        if index == 0 and (root / paths.workspace / "project-canvas.md").is_file():
            body.append(labels["canvas_link"])
        if index == 3 and (root / paths.workspace / "sources" / "index.md").is_file():
            body.append(labels["sources_link"])
        if index == 4:
            body.append(labels["decisions_link"])
        lines += body or [labels["todo"]]
    return "\n".join(lines) + "\n"


def decisions_template(language: str) -> str:
    labels = LABELS[language]
    columns = labels["columns"]
    return "\n".join([
        labels["decisions_title"],
        "",
        *labels["decisions_intro"],
        "",
        "| " + " | ".join(columns) + " |",
        "|" + "|".join(" --- " for _ in columns) + "|",
    ]) + "\n"


def render_block(language: str, agent: str, rules: list[str], workspace: str) -> str:
    labels = LABELS[language]
    load = labels["claude_load"] if agent == "claude" else labels["codex_load"]
    lines = [*load, "", *rules]
    body = [line.format(workspace=workspace) for line in lines]
    return "\n".join(
        [BLOCK_START, labels["block_title"], "", *body, BLOCK_END]
    ) + "\n"


def block_text(language: str, agent: str, workspace: str = project_paths.WORKSPACE) -> str:
    return render_block(language, agent, LABELS[language]["rules"], workspace)


def recognised_block_texts(language: str, agent: str) -> list[str]:
    """Every block the plugin wrote in `language`: previous or current rules, both workspaces."""
    return [
        render_block(language, agent, rules, workspace)
        for rules in (PREVIOUS_RULES[language], LABELS[language]["rules"])
        for workspace in (project_paths.WORKSPACE, project_paths.LEGACY_WORKSPACE)
    ]


def previous_block_texts(language: str, agent: str, workspace: str = project_paths.WORKSPACE) -> list[str]:
    """Every block text the plugin recognises as its own, except the current one."""
    current = block_text(language, agent, workspace)
    return [
        text
        for known in LABELS
        for text in recognised_block_texts(known, agent)
        if text != current
    ]


def find_block(text: str) -> tuple[int, int] | None:
    start = text.find(BLOCK_START)
    end = text.find(BLOCK_END)
    if start < 0 and end < 0:
        return None
    if start < 0 or end < start or text.count(BLOCK_START) != 1 or text.count(BLOCK_END) != 1:
        raise ProjectMemoryError("the project-design memory block markers are malformed")
    end += len(BLOCK_END)
    if text[end:end + 1] == "\n":
        end += 1
    return start, end


def classify_block(found: str, agent: str, workspace: str) -> tuple[str, str | None]:
    """(`current` or `outdated` or `modified`, language of the block when recognised)."""
    for language in LABELS:
        if found == block_text(language, agent, workspace):
            return "current", language
    for language in LABELS:
        if found in recognised_block_texts(language, agent):
            return "outdated", language
    return "modified", None


def block_status(root: Path, agent: str, language: str, paths: MemoryPaths) -> str:
    text = read_text(root, root / INSTRUCTION_FILES[agent])
    if text is None:
        return "missing_file"
    try:
        located = find_block(text)
    except ProjectMemoryError:
        return "malformed"
    if located is None:
        return "absent"
    return classify_block(text[located[0]:located[1]], agent, paths.workspace)[0]


# --- Decisions -------------------------------------------------------------


def split_row(line: str) -> list[str]:
    inner = line.strip()[1:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", inner)]


def cell(value: object) -> str:
    text = " ".join(str(value).split())
    return text.replace("|", "\\|")


class DecisionTable:
    """decisions.md, parsed so that unchanged rows keep their exact text."""

    def __init__(self, text: str, language: str) -> None:
        self.language = language
        self.labels = LABELS[language]
        lines = text.splitlines()
        header = next(
            (index for index, line in enumerate(lines)
             if line.startswith("|") and split_row(line)[:1] == ["ID"]),
            None,
        )
        if header is None or header + 1 >= len(lines):
            raise ProjectMemoryError("decisions.md has no decision table")
        end = header + 2
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        self.before = lines[: header + 2]
        self.after = lines[end:]
        self.rows: list[dict[str, Any]] = []
        self.invalid: list[str] = []
        for line in lines[header + 2 : end]:
            cells = split_row(line)
            if len(cells) != 8 or not DECISION_ID.match(cells[0]):
                self.invalid.append(line)
                continue
            self.rows.append({"cells": cells, "line": line})

    @staticmethod
    def number(identifier: str) -> int:
        match = DECISION_ID.match(identifier)
        if not match:
            raise ProjectMemoryError(f"invalid decision identifier: {identifier}")
        return int(match.group(1))

    def ids(self) -> list[str]:
        return [row["cells"][0] for row in self.rows]

    def next_id(self) -> str:
        numbers = [self.number(identifier) for identifier in self.ids()]
        return f"DEC-{max(numbers, default=0) + 1:03d}"

    def find(self, identifier: str) -> dict[str, Any]:
        matches = [row for row in self.rows if row["cells"][0] == identifier]
        if not matches:
            raise ProjectMemoryError(f"unknown decision: {identifier}")
        if len(matches) > 1:
            raise ProjectMemoryError(
                f"{identifier} is duplicated: run renumber-decision first"
            )
        return matches[0]

    def status(self, row: dict[str, Any]) -> str | None:
        return STATUS_LOOKUP.get(row["cells"][6])

    def set_cells(self, row: dict[str, Any], **values: str) -> None:
        index = {"status": 6, "replaced_by": 7, "id": 0}
        for key, value in values.items():
            row["cells"][index[key]] = value
        row["line"] = None

    def add(self, values: dict[str, str]) -> str:
        identifier = self.next_id()
        cells = [identifier] + [
            cell(values[key]) for key in ("date", "decision", "scope", "decider", "source")
        ] + [self.labels["statuses"]["active"], ""]
        self.rows.append({"cells": cells, "line": None})
        return identifier

    def supersede(self, identifier: str, replacement: str) -> None:
        row = self.find(identifier)
        if self.status(row) != "active":
            raise ProjectMemoryError(f"{identifier} is not active and cannot be superseded")
        if replacement == identifier:
            raise ProjectMemoryError("a decision cannot supersede itself")
        self.find(replacement)
        self.set_cells(
            row, status=self.labels["statuses"]["superseded"], replaced_by=replacement
        )

    def abandon(self, identifier: str) -> None:
        row = self.find(identifier)
        if self.status(row) != "active":
            raise ProjectMemoryError(f"{identifier} is not active and cannot be abandoned")
        self.set_cells(row, status=self.labels["statuses"]["abandoned"])

    def duplicates(self) -> list[str]:
        seen: dict[str, int] = {}
        for identifier in self.ids():
            seen[identifier] = seen.get(identifier, 0) + 1
        return sorted(identifier for identifier, count in seen.items() if count > 1)

    def broken_links(self) -> list[str]:
        known = set(self.ids())
        problems = []
        for row in self.rows:
            identifier, replaced_by = row["cells"][0], row["cells"][7]
            status = self.status(row)
            if status is None:
                problems.append(f"{identifier}: unknown status {row['cells'][6]!r}")
            elif status == "superseded" and replaced_by not in known:
                problems.append(f"{identifier}: superseded without a known replacement")
            elif status != "superseded" and replaced_by:
                problems.append(f"{identifier}: replacement set on a non-superseded decision")
        return problems

    def render(self) -> str:
        ordered = sorted(
            enumerate(self.rows), key=lambda item: (self.number(item[1]["cells"][0]), item[0])
        )
        lines = [
            row["line"] if row["line"] is not None
            else "| " + " | ".join(row["cells"]) + " |"
            for _, row in ordered
        ]
        lines += self.invalid
        return "\n".join(self.before + lines + self.after) + "\n"

    def as_records(self) -> list[dict[str, str]]:
        keys = ("id", "date", "decision", "scope", "decider", "source", "status", "superseded_by")
        records = []
        for row in self.rows:
            record = dict(zip(keys, row["cells"]))
            record["status"] = self.status(row) or row["cells"][6]
            records.append(record)
        return records


def load_decisions(
    root: Path, paths: MemoryPaths, changes: Changes | None = None
) -> DecisionTable:
    text = changes.get(paths.decisions_file) if changes else read_text(root, root / paths.decisions_file)
    if text is None:
        raise ProjectMemoryError("the project memory is not initialized: run init-memory")
    return DecisionTable(text, detect_language(root, paths))


# --- Authors and journal ---------------------------------------------------


def slugify(name: str) -> str:
    if "@" in name:
        raise ProjectMemoryError("the author must be a name, never an e-mail address")
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")
    if not slug:
        raise ProjectMemoryError(f"cannot build an author slug from {name!r}")
    return slug


def run_git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str] | None:
    """Read-only Git call; optional locks are disabled so nothing is written."""
    try:
        return subprocess.run(
            ["git", *arguments],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
    except (OSError, subprocess.SubprocessError):
        return None


def current_author(root: Path, explicit: str | None) -> str:
    if explicit:
        return slugify(explicit)
    result = run_git(root, "config", "user.name")
    if result is None or result.returncode != 0 or not result.stdout.strip():
        raise ProjectMemoryError(
            "git config user.name is not available: pass --author <name>"
        )
    return slugify(result.stdout.strip())


def journal_name(entry_date: str, author: str, paths: MemoryPaths) -> str:
    return f"{paths.journal}/{entry_date}-{author}.md"


def render_entry(entry: dict[str, Any], labels: dict[str, Any]) -> str:
    fields = labels["fields"]
    colon = labels["colon"]
    lines = ["", f"## {entry['time']}", ""]
    for key in ("request", "result", "files", "decisions"):
        value = entry.get(key)
        if not value:
            continue
        label = fields[key]
        if key == "files":
            items = value if isinstance(value, list) else [value]
            lines.append(f"- {label}{colon}" + ", ".join(f"`{item}`" for item in items))
        elif key == "decisions" and isinstance(value, list):
            lines.append(f"- {label}{colon}" + ", ".join(str(item) for item in value))
        elif isinstance(value, list):
            lines.append(f"- {label}{colon.rstrip()}")
            lines.extend(f"  - {' '.join(str(item).split())}" for item in value)
        else:
            lines.append(f"- {label}{colon}{' '.join(str(value).split())}")
    return "\n".join(lines) + "\n"


# --- Commands --------------------------------------------------------------


def init_memory(
    root: Path, language: str | None, create: dict[str, bool], replace_blocks: bool,
    check: bool, confirmed: bool,
) -> dict[str, object]:
    paths = memory_paths(root)
    require_supported_format(root, paths)
    if language is None:
        language = detect_language(root, paths)
    changes = Changes(root)
    if read_text(root, root / paths.memory_file) is None:
        changes.set(paths.memory_file, memory_template(root, language, paths))
    if read_text(root, root / paths.decisions_file) is None:
        changes.set(paths.decisions_file, decisions_template(language))
    if read_lock(root, paths) is None:
        changes.set(paths.lock, render_lock(
            {"memory_format": MEMORY_FORMAT, "minimum_plugin_version": PLUGIN_VERSION}
        ))
    blocks: dict[str, str] = {}
    for agent, name in INSTRUCTION_FILES.items():
        text = read_text(root, root / name)
        wanted = block_text(language, agent, paths.workspace)
        if text is None:
            if create[agent]:
                changes.set(name, wanted)
                blocks[name] = "file_created"
            else:
                blocks[name] = "missing_file: ask the user, then rerun with the create flag"
            continue
        try:
            located = find_block(text)
        except ProjectMemoryError:
            blocks[name] = "malformed: left as is"
            continue
        if located is None:
            separator = "" if text.endswith("\n\n") or not text else (
                "\n" if text.endswith("\n") else "\n\n"
            )
            changes.set(name, text + separator + wanted)
            blocks[name] = "block_added"
        else:
            found = text[located[0]:located[1]]
            kind, block_language = classify_block(found, agent, paths.workspace)
            if kind == "current":
                blocks[name] = "unchanged"
            elif kind == "outdated":
                if replace_blocks:
                    own = block_text(block_language or language, agent, paths.workspace)
                    changes.set(name, text[: located[0]] + own + text[located[1]:])
                    blocks[name] = "block_replaced"
                else:
                    blocks[name] = "outdated: rerun with --replace-blocks after agreement"
            else:
                blocks[name] = "modified_by_hand: left as is"
    result = changes.finish(check, confirmed, blocks=blocks, language=language)
    if not check:
        (root / paths.journal).mkdir(parents=True, exist_ok=True)
    return result


def resolve_tokens(value: Any, mapping: dict[str, str]) -> Any:
    if isinstance(value, list):
        return [resolve_tokens(item, mapping) for item in value]
    if isinstance(value, str):
        def replace(match: re.Match[str]) -> str:
            token = match.group(0)
            if token not in mapping:
                raise ProjectMemoryError(f"{token} does not match a new decision of the plan")
            return mapping[token]
        return NEW_TOKEN.sub(replace, value)
    return value


def add_memory_lines(current: str, items: Any) -> tuple[str, dict[str, int]]:
    """`current` with each line of `items` added at the end of its `## ` section; nothing else changes."""
    if not isinstance(items, list):
        raise ProjectMemoryError("memory_add must be a list of {section, line} objects")
    lines = current.split("\n")
    headings = {
        line[3:].strip(): number for number, line in enumerate(lines) if line.startswith("## ")
    }
    placeholders = {labels["todo"] for labels in LABELS.values()}
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict) or set(item) - {"section", "line"}:
            raise ProjectMemoryError(f"memory_add {index}: an object with section and line only")
        section, line = item.get("section"), item.get("line")
        if not isinstance(section, str) or section.strip() not in headings:
            raise ProjectMemoryError(
                f"memory_add {index}: unknown section; existing sections: {', '.join(headings) or 'none'}"
            )
        if not isinstance(line, str) or not line.strip():
            raise ProjectMemoryError(f"memory_add {index}: the line is empty")
        if "\n" in line or "\r" in line:
            raise ProjectMemoryError(f"memory_add {index}: the line must hold one sentence, no line break")
    added = skipped = 0
    for item in items:
        lines_now = lines
        start = next(
            number for number, line in enumerate(lines_now)
            if line.startswith("## ") and line[3:].strip() == item["section"].strip()
        )
        end = next(
            (number for number in range(start + 1, len(lines_now)) if lines_now[number].startswith("#")),
            len(lines_now),
        )
        body = range(start + 1, end)
        text = item["line"].strip()
        if any(lines_now[number].strip() == text for number in body):
            skipped += 1
            continue
        last = max((number for number in body if lines_now[number].strip()), default=None)
        if last is not None and all(
            lines_now[number].strip() in placeholders for number in body if lines_now[number].strip()
        ):
            lines_now[last] = text
        elif last is None:
            lines_now[start + 1:start + 1] = ["", text]
        else:
            lines_now.insert(last + 1, text)
        added += 1
    return "\n".join(lines), {"added": added, "skipped": skipped}


def apply_plan(
    root: Path, plan_path: Path | None, author: str | None, check: bool, confirmed: bool
) -> dict[str, object]:
    """Apply a plan read from `plan_path`, or from standard input when it is None."""
    paths = memory_paths(root)
    require_supported_format(root, paths)
    if not memory_initialized(root):
        raise ProjectMemoryError("the project memory is not initialized: run init-memory")
    try:
        plan = json.loads(sys.stdin.read() if plan_path is None else read_input(plan_path))
    except json.JSONDecodeError as error:
        raise ProjectMemoryError(f"the plan is not valid JSON: {error}") from error
    if not isinstance(plan, dict):
        raise ProjectMemoryError("the plan must be a JSON object")
    unknown = set(plan) - {"decisions", "status_changes", "journal", "memory_file", "memory_add"}
    if unknown:
        raise ProjectMemoryError(f"unknown plan keys: {', '.join(sorted(unknown))}")
    language = detect_language(root, paths)
    labels = LABELS[language]
    changes = Changes(root)
    table = load_decisions(root, paths, changes)
    today = date.today().isoformat()
    mapping: dict[str, str] = {}
    created: list[str] = []

    for index, item in enumerate(plan.get("decisions", []), start=1):
        missing = [key for key in ("decision", "scope", "decider", "source") if not item.get(key)]
        if missing:
            raise ProjectMemoryError(f"decision {index} lacks: {', '.join(missing)}")
        decision_date = item.get("date", today)
        if not DATE_PATTERN.match(decision_date):
            raise ProjectMemoryError(f"decision {index}: date must be AAAA-MM-JJ")
        identifier = table.add({**item, "date": decision_date})
        mapping[f"NEW-{index}"] = identifier
        created.append(identifier)
    for index, item in enumerate(plan.get("decisions", []), start=1):
        if item.get("supersedes"):
            table.supersede(resolve_tokens(item["supersedes"], mapping), mapping[f"NEW-{index}"])
    for item in plan.get("status_changes", []):
        identifier = resolve_tokens(item.get("id", ""), mapping)
        status = item.get("status")
        if status == "superseded":
            table.supersede(identifier, resolve_tokens(item.get("by", ""), mapping))
        elif status == "abandoned":
            table.abandon(identifier)
        else:
            raise ProjectMemoryError(
                "a status change is either superseded (with by) or abandoned"
            )
    if plan.get("decisions") or plan.get("status_changes"):
        changes.set(paths.decisions_file, table.render())

    if plan.get("memory_file") and plan.get("memory_add") is not None:
        raise ProjectMemoryError("memory_add and memory_file cannot be given together")
    text = None
    memory_added = {"added": 0, "skipped": 0}
    if plan.get("memory_add") is not None:
        current = read_text(root, root / paths.memory_file) or ""
        text, memory_added = add_memory_lines(current, plan["memory_add"])
    elif plan.get("memory_file"):
        source = Path(plan["memory_file"]).expanduser()
        if not source.is_absolute():
            if plan_path is None:
                raise ProjectMemoryError(
                    "with a plan read from stdin, memory_file must be an absolute path (or use memory_add)"
                )
            source = plan_path.parent / source
        text = read_input(source)
    if text is not None:
        changes.set(paths.memory_file, text if text.endswith("\n") else text + "\n")

    known = set(table.ids())
    unknown_references: list[str] = []
    default_author: str | None = None
    now = datetime.now()
    for index, item in enumerate(plan.get("journal", []), start=1):
        if not item.get("request"):
            raise ProjectMemoryError(f"journal entry {index} lacks its request")
        extra_keys = set(item) - JOURNAL_KEYS
        if extra_keys:
            raise ProjectMemoryError(
                f"journal entry {index}: unknown keys {', '.join(sorted(extra_keys))}"
            )
        if not item.get("author") and default_author is None:
            default_author = current_author(root, author)
        entry = {key: resolve_tokens(value, mapping) for key, value in item.items()}
        entry_date = entry.pop("date", now.date().isoformat())
        entry.setdefault("time", now.strftime("%H:%M"))
        if not DATE_PATTERN.match(entry_date) or not TIME_PATTERN.match(entry["time"]):
            raise ProjectMemoryError(f"journal entry {index}: date AAAA-MM-JJ and time HH:MM")
        entry_author = slugify(entry.pop("author")) if entry.get("author") else default_author
        for match in re.findall(r"DEC-\d{3,}", json.dumps(entry.get("decisions", ""))):
            if match not in known:
                unknown_references.append(match)
        name = journal_name(entry_date, entry_author, paths)
        existing = changes.get(name)
        if existing is None:
            existing = labels["journal_title"].format(date=entry_date, author=entry_author) + "\n"
        elif not existing.endswith("\n"):
            existing += "\n"
        changes.set(name, existing + render_entry(entry, labels))

    extra: dict[str, object] = {"decisions_created": mapping}
    if plan.get("memory_add") is not None:
        extra["memory_lines"] = memory_added
    if unknown_references:
        extra["unknown_decision_references"] = sorted(set(unknown_references))
    memory_text = changes.get(paths.memory_file) or ""
    extra["memory_size"] = memory_size(memory_text)
    return changes.finish(check, confirmed, **extra)


def memory_size(text: str) -> dict[str, object]:
    lines = len(text.splitlines())
    size = len(text.encode("utf-8"))
    return {
        "lines": lines,
        "bytes": size,
        "line_limit": MEMORY_LINE_LIMIT,
        "byte_limit": MEMORY_BYTE_LIMIT,
        "consolidation_suggested": lines > MEMORY_LINE_LIMIT or size > MEMORY_BYTE_LIMIT,
    }


def renumber_decision(
    root: Path, identifier: str, occurrence: int, check: bool, confirmed: bool
) -> dict[str, object]:
    paths = memory_paths(root)
    require_supported_format(root, paths)
    changes = Changes(root)
    table = load_decisions(root, paths, changes)
    matches = [row for row in table.rows if row["cells"][0] == identifier]
    if len(matches) < 2:
        raise ProjectMemoryError(f"{identifier} is not duplicated")
    if not 1 <= occurrence <= len(matches):
        raise ProjectMemoryError(f"occurrence must be between 1 and {len(matches)}")
    replacement = table.next_id()
    table.set_cells(matches[occurrence - 1], id=replacement)
    changes.set(paths.decisions_file, table.render())
    references = [
        row["cells"][0] for row in table.rows if row["cells"][7] == identifier
    ]
    return changes.finish(
        check, confirmed, renumbered={"from": identifier, "to": replacement},
        ambiguous_references=references,
    )


def pin_plugin_version(root: Path, check: bool, confirmed: bool) -> dict[str, object]:
    paths = memory_paths(root)
    require_supported_format(root, paths)
    lock = read_lock(root, paths) or {"memory_format": MEMORY_FORMAT}
    current = str(lock.get("minimum_plugin_version", "0"))
    if parse_version(current) >= parse_version(PLUGIN_VERSION):
        raise ProjectMemoryError(
            f"the project already requires {current}; the minimum is never lowered"
        )
    changes = Changes(root)
    changes.set(paths.lock, render_lock({**lock, "minimum_plugin_version": PLUGIN_VERSION}))
    return changes.finish(check, confirmed)


def journal_files(root: Path, paths: MemoryPaths) -> list[dict[str, str]]:
    directory = guarded(root, root / paths.journal)
    if not directory.is_dir():
        return []
    files = []
    for path in sorted(directory.iterdir()):
        match = JOURNAL_NAME.match(path.name)
        if match and path.is_file():
            files.append(
                {"path": relative(root, path), "date": match.group(1), "author": match.group(2)}
            )
    return files


def check_memory(root: Path) -> dict[str, object]:
    paths = memory_paths(root)
    language = detect_language(root, paths)
    result: dict[str, object] = {
        "initialized": memory_initialized(root),
        "plugin_version": PLUGIN_VERSION,
        "lock": read_lock(root, paths),
        "warnings": lock_warnings(root),
    }
    if not result["initialized"]:
        result["warnings"].append(  # type: ignore[union-attr]
            "the project memory is not initialized: propose init-memory, then scan-legacy"
        )
        return result
    memory_text = read_text(root, root / paths.memory_file) or ""
    size = memory_size(memory_text)
    table = load_decisions(root, paths)
    records = table.as_records()
    files = journal_files(root, paths)
    blocks = {
        INSTRUCTION_FILES[agent]: block_status(root, agent, language, paths)
        for agent in INSTRUCTION_FILES
    }
    missing_sections = [
        section for section in LABELS[language]["sections"]
        if f"## {section}" not in memory_text
    ]
    result.update({
        "language": language,
        "memory": {**size, "missing_sections": missing_sections},
        "decisions": {
            "count": len(records),
            "active": sum(record["status"] == "active" for record in records),
            "duplicates": table.duplicates(),
            "link_problems": table.broken_links(),
            "invalid_rows": table.invalid,
        },
        "journal": {
            "files": len(files),
            "authors": sorted({item["author"] for item in files}),
        },
        "blocks": blocks,
    })
    warnings = result["warnings"]
    if size["consolidation_suggested"]:
        warnings.append(  # type: ignore[union-attr]
            f"memoire.md exceeds {MEMORY_LINE_LIMIT} lines or {MEMORY_BYTE_LIMIT} bytes: "
            "suggest consolidate-memory"
        )
    if table.duplicates():
        warnings.append(  # type: ignore[union-attr]
            "duplicated decision identifiers after a merge: propose renumber-decision"
        )
    for name, status in blocks.items():
        if status != "current":
            warnings.append(f"{name}: memory loading block is {status}")  # type: ignore[union-attr]
    return result


def git_summary(root: Path, paths: MemoryPaths) -> dict[str, object]:
    branch = run_git(root, "status", "--porcelain=v1", "--branch")
    if branch is None or branch.returncode != 0:
        return {"available": False}
    lines = branch.stdout.splitlines()
    last = run_git(root, "log", "-1", "--date=short", "--format=%h %ad %s")
    return {
        "available": True,
        "branch": lines[0][3:] if lines else "",
        "changed_files": len(lines) - 1,
        "memory_changes": [
            line[3:] for line in lines[1:] if line[3:].startswith(paths.memory)
        ],
        "last_commit": last.stdout.strip() if last and last.returncode == 0 else None,
    }


def onboard(root: Path, days: int, decisions: int) -> dict[str, object]:
    paths = memory_paths(root)
    result = check_memory(root)
    if result["initialized"]:
        records = load_decisions(root, paths).as_records()
        result["recent_decisions"] = sorted(
            records, key=lambda record: DecisionTable.number(record["id"])
        )[-decisions:]
        files = journal_files(root, paths)
        recent_dates = sorted({item["date"] for item in files})[-days:]
        result["recent_journal"] = [item for item in files if item["date"] in recent_dates]
        result["memory_file"] = paths.memory_file
    state = read_text(root, root / paths.state)
    if state is not None:
        try:
            parsed = json.loads(state)
            result["workflow"] = {
                "phase": parsed.get("phase"),
                "schema_version": parsed.get("schema_version"),
            }
        except json.JSONDecodeError:
            result["workflow"] = {"phase": None, "error": "unreadable state"}
    result["git"] = git_summary(root, paths)
    return result


SKIPPED_DIRECTORIES = {
    ".git", "sources", "documents", ".project-design", "_project-design", "_sources",
    "node_modules", ".venv", "venv",
}
LEGACY_NAMES = ("memoire", "memory", "journal", "decision", "context", "contexte")
IMPORT_PATTERN = re.compile(r"(?:^|\s)@([^\s`@]+)")
DATED_HEADING = re.compile(r"^#+ .*?(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})", re.MULTILINE)


def describe_file(root: Path, path: Path, reason: str) -> dict[str, object]:
    text = read_text(root, path) or ""
    lowered = path.stem.lower()
    kind = "journal" if "journal" in lowered else (
        "decisions" if "decision" in lowered else "memory"
    )
    return {
        "path": relative(root, path),
        "reason": reason,
        "kind": kind,
        "lines": len(text.splitlines()),
        "dated_headings": len(DATED_HEADING.findall(text)),
    }


def instruction_imports(root: Path, paths: MemoryPaths) -> tuple[list[dict[str, object]], list[dict[str, str]]]:
    found: list[dict[str, object]] = []
    external: list[dict[str, str]] = []
    for name in ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", "AGENTS.md"):
        path = root / name
        text = read_text(root, path)
        if text is None:
            continue
        located = find_block(text)
        if located is not None:
            text = text[: located[0]] + text[located[1]:]
        fenced = False
        for number, line in enumerate(text.splitlines(), start=1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            for target in IMPORT_PATTERN.findall(line):
                if "/" not in target and "." not in target:
                    continue
                reference = {"file": name, "line": str(number), "import": f"@{target}"}
                candidate = Path(target).expanduser()
                if target.startswith("~") or candidate.is_absolute():
                    external.append(reference)
                    continue
                resolved = (path.parent / candidate).resolve()
                if root not in resolved.parents or not resolved.is_file():
                    external.append(reference)
                    continue
                if (root / paths.memory) in resolved.parents:
                    continue
                described = describe_file(root, resolved, f"imported by {name} line {number}")
                described["cleanup"] = reference
                found.append(described)
    return found, external


def scan_legacy(root: Path) -> dict[str, object]:
    paths = memory_paths(root)
    imported, external = instruction_imports(root, paths)
    seen = {item["path"] for item in imported}
    named: list[dict[str, object]] = []
    for current, directories, files in os.walk(root):
        directory = Path(current)
        depth = len(directory.relative_to(root).parts)
        directories[:] = sorted(
            name for name in directories
            if name not in SKIPPED_DIRECTORIES
            and (not name.startswith(".") or name == ".claude")
            and depth < 3
        )
        for name in sorted(files):
            path = directory / name
            if path.suffix.lower() != ".md" or relative(root, path) in seen:
                continue
            if any(token in name.lower() for token in LEGACY_NAMES):
                named.append(describe_file(root, path, "file name"))
    artefacts = [
        f"{paths.workspace}/{name}"
        for name in ("project-canvas.md", "functional-design.md", "product-backlog.md")
        if (root / paths.workspace / name).is_file()
    ]
    milestones: list[dict[str, str]] = []
    state = read_text(root, root / paths.state)
    if state:
        try:
            for item in json.loads(state).get("history", []):
                milestones.append({"event": item.get("event"), "date": str(item.get("at", ""))[:10]})
        except json.JSONDecodeError:
            pass
    history: list[dict[str, str]] = []
    log = run_git(
        root, "log", "-n", "100", "--date=short", "--format=%h%x09%ad%x09%an%x09%s",
        "--", paths.workspace,
    )
    if log is not None and log.returncode == 0:
        for line in log.stdout.splitlines():
            parts = line.split("\t", 3)
            if len(parts) == 4:
                try:
                    author = slugify(parts[2])
                except ProjectMemoryError:
                    author = "unknown"
                history.append(
                    {"commit": parts[0], "date": parts[1], "author": author, "subject": parts[3]}
                )
    return {
        "memory_initialized": memory_initialized(root),
        "legacy_files": imported + named,
        "external_imports_not_read": external,
        "project_artefacts": artefacts,
        "workflow_milestones": milestones,
        "git_history": history,
    }


# --- CLI -------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    def command(name: str, writes: bool = False) -> argparse.ArgumentParser:
        child = subparsers.add_parser(name)
        child.add_argument(
            "--project-root",
            help="defaults to the nearest folder holding .project-design/ (or _project-design/), else the Git root",
        )
        if writes:
            child.add_argument("--check", action="store_true", help="show the diff, write nothing")
            child.add_argument("--confirmed", action="store_true")
        return child

    init_parser = command("init-memory", writes=True)
    init_parser.add_argument("--language", choices=tuple(LABELS))
    init_parser.add_argument("--create-claude-md", action="store_true")
    init_parser.add_argument("--create-agents-md", action="store_true")
    init_parser.add_argument(
        "--replace-blocks", action="store_true",
        help="replace a block the plugin wrote with an older version, after the user's agreement; "
             "a block edited by hand is never replaced",
    )
    apply_parser = command("apply", writes=True)
    apply_parser.add_argument("--input", required=True, help="JSON plan validated by the user; `-` reads it from standard input")
    apply_parser.add_argument("--author", help="defaults to git config user.name")
    renumber_parser = command("renumber-decision", writes=True)
    renumber_parser.add_argument("--id", required=True)
    renumber_parser.add_argument("--occurrence", type=int, required=True)
    command("pin-plugin-version", writes=True)
    command("check-memory")
    onboard_parser = command("onboard")
    onboard_parser.add_argument("--days", type=int, default=5)
    onboard_parser.add_argument("--decisions", type=int, default=10)
    command("scan-legacy")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        root = resolve_project_root(args.project_root)
        if args.command == "init-memory":
            result = init_memory(
                root, args.language,
                {"claude": args.create_claude_md, "codex": args.create_agents_md},
                args.replace_blocks, args.check, args.confirmed,
            )
        elif args.command == "apply":
            result = apply_plan(
                root, None if args.input == "-" else Path(args.input).expanduser(),
                args.author, args.check, args.confirmed
            )
        elif args.command == "renumber-decision":
            result = renumber_decision(root, args.id, args.occurrence, args.check, args.confirmed)
        elif args.command == "pin-plugin-version":
            result = pin_plugin_version(root, args.check, args.confirmed)
        elif args.command == "check-memory":
            result = check_memory(root)
        elif args.command == "onboard":
            result = onboard(root, args.days, args.decisions)
        else:
            result = scan_legacy(root)
        emit("ok", **result)
        return 0
    except (WorkspaceError, NativeMemoryError, OSError) as error:
        emit("error", error=str(error))
        return 2


if __name__ == "__main__":
    # Run through the importable module so the error classes raised by the
    # sibling modules are the ones caught by main().
    import project_memory

    raise SystemExit(project_memory.main())
