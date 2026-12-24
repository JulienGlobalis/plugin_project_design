from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
BUNDLE = REPOSITORY_ROOT / "plugins/project-design"
sys.path.insert(0, str(BUNDLE / "skills/project-design/scripts"))

from plugin_version import PLUGIN_VERSION, parse_version  # noqa: E402


class PluginVersionTests(unittest.TestCase):
    def test_constant_matches_both_manifests(self) -> None:
        claude = json.loads((BUNDLE / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        codex = json.loads((BUNDLE / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude["version"], PLUGIN_VERSION)
        self.assertEqual(codex["version"].split("+", 1)[0], PLUGIN_VERSION)

    def test_plugin_is_version_2_1_0(self) -> None:
        self.assertEqual(PLUGIN_VERSION, "2.1.0")

    def test_versions_compare_numerically(self) -> None:
        self.assertGreater(parse_version("0.10.0"), parse_version("0.9.1"))
        self.assertEqual(parse_version("0.8.0+codex.20261216"), (0, 8, 0))


if __name__ == "__main__":
    unittest.main()
