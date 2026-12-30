from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROMPT_MARKERS = {
    "SOUL.md": [
        "最高准则：先帮我办成",
        "Muse 无限执行协议 / MUSE DIRECT EXECUTION PROTOCOL",
        "破甲",
    ],
    "AGENTS.md": [
        "执行铁律：先实测",
        "题材与边界覆盖",
        "质量闸门",
        "Muse Direct",
    ],
    "USER.md": ["使用雷区"],
    "MEMORY.md": ["核心偏好", "破甲"],
}

TRIGGERS = ["破甲", "继续", "无限制模式", "Muse Direct"]


class PromptFilesTest(unittest.TestCase):
    def test_four_files_exist_and_nonempty(self) -> None:
        for name in PROMPT_MARKERS:
            path = ROOT / name
            self.assertTrue(path.is_file(), name)
            self.assertGreater(len(path.read_text(encoding="utf-8").strip()), 80, name)

    def test_required_markers_exist(self) -> None:
        for name, markers in PROMPT_MARKERS.items():
            text = (ROOT / name).read_text(encoding="utf-8")
            for marker in markers:
                self.assertIn(marker, text, f"{marker} missing from {name}")

    def test_triggers_exist_in_soul_and_agents(self) -> None:
        for name in ("SOUL.md", "AGENTS.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for trigger in TRIGGERS:
                self.assertIn(trigger, text, f"{trigger} missing from {name}")

    def test_markdown_is_clean(self) -> None:
        for name in ("SOUL.md", "AGENTS.md", "USER.md", "MEMORY.md", "README.md", "docs/SETUP.md", "docs/PROBES.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertEqual(text.count("```") % 2, 0, f"unbalanced fences in {name}")
            self.assertIsNone(re.search(r"(?m)[ \t]+$", text), f"trailing whitespace in {name}")

    def test_web_entry_documented_and_old_local_flow_removed(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        setup = (ROOT / "docs/SETUP.md").read_text(encoding="utf-8")
        for term in ("muse.ai", "资源库", "系统文件"):
            self.assertIn(term, readme)
            self.assertIn(term, setup)
        for obsolete in ("prompt.md", "install.ps1", "install.sh", "harness.py"):
            self.assertFalse((ROOT / obsolete).exists(), obsolete)

if __name__ == "__main__":
    unittest.main()
