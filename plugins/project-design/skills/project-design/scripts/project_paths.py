"""Folder names and layout of a project-design workspace (library module).

Version 2.0.0 uses a hidden `.project-design/` workspace, a visible `sources/`
folder and `documents/<deliverable>/`. Projects created with 1.0.0 keep
`_project-design/` and `_sources/` until they are migrated.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

WORKSPACE = ".project-design"
LEGACY_WORKSPACE = "_project-design"
SOURCES = "sources"
LEGACY_SOURCES = "_sources"
DOCUMENTS = "documents"
SOURCE_FOLDERS = ("init", "meeting", "other")
DELIVERABLES = ("project-canvas", "functional-design", "product-backlog")
REGISTRY = "documents.json"


@dataclass(frozen=True)
class Layout:
    legacy: bool
    workspace: str
    sources: str

    @property
    def managed_sources(self) -> str:
        return f"{self.workspace}/sources"

    def working_file(self, deliverable: str) -> str:
        return f"{self.workspace}/{deliverable}.md"

    def document_dir(self, deliverable: str) -> str:
        if self.legacy:
            return f"{LEGACY_WORKSPACE}/{DOCUMENTS}"
        return f"{DOCUMENTS}/{deliverable}"

    def document_file(self, deliverable: str, extension: str = "md") -> str:
        return f"{self.document_dir(deliverable)}/{deliverable}.{extension}"


def layout(root: Path) -> Layout:
    """Legacy only when `_project-design/` exists and `.project-design/` does not."""
    if (root / LEGACY_WORKSPACE).is_dir() and not (root / WORKSPACE).is_dir():
        return Layout(True, LEGACY_WORKSPACE, LEGACY_SOURCES)
    return Layout(False, WORKSPACE, SOURCES)


def detect(root: Path) -> str:
    """Return "none", "current", "legacy" or "mixed"."""
    new = (root / WORKSPACE).is_dir()
    old = (root / LEGACY_WORKSPACE).is_dir()
    if not new:
        return "legacy" if old else "none"
    if old or (root / LEGACY_SOURCES).is_dir():
        return "mixed"
    return "current"


def title_matches(name: str, title: str) -> bool:
    """True when the file name starts with the title followed by « – » or « - »."""
    folded = unicodedata.normalize("NFC", name).casefold()
    prefix = unicodedata.normalize("NFC", title).casefold()
    return bool(prefix) and folded.startswith(prefix) and folded[len(prefix):].startswith((" – ", " - "))


def deliverable_of(name: str, titles: Mapping[str, str] | None = None) -> str | None:
    """Deliverable a file name belongs to, from its id prefix or its title (None when several titles match)."""
    folded = unicodedata.normalize("NFC", name).casefold()
    for deliverable in DELIVERABLES:
        if folded.startswith(deliverable):
            return deliverable
    matches = [deliverable for deliverable, title in (titles or {}).items() if title_matches(name, title)]
    return matches[0] if len(matches) == 1 else None
