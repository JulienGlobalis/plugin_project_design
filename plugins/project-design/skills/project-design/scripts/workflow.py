#!/usr/bin/env python3
"""Enforce and persist the guided project-design workflow state."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from typing import Any
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
import sys

# Isolated mode (python3 -I) drops the script directory from sys.path: add it
# back so the sibling modules of this directory stay importable.
SCRIPT_DIRECTORY = str(Path(__file__).resolve().parent)
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import document_state
import project_paths
from init_workspace import WorkspaceError, initialize_workspace, resolve_project_root
from plugin_version import PLUGIN_VERSION
from project_paths import Layout
from source_workspace import initialize_source_workspace


STATE_NAME = "project-design-state.json"
SCHEMA_VERSION = 5
CANVAS = "project-canvas"


class WorkflowError(ValueError):
    """Raised when a requested workflow transition is invalid."""


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def emit(status: str, **values: object) -> None:
    print(json.dumps({"status": status, **values}, ensure_ascii=False, sort_keys=True))


def state_path(root: Path) -> Path:
    return root / project_paths.layout(root).workspace / STATE_NAME


def load_state(root: Path) -> dict[str, Any]:
    path = state_path(root)
    if not path.is_file():
        raise WorkflowError("workflow is not initialized; run start after user consent")
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise WorkflowError(f"workflow state is unreadable: {error}") from error
    # Since schema 5 the state records no absolute path: the project root is
    # the folder that holds the workspace, wherever the clone lives.
    lay = project_paths.layout(root)
    schema_version = state.get("schema_version", 1)
    migrated = False
    if schema_version == 1:
        state["source_workspace"] = {
            "mode": None,
            "path": None,
            "gitignored": False,
        }
        if state.get("phase") == "awaiting_sources":
            state["phase"] = "awaiting_source_strategy"
        elif state.get("phase") in {
            "framing_iterations", "awaiting_canvas_approval",
            "awaiting_document", "complete"
        }:
            state["source_workspace"]["mode"] = "external"
        schema_version = 2
        state["schema_version"] = schema_version
        state.setdefault("history", []).append(
            {"event": "workflow_state_migrated_to_v2", "at": now()}
        )
        migrated = True
    if schema_version == 2:
        framing = state.setdefault("framing", {})
        framing["active_iteration"] = None
        for iteration in framing.setdefault("iterations", []):
            iteration.setdefault("status", "legacy_recorded")
            iteration.setdefault("resolution_status", "legacy_ambiguous")
        if state.get("phase") == "framing_iterations":
            state["phase"] = "framing_recovery"
            framing["recovery"] = {
                "reason": "legacy_framing_state_ambiguous",
                "questions_asked": None,
                "answers_received": None,
                "questions_deferred": None,
                "questions_pending": None,
            }
        schema_version = 3
        state["schema_version"] = schema_version
        state.setdefault("history", []).append(
            {"event": "workflow_state_migrated_to_v3", "at": now()}
        )
        migrated = True
    if schema_version == 3:
        migrate_source_workspace_to_v4(root, lay, state)
        schema_version = 4
        state["schema_version"] = schema_version
        state.setdefault("history", []).append(
            {"event": "workflow_state_migrated_to_v4", "at": now()}
        )
        migrated = True
    if schema_version == 4:
        make_state_portable(root, state)
        state["schema_version"] = SCHEMA_VERSION
        state.setdefault("history", []).append(
            {"event": "workflow_state_migrated_to_v5", "at": now()}
        )
        migrated = True
    elif schema_version != SCHEMA_VERSION:
        raise WorkflowError(f"unsupported workflow schema version: {schema_version}")
    if "canvas_freeze" not in state:
        # Optional control added on 2026-11-15; absent means not yet decided.
        state["canvas_freeze"] = undecided_canvas_freeze()
    if migrated:
        save_state(root, state)
    return state


def undecided_canvas_freeze() -> dict[str, Any]:
    return {"frozen": None, "decided_at": None}


def centralized_source_workspace(lay: Layout) -> dict[str, Any]:
    # The plugin never excludes the source folder from Git: originals are versioned.
    return {"mode": "centralized", "path": lay.sources, "gitignored": False}


def migrate_source_workspace_to_v4(root: Path, lay: Layout, state: dict[str, Any]) -> None:
    """Adopt the default source workspace created at start since schema 4."""
    sources = state.setdefault(
        "source_workspace", {"mode": None, "path": None, "gitignored": False}
    )
    phase = state.get("phase")
    early = phase in {"awaiting_stage", "awaiting_delivery", "awaiting_source_strategy"}
    realign = sources.get("mode") == "external" and (root / lay.sources).is_dir()
    if early or realign:
        initialize_source_workspace(root)
        state["source_workspace"] = centralized_source_workspace(lay)
    if phase == "awaiting_source_strategy":
        state["phase"] = "awaiting_sources"


def portable_path(root: Path, value: str) -> str:
    """Return a POSIX path relative to the project root when it lies inside."""
    path = Path(value).expanduser()
    if not path.is_absolute():
        return path.as_posix()
    resolved = path.resolve()
    for base in {root, root.resolve()}:
        try:
            return resolved.relative_to(base).as_posix()
        except ValueError:
            continue
    return value


def make_state_portable(root: Path, state: dict[str, Any]) -> None:
    """Schema 5: drop the absolute project root and relativize local paths.

    The absolute root recorded before schema 5 is removed even when it named
    another workstation: paths that lay under it are rebased on it first.
    """
    recorded = state.pop("project_root", None)
    bases = [root] + ([Path(recorded)] if recorded else [])
    document = state.get("document") or {}
    delivery = state.get("delivery") or {}
    for holder, key in ((document, "file"), (delivery, "template_reference")):
        value = holder.get(key)
        if not value or (holder is delivery and delivery.get("template_mode") != "local"):
            continue
        for base in bases:
            relative = portable_path(base, value)
            if relative != value:
                holder[key] = relative
                break


def local_path(root: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else root / path


def state_warnings(root: Path, state: dict[str, Any]) -> list[str]:
    """Workstation checks reported with every result, never stored."""
    warnings: list[str] = []
    delivery = state.get("delivery") or {}
    reference = delivery.get("template_reference")
    if delivery.get("template_mode") == "local" and reference:
        if Path(reference).expanduser().is_absolute():
            warnings.append(
                "the local Word template lies outside the project and may be missing "
                f"on another workstation: {reference}"
            )
        elif not local_path(root, reference).is_file():
            warnings.append(f"the local Word template is missing: {reference}")
    from project_memory import check_memory, lock_warnings, memory_initialized

    warnings.extend(lock_warnings(root))
    if not memory_initialized(root):
        warnings.append(
            "the shared project memory is not initialized: follow « Existing Project Without "
            "Memory » of the shared welcome (references/welcome.md), one proposal per conversation"
        )
    else:
        try:
            blocks = check_memory(root).get("blocks") or {}
        except Exception:  # noqa: BLE001 - a warning check never makes the status fail
            blocks = {}
        for name, status in sorted(blocks.items()):
            if status == "outdated":
                warnings.append(
                    f"the managed block of {name} was written by an earlier plugin version: offer once "
                    "per conversation to update it (show the list of init-memory --replace-blocks --check, "
                    "then --confirmed after agreement)"
                )
            elif status in ("modified", "malformed"):
                warnings.append(
                    f"the managed block of {name} was edited by hand (or its markers are malformed): "
                    "report it once, never overwrite it"
                )
    return warnings


def save_state(root: Path, state: dict[str, Any]) -> None:
    path = state_path(root)
    state["updated_at"] = now()
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".state-", delete=False
    )
    temporary = Path(handle.name)
    try:
        with handle:
            json.dump(state, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def awaiting_sources_text(lay: Layout) -> str:
    if lay.legacy:
        return f"Use the project description or sources already available; collect only missing initial inputs. Unless the user opted out with set-source-strategy --mode external, invite them to drop or copy source files themselves anywhere in {lay.sources}/, organized freely in subdirectories, or to provide Google links (source_workspace.py add-link). {lay.sources}/ belongs to the user: never write, move, rename, or delete anything in it. Then run source_workspace.py sync-sources, which indexes every document in {lay.managed_sources}/index.json and refreshes the Markdown copies; read the copies first and cite the originals."
    return (
        "Use the project description or sources already available; collect only missing initial inputs. "
        f"Unless the user opted out with set-source-strategy --mode external, ask for the initial documents: "
        f"the user may drop them in {lay.sources}/init, give the path of a file to copy there "
        "(source_intake.py copy-in --to init --confirmed; an attachment that answers the request is the agreement), "
        "or provide Google links (source_workspace.py add-link). "
        f"{lay.sources}/ belongs to the user: only source_intake.py creates folders there, copies a file whose path the user gave, "
        "or moves something with the user's agreement; it never modifies, overwrites or deletes. "
        "Never recreate a file that exists only in the conversation: ask for the original. "
        f"Then run source_workspace.py sync-sources, which indexes every document in {lay.managed_sources}/index.json "
        "and refreshes the Markdown copies; read the copies first and cite the originals."
    )


def next_action(state: dict[str, Any], lay: Layout) -> str:
    phase = state["phase"]
    canvas = lay.working_file(CANVAS)
    backlog = lay.working_file("product-backlog")
    if phase == "awaiting_framing_answers":
        iteration = state["framing"]["active_iteration"]
        pending = iteration["questions_pending"]
        if pending == 0:
            return (
                "All presented questions are accounted for. Close the question batch; "
                "do not open or record another iteration yet."
            )
        return (
            "Read the currently unanswered business questions in the Questions section "
            f"of {canvas} and present or resume exactly those "
            f"existing questions ({pending} pending) without inventing new ones. Wait for "
            "answers or an explicit deferral, update the Canvas only from answers actually "
            "received, and record only the corresponding counts. Do not open or record a "
            "new iteration while this batch is pending. A conversation change or technical "
            "transition request is neither an answer nor a deferral. Exclude explicitly "
            "deferred questions from the active subset; reconcile it with the pending "
            "count before recording answers."
        )
    return {
        "awaiting_stage": "Record project-framing when the user already explicitly selected framing; otherwise recommend it and ask for the missing stage choice.",
        "awaiting_delivery": "Reuse an explicit formats choice already supplied; otherwise ask which formats to produce besides the Markdown, which is always produced: none, Word, Google Docs or both, and announce « Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle. » in the user's language. Never ask for a template.",
        "awaiting_sources": awaiting_sources_text(lay),
        "framing_iterations": "Open one framing iteration before analyzing sources or changing the working Canvas.",
        "framing_iteration_preparation": f"Use project-framing to analyze the available information, update {canvas}, identify every necessary decision question, present the complete non-duplicated batch to the user, then record the number actually presented.",
        "framing_iteration_completion": "Update the Canvas from the recorded answers, keep unresolved or explicitly deferred questions visible as appropriate, then complete the active iteration and choose another iteration or Canvas review.",
        "framing_recovery": f"This migrated framing state is ambiguous. Read the Questions section of {canvas} without changing or duplicating it, then explicitly recover the existing presented batch with its observed count or confirm that a new iteration may be prepared. Do not infer answers, deferrals, or pending counts from legacy counters.",
        "awaiting_canvas_approval": "Link the saved Project Canvas, summarize material changes, remaining blockers, and separate downstream readiness, then ask for approval or continue framing iterations.",
        "awaiting_document": awaiting_document_text(lay),
        "complete": f"Report the completed framing delivery and preserve the state file. {canvas_document_text(lay)}Use the Canvas readiness to recommend the next useful action; functional-design is directly callable with a validated ready Canvas, not a guided transition. When the next step starts and canvas_freeze.frozen is null, ask whether to freeze the Canvas (recommended once the client has validated it) and record the answer with set-canvas-freeze. A frozen Canvas changes only on the user's express request or an accepted proposal; scope then evolves in {backlog}. Do not claim that the whole project is complete.",
    }[phase]


def awaiting_document_text(lay: Layout) -> str:
    """The delivery of the formats chosen besides the Markdown; a project not migrated records no member."""
    record = "" if lay.legacy else (
        "record each delivered format as a member with document_state.py record --deliverable project-canvas "
        "--member <docx|google-docs>, "
    )
    return (
        "Use document-project-canvas for each recorded format besides the Markdown (Word, Google Docs), "
        f"verify each native result, {record}then record the delivery with workflow.py complete-document."
    )


def canvas_document_text(lay: Layout) -> str:
    """Where the Markdown document of the Canvas stands in the complete phase."""
    if lay.legacy:
        return (
            "In this project not migrated, the Markdown document of the Canvas is produced "
            "only on the user's request, as in 1.0.0. "
        )
    return (
        "After each approval or update of the Canvas, project-framing hands it over to "
        f"document-project-canvas, which updates the Markdown document {lay.document_file(CANVAS)} "
        "in this phase too, without changing the state. "
    )


def require_phase(state: dict[str, Any], expected: str) -> None:
    if state["phase"] != expected:
        raise WorkflowError(
            f"transition requires phase {expected}; current phase is {state['phase']}"
        )


def append_event(state: dict[str, Any], event: str) -> None:
    state["history"].append({"event": event, "at": now()})


def start(root: Path, confirmed: bool, use_existing: bool = False) -> tuple[dict[str, Any], str | None]:
    """Start or resume the workflow; return the state and the `sources/` layout.

    The layout (`ok`, `missing`, `legacy`, or None for a 1.0.0 project) is
    reported to the caller only and never stored in the state file.
    """
    if not confirmed:
        raise WorkflowError("explicit user confirmation is required")
    lay = project_paths.layout(root)
    path = root / lay.workspace / STATE_NAME
    if path.exists():
        # Resume unchanged; a recorded opt-out from the source folder stays respected.
        initialize_workspace(root, sources=False)
        state = load_state(root)
        if lay.legacy:
            return state, None
        import source_intake

        if state["source_workspace"]["mode"] != "external":
            source_intake.ensure_layout(root)
        return state, source_intake.layout_status(root)["layout"]
    result = initialize_workspace(root, use_existing=use_existing)
    timestamp = now()
    state: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "phase": "awaiting_stage",
        "consent": {"confirmed": True, "confirmed_at": timestamp},
        "stage": None,
        "delivery": {
            "markdown_path": lay.working_file(CANVAS),
            "additional_format": None,
            "template_mode": None,
            "template_reference": None,
        },
        "inputs": {"description_provided": False, "documents_provided": False},
        "source_workspace": centralized_source_workspace(lay),
        "framing": {
            "iterations": [],
            "active_iteration": None,
            "canvas_approved": False,
        },
        "document": {"file": None, "url": None},
        "canvas_freeze": undecided_canvas_freeze(),
        "history": [{"event": "workflow_started", "at": timestamp}],
        "created_at": timestamp,
        "updated_at": timestamp,
    }
    save_state(root, state)
    return state, result["sources_layout"]


def select_stage(state: dict[str, Any], stage: str) -> None:
    require_phase(state, "awaiting_stage")
    if stage != "project-framing":
        raise WorkflowError(f"stage is not supported by the guided workflow: {stage}")
    state["stage"] = stage
    state["phase"] = "awaiting_delivery"
    append_event(state, "stage_selected")


FORMAT_NAMES = ("docx", "google-docs")


def parse_formats(value: str) -> list[str]:
    """`none`, `docx`, `google-docs` or both, comma separated, spaces tolerated."""
    names = [item.strip() for item in value.split(",")]
    if names == ["none"]:
        return []
    if any(name not in FORMAT_NAMES for name in names):
        raise WorkflowError(
            "--formats takes none, docx, google-docs or docx,google-docs "
            "('none' cannot be combined)"
        )
    return [name for name in FORMAT_NAMES if name in names]


def external_formats(root: Path, state: dict[str, Any]) -> list[str]:
    """Canvas formats other than Markdown: the registry, else a 2.0.0 state's choice."""
    recorded = document_state.formats(root, CANVAS)["formats"]
    if recorded is not None:
        return [name for name in recorded if name != "markdown"]
    older = state["delivery"].get("additional_format")
    return [older] if older is not None else []


def set_delivery(root: Path, state: dict[str, Any], chosen: list[str]) -> None:
    require_phase(state, "awaiting_delivery")
    if project_paths.layout(root).legacy:
        if len(chosen) > 1:
            raise WorkflowError(
                "Word and Google Docs together need the 2.0.0 layout: migrate the "
                "project first (layout_migration.py migrate-layout)"
            )
        state["delivery"]["additional_format"] = chosen[0] if chosen else None
    else:
        document_state.set_formats(root, CANVAS, chosen)
    state["phase"] = "awaiting_sources"
    append_event(state, "delivery_selected")


def set_source_strategy(
    root: Path, state: dict[str, Any], mode: str, confirmed: bool
) -> None:
    """Optionally opt out of, or back into, the default source workspace."""
    require_phase(state, "awaiting_sources")
    lay = project_paths.layout(root)
    if mode == "centralized":
        if not confirmed:
            raise WorkflowError(
                f"explicit confirmation is required to create or reuse {lay.sources}"
            )
        initialize_source_workspace(root)
        state["source_workspace"] = centralized_source_workspace(lay)
        append_event(state, "source_workspace_initialized")
    else:
        # The existing source directory is kept; nothing is ever deleted.
        state["source_workspace"] = {
            "mode": "external",
            "path": None,
            "gitignored": False,
        }
        append_event(state, "external_sources_selected")


def confirm_inputs(state: dict[str, Any], description: bool, documents: bool) -> None:
    require_phase(state, "awaiting_sources")
    if not description and not documents:
        raise WorkflowError("a project description, source documents, or both are required")
    state["inputs"] = {
        "description_provided": description,
        "documents_provided": documents,
    }
    state["phase"] = "framing_iterations"
    append_event(state, "inputs_confirmed")


def open_iteration(state: dict[str, Any]) -> None:
    require_phase(state, "framing_iterations")
    if state["framing"].get("active_iteration") is not None:
        raise WorkflowError("a framing iteration is already active")
    timestamp = now()
    state["framing"]["active_iteration"] = {
        "number": len(state["framing"]["iterations"]) + 1,
        "status": "preparing",
        "questions_asked": None,
        "answers_received": 0,
        "questions_deferred": 0,
        "questions_pending": None,
        "opened_at": timestamp,
    }
    state["phase"] = "framing_iteration_preparation"
    append_event(state, "framing_iteration_opened")


def active_iteration(state: dict[str, Any]) -> dict[str, Any]:
    iteration = state["framing"].get("active_iteration")
    if not isinstance(iteration, dict):
        raise WorkflowError("no framing iteration is active")
    return iteration


def present_questions(state: dict[str, Any], questions: int) -> None:
    require_phase(state, "framing_iteration_preparation")
    if questions < 0:
        raise WorkflowError("questions asked must be zero or greater")
    iteration = active_iteration(state)
    iteration.update(
        {
            "status": "awaiting_answers" if questions else "question_batch_closed",
            "questions_asked": questions,
            "questions_pending": questions,
            "presented_at": now(),
        }
    )
    if questions:
        state["phase"] = "awaiting_framing_answers"
        append_event(state, "framing_questions_presented")
    else:
        iteration["batch_closed_at"] = now()
        state["phase"] = "framing_iteration_completion"
        append_event(state, "framing_question_batch_empty")


def record_answers(state: dict[str, Any], answers: int) -> None:
    require_phase(state, "awaiting_framing_answers")
    if answers < 1:
        raise WorkflowError("answers received must be greater than zero")
    iteration = active_iteration(state)
    if answers > iteration["questions_pending"]:
        raise WorkflowError("answers received cannot exceed pending questions")
    iteration["answers_received"] += answers
    iteration["questions_pending"] -= answers
    append_event(state, "framing_answers_recorded")


def defer_questions(state: dict[str, Any], questions: int, confirmed: bool) -> None:
    require_phase(state, "awaiting_framing_answers")
    if not confirmed:
        raise WorkflowError("explicit user deferral is required")
    if questions < 1:
        raise WorkflowError("questions deferred must be greater than zero")
    iteration = active_iteration(state)
    if questions > iteration["questions_pending"]:
        raise WorkflowError("questions deferred cannot exceed pending questions")
    iteration["questions_deferred"] += questions
    iteration["questions_pending"] -= questions
    append_event(state, "framing_questions_deferred")


def close_question_batch(state: dict[str, Any]) -> None:
    require_phase(state, "awaiting_framing_answers")
    iteration = active_iteration(state)
    if iteration["questions_pending"] != 0:
        raise WorkflowError(
            "cannot close question batch while questions remain unanswered or not deferred"
        )
    if (
        iteration["answers_received"] + iteration["questions_deferred"]
        != iteration["questions_asked"]
    ):
        raise WorkflowError("answer and deferral counts do not cover the presented questions")
    iteration["status"] = "question_batch_closed"
    iteration["batch_closed_at"] = now()
    state["phase"] = "framing_iteration_completion"
    append_event(state, "framing_question_batch_closed")


def complete_iteration(state: dict[str, Any], ready_for_review: bool) -> None:
    require_phase(state, "framing_iteration_completion")
    iteration = active_iteration(state)
    iteration["status"] = "completed"
    iteration["ready_for_review"] = ready_for_review
    iteration["completed_at"] = now()
    state["framing"]["iterations"].append(iteration)
    state["framing"]["active_iteration"] = None
    state["phase"] = (
        "awaiting_canvas_approval" if ready_for_review else "framing_iterations"
    )
    append_event(state, "framing_iteration_completed")


def resolve_framing_recovery(
    state: dict[str, Any], mode: str, questions: int | None, confirmed: bool
) -> None:
    require_phase(state, "framing_recovery")
    if not confirmed:
        raise WorkflowError("explicit recovery confirmation is required")
    if mode == "pending-questions":
        if questions is None or questions < 1:
            raise WorkflowError("pending-question recovery requires a positive observed count")
        timestamp = now()
        state["framing"]["active_iteration"] = {
            "number": len(state["framing"]["iterations"]) + 1,
            "status": "awaiting_answers",
            "questions_asked": questions,
            "answers_received": 0,
            "questions_deferred": 0,
            "questions_pending": questions,
            "opened_at": timestamp,
            "presented_at": timestamp,
            "recovered_from_legacy_state": True,
        }
        state["phase"] = "awaiting_framing_answers"
        append_event(state, "legacy_question_batch_recovered")
    else:
        if questions is not None:
            raise WorkflowError("new-iteration recovery does not accept a question count")
        state["phase"] = "framing_iterations"
        append_event(state, "legacy_framing_recovery_resolved")
    state["framing"].pop("recovery", None)


def continue_framing(state: dict[str, Any]) -> None:
    require_phase(state, "awaiting_canvas_approval")
    state["phase"] = "framing_iterations"
    append_event(state, "canvas_review_deferred")


def approve_canvas(root: Path, state: dict[str, Any], confirmed: bool) -> None:
    require_phase(state, "awaiting_canvas_approval")
    if not confirmed:
        raise WorkflowError("explicit Canvas approval is required")
    lay = project_paths.layout(root)
    canvas = root / lay.working_file(CANVAS)
    if not canvas.is_file() or not canvas.read_text(encoding="utf-8").strip():
        raise WorkflowError(f"a non-empty {lay.working_file(CANVAS)} is required")
    state["framing"]["canvas_approved"] = True
    state["framing"]["canvas_path"] = lay.working_file(CANVAS)
    state["phase"] = (
        "awaiting_document"
        if external_formats(root, state)
        else "complete"
    )
    append_event(state, "canvas_approved")


def set_canvas_freeze(state: dict[str, Any], decision: str, confirmed: bool) -> None:
    """Record whether the approved Canvas is frozen; never changes the phase."""
    if not state["framing"].get("canvas_approved"):
        raise WorkflowError("the Canvas must be approved before it can be frozen")
    if not confirmed:
        raise WorkflowError("an explicit user decision is required to freeze or unfreeze the Canvas")
    frozen = decision == "frozen"
    state["canvas_freeze"] = {"frozen": frozen, "decided_at": now()}
    append_event(state, "canvas_frozen" if frozen else "canvas_unfrozen")


def validate_docx(path: Path) -> None:
    """Check basic Word package structure; native visual QA remains required."""
    try:
        with ZipFile(path) as package:
            content_types = ElementTree.fromstring(package.read("[Content_Types].xml"))
            document = ElementTree.fromstring(package.read("word/document.xml"))
        namespace = "http://schemas.openxmlformats.org/package/2006/content-types"
        main_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
        if content_types.tag != f"{{{namespace}}}Types" or not any(
            item.get("PartName") == "/word/document.xml"
            and item.get("ContentType") == main_type
            for item in content_types.findall(f"{{{namespace}}}Override")
        ):
            raise ValueError("missing Word main-document content type")
        # Accept both transitional and strict OOXML Word namespaces.
        word_namespaces = (
            "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
            "http://purl.oclc.org/ooxml/wordprocessingml/main",
        )
        if not any(
            document.tag == f"{{{namespace}}}document"
            and document.find(f"{{{namespace}}}body") is not None
            for namespace in word_namespaces
        ):
            raise ValueError("missing Word document body")
    except (OSError, BadZipFile, KeyError, ElementTree.ParseError, ValueError,
            RuntimeError, NotImplementedError) as error:
        raise WorkflowError(
            "Word delivery requires a readable OOXML .docx package with a document body"
        ) from error


def complete_document(
    root: Path, state: dict[str, Any], document_file: str | None,
    document_url: str | None
) -> None:
    require_phase(state, "awaiting_document")
    chosen = external_formats(root, state)
    if not chosen:
        raise WorkflowError("no external document is configured")
    if document_file and "docx" not in chosen:
        raise WorkflowError("Word was not chosen for the Canvas")
    if document_url and "google-docs" not in chosen:
        raise WorkflowError("Google Docs was not chosen for the Canvas")
    if not document_file and not document_url:
        if "docx" in chosen and "google-docs" not in chosen:
            raise WorkflowError("Word delivery requires --document-file")
        if "google-docs" in chosen and "docx" not in chosen:
            raise WorkflowError("Google Docs delivery requires a native document URL")
        raise WorkflowError("give --document-file and/or --document-url")
    recorded: dict[str, str] = {}
    if document_file:
        path = local_path(root, document_file).resolve()
        if not path.is_file() or path.suffix.lower() != ".docx":
            raise WorkflowError("Word delivery must reference an existing .docx file")
        folder = project_paths.layout(root).document_dir(CANVAS)
        try:
            relative = path.relative_to((root / folder).resolve())
        except ValueError as error:
            raise WorkflowError(
                f"Word delivery must be stored under {folder}"
            ) from error
        validate_docx(path)
        recorded["file"] = (Path(folder) / relative).as_posix()
    if document_url:
        if not document_url.startswith("https://docs.google.com/document/"):
            raise WorkflowError("Google Docs delivery requires a native document URL")
        recorded["url"] = document_url
    state["document"].update(recorded)
    missing = (
        ("docx" in chosen and not state["document"].get("file"))
        or ("google-docs" in chosen and not state["document"].get("url"))
    )
    if not missing:
        state["phase"] = "complete"
        append_event(state, "document_delivered")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    def command(name: str) -> argparse.ArgumentParser:
        child = subparsers.add_parser(name)
        child.add_argument(
            "--project-root",
            help="defaults to the nearest folder holding .project-design/ (or _project-design/), else the Git root",
        )
        return child

    command("status")
    start_parser = command("start")
    start_parser.add_argument("--confirmed", action="store_true")
    start_parser.add_argument(
        "--use-existing",
        action="store_true",
        help="the user agreed to use an existing non-empty sources/ or documents/ as it is",
    )
    stage_parser = command("select-stage")
    stage_parser.add_argument("--stage", required=True)
    delivery_parser = command("set-delivery")
    delivery_parser.add_argument(
        "--formats", required=True,
        help="Canvas formats besides the Markdown: none, docx, google-docs or docx,google-docs",
    )
    input_parser = command("confirm-inputs")
    input_parser.add_argument("--description-provided", action="store_true")
    input_parser.add_argument("--documents-provided", action="store_true")
    source_parser = command("set-source-strategy")
    source_parser.add_argument("--mode", choices=("external", "centralized"), required=True)
    source_parser.add_argument("--confirmed", action="store_true")
    command("open-iteration")
    question_parser = command("present-questions")
    question_parser.add_argument("--questions-asked", type=int, required=True)
    answer_parser = command("record-answers")
    answer_parser.add_argument("--answers-received", type=int, required=True)
    defer_parser = command("defer-questions")
    defer_parser.add_argument("--questions-deferred", type=int, required=True)
    defer_parser.add_argument("--confirmed", action="store_true")
    command("close-question-batch")
    completion_parser = command("complete-iteration")
    completion_parser.add_argument("--ready-for-review", action="store_true")
    recovery_parser = command("resolve-framing-recovery")
    recovery_parser.add_argument(
        "--mode", choices=("pending-questions", "new-iteration"), required=True
    )
    recovery_parser.add_argument("--questions-asked", type=int)
    recovery_parser.add_argument("--confirmed", action="store_true")
    command("continue-framing")
    approval_parser = command("approve-canvas")
    approval_parser.add_argument("--confirmed", action="store_true")
    freeze_parser = command("set-canvas-freeze")
    freeze_parser.add_argument("--decision", choices=("frozen", "editable"), required=True)
    freeze_parser.add_argument("--confirmed", action="store_true")
    document_parser = command("complete-document")
    document_parser.add_argument("--document-file")
    document_parser.add_argument("--document-url")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        root = resolve_project_root(args.project_root)
        lay = project_paths.layout(root)
        sources_layout = None
        if args.command == "start":
            state, sources_layout = start(root, args.confirmed, args.use_existing)
        else:
            state = load_state(root)
            if args.command == "select-stage":
                select_stage(state, args.stage)
            elif args.command == "set-delivery":
                set_delivery(root, state, parse_formats(args.formats))
            elif args.command == "confirm-inputs":
                confirm_inputs(
                    state, args.description_provided, args.documents_provided
                )
            elif args.command == "set-source-strategy":
                set_source_strategy(root, state, args.mode, args.confirmed)
            elif args.command == "open-iteration":
                open_iteration(state)
            elif args.command == "present-questions":
                present_questions(state, args.questions_asked)
            elif args.command == "record-answers":
                record_answers(state, args.answers_received)
            elif args.command == "defer-questions":
                defer_questions(state, args.questions_deferred, args.confirmed)
            elif args.command == "close-question-batch":
                close_question_batch(state)
            elif args.command == "complete-iteration":
                complete_iteration(state, args.ready_for_review)
            elif args.command == "resolve-framing-recovery":
                resolve_framing_recovery(
                    state, args.mode, args.questions_asked, args.confirmed
                )
            elif args.command == "continue-framing":
                continue_framing(state)
            elif args.command == "approve-canvas":
                approve_canvas(root, state, args.confirmed)
            elif args.command == "set-canvas-freeze":
                set_canvas_freeze(state, args.decision, args.confirmed)
            elif args.command == "complete-document":
                complete_document(root, state, args.document_file, args.document_url)
            if args.command != "status":
                save_state(root, state)
        emit(
            "ok", phase=state["phase"], next_action=next_action(state, lay), state=state,
            warnings=state_warnings(root, state), plugin_version=PLUGIN_VERSION,
            **({"sources_layout": sources_layout} if args.command == "start" else {}),
        )
        return 0
    except (WorkflowError, WorkspaceError, OSError) as error:
        emit("error", error=str(error))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
