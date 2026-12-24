#!/usr/bin/env python3
"""Read-only state of a project-design project: welcome check and next-step recommendation.

Commands:
  welcome  what the plugin may do in this folder before any write (welcome, resume, migrate, refuse);
  status   facts read from the project and the next recommended skill.

Nothing here writes, migrates or records anything; a fact that cannot be read is None.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import backlog_check
import document_content
import document_state
import init_workspace
import layout_check
import memory_guard
import project_memory
import project_paths

STATE_NAME = "project-design-state.json"
INSTRUCTION_FILES = ("CLAUDE.md", "AGENTS.md")
NONE_VALUES = {"aucun", "aucune", "none", "—", "-", "–"}
NO_VERSION = {"aucune version transmise", "no version delivered"}
HISTORY_LABELS = ("versions successives", "version history")
GOOGLE_MEMBERS = ("google-docs", "google-sheets")
OWNERS = {"project-canvas": "project-framing", "functional-design": "functional-design",
          "product-backlog": "product-backlog"}
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SECTION_NINE = re.compile(r"^9\.")
STEP = re.compile(r"(?:Étape en cours|Current step)\s*\**\s*:\s*\**\s*(.*)", re.IGNORECASE)
PENDING = re.compile(r"(?:Points en attente|Pending points)\s*\**\s*:?\s*\**\s*(.*)", re.IGNORECASE)
NEXT_STEP = re.compile(r"(?:suivante?|next)\s*\**\s*:\s*\**\s*(.*)$", re.IGNORECASE)
NEXT_NONE = {"aucun", "aucune", "none", "rien", "—", "-", "–"}
PLACEHOLDERS = ("à rédiger", "to be drafted")
DONE_STEPS = ("aucune", "aucun", "terminé", "terminée", "none", "done", "complete", "completed", "finished")
HEADING_PLACEHOLDER = re.compile(r"[—–:(-]\s*[*_]*(?:à rédiger|to be drafted)[*_.]*\s*\)?\s*$", re.IGNORECASE)


CANVAS_FALLBACK = {"exists": None, "approved": None, "frozen": None, "questions_open": None}
DESIGN_FALLBACK = {"exists": None, "to_draft": None, "step": None, "pending_points": None}
BACKLOG_FALLBACK = {"exists": None, "managed": None, "values_pending": None}


# --- helpers ---------------------------------------------------------------


def attempt(function, *arguments):
    """The value of `function`, or None when the project cannot be read."""
    try:
        return function(*arguments)
    except Exception:  # noqa: BLE001 - a half-built project never makes the status fail
        return None


def read_state(root: Path):
    """The workflow state as a dict, read directly (never migrated), or None."""
    state = attempt(lambda: json.loads((root / project_paths.WORKSPACE / STATE_NAME).read_text(encoding="utf-8")))
    return state if isinstance(state, dict) else None


def read_text(path: Path):
    return attempt(lambda: path.read_text(encoding="utf-8")) if path.is_file() else None


def is_empty_marker(value: str) -> bool:
    return value.strip().strip("*").strip().rstrip(".").casefold() in NONE_VALUES or not value.strip().strip("*")


def bare(value: str) -> str:
    """A line or cell without list/quote markers, emphasis and trailing period, casefolded."""
    value = re.sub(r"^[\s>*+-]+(?=\S)", "", value.strip()) if value.lstrip()[:1] in ">-+" or value.lstrip()[:2] == "* " \
        else value.strip()
    return value.strip().strip("*_").strip().rstrip(".").strip("*_").strip().casefold()


def is_placeholder_line(line: str) -> bool:
    text = line.strip()
    if text.startswith("|"):
        return any(bare(cell) in PLACEHOLDERS for cell in backlog_check.split_row(text))
    if text.startswith("#"):
        return bool(HEADING_PLACEHOLDER.search(text)) or bare(text.lstrip("#")) in PLACEHOLDERS
    return bare(text) in PLACEHOLDERS


def finished_step(step: str) -> bool:
    value = bare(step)
    if not value or value in NONE_VALUES or value.startswith(DONE_STEPS):
        return True
    following = NEXT_STEP.search(step)
    return bool(following) and bare(following.group(1)) in NEXT_NONE


def spelled(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def because(group: str, facts: dict, *keys: str) -> list:
    return [f"{group}.{key}={spelled((facts.get(group) or {}).get(key))}" for key in keys]


# --- welcome ---------------------------------------------------------------


def is_refused(root: Path) -> bool:
    """True for the filesystem root, the home folder and the native memory folders (decided on the path alone)."""
    resolved = root.resolve()
    return resolved == Path(resolved.anchor) or resolved == Path.home().resolve() or memory_guard.is_native(root)


def enclosing_project(root: Path):
    """The nearest parent folder (below the home folder) that holds a workspace, else None."""
    home = Path.home().resolve()
    for parent in root.resolve().parents:
        if parent == Path(parent.anchor) or parent == home:
            break
        if project_paths.detect(parent) != "none":
            return parent
    return None


def welcome_check(root: Path) -> dict:
    root = Path(root)
    if is_refused(root):
        return {"layout": None, "action": "refuse", "reason": "not a valid target", "existing_folders": [],
                "instruction_files": {}, "project_root": str(root.resolve())}
    parent = enclosing_project(root) if project_paths.detect(root) == "none" else None
    used = parent or root
    layout = project_paths.detect(used)
    result = {"layout": layout, "action": "welcome", "reason": None, "existing_folders": [],
              "instruction_files": {name: (used / name).is_file() for name in INSTRUCTION_FILES},
              "project_root": str(used.resolve())}
    result["action"] = {"none": "welcome", "current": "resume"}.get(layout, "migrate")
    result["existing_folders"] = sorted(
        name for name in (project_paths.SOURCES, project_paths.DOCUMENTS)
        if (used / name).is_dir() and init_workspace.has_user_content(used / name))
    return result


# --- facts -----------------------------------------------------------------


def delivered_version(text: str):
    """True when the « Versions successives » table lists a delivered version, None when it is not found."""
    for table in backlog_check.parse_tables(text):
        if any(label in table.label.casefold() for label in HISTORY_LABELS):
            return any(row and backlog_check.plain(row[0]).casefold() not in NO_VERSION
                       and backlog_check.plain(row[0]) for row in table.rows)
    return None


def open_questions(text: str):
    """Rows of the first table under the `9.` heading whose last cell is empty; None without that table."""
    lines = text.splitlines()
    start = level = None
    for number, line in enumerate(lines):
        match = HEADING.match(line.strip())
        if match and len(match.group(1)) in (2, 3) and SECTION_NINE.match(match.group(2)):
            start, level = number, len(match.group(1))
            break
    if start is None:
        return None
    end = len(lines)
    for number in range(start + 1, len(lines)):
        match = HEADING.match(lines[number].strip())
        if match and len(match.group(1)) <= level:
            end = number
            break
    tables = backlog_check.parse_tables("\n".join(lines[start:end]))
    if not tables:
        return None
    return sum(1 for row in tables[0].rows if row and not row[-1].strip())


def canvas_facts(root: Path, state) -> dict:
    working = root / project_paths.layout(root).working_file("project-canvas")
    facts = {"exists": working.is_file(), "approved": None, "frozen": None, "questions_open": None}
    from_state = None
    if state is not None:
        framing = state.get("framing")
        if isinstance(framing, dict) and isinstance(framing.get("canvas_approved"), bool):
            from_state = framing["canvas_approved"]
        freeze = state.get("canvas_freeze")
        if isinstance(freeze, dict) and isinstance(freeze.get("frozen"), bool):
            facts["frozen"] = freeze["frozen"]
    text = read_text(working) if facts["exists"] else None
    delivered = attempt(delivered_version, text) if text is not None else None
    if from_state is True or delivered is True:
        facts["approved"] = True
    elif from_state is False or delivered is False:
        facts["approved"] = False
    if text is not None:
        facts["questions_open"] = attempt(open_questions, text)
    return facts


def pending_points(text: str):
    lines = text.splitlines()
    for number, line in enumerate(lines):
        match = PENDING.search(line)
        if not match:
            continue
        rest = match.group(1).strip()
        if rest and not is_empty_marker(rest):
            return True
        if rest:
            return False
        heading = line.lstrip().startswith("#")
        indent = len(line) - len(line.lstrip())
        for following in lines[number + 1:]:
            if not following.strip():
                continue
            if heading:
                if HEADING.match(following.strip()):
                    break
            elif len(following) - len(following.lstrip()) <= indent:
                break
            if not is_empty_marker(re.sub(r"^\s*(?:[-*+]|\d+[.)])\s*", "", following)):
                return True
        return False
    return None


def functional_design_facts(root: Path) -> dict:
    working = root / project_paths.layout(root).working_file("functional-design")
    facts = {"exists": working.is_file(), "to_draft": None, "step": None, "pending_points": None}
    text = read_text(working) if facts["exists"] else None
    if text is None:
        return facts
    facts["to_draft"] = sum(1 for line in text.splitlines() if is_placeholder_line(line))
    for line in text.splitlines():
        match = STEP.search(line)
        if match:
            step = match.group(1).strip().rstrip("*").strip()
            facts["step"] = None if finished_step(step) else step
            break
    facts["pending_points"] = attempt(pending_points, text)
    return facts


def backlog_facts(root: Path, documents: dict) -> dict:
    working = root / project_paths.layout(root).working_file("product-backlog")
    facts = {"exists": working.is_file(), "managed": None, "values_pending": None}
    text = read_text(working) if facts["exists"] else None
    if text is not None:
        facts["managed"] = attempt(document_content.backlog_writer, text) == "product-backlog"
    status = documents.get("product-backlog")
    if status is not None:
        facts["values_pending"] = len(status["values_pending"])
    return facts


def document_facts(root: Path):
    """(facts, statuses by deliverable); facts is None when no document status can be read."""
    statuses = {name: attempt(document_state.document_status, root, name) for name in project_paths.DELIVERABLES}
    statuses = {name: status for name, status in statuses.items() if status is not None}
    if not statuses:
        return None, {}
    facts = {"stale": [], "edited": [], "missing": []}
    for name in project_paths.DELIVERABLES:
        members = (statuses.get(name) or {}).get("members") or {}
        for member_name in sorted(members, key=lambda item: item != "markdown"):
            member = members[member_name]
            if member_name in GOOGLE_MEMBERS or not member.get("active") or member.get("error"):
                continue
            if member.get("exists") is False:
                facts["missing"].append(member["location"])
                continue
            if member.get("stale"):
                facts["stale"].append(member["location"])
            if member.get("edited") and not member.get("refused"):
                facts["edited"].append(member["location"])
    return facts, statuses


def source_facts(root: Path):
    gaps = attempt(layout_check.collect_gaps, root)
    if gaps is None:
        return None
    return {"unindexed": sum(len(gap["items"]) for gap in gaps if gap["code"] == "unindexed")}


def memory_facts(root: Path):
    initialized = attempt(project_memory.memory_initialized, root)
    if initialized is None:
        return None
    facts = {"initialized": initialized, "blocks": None}
    if initialized:
        checked = attempt(project_memory.check_memory, root)
        facts["blocks"] = (checked or {}).get("blocks")
    return facts


def owner_of(root: Path, deliverable: str) -> str:
    if deliverable != "product-backlog":
        return OWNERS[deliverable]
    working = root / project_paths.layout(root).working_file(deliverable)
    text = read_text(working)
    return "product-backlog" if text is not None and attempt(document_content.backlog_writer, text) == "product-backlog" \
        else "functional-design"


# --- recommendation --------------------------------------------------------


def recommend(layout: str, facts: dict) -> dict:
    def pick(skill: str, reason: str, items: list) -> dict:
        return {"skill": skill, "reason": reason, "because": items}

    if layout == "none":
        return pick("project-design", "not-initialized", [f"project.layout={spelled(layout)}"])
    if layout in ("legacy", "mixed"):
        return pick("project-design", "migration", [f"project.layout={spelled(layout)}"])
    canvas, design, backlog = facts["canvas"], facts["functional_design"], facts["backlog"]
    if not canvas["exists"]:
        return pick("project-framing", "no-canvas", because("canvas", facts, "exists"))
    if canvas["approved"] is not True:
        return pick("project-framing", "canvas-not-approved",
                    because("canvas", facts, "approved", "questions_open"))
    if not design["exists"]:
        return pick("functional-design", "no-functional-design",
                    because("canvas", facts, "approved") + because("functional_design", facts, "exists"))
    finished_by_backlog = (design["to_draft"] or 0) == 0 and backlog["managed"] is True
    if (design["to_draft"] or 0) > 0 or (design["step"] and not finished_by_backlog):
        return pick("functional-design", "drafting-in-progress",
                    because("functional_design", facts, "to_draft", "step"))
    if not backlog["exists"]:
        return pick("functional-design", "no-backlog", because("backlog", facts, "exists"))
    if backlog["managed"] is not True:
        return pick("product-backlog", "backlog-seeded", because("backlog", facts, "managed"))
    return pick("product-backlog", "backlog-managed", because("backlog", facts, "managed"))


def working_exists(root: Path, deliverable: str) -> bool:
    """True when the working file is a file; computed outside the guarded fact builders."""
    return bool(attempt(lambda: (root / project_paths.layout(root).working_file(deliverable)).is_file()))


def project_status(root: Path) -> dict:
    root = Path(root)
    facts = {"canvas": None, "functional_design": None, "backlog": None, "documents": None,
             "sources": None, "memory": None}
    if is_refused(root):
        return {"layout": None, "facts": facts, "others": [],
                "next": {"skill": "none", "reason": "not-a-valid-target", "because": []}}
    layout = project_paths.detect(root)
    statuses: dict = {}
    if layout in ("current", "mixed"):
        state = read_state(root)
        facts["canvas"] = attempt(canvas_facts, root, state) or {
            **CANVAS_FALLBACK, "exists": working_exists(root, "project-canvas")}
        facts["functional_design"] = attempt(functional_design_facts, root) or {
            **DESIGN_FALLBACK, "exists": working_exists(root, "functional-design")}
        facts["documents"], statuses = attempt(document_facts, root) or (None, {})
        facts["backlog"] = attempt(backlog_facts, root, statuses) or {
            **BACKLOG_FALLBACK, "exists": working_exists(root, "product-backlog")}
        facts["sources"] = attempt(source_facts, root)
        facts["memory"] = attempt(memory_facts, root)
    elif layout == "legacy":
        facts["memory"] = attempt(memory_facts, root)
    recommended = recommend(layout, facts)
    others = []
    if layout == "current":
        documents = facts["documents"] or {}
        for kind, reason in (("edited", "documents-edited"), ("stale", "documents-stale")):
            names = [name for name in project_paths.DELIVERABLES
                     if member_location(statuses.get(name), kind)]
            if documents.get(kind) and names:
                others.append({"skill": owner_of(root, names[0]), "reason": reason,
                               "because": [f"documents.{kind}={spelled(documents[kind])}"]})
        memory = facts["memory"] or {}
        outdated = sorted(name for name, status in (memory.get("blocks") or {}).items() if status == "outdated")
        if memory.get("initialized") and outdated:
            others.append({"skill": "project-memory", "reason": "memory-block-outdated",
                           "because": [f"memory.blocks={spelled(memory.get('blocks'))}"]})
        unindexed = (facts["sources"] or {}).get("unindexed")
        if unindexed and recommended["skill"] != "project-design":
            others.append({"skill": "project-design", "reason": "sources-unindexed",
                           "because": [f"sources.unindexed={unindexed}"]})
    return {"layout": layout, "facts": facts, "next": recommended, "others": others[:2]}


def member_location(status, kind: str) -> bool:
    """True when a counted member of this deliverable is stale or edited (same filter as the facts)."""
    for name, member in ((status or {}).get("members") or {}).items():
        if name in GOOGLE_MEMBERS or not member.get("active") or member.get("error"):
            continue
        if member.get("exists") is False:
            continue
        if kind == "stale" and member.get("stale"):
            return True
        if kind == "edited" and member.get("edited") and not member.get("refused"):
            return True
    return False


# --- command line ----------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("welcome", "what to do in this folder before any write"),
                       ("status", "facts and next recommended skill")):
        command = commands.add_parser(name, help=text)
        command.add_argument("--project-root", default=None,
                             help="defaults to the nearest folder holding .project-design/ (or _project-design/), else the Git root, else the current folder")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.project_root is None:
        root = (init_workspace.find_project_root(Path.cwd()) or Path.cwd()).resolve()
    else:
        root = Path(args.project_root).expanduser().resolve()
    if not root.is_dir():
        print(json.dumps({"status": "error", "error": "project root must be an existing directory"}))
        return 2
    try:
        result = welcome_check(root) if args.command == "welcome" else project_status(root)
    except Exception as error:  # noqa: BLE001
        print(json.dumps({"status": "error", "error": f"project status failed: {error}"}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
