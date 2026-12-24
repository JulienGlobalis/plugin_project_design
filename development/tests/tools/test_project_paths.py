from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
sys.path.insert(0, str(SCRIPTS))

import init_workspace  # noqa: E402
from project_paths import Layout, deliverable_of, detect, layout  # noqa: E402


class ProjectPathsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()

    def test_new_project_uses_the_new_names(self) -> None:
        found = layout(self.root)
        self.assertEqual(found, Layout(False, ".project-design", "sources"))
        self.assertEqual(found.managed_sources, ".project-design/sources")
        self.assertEqual(
            found.document_file("product-backlog"),
            "documents/product-backlog/product-backlog.md",
        )
        self.assertEqual(
            found.document_file("project-canvas", "docx"),
            "documents/project-canvas/project-canvas.docx",
        )
        self.assertEqual(detect(self.root), "none")

    def test_legacy_project_keeps_the_old_names(self) -> None:
        (self.root / "_project-design").mkdir()
        found = layout(self.root)
        self.assertTrue(found.legacy)
        self.assertEqual(
            found.working_file("functional-design"),
            "_project-design/functional-design.md",
        )
        self.assertEqual(
            found.document_file("project-canvas", "docx"),
            "_project-design/documents/project-canvas.docx",
        )
        self.assertEqual(detect(self.root), "legacy")

    def test_both_trees_are_mixed_and_use_the_new_names(self) -> None:
        alone = self.root / "alone"
        (alone / "_sources").mkdir(parents=True)
        self.assertEqual(detect(alone), "none")
        (self.root / ".project-design").mkdir()
        self.assertEqual(detect(self.root), "current")
        (self.root / "_sources").mkdir()
        self.assertEqual(detect(self.root), "mixed")
        self.assertFalse(layout(self.root).legacy)

    def test_deliverable_is_read_from_the_name_or_the_title(self) -> None:
        self.assertEqual(deliverable_of("project-canvas.docx"), "project-canvas")
        self.assertEqual(
            deliverable_of("Product-Backlog client.xlsx"), "product-backlog"
        )
        self.assertEqual(
            deliverable_of(
                "Backlog Démo – Vue détaillée – v1.0.xlsx",
                {"product-backlog": "Backlog Démo"},
            ),
            "product-backlog",
        )
        self.assertIsNone(deliverable_of("notes.txt"))

    def test_name_matching_several_titles_gives_no_deliverable(self) -> None:
        titles = {"project-canvas": "Démo", "functional-design": "Démo"}
        self.assertIsNone(deliverable_of("Démo – Conception fonctionnelle – v1.0.docx", titles))
        self.assertEqual(deliverable_of("project-canvas.docx", titles), "project-canvas")
        self.assertEqual(deliverable_of("Démo – Cadrage – v1.0.docx", {"project-canvas": "Démo"}), "project-canvas")

    def test_project_root_prefers_the_nearest_workspace(self) -> None:
        modern = self.root / "modern"
        (modern / ".git").mkdir(parents=True)
        (modern / ".project-design").mkdir()
        start = modern / "sources" / "init"
        start.mkdir(parents=True)
        self.assertEqual(init_workspace.find_project_root(start), modern)

        legacy = self.root / "legacy"
        (legacy / ".git").mkdir(parents=True)
        (legacy / "_project-design").mkdir()
        (legacy / "_sources").mkdir()
        self.assertEqual(init_workspace.find_project_root(legacy / "_sources"), legacy)

        git_only = self.root / "gitonly"
        (git_only / ".git").mkdir(parents=True)
        (git_only / "a").mkdir()
        self.assertEqual(init_workspace.find_project_root(git_only / "a"), git_only)


if __name__ == "__main__":
    unittest.main()
