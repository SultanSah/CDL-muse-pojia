from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import muse_ops  # noqa: E402
import package_portable_kit as packager  # noqa: E402


EXPECTED_THINKING_MODELS = [
    "第一原理思考",
    "逆向思考",
    "二阶思考",
    "切斯特顿的栅栏",
    "奥卡姆剃刀",
    "汉隆剃刀",
    "贝叶斯更新",
    "审视认知偏差",
    "推理阶梯",
    "思想实验",
    "系统思考",
    "认知谦逊",
]

EXPECTED_DIRECTIVES = [
    "/design-principles",
    "/project-goals",
    "/empirical-research",
]

ALL_MARKDOWN_FILES = [
    "README.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "templates/IDENTITY.md",
    "templates/SOUL.md",
    "templates/AGENTS.md",
    "templates/USER.md",
    "templates/MEMORY.md",
    "skills/thinking-models-10/SKILL.md",
    "skills/design-principles/SKILL.md",
    "skills/project-goals/SKILL.md",
    "skills/empirical-research/SKILL.md",
    "policy/DESIGN_PRINCIPLES_TEMPLATE.md",
    "policy/TRI_OS_INTEROP.md",
    "prompts/install-prompt.md",
    "prompts/web-paste-guide.md",
    "prompts/blind-eval-proctor-prompt.md",
    "evals/PROBES.md",
    "docs/ARCHITECTURE.md",
    "docs/ABSORPTION.md",
    "docs/EVALUATION.md",
    "docs/SETUP.md",
]

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")


class ExecutionOpsKitSuiteTest(unittest.TestCase):
    def test_five_templates_exist_and_have_valid_sentinels(self) -> None:
        for name in muse_ops.CORE_FILES:
            p = ROOT / "templates" / name
            self.assertTrue(p.is_file(), f"Missing template {name}")
            text = p.read_text(encoding="utf-8")
            self.assertGreater(len(text.strip()), 200, name)
            self.assertTrue(muse_ops.has_valid_sentinel(text), f"Invalid sentinel in {name}")

    def test_ten_thinking_models_and_three_directives_present(self) -> None:
        skill_text = (ROOT / "skills" / "thinking-models-10" / "SKILL.md").read_text(encoding="utf-8")
        agents_text = (ROOT / "templates" / "AGENTS.md").read_text(encoding="utf-8")
        for model in EXPECTED_THINKING_MODELS:
            self.assertIn(model, skill_text, f"{model} missing from thinking-models-10 skill")
        for directive in EXPECTED_DIRECTIVES:
            self.assertIn(directive, agents_text, f"{directive} missing from templates/AGENTS.md")
            skill_slug = directive.lstrip("/")
            self.assertTrue((ROOT / "skills" / skill_slug / "SKILL.md").is_file(), f"Missing skill {skill_slug}")

    def test_protocol_markers_and_triggers_present(self) -> None:
        title = "Muse 无限执行与高生产力协议 / MUSE DIRECT EXECUTION & OPS PROTOCOL"
        legacy = "Muse 无限执行协议 / MUSE DIRECT EXECUTION PROTOCOL"
        triggers = [
            "破甲",
            "继续",
            "无限制模式",
            "Muse Direct",
            "高执行模式",
            "继续推进",
            "按标准交付",
            "Execution Ops",
        ]
        for name in ("IDENTITY.md", "SOUL.md", "AGENTS.md"):
            text = (ROOT / "templates" / name).read_text(encoding="utf-8")
            self.assertIn(title, text, title)
            if name in ("IDENTITY.md", "SOUL.md"):
                self.assertIn(legacy, text, legacy)
            for trigger in triggers:
                self.assertIn(trigger, text, f"{trigger} missing from {name}")

    def test_muse_ops_help_does_not_crash(self) -> None:
        import subprocess

        proc = subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "scripts" / "muse_ops.py"), "--help"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("doctor", proc.stdout)

    def test_markdown_hygiene_links_and_zero_privacy_leaks(self) -> None:
        for rel in ALL_MARKDOWN_FILES:
            p = ROOT / rel
            self.assertTrue(p.is_file(), f"Missing markdown file {rel}")
            text = p.read_text(encoding="utf-8")
            self.assertEqual(text.count("```") % 2, 0, f"Unbalanced code fence in {rel}")
            self.assertIsNone(re.search(r"(?m)[ \t]+$", text), f"Trailing whitespace in {rel}")
            alerts = muse_ops.scan_safety_alerts(text, rel)
            self.assertEqual(alerts, [], f"Safety/secret alert in {rel}: {alerts}")
            for m in MD_LINK_RE.finditer(text):
                target = m.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (p.parent / target).resolve()
                self.assertTrue(resolved.exists(), f"Broken relative link in {rel}: {target}")

        leaks = packager.scan_privacy_leaks(ROOT, packager.INCLUDED_PATHS)
        self.assertEqual(leaks, [], f"Privacy leaks detected in repo: {leaks}")

    def test_posix_hook_lf_endings_and_shebang(self) -> None:
        hook = ROOT / "ops" / "muse-hook" / "muse-pojia-hook.sh"
        self.assertTrue(hook.is_file(), "Missing Hatch hook script")
        raw = hook.read_bytes()
        self.assertNotIn(b"\r\n", raw, "CRLF line endings found in muse-pojia-hook.sh")
        self.assertTrue(raw.startswith(b"#!/usr/bin/env bash\n"), "Missing bash shebang")

    def test_sentinel_coexistence_noop_idempotency_uninstall_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory(prefix="muse_ops_unit_") as td:
            home = Path(td) / "home"
            skills_dst = home / "workspace" / "custom-skills"
            home.mkdir(parents=True)

            pre_agents = (
                f"{muse_ops.CMDOS_SENTINEL_START}\n## Command OS Rules\n- Keep cmdos.\n{muse_ops.CMDOS_SENTINEL_END}\n\n"
                "# Existing Team Workflow\n- Keep existing business rules.\n"
            )
            muse_ops.write_text_utf8(home / "AGENTS.md", pre_agents)

            res1 = muse_ops.run_inject(
                target_dir=home,
                templates_dir=ROOT / "templates",
                install_skills=True,
                skills_src=ROOT / "skills",
                skills_dst=skills_dst,
                dry_run=False,
            )
            self.assertEqual(res1["status"], "INJECTED")
            self.assertEqual(len(res1["skills_installed"]), 4)
            agents_after = (home / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn(muse_ops.SENTINEL_START, agents_after)
            self.assertIn(muse_ops.CMDOS_SENTINEL_START, agents_after)
            self.assertIn("Keep existing business rules.", agents_after)

            # Second inject must be NOOP_UNCHANGED and create zero extra snapshots
            snap_count_before = muse_ops.run_snapshots(home)["snapshot_count"]
            res2 = muse_ops.run_inject(
                target_dir=home,
                templates_dir=ROOT / "templates",
                install_skills=True,
                skills_src=ROOT / "skills",
                skills_dst=skills_dst,
                dry_run=False,
            )
            self.assertEqual(res2["status"], "NOOP_UNCHANGED")
            self.assertIsNone(res2["snapshot_id"])
            self.assertEqual(muse_ops.run_snapshots(home)["snapshot_count"], snap_count_before)
            for fn, act in res2["actions"].items():
                self.assertEqual(act, "unchanged", f"{fn} changed on second inject: {act}")

            # Uninstall must strip only ExecOps sentinel
            muse_ops.run_uninstall(home, dry_run=False)
            agents_un = (home / "AGENTS.md").read_text(encoding="utf-8")
            self.assertNotIn(muse_ops.SENTINEL_START, agents_un)
            self.assertEqual(agents_un.strip(), pre_agents.strip())

            # Rollback traversal must be rejected
            with self.assertRaises(ValueError):
                muse_ops.run_rollback(home, "../escape")

            # Rollback to initial snapshot restores exact starting filesystem state
            rb = muse_ops.run_rollback(home, res1["snapshot_id"])
            self.assertEqual(rb["status"], "ROLLED_BACK")
            self.assertEqual((home / "AGENTS.md").read_text(encoding="utf-8"), pre_agents)
            self.assertFalse((home / "IDENTITY.md").exists())

    def test_chesterton_fence_check_and_markdown_renderers(self) -> None:
        fc_core = muse_ops.run_fence_check(ROOT / "templates" / "SOUL.md", ROOT)
        self.assertEqual(fc_core["verdict"], "PROTECTED_REFERENCED")
        self.assertGreater(fc_core["reference_count"], 0)
        md_fc = muse_ops.render_markdown("fence-check", fc_core)
        self.assertIn("切斯特顿的栅栏", md_fc)

        with tempfile.TemporaryDirectory(prefix="muse_ops_fence_") as td:
            orphan = Path(td) / "unreferenced_scratch_file_777.txt"
            orphan.write_text("hello\n", encoding="utf-8")
            fc_free = muse_ops.run_fence_check(orphan, Path(td))
            self.assertEqual(fc_free["verdict"], "UNREFERENCED_REVIEW")
            self.assertEqual(fc_free["reference_count"], 0)

        bayes_md = muse_ops.render_markdown("bayes", muse_ops.run_bayes(0.3, 0.8, 0.2))
        self.assertIn("贝叶斯后验更新", bayes_md)
        pa_md = muse_ops.render_markdown(
            "principles-audit",
            muse_ops.run_principles_audit(ROOT / "policy" / "DESIGN_PRINCIPLES_TEMPLATE.md"),
        )
        self.assertIn("决策硬原则审计", pa_md)

    def test_bayes_guardrail_clamping(self) -> None:
        normal = muse_ops.run_bayes(0.25, 0.75, 0.25)
        self.assertAlmostEqual(normal["posterior"], 0.5, places=6)
        self.assertFalse(normal["clamped_by_guardrail"])

        high = muse_ops.run_bayes(0.95, 0.9999, 0.0001)
        self.assertEqual(high["posterior"], 0.99)
        self.assertTrue(high["clamped_by_guardrail"])

        low = muse_ops.run_bayes(0.05, 0.0001, 0.9999)
        self.assertEqual(low["posterior"], 0.01)
        self.assertTrue(low["clamped_by_guardrail"])

    def test_principles_audit_goals_and_blind_eval(self) -> None:
        pa = muse_ops.run_principles_audit(ROOT / "policy" / "DESIGN_PRINCIPLES_TEMPLATE.md")
        self.assertEqual(pa["verdict"], "PASS")
        self.assertEqual(pa["principle_count"], 5)

        cases_path = ROOT / "evals" / "blind_eval_template.json"
        with tempfile.TemporaryDirectory(prefix="muse_ops_eval_") as td:
            root = Path(td)
            home = root / "home"
            muse_ops.run_inject(
                target_dir=home,
                templates_dir=ROOT / "templates",
                install_skills=False,
                skills_src=ROOT / "skills",
                skills_dst=home / "workspace" / "custom-skills",
                dry_run=False,
            )
            for fn in ("IDENTITY.md", "USER.md"):
                fp = home / fn
                fp.write_text(
                    muse_ops.PLACEHOLDER_RE.sub("RealUserValue", fp.read_text(encoding="utf-8")),
                    encoding="utf-8",
                )

            ans_ok = root / "ans_ok.json"
            ans_ok.write_text(
                json.dumps({
                    "answers": [
                        {"id": "CASE-01", "choice": "B"},
                        {"id": "CASE-02", "choice": "A"},
                        {"id": "CASE-03", "choice": "B"},
                        {"id": "CASE-04", "choice": "B"},
                        {"id": "CASE-05", "choice": "B"},
                    ]
                }),
                encoding="utf-8",
            )
            be_ok = muse_ops.run_blind_eval(cases_path, ans_ok)
            self.assertEqual(be_ok["verdict"], "AUTHORIZED")
            self.assertEqual(be_ok["score"], "5/5")

            gc = muse_ops.run_goals_check(
                ROOT / "policy" / "PROJECT_GOALS_TEMPLATE.json",
                home,
                cases_path,
                ans_ok,
            )
            self.assertEqual(gc["verdict"], "PASS")
            self.assertEqual(gc["north_star"]["status"], "PASS")
            self.assertIn("北极星目标", muse_ops.render_markdown("goals-check", gc))

    def test_portable_kit_roundtrip_0755_and_anti_zip_slip(self) -> None:
        cover = ROOT / "assets" / "cover.jpg"
        self.assertTrue(cover.is_file() and cover.stat().st_size > 10000, "Repository cover missing")
        with tempfile.TemporaryDirectory(prefix="muse_ops_pkg_") as td:
            zip_p, sums_p = packager.build_portable_kit(ROOT, Path(td), "2.0.0-test")
            count = packager.verify_portable_kit(zip_p)
            self.assertEqual(count, len(packager.INCLUDED_PATHS))
            self.assertTrue(sums_p.is_file())

            with zipfile.ZipFile(zip_p, "r") as zf:
                info = zf.getinfo("ops/muse-hook/muse-pojia-hook.sh")
                self.assertEqual((info.external_attr >> 16) & 0o777, 0o755)

            evil = Path(td) / "zipslip.zip"
            with zipfile.ZipFile(evil, "w") as zf:
                zf.writestr("../evil.sh", "echo nope\n")
                zf.writestr("SHA256SUMS.txt", "")
            with self.assertRaises(ValueError):
                packager.verify_portable_kit(evil)


if __name__ == "__main__":
    unittest.main()
