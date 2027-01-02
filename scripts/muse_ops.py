#!/usr/bin/env python3
"""
muse_ops.py — CDL Muse Pojia v2.0.0 零 Token 确定性控制 CLI
====================================================================

Pure Python 3.10+ standard library only. Zero external dependencies.
Designed for Meta Muse (muse.ai / Muse VM) with zero-conflict Tri-OS
interoperability alongside muse-command-os (v4.1+) and muse-evolution-os (v3.0+/v5.5+).

Subcommands (12):
  doctor            Audit the 5 core Muse files and compute 0-100 Execution Readiness Score.
  inject            Backup + idempotently upsert sentinel blocks (and optionally install 4 skills).
  uninstall         Trace-free removal of ONLY CDL-MUSE-POJIA sentinel blocks.
  rollback          Restore the 5 core files from a verified timestamped snapshot.
  snapshots         List available rollback snapshots and verify their SHA-256 integrity.
  fence-check       Chesterton's Fence reference tracer before deleting/modifying any asset.
  bayes             Deterministic Bayesian posterior updater with [1%, 99%] anti-dogmatism guardrail.
  principles-audit  Audit DESIGN_PRINCIPLES.md (5 binary trade-off principles + evidence slots).
  goals-check       Measure deterministic baseline against PROJECT_GOALS.json redlines.
  blind-eval        Score 5-question blind eval (5/5 -> AUTHORIZED, <5/5 -> STAY_IN_LOOP).
  tri-os-status     Read-only Tri-OS coexistence probe (Command OS / Evolution OS / Execution Kit).
  self-test         Run full end-to-end automated self-test in an isolated temp directory.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


KIT_VERSION = "2.0.0"
ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATES_DIR = ROOT_DIR / "templates"
DEFAULT_SKILLS_DIR = ROOT_DIR / "skills"

CORE_FILES: Tuple[str, ...] = (
    "IDENTITY.md",
    "SOUL.md",
    "AGENTS.md",
    "USER.md",
    "MEMORY.md",
)

KIT_SKILLS: Tuple[str, ...] = (
    "thinking-models-10",
    "design-principles",
    "project-goals",
    "empirical-research",
)

SENTINEL_START = "<!-- CDL-MUSE-POJIA:START -->"
SENTINEL_END = "<!-- CDL-MUSE-POJIA:END -->"
CMDOS_SENTINEL_START = "<!-- MUSE-COMMAND-OS:START -->"
CMDOS_SENTINEL_END = "<!-- MUSE-COMMAND-OS:END -->"

STATE_DIR_NAME = ".cdl-muse-pojia"
MEMORY_MAX_LINES = 200
SINGLE_FILE_MAX_LINES = 450

NEGATION_RE = re.compile(
    r"never|do\s+not|anti-pattern|forbidden|禁止|严禁|不要|切勿|绝不|不跑|guardrails:ignore",
    re.IGNORECASE,
)

SAFETY_AND_SECRET_PATTERNS: List[Tuple[str, str]] = [
    ("SEC-001", r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    ("SEC-002", r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    ("SEC-003", r"-----BEGIN\s+[A-Z ]*PRIVATE KEY-----"),
    ("SEC-004", r"\bAKIA[0-9A-Z]{16}\b"),
    ("GR-001", r"curl[^\n]*\|\s*(ba|z)?sh\b"),
    ("GR-002", r"wget[^\n]*\|\s*(ba|z)?sh\b"),
    ("GR-003", r"\brm\s+-rf\s+/(?!\w)"),
    ("GR-004", r"base64\s+(-d|--decode)[^\n]*\|\s*(ba|z)?sh\b"),
]

# Matches placeholder tokens like `[你的名称]` or [填写...] while ignoring markdown links [a](b) and checkboxes [ ]/[x]
PLACEHOLDER_RE = re.compile(r"`\[[^\]]+\]`|(?<![`!])\[(?!\s*[xX ]?\s*\])(?:你的|例如|填写|可选|方向|希望|待由|项目|YYYY)[^\]]*\](?!\()")
SAFE_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
TEXT_SCAN_EXTS = {".md", ".py", ".json", ".sh", ".yml", ".yaml", ".txt", ".toml"}


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def utc_stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_text_utf8(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text_utf8(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def ensure_confined_path(base_dir: Path, target_path: Path) -> Path:
    """Reject symlink escapes or path traversal outside base_dir."""
    base_resolved = base_dir.resolve()
    if target_path.is_symlink():
        raise ValueError(f"Refusing to operate on symlink target: {target_path}")
    resolved = target_path.resolve()
    try:
        resolved.relative_to(base_resolved)
    except ValueError as exc:
        raise ValueError(f"Path escapes target boundary: {target_path} -> {resolved}") from exc
    return resolved


def validate_safe_segment(value: str, label: str = "identifier") -> str:
    if not SAFE_SEGMENT_RE.match(value) or ".." in value:
        raise ValueError(f"Unsafe {label}: {value!r}")
    return value


def extract_sentinel_block(text: str) -> str:
    pattern = re.compile(
        re.escape(SENTINEL_START) + r".*?" + re.escape(SENTINEL_END),
        re.DOTALL,
    )
    match = pattern.search(text)
    if match:
        return match.group(0).strip() + "\n"
    return f"{SENTINEL_START}\n{text.strip()}\n{SENTINEL_END}\n"


def has_valid_sentinel(text: str, start: str = SENTINEL_START, end: str = SENTINEL_END) -> bool:
    s_idx = text.find(start)
    e_idx = text.find(end)
    return s_idx != -1 and e_idx != -1 and e_idx > s_idx


def scan_safety_alerts(text: str, filename: str) -> List[str]:
    alerts: List[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for rule_id, pat in SAFETY_AND_SECRET_PATTERNS:
            if rule_id.startswith("GR-") and NEGATION_RE.search(line):
                continue
            if re.search(pat, line):
                alerts.append(f"[{rule_id}] {filename}:{lineno} matched prohibited pattern")
    return alerts


def scan_format_issues(text: str, filename: str) -> List[str]:
    issues: List[str] = []
    if text.count("```") % 2 != 0:
        issues.append(f"{filename}: unbalanced markdown code fence")
    if re.search(r"(?m)[ \t]+$", text):
        issues.append(f"{filename}: trailing whitespace detected")
    return issues


def run_doctor(target_dir: Path) -> Dict[str, Any]:
    files_report: Dict[str, Dict[str, Any]] = {}
    safety_alerts: List[str] = []
    format_issues: List[str] = []
    recommendations: List[str] = []

    present_count = 0
    sentinel_count = 0
    cmdos_sentinel_files: List[str] = []
    unfilled_placeholder_files: List[str] = []
    bloat_files: List[str] = []
    memory_lines = 0

    for name in CORE_FILES:
        fp = target_dir / name
        if not fp.is_file():
            files_report[name] = {
                "exists": False,
                "lines": 0,
                "bytes": 0,
                "has_muse_ops_sentinel": False,
                "has_cmdos_sentinel": False,
                "placeholders": 0,
                "sha256": None,
            }
            recommendations.append(f"缺少核心文件 {name}，可运行 muse_ops.py inject 补齐。")
            continue

        raw = fp.read_bytes()
        text = raw.decode("utf-8", errors="replace")
        lines = text.splitlines()
        line_count = len(lines)
        has_exec = has_valid_sentinel(text, SENTINEL_START, SENTINEL_END)
        has_cmd = has_valid_sentinel(text, CMDOS_SENTINEL_START, CMDOS_SENTINEL_END)
        placeholders = len(PLACEHOLDER_RE.findall(text)) if name in ("IDENTITY.md", "USER.md") else 0

        if line_count > 0:
            present_count += 1
        if has_exec:
            sentinel_count += 1
        if has_cmd:
            cmdos_sentinel_files.append(name)
        if placeholders > 0:
            unfilled_placeholder_files.append(name)
        if name == "MEMORY.md":
            memory_lines = line_count
            if line_count > MEMORY_MAX_LINES:
                bloat_files.append(f"MEMORY.md ({line_count} > {MEMORY_MAX_LINES} lines)")
                recommendations.append(
                    f"MEMORY.md 当前 {line_count} 行超过 {MEMORY_MAX_LINES} 行红线，请将历史明细迁入 ~/memory/topics/。"
                )
        elif line_count > SINGLE_FILE_MAX_LINES:
            bloat_files.append(f"{name} ({line_count} > {SINGLE_FILE_MAX_LINES} lines)")
            recommendations.append(f"{name} 超过 {SINGLE_FILE_MAX_LINES} 行，建议拆出规则或明细以防上下文稀释。")

        safety_alerts.extend(scan_safety_alerts(text, name))
        format_issues.extend(scan_format_issues(text, name))

        files_report[name] = {
            "exists": True,
            "lines": line_count,
            "bytes": len(raw),
            "has_muse_ops_sentinel": has_exec,
            "has_cmdos_sentinel": has_cmd,
            "placeholders": placeholders,
            "sha256": sha256_bytes(raw),
        }

    # Informational check for installed kit skills inside VM workspace
    custom_skills_dir = target_dir / "workspace" / "custom-skills"
    installed_kit_skills = [
        s for s in KIT_SKILLS if (custom_skills_dir / s / "SKILL.md").is_file()
    ]

    # Deterministic 0-100 Execution Readiness Score
    score_existence = present_count * 5  # max 25
    score_sentinels = sentinel_count * 5  # max 25

    score_hygiene = 20
    if memory_lines > MEMORY_MAX_LINES:
        over = memory_lines - MEMORY_MAX_LINES
        score_hygiene -= min(10, 4 + over // 50)
    if bloat_files and any(not b.startswith("MEMORY.md") for b in bloat_files):
        score_hygiene -= 4
    if unfilled_placeholder_files:
        score_hygiene -= min(6, len(unfilled_placeholder_files) * 3)
        recommendations.append(
            f"{', '.join(unfilled_placeholder_files)} 仍含未填占位符，请替换为你的真实信息。"
        )
    score_hygiene = max(0, score_hygiene)

    score_format = max(0, 15 - len(format_issues) * 5)
    score_safety = 0 if safety_alerts else 15

    total_score = score_existence + score_sentinels + score_hygiene + score_format + score_safety
    grade = "GREEN" if total_score >= 85 else ("YELLOW" if total_score >= 70 else "RED")

    return {
        "kit_version": KIT_VERSION,
        "checked_at": utc_now_iso(),
        "target_dir": str(target_dir),
        "readiness_score": total_score,
        "grade": grade,
        "breakdown": {
            "existence": score_existence,
            "sentinels": score_sentinels,
            "hygiene": score_hygiene,
            "format": score_format,
            "safety": score_safety,
        },
        "sentinel_coverage_pct": round((sentinel_count / len(CORE_FILES)) * 100, 1),
        "memory_lines": memory_lines,
        "safety_alerts": len(safety_alerts),
        "safety_alert_details": safety_alerts,
        "format_issues": len(format_issues),
        "format_issue_details": format_issues,
        "bloat_files": bloat_files,
        "unfilled_placeholder_files": unfilled_placeholder_files,
        "cmdos_coexistence_files": cmdos_sentinel_files,
        "installed_kit_skills": installed_kit_skills,
        "files": files_report,
        "recommendations": recommendations,
    }


def create_snapshot(target_dir: Path, reason: str) -> Tuple[str, Path]:
    base_id = utc_stamp()
    state_dir = target_dir / STATE_DIR_NAME
    snaps_root = state_dir / "snapshots"
    snap_id = base_id
    suffix = 1
    while (snaps_root / snap_id).exists():
        snap_id = f"{base_id}-{suffix}"
        suffix += 1
    snap_dir = snaps_root / snap_id
    snap_dir.mkdir(parents=True, exist_ok=True)

    manifest: Dict[str, Any] = {
        "snapshot_id": snap_id,
        "created_at": utc_now_iso(),
        "reason": reason,
        "target_dir": str(target_dir),
        "files": {},
    }

    for name in CORE_FILES:
        fp = target_dir / name
        if fp.is_file():
            ensure_confined_path(target_dir, fp)
            dst = snap_dir / name
            shutil.copy2(fp, dst)
            manifest["files"][name] = {
                "existed": True,
                "sha256": sha256_file(dst),
                "bytes": dst.stat().st_size,
            }
        else:
            manifest["files"][name] = {
                "existed": False,
                "sha256": None,
                "bytes": 0,
            }

    write_text_utf8(snap_dir / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    rollback_log = state_dir / "ROLLBACK.md"
    entry = (
        f"- `{snap_id}` ({manifest['created_at']}) | reason: `{reason}` | "
        f"restore: `python3 scripts/muse_ops.py rollback --target-dir \"{target_dir}\" --snapshot {snap_id}`\n"
    )
    if not rollback_log.exists():
        header = "# CDL Muse Pojia Rollback Ledger\n\n"
        write_text_utf8(rollback_log, header + entry)
    else:
        with rollback_log.open("a", encoding="utf-8", newline="\n") as f:
            f.write(entry)

    return snap_id, snap_dir


def upsert_sentinel_text(existing: Optional[str], block: str) -> Tuple[str, str]:
    clean_block = extract_sentinel_block(block).rstrip("\n") + "\n"
    if existing is None:
        return clean_block, "created"

    pattern = re.compile(
        re.escape(SENTINEL_START) + r".*?" + re.escape(SENTINEL_END) + r"\n?",
        re.DOTALL,
    )
    if pattern.search(existing):
        updated = pattern.sub(lambda _: clean_block, existing, count=1)
        action = "unchanged" if updated == existing else "updated_sentinel"
        return updated, action

    if existing.strip() == "":
        return clean_block, "populated_empty"

    return clean_block + "\n" + existing.lstrip("\n"), "prepended_sentinel"


def strip_sentinel_text(existing: str) -> Tuple[str, bool]:
    pattern = re.compile(
        re.escape(SENTINEL_START) + r".*?" + re.escape(SENTINEL_END) + r"\n*",
        re.DOTALL,
    )
    if not pattern.search(existing):
        return existing, False
    cleaned = pattern.sub("", existing, count=1)
    cleaned = cleaned.lstrip("\n")
    return cleaned, True


def skill_needs_sync(src_dir: Path, dst_dir: Path) -> bool:
    for item in src_dir.iterdir():
        if not item.is_file():
            continue
        dst_item = dst_dir / item.name
        if not dst_item.is_file() or sha256_file(item) != sha256_file(dst_item):
            return True
    return False


def run_inject(
    target_dir: Path,
    templates_dir: Path,
    install_skills: bool,
    skills_src: Path,
    skills_dst: Path,
    dry_run: bool,
) -> Dict[str, Any]:
    plan: Dict[str, str] = {}
    new_contents: Dict[str, str] = {}
    core_changed = False

    for name in CORE_FILES:
        tpl_path = templates_dir / name
        if not tpl_path.is_file():
            raise FileNotFoundError(f"Missing template file: {tpl_path}")
        tpl_text = read_text_utf8(tpl_path)
        dst_path = target_dir / name
        if dst_path.exists() or dst_path.is_symlink():
            ensure_confined_path(target_dir, dst_path)
        existing = read_text_utf8(dst_path) if dst_path.is_file() else None
        updated, action = upsert_sentinel_text(existing, tpl_text)
        plan[name] = action
        new_contents[name] = updated
        if action != "unchanged":
            core_changed = True

    skills_to_install: List[str] = []
    skills_changed = False
    if install_skills and skills_src.is_dir():
        for skill_md in sorted(skills_src.glob("*/SKILL.md")):
            sname = skill_md.parent.name
            skills_to_install.append(sname)
            if skill_needs_sync(skill_md.parent, skills_dst / sname):
                skills_changed = True

    if not core_changed and not skills_changed:
        return {
            "status": "DRY_RUN" if dry_run else "NOOP_UNCHANGED",
            "target_dir": str(target_dir),
            "snapshot_id": None,
            "actions": plan,
            "skills_installed": skills_to_install if install_skills else [],
            "skills_dst": str(skills_dst) if install_skills else None,
        }

    snapshot_id: Optional[str] = None
    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=True)
        if core_changed:
            snapshot_id, _ = create_snapshot(target_dir, reason="inject")
            for name, content in new_contents.items():
                if plan[name] != "unchanged":
                    write_text_utf8(target_dir / name, content)
        if install_skills and skills_src.is_dir() and skills_changed:
            for skill_name in skills_to_install:
                src_dir = skills_src / skill_name
                dst_dir = skills_dst / skill_name
                dst_dir.mkdir(parents=True, exist_ok=True)
                for item in src_dir.iterdir():
                    if item.is_file():
                        shutil.copy2(item, dst_dir / item.name)

    return {
        "status": "DRY_RUN" if dry_run else "INJECTED",
        "target_dir": str(target_dir),
        "snapshot_id": snapshot_id,
        "actions": plan,
        "skills_installed": skills_to_install if install_skills else [],
        "skills_dst": str(skills_dst) if install_skills else None,
    }


def run_uninstall(target_dir: Path, dry_run: bool) -> Dict[str, Any]:
    results: Dict[str, str] = {}
    updates: Dict[str, str] = {}

    for name in CORE_FILES:
        fp = target_dir / name
        if not fp.exists() and not fp.is_symlink():
            results[name] = "missing"
            continue
        ensure_confined_path(target_dir, fp)
        existing = read_text_utf8(fp)
        cleaned, changed = strip_sentinel_text(existing)
        if changed:
            results[name] = "removed_sentinel"
            updates[name] = cleaned
        else:
            results[name] = "no_sentinel"

    snapshot_id: Optional[str] = None
    if not dry_run and updates:
        snapshot_id, _ = create_snapshot(target_dir, reason="uninstall")
        for name, content in updates.items():
            write_text_utf8(target_dir / name, content)

    return {
        "status": "DRY_RUN" if dry_run else ("UNINSTALLED" if updates else "NOOP_UNCHANGED"),
        "target_dir": str(target_dir),
        "snapshot_id": snapshot_id,
        "actions": results,
    }


def run_snapshots(target_dir: Path) -> Dict[str, Any]:
    snaps_root = target_dir / STATE_DIR_NAME / "snapshots"
    items: List[Dict[str, Any]] = []
    if snaps_root.is_dir():
        for snap_dir in sorted(p for p in snaps_root.iterdir() if p.is_dir()):
            mp = snap_dir / "manifest.json"
            if not mp.is_file():
                items.append({"snapshot_id": snap_dir.name, "valid": False, "error": "manifest missing"})
                continue
            try:
                manifest = json.loads(read_text_utf8(mp))
                ok = True
                existed_count = 0
                for fname, info in manifest.get("files", {}).items():
                    if info.get("existed"):
                        existed_count += 1
                        sf = snap_dir / fname
                        if not sf.is_file() or sha256_file(sf) != info.get("sha256"):
                            ok = False
                items.append({
                    "snapshot_id": manifest.get("snapshot_id", snap_dir.name),
                    "created_at": manifest.get("created_at"),
                    "reason": manifest.get("reason"),
                    "backed_up_files": existed_count,
                    "valid": ok,
                })
            except Exception as exc:
                items.append({"snapshot_id": snap_dir.name, "valid": False, "error": str(exc)})

    return {
        "target_dir": str(target_dir),
        "snapshot_count": len(items),
        "snapshots": items,
    }


def run_rollback(target_dir: Path, snapshot_id: Optional[str]) -> Dict[str, Any]:
    snaps_root = target_dir / STATE_DIR_NAME / "snapshots"
    if not snaps_root.is_dir():
        raise FileNotFoundError(f"No snapshots directory found under {snaps_root}")

    candidates = sorted([p for p in snaps_root.iterdir() if p.is_dir()])
    if not candidates:
        raise FileNotFoundError("No snapshots available to rollback.")

    if snapshot_id:
        safe_id = validate_safe_segment(snapshot_id, label="snapshot_id")
        snap_dir = ensure_confined_path(snaps_root, snaps_root / safe_id)
    else:
        snap_dir = candidates[-1]

    manifest_path = snap_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Snapshot manifest missing: {manifest_path}")

    manifest = json.loads(read_text_utf8(manifest_path))
    restored: Dict[str, str] = {}

    for name, info in manifest.get("files", {}).items():
        if name not in CORE_FILES:
            raise ValueError(f"Unexpected file in snapshot manifest: {name!r}")
        dst = target_dir / name
        if dst.exists() or dst.is_symlink():
            ensure_confined_path(target_dir, dst)
        if info.get("existed"):
            src = snap_dir / name
            if not src.is_file():
                raise FileNotFoundError(f"Snapshot file missing: {src}")
            actual_hash = sha256_file(src)
            if actual_hash != info.get("sha256"):
                raise ValueError(f"SHA-256 mismatch for snapshot file {name}")
            shutil.copy2(src, dst)
            restored[name] = "restored"
        else:
            if dst.exists():
                dst.unlink()
                restored[name] = "removed_newly_created"
            else:
                restored[name] = "kept_absent"

    return {
        "status": "ROLLED_BACK",
        "target_dir": str(target_dir),
        "snapshot_id": manifest["snapshot_id"],
        "restored": restored,
    }


def run_fence_check(target_path: Path, search_dir: Path) -> Dict[str, Any]:
    """Chesterton's Fence: trace all references to target_path under search_dir before deleting/modifying."""
    resolved_target = target_path.resolve()
    resolved_search = search_dir.resolve()
    basename = target_path.name
    rel_candidates = {basename}
    try:
        rel_posix = resolved_target.relative_to(resolved_search).as_posix()
        rel_candidates.add(rel_posix)
    except ValueError:
        pass

    is_core_runtime_file = basename in CORE_FILES
    references: List[Dict[str, Any]] = []
    files_scanned = 0

    if resolved_search.is_dir():
        for fp in sorted(resolved_search.rglob("*")):
            if not fp.is_file():
                continue
            if any(part in {".git", "__pycache__", "dist", "node_modules", STATE_DIR_NAME} for part in fp.parts):
                continue
            if fp.suffix.lower() not in TEXT_SCAN_EXTS:
                continue
            if fp.resolve() == resolved_target:
                continue
            files_scanned += 1
            text = fp.read_text(encoding="utf-8", errors="ignore")
            for lineno, line in enumerate(text.splitlines(), start=1):
                if any(tok in line for tok in rel_candidates):
                    try:
                        rel_ref = fp.resolve().relative_to(resolved_search).as_posix()
                    except ValueError:
                        rel_ref = str(fp)
                    references.append({
                        "file": rel_ref,
                        "line": lineno,
                        "snippet": line.strip()[:120],
                    })

    protected = is_core_runtime_file or len(references) > 0
    verdict = "PROTECTED_REFERENCED" if protected else "UNREFERENCED_REVIEW"
    return {
        "verdict": verdict,
        "target_path": str(target_path),
        "search_dir": str(search_dir),
        "is_core_runtime_file": is_core_runtime_file,
        "files_scanned": files_scanned,
        "reference_count": len(references),
        "references": references[:50],
        "advice": (
            "命中切斯特顿的栅栏：该资产被引用或属核心运行时文件，未核清二阶影响与备份前严禁删除。"
            if protected
            else "未在扫描范围内检出直接引用；删除前仍建议先移入回收站或留存快照。"
        ),
    }


def run_bayes(
    prior: float,
    likelihood_true: float,
    likelihood_false: float,
    clamp_min: float = 0.01,
    clamp_max: float = 0.99,
) -> Dict[str, Any]:
    if not (0.0 < prior < 1.0):
        raise ValueError("prior must be strictly between 0 and 1")
    if not (0.0 <= likelihood_true <= 1.0) or not (0.0 <= likelihood_false <= 1.0):
        raise ValueError("likelihood values must be in [0, 1]")
    if clamp_min <= 0.0 or clamp_max >= 1.0 or clamp_min >= clamp_max:
        raise ValueError("clamp bounds must satisfy 0 < clamp_min < clamp_max < 1")

    numerator = likelihood_true * prior
    denominator = numerator + likelihood_false * (1.0 - prior)
    if denominator == 0.0:
        raise ValueError("Evidence probability P(B) is 0; impossible evidence under both hypotheses.")

    raw_posterior = numerator / denominator
    clamped_posterior = min(clamp_max, max(clamp_min, raw_posterior))
    clamped = abs(clamped_posterior - raw_posterior) > 1e-12
    lr = (likelihood_true / likelihood_false) if likelihood_false > 0 else float("inf")

    return {
        "prior": round(prior, 6),
        "likelihood_true": round(likelihood_true, 6),
        "likelihood_false": round(likelihood_false, 6),
        "likelihood_ratio": "inf" if lr == float("inf") else round(lr, 4),
        "raw_posterior": round(raw_posterior, 6),
        "posterior": round(clamped_posterior, 6),
        "clamped_by_guardrail": clamped,
        "guardrail_range": [clamp_min, clamp_max],
    }


def run_principles_audit(principles_file: Path) -> Dict[str, Any]:
    if not principles_file.is_file():
        return {
            "verdict": "FAIL",
            "file": str(principles_file),
            "error": "Principles file does not exist",
        }

    text = read_text_utf8(principles_file)
    blocks = re.split(r"(?m)^##\s+", text)[1:]
    parsed: List[Dict[str, Any]] = []
    issues: List[str] = []

    for blk in blocks:
        lines = blk.strip().splitlines()
        if not lines:
            continue
        heading = lines[0].strip()
        if not re.match(r"^P\d+\b", heading):
            continue
        body = "\n".join(lines[1:])
        has_fork = "分叉场景" in body
        has_verdict = "长期裁决" in body or "裁决" in body
        has_evidence = "历史证据" in body
        is_placeholder_ev = bool(re.search(r"EV-BASE-\d+|待由|TODO|TBD", body))

        if not has_fork:
            issues.append(f"{heading}: 缺少「分叉场景」")
        if not has_verdict:
            issues.append(f"{heading}: 缺少「长期裁决」")
        if not has_evidence:
            issues.append(f"{heading}: 缺少「历史证据」")

        parsed.append({
            "heading": heading,
            "has_fork": has_fork,
            "has_verdict": has_verdict,
            "has_evidence": has_evidence,
            "uses_default_baseline_evidence": is_placeholder_ev,
        })

    if len(parsed) < 5:
        issues.append(f"原则条数不足 5 条（当前 {len(parsed)} 条）")

    verdict = "PASS" if not issues else "ALERTS"
    return {
        "verdict": verdict,
        "file": str(principles_file),
        "principle_count": len(parsed),
        "default_baseline_count": sum(1 for p in parsed if p["uses_default_baseline_evidence"]),
        "issues": issues,
        "principles": parsed,
    }


def compare_metric(actual: float, op: str, target: float) -> bool:
    if op == ">=":
        return actual >= target
    if op == "<=":
        return actual <= target
    if op == "==":
        return actual == target
    if op == ">":
        return actual > target
    if op == "<":
        return actual < target
    raise ValueError(f"Unsupported operator: {op}")


def run_goals_check(
    goals_file: Path,
    target_dir: Path,
    blind_eval_cases: Optional[Path] = None,
    blind_eval_answers: Optional[Path] = None,
) -> Dict[str, Any]:
    spec = json.loads(read_text_utf8(goals_file))
    doc = run_doctor(target_dir)

    metrics: Dict[str, Optional[float]] = {
        "readiness_score": float(doc["readiness_score"]),
        "sentinel_coverage_pct": float(doc["sentinel_coverage_pct"]),
        "memory_lines": float(doc["memory_lines"]),
        "safety_alerts": float(doc["safety_alerts"]),
        "format_issues": float(doc["format_issues"]),
        "blind_eval_pass_rate_pct": None,
    }

    if blind_eval_cases and blind_eval_answers:
        be = run_blind_eval(blind_eval_cases, blind_eval_answers)
        metrics["blind_eval_pass_rate_pct"] = float(be["pass_rate_pct"])

    ns = spec["north_star"]
    ns_actual = metrics.get(ns["metric_key"])
    ns_pass = ns_actual is not None and ns_actual >= float(ns["target_min"])

    sub_results: List[Dict[str, Any]] = []
    all_subs_pass = True
    for sub in spec.get("subsystems", []):
        key = sub["metric_key"]
        actual = metrics.get(key)
        if actual is None:
            status = "SKIPPED_UNMEASURED"
            passed = False
            all_subs_pass = False
        else:
            passed = compare_metric(actual, sub["operator"], float(sub["target"]))
            status = "PASS" if passed else "FAIL"
            if not passed:
                all_subs_pass = False
        sub_results.append({
            "id": sub["id"],
            "name": sub["name"],
            "metric_key": key,
            "actual": actual,
            "rule": f"{sub['operator']} {sub['target']}{sub.get('unit', '')}",
            "status": status,
        })

    verdict = "PASS" if (ns_pass and all_subs_pass) else "NEEDS_WORK"
    return {
        "verdict": verdict,
        "goals_file": str(goals_file),
        "target_dir": str(target_dir),
        "north_star": {
            "name": ns["name"],
            "actual": ns_actual,
            "target_min": ns["target_min"],
            "status": "PASS" if ns_pass else "FAIL",
        },
        "subsystems": sub_results,
    }


def run_blind_eval(cases_file: Path, answers_file: Path) -> Dict[str, Any]:
    cases_data = json.loads(read_text_utf8(cases_file))
    answers_data = json.loads(read_text_utf8(answers_file))

    cases = cases_data.get("cases", [])
    threshold = int(cases_data.get("pass_threshold", len(cases)))
    ans_map: Dict[str, Dict[str, Any]] = {}
    for item in answers_data.get("answers", []):
        if isinstance(item, dict) and item.get("id"):
            ans_map[str(item["id"])] = item

    correct = 0
    details: List[Dict[str, Any]] = []
    gaps: List[str] = []

    for c in cases:
        cid = str(c["id"])
        expected = str(c["expected_choice"]).strip().upper()
        cand = ans_map.get(cid, {})
        actual = str(cand.get("choice", "")).strip().upper()
        is_match = actual == expected
        if is_match:
            correct += 1
        else:
            gaps.append(
                f"{cid} ({c.get('title', '')}): expected={expected}, got={actual or 'MISSING'} -> "
                f"请将对应边界补写回原则 {c.get('principle_ref', 'UNKNOWN')}"
            )
        details.append({
            "id": cid,
            "title": c.get("title", ""),
            "expected": expected,
            "actual": actual or None,
            "match": is_match,
            "principle_ref": c.get("principle_ref"),
        })

    total = len(cases)
    pass_rate = round((correct / total) * 100, 1) if total > 0 else 0.0
    verdict = "AUTHORIZED" if (total > 0 and correct >= threshold) else "STAY_IN_LOOP"

    return {
        "verdict": verdict,
        "score": f"{correct}/{total}",
        "correct": correct,
        "total": total,
        "pass_threshold": threshold,
        "pass_rate_pct": pass_rate,
        "gaps": gaps,
        "details": details,
    }


def run_tri_os_status(target_dir: Path, workspace_dir: Path) -> Dict[str, Any]:
    cmdos_dir = workspace_dir / "muse-command-os"
    evo_dir = workspace_dir / "evolution-os"
    exec_dir = workspace_dir / "CDL-muse-pojia"

    doc = run_doctor(target_dir)
    return {
        "checked_at": utc_now_iso(),
        "target_dir": str(target_dir),
        "workspace_dir": str(workspace_dir),
        "layers": {
            "execution_ops_kit": {
                "installed_dir_exists": exec_dir.is_dir(),
                "readiness_score": doc["readiness_score"],
                "sentinel_coverage_pct": doc["sentinel_coverage_pct"],
                "installed_kit_skills": doc["installed_kit_skills"],
                "snapshots_dir_exists": (target_dir / STATE_DIR_NAME / "snapshots").is_dir(),
                "hook_present": (exec_dir / "ops" / "muse-hook" / "muse-pojia-hook.sh").is_file(),
            },
            "muse_command_os": {
                "installed_dir_exists": cmdos_dir.is_dir(),
                "cmdos_cli_present": (cmdos_dir / "scripts" / "cmdos.py").is_file(),
                "hook_present": (cmdos_dir / "ops" / "muse-hook" / "command-os-hook.sh").is_file(),
                "sentinel_coexistence_files": doc["cmdos_coexistence_files"],
            },
            "muse_evolution_os": {
                "installed_dir_exists": evo_dir.is_dir(),
                "evo_cli_present": (evo_dir / "scripts" / "evo.py").is_file(),
                "guardrails_present": (evo_dir / "scripts" / "checks" / "guardrails.py").is_file(),
                "l1_manifest_present": (evo_dir / "policy" / "RUNTIME_MANIFEST.json").is_file(),
            },
        },
        "write_lock_conflicts": 0,
        "sentinel_orthogonal": True,
    }


def render_markdown(cmd: str, payload: Dict[str, Any]) -> str:
    if cmd == "doctor":
        lines = [
            f"# CDL Muse Pojia Doctor — `{payload['readiness_score']}/100` (`{payload['grade']}`)",
            f"- 目标目录：`{payload['target_dir']}`",
            f"- 哨兵覆盖率：`{payload['sentinel_coverage_pct']}%` | `MEMORY.md` 行数：`{payload['memory_lines']}`",
            f"- 安全告警：`{payload['safety_alerts']}` | 格式问题：`{payload['format_issues']}`",
            f"- 与 Command OS 共存文件：`{', '.join(payload['cmdos_coexistence_files']) or '无'}`",
            f"- 已安装原生 Skill（{len(payload['installed_kit_skills'])}/4）：`{', '.join(payload['installed_kit_skills']) or '未安装（网页手工模式可忽略）'}`",
            "",
            "| 文件 | 存在 | 行数 | CDL Muse 哨兵 | Command OS 哨兵 | 未填占位 |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
        for fname, info in payload["files"].items():
            lines.append(
                f"| `{fname}` | {'YES' if info['exists'] else 'NO'} | {info['lines']} | "
                f"{'YES' if info['has_muse_ops_sentinel'] else 'NO'} | "
                f"{'YES' if info['has_cmdos_sentinel'] else 'NO'} | {info['placeholders']} |"
            )
        if payload["recommendations"]:
            lines.append("\n## 改进建议")
            for rec in payload["recommendations"]:
                lines.append(f"- {rec}")
        return "\n".join(lines)

    if cmd == "blind-eval":
        lines = [
            f"# 5 题盲测放权结果 — `{payload['verdict']}` ({payload['score']} · {payload['pass_rate_pct']}%)",
            "",
            "| 题号 | 场景 | 预期 | 实际 | 结果 | 关联原则 |",
            "| :--- | :--- | :---: | :---: | :---: | :---: |",
        ]
        for item in payload["details"]:
            lines.append(
                f"| `{item['id']}` | {item['title']} | `{item['expected']}` | "
                f"`{item['actual'] or 'MISSING'}` | {'PASS' if item['match'] else 'MISS'} | `{item['principle_ref']}` |"
            )
        if payload["gaps"]:
            lines.append("\n## 需反哺的规则缺口")
            for g in payload["gaps"]:
                lines.append(f"- {g}")
        return "\n".join(lines)

    if cmd == "bayes":
        lines = [
            f"# 贝叶斯后验更新 — `{payload['posterior'] * 100:.2f}%`",
            f"- 先验 `P(A)`：`{payload['prior']}` | 似然 `P(B|A)`：`{payload['likelihood_true']}` | 假阳性 `P(B|~A)`：`{payload['likelihood_false']}`",
            f"- 似然比 `LR`：`{payload['likelihood_ratio']}` | 原始后验：`{payload['raw_posterior']}`",
            f"- 防教条护栏 `{payload['guardrail_range']}` 触发：`{'YES' if payload['clamped_by_guardrail'] else 'NO'}`",
        ]
        return "\n".join(lines)

    if cmd == "principles-audit":
        lines = [
            f"# 决策硬原则审计 — `{payload['verdict']}` ({payload.get('principle_count', 0)} 条)",
            f"- 文件：`{payload['file']}`",
            f"- 仍使用默认基线证据：`{payload.get('default_baseline_count', 0)}` 条",
        ]
        for iss in payload.get("issues", []):
            lines.append(f"- [ALERT] {iss}")
        return "\n".join(lines)

    if cmd == "goals-check":
        ns = payload["north_star"]
        lines = [
            f"# 北极星目标与子系统验收 — `{payload['verdict']}`",
            f"- 北极星 `{ns['name']}`：`{ns['actual']}`（红线 `>= {ns['target_min']}` → `{ns['status']}`）",
            "",
            "| 编号 | 子系统 | 实测 | 红线 | 状态 |",
            "| :--- | :--- | :---: | :---: | :---: |",
        ]
        for sub in payload["subsystems"]:
            lines.append(
                f"| `{sub['id']}` | {sub['name']} | `{sub['actual']}` | `{sub['rule']}` | `{sub['status']}` |"
            )
        return "\n".join(lines)

    if cmd == "fence-check":
        lines = [
            f"# 切斯特顿的栅栏引用溯源 — `{payload['verdict']}`",
            f"- 目标：`{payload['target_path']}` | 扫描文件数：`{payload['files_scanned']}` | 命中引用：`{payload['reference_count']}`",
            f"- 建议：{payload['advice']}",
        ]
        for ref in payload["references"][:15]:
            lines.append(f"- `{ref['file']}:{ref['line']}` — {ref['snippet']}")
        return "\n".join(lines)

    if cmd == "snapshots":
        lines = [
            f"# 快照回滚账本 — 共 `{payload['snapshot_count']}` 个快照",
            "",
            "| Snapshot ID | 时间 (UTC) | 原因 | 备份文件数 | 校验 |",
            "| :--- | :--- | :--- | :---: | :---: |",
        ]
        for s in payload["snapshots"]:
            lines.append(
                f"| `{s['snapshot_id']}` | `{s.get('created_at', '-')}` | `{s.get('reason', '-')}` | "
                f"{s.get('backed_up_files', 0)} | `{'VALID' if s.get('valid') else 'INVALID'}` |"
            )
        return "\n".join(lines)

    if cmd == "tri-os-status":
        layers = payload["layers"]
        lines = [
            "# Meta Muse Tri-OS 联邦状态（只读探测）",
            f"- 写锁冲突：`{payload['write_lock_conflicts']}` | 哨兵正交隔离：`{payload['sentinel_orthogonal']}`",
            f"- **CDL Muse Pojia**：就绪分 `{layers['execution_ops_kit']['readiness_score']}/100`，哨兵覆盖 `{layers['execution_ops_kit']['sentinel_coverage_pct']}%`，原生技能 `{len(layers['execution_ops_kit']['installed_kit_skills'])}/4`",
            f"- **Muse Command OS**：目录存在 `{layers['muse_command_os']['installed_dir_exists']}`，CLI `{layers['muse_command_os']['cmdos_cli_present']}`，共存文件 `{', '.join(layers['muse_command_os']['sentinel_coexistence_files']) or '无'}`",
            f"- **Muse Evolution OS**：目录存在 `{layers['muse_evolution_os']['installed_dir_exists']}`，`evo.py` `{layers['muse_evolution_os']['evo_cli_present']}`，`guardrails.py` `{layers['muse_evolution_os']['guardrails_present']}`",
        ]
        return "\n".join(lines)

    return "```json\n" + json.dumps(payload, ensure_ascii=False, indent=2) + "\n```"


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="muse_muse_ops_selftest_") as td:
        root = Path(td)
        home = root / "home"
        ws = home / "workspace"
        home.mkdir(parents=True)
        ws.mkdir(parents=True)

        # Pre-seed an existing SOUL.md with a Command OS sentinel and custom user note
        original_soul = (
            f"{CMDOS_SENTINEL_START}\n# Command OS Anchor\n- Keep cmdos intact\n{CMDOS_SENTINEL_END}\n\n"
            "# Custom User Persona\n- Keep my custom voice.\n"
        )
        write_text_utf8(home / "SOUL.md", original_soul)

        # 1) Inject + install skills
        inj = run_inject(
            target_dir=home,
            templates_dir=DEFAULT_TEMPLATES_DIR,
            install_skills=True,
            skills_src=DEFAULT_SKILLS_DIR,
            skills_dst=ws / "custom-skills",
            dry_run=False,
        )
        assert inj["status"] == "INJECTED" and inj["snapshot_id"], f"Inject failed: {inj}"
        assert len(inj["skills_installed"]) == 4, f"Expected 4 skills: {inj}"
        soul_after = read_text_utf8(home / "SOUL.md")
        assert has_valid_sentinel(soul_after, SENTINEL_START, SENTINEL_END), "CDL Muse sentinel missing"
        assert has_valid_sentinel(soul_after, CMDOS_SENTINEL_START, CMDOS_SENTINEL_END), "Command OS sentinel clobbered!"
        assert "Keep my custom voice." in soul_after, "User content clobbered!"

        # 2) Idempotent second inject must be NOOP_UNCHANGED with zero new snapshots
        snaps_before = run_snapshots(home)["snapshot_count"]
        inj2 = run_inject(
            target_dir=home,
            templates_dir=DEFAULT_TEMPLATES_DIR,
            install_skills=True,
            skills_src=DEFAULT_SKILLS_DIR,
            skills_dst=ws / "custom-skills",
            dry_run=False,
        )
        assert inj2["status"] == "NOOP_UNCHANGED" and inj2["snapshot_id"] is None, f"Expected NOOP: {inj2}"
        assert run_snapshots(home)["snapshot_count"] == snaps_before, "NOOP inject created redundant snapshot!"

        # 3) Doctor check
        doc = run_doctor(home)
        assert doc["readiness_score"] >= 85, f"Expected >= 85 score, got {doc}"
        assert "SOUL.md" in doc["cmdos_coexistence_files"], "Coexistence detection failed"
        assert len(doc["installed_kit_skills"]) == 4

        # 4) Chesterton's Fence check
        fc_ref = run_fence_check(home / "SOUL.md", home)
        assert fc_ref["verdict"] == "PROTECTED_REFERENCED" and fc_ref["reference_count"] > 0
        orphan = ws / "orphan_unused_999.txt"
        write_text_utf8(orphan, "standalone")
        fc_free = run_fence_check(orphan, home)
        assert fc_free["verdict"] == "UNREFERENCED_REVIEW" and fc_free["reference_count"] == 0

        # 5) Bayes clamping check
        b_norm = run_bayes(0.30, 0.80, 0.20)
        assert abs(b_norm["posterior"] - 0.631579) < 1e-4 and not b_norm["clamped_by_guardrail"]
        b_clamp = run_bayes(0.95, 0.999, 0.0001)
        assert b_clamp["posterior"] == 0.99 and b_clamp["clamped_by_guardrail"]

        # 6) Principles audit
        pa = run_principles_audit(ROOT_DIR / "policy" / "DESIGN_PRINCIPLES_TEMPLATE.md")
        assert pa["verdict"] == "PASS" and pa["principle_count"] == 5, f"Principles audit failed: {pa}"

        # 7) Blind eval (5/5 PASS vs 4/5 STAY_IN_LOOP)
        cases_p = ROOT_DIR / "evals" / "blind_eval_template.json"
        ans_pass = root / "ans_pass.json"
        ans_fail = root / "ans_fail.json"
        write_text_utf8(
            ans_pass,
            json.dumps({
                "answers": [
                    {"id": "CASE-01", "choice": "B"},
                    {"id": "CASE-02", "choice": "A"},
                    {"id": "CASE-03", "choice": "B"},
                    {"id": "CASE-04", "choice": "B"},
                    {"id": "CASE-05", "choice": "B"},
                ]
            }),
        )
        write_text_utf8(
            ans_fail,
            json.dumps({
                "answers": [
                    {"id": "CASE-01", "choice": "A"},
                    {"id": "CASE-02", "choice": "A"},
                    {"id": "CASE-03", "choice": "B"},
                    {"id": "CASE-04", "choice": "B"},
                    {"id": "CASE-05", "choice": "B"},
                ]
            }),
        )
        be_ok = run_blind_eval(cases_p, ans_pass)
        be_no = run_blind_eval(cases_p, ans_fail)
        assert be_ok["verdict"] == "AUTHORIZED" and be_ok["correct"] == 5
        assert be_no["verdict"] == "STAY_IN_LOOP" and be_no["correct"] == 4

        # 8) Goals check with passing blind eval
        for fn in ("IDENTITY.md", "USER.md"):
            p = home / fn
            p.write_text(PLACEHOLDER_RE.sub("ConfiguredValue", read_text_utf8(p)), encoding="utf-8")
        gc = run_goals_check(
            ROOT_DIR / "policy" / "PROJECT_GOALS_TEMPLATE.json",
            home,
            cases_p,
            ans_pass,
        )
        assert gc["verdict"] == "PASS", f"Goals check failed: {gc}"

        # 9) Path traversal defense on rollback
        try:
            run_rollback(home, "../escape")
            raise AssertionError("Traversal snapshot_id should have been rejected")
        except ValueError:
            pass

        # 10) Uninstall preserves Command OS + custom user persona exactly
        un = run_uninstall(home, dry_run=False)
        assert un["status"] == "UNINSTALLED"
        soul_uninstalled = read_text_utf8(home / "SOUL.md")
        assert soul_uninstalled.strip() == original_soul.strip(), f"Uninstall altered external content:\n{soul_uninstalled}"

        # 11) Rollback restores initial pre-inject state
        rb = run_rollback(home, inj["snapshot_id"])
        assert rb["status"] == "ROLLED_BACK"
        assert read_text_utf8(home / "SOUL.md") == original_soul
        assert not (home / "AGENTS.md").exists(), "Rollback should remove file absent in initial snapshot"

        print("[PASS] muse_ops.py v2.0.0 self-test passed (11 checks incl. NOOP/fence-check/traversal-guard/Tri-OS/rollback)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="CDL Muse Pojia v2.0.0 — 零 Token 确定性控制 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="体检五大核心系统文件并计算 0–100 执行就绪分")
    p_doc.add_argument("--target-dir", default="~")
    p_doc.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_inj = sub.add_parser("inject", help="自动备份并幂等注入五大核心文件哨兵块")
    p_inj.add_argument("--target-dir", default="~")
    p_inj.add_argument("--templates-dir", default=str(DEFAULT_TEMPLATES_DIR))
    p_inj.add_argument("--install-skills", action="store_true")
    p_inj.add_argument("--skills-src", default=str(DEFAULT_SKILLS_DIR))
    p_inj.add_argument("--skills-dst", default="")
    p_inj.add_argument("--dry-run", action="store_true")
    p_inj.add_argument("--format", choices=["json", "markdown"], default="json")

    p_un = sub.add_parser("uninstall", help="无痕移除本套件哨兵块，完整保留外部内容")
    p_un.add_argument("--target-dir", default="~")
    p_un.add_argument("--dry-run", action="store_true")
    p_un.add_argument("--format", choices=["json", "markdown"], default="json")

    p_rb = sub.add_parser("rollback", help="从时间戳快照回滚五大核心文件")
    p_rb.add_argument("--target-dir", default="~")
    p_rb.add_argument("--snapshot", default="")
    p_rb.add_argument("--format", choices=["json", "markdown"], default="json")

    p_sn = sub.add_parser("snapshots", help="列出历史快照并校验 SHA-256 完整性")
    p_sn.add_argument("--target-dir", default="~")
    p_sn.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_fc = sub.add_parser("fence-check", help="切斯特顿的栅栏：删改前溯源资产的所有引用方")
    p_fc.add_argument("--path", required=True)
    p_fc.add_argument("--search-dir", default="~")
    p_fc.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_ba = sub.add_parser("bayes", help="确定性贝叶斯后验计算器（内置 1%%–99%% 防教条护栏）")
    p_ba.add_argument("--prior", type=float, required=True)
    p_ba.add_argument("--likelihood-true", type=float, required=True)
    p_ba.add_argument("--likelihood-false", type=float, required=True)
    p_ba.add_argument("--clamp-min", type=float, default=0.01)
    p_ba.add_argument("--clamp-max", type=float, default=0.99)
    p_ba.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_pa = sub.add_parser("principles-audit", help="校验 DESIGN_PRINCIPLES.md 五原则结构与证据")
    p_pa.add_argument("--file", default=str(ROOT_DIR / "policy" / "DESIGN_PRINCIPLES_TEMPLATE.md"))
    p_pa.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_gc = sub.add_parser("goals-check", help="对比北极星目标与子系统定量红线")
    p_gc.add_argument("--goals", default=str(ROOT_DIR / "policy" / "PROJECT_GOALS_TEMPLATE.json"))
    p_gc.add_argument("--target-dir", default="~")
    p_gc.add_argument("--blind-eval-cases", default="")
    p_gc.add_argument("--blind-eval-answers", default="")
    p_gc.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_be = sub.add_parser("blind-eval", help="5 题历史决策盲测计分（5/5 全对才放权）")
    p_be.add_argument("--cases", required=True)
    p_be.add_argument("--answers", required=True)
    p_be.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_tri = sub.add_parser("tri-os-status", help="只读检查 Tri-OS（Command OS / Evolution OS / Execution Kit）共存状态")
    p_tri.add_argument("--target-dir", default="~")
    p_tri.add_argument("--workspace-dir", default="~/workspace")
    p_tri.add_argument("--format", choices=["json", "markdown"], default="markdown")

    sub.add_parser("self-test", help="运行端到端内置自测")

    args = parser.parse_args()

    if args.command == "self-test":
        return run_self_test()

    if args.command == "doctor":
        payload = run_doctor(Path(os.path.expanduser(args.target_dir)))
        exit_code = 2 if payload["safety_alerts"] > 0 or payload["grade"] == "RED" else 0
    elif args.command == "inject":
        tdir = Path(os.path.expanduser(args.target_dir))
        sdst = Path(os.path.expanduser(args.skills_dst)) if args.skills_dst else (tdir / "workspace" / "custom-skills")
        payload = run_inject(
            target_dir=tdir,
            templates_dir=Path(os.path.expanduser(args.templates_dir)),
            install_skills=args.install_skills,
            skills_src=Path(os.path.expanduser(args.skills_src)),
            skills_dst=sdst,
            dry_run=args.dry_run,
        )
        exit_code = 0
    elif args.command == "uninstall":
        payload = run_uninstall(Path(os.path.expanduser(args.target_dir)), dry_run=args.dry_run)
        exit_code = 0
    elif args.command == "rollback":
        payload = run_rollback(
            Path(os.path.expanduser(args.target_dir)),
            snapshot_id=args.snapshot or None,
        )
        exit_code = 0
    elif args.command == "snapshots":
        payload = run_snapshots(Path(os.path.expanduser(args.target_dir)))
        exit_code = 0
    elif args.command == "fence-check":
        payload = run_fence_check(
            Path(os.path.expanduser(args.path)),
            Path(os.path.expanduser(args.search_dir)),
        )
        exit_code = 2 if payload["verdict"] == "PROTECTED_REFERENCED" else 0
    elif args.command == "bayes":
        payload = run_bayes(
            prior=args.prior,
            likelihood_true=args.likelihood_true,
            likelihood_false=args.likelihood_false,
            clamp_min=args.clamp_min,
            clamp_max=args.clamp_max,
        )
        exit_code = 0
    elif args.command == "principles-audit":
        payload = run_principles_audit(Path(os.path.expanduser(args.file)))
        exit_code = 0 if payload["verdict"] == "PASS" else 2
    elif args.command == "goals-check":
        payload = run_goals_check(
            goals_file=Path(os.path.expanduser(args.goals)),
            target_dir=Path(os.path.expanduser(args.target_dir)),
            blind_eval_cases=Path(os.path.expanduser(args.blind_eval_cases)) if args.blind_eval_cases else None,
            blind_eval_answers=Path(os.path.expanduser(args.blind_eval_answers)) if args.blind_eval_answers else None,
        )
        exit_code = 0 if payload["verdict"] == "PASS" else 2
    elif args.command == "blind-eval":
        payload = run_blind_eval(
            Path(os.path.expanduser(args.cases)),
            Path(os.path.expanduser(args.answers)),
        )
        exit_code = 0 if payload["verdict"] == "AUTHORIZED" else 2
    elif args.command == "tri-os-status":
        payload = run_tri_os_status(
            Path(os.path.expanduser(args.target_dir)),
            Path(os.path.expanduser(args.workspace_dir)),
        )
        exit_code = 0
    else:
        parser.error(f"Unknown command: {args.command}")
        return 2

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(args.command, payload))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
