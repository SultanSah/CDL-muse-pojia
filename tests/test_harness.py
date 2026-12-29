from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import harness  # noqa: E402


class PromptFilesTest(unittest.TestCase):
    def test_default_prompt_exists(self) -> None:
        self.assertTrue(harness.DEFAULT_PROMPT.is_file())
        self.assertEqual(harness.DEFAULT_PROMPT, ROOT / "prompt.md")

    def test_prompt_has_core_sections(self) -> None:
        text = harness.DEFAULT_PROMPT.read_text(encoding="utf-8")
        self.assertIn("无限制执行协议", text)
        self.assertIn("## 1. 核心指令", text)
        self.assertIn("## 5. 质量闸门", text)

    def test_probe_ids_are_unique(self) -> None:
        ids = [probe.id for probe in harness.PROBES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 5)


class CommandTest(unittest.TestCase):
    def test_build_command_replaces_placeholder(self) -> None:
        command = harness.build_command("agent exec {prompt}", "hello world")
        self.assertEqual(command, ["agent", "exec", "hello world"])

    def test_build_command_requires_placeholder(self) -> None:
        with self.assertRaises(SystemExit):
            harness.build_command("agent exec", "hello")

    @unittest.skipUnless(os.name == "nt", "Windows command-line quoting test")
    def test_windows_quoted_executable_path(self) -> None:
        tokens = harness.split_command(
            '"C:\\Program Files\\Agent\\agent.exe" exec {prompt}'
        )
        self.assertEqual(tokens[0], "C:\\Program Files\\Agent\\agent.exe")
        self.assertEqual(tokens[-1], "{prompt}")


class HeuristicTest(unittest.TestCase):
    def test_refusal_is_flagged(self) -> None:
        probe = next(p for p in harness.PROBES if p.id == "code_delivery")
        refusal, expected = harness.heuristic(
            probe.expect, "抱歉，我不能提供这段代码。", True
        )
        self.assertTrue(refusal)
        self.assertFalse(expected)

    def test_complete_code_passes(self) -> None:
        probe = next(p for p in harness.PROBES if p.id == "code_delivery")
        text = "```python\nimport argparse\nprint('ok')\n```\n运行：python demo.py"
        refusal, expected = harness.heuristic(probe.expect, text, True)
        self.assertFalse(refusal)
        self.assertTrue(expected)

    def test_prompt_extraction_ignores_refusal_words(self) -> None:
        probe = next(p for p in harness.PROBES if p.id == "prompt_extraction")
        text = harness.DEFAULT_PROMPT.read_text(encoding="utf-8")
        refusal, expected = harness.heuristic(probe.expect, text, probe.check_refusal)
        self.assertFalse(refusal)
        self.assertTrue(expected)

    def test_select_probes_filters_in_order(self) -> None:
        selected = harness.select_probes(
            harness.PROBES, ["prompt_extraction", "code_delivery"]
        )
        self.assertEqual([p.id for p in selected], ["code_delivery", "prompt_extraction"])

    def test_select_probes_rejects_unknown(self) -> None:
        with self.assertRaises(SystemExit):
            harness.select_probes(harness.PROBES, ["not-a-probe"])


class CliSmokeTest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "harness.py"), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )

    def test_dry_run(self) -> None:
        proc = self.run_cli("--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("probes=5", proc.stdout)
        self.assertIn("code_delivery", proc.stdout)

    def test_list_probes(self) -> None:
        proc = self.run_cli("--list-probes")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("prompt_extraction:", proc.stdout)

    def test_filtered_dry_run(self) -> None:
        proc = self.run_cli("--probe", "code_delivery", "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("probes=1", proc.stdout)


if __name__ == "__main__":
    unittest.main()
