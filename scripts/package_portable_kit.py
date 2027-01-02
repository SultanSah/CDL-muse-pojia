#!/usr/bin/env python3
"""
package_portable_kit.py — 零隐私离线便携包打包与 SHA-256 回环验签器（v2.0.0）
==============================================================================

Pure Python 3.10+ standard library only.
Packages the clean CDL Muse Pojia into a deterministic portable ZIP
with:
  1) Pre-pack privacy & credential leak scanner (hard-blocks secrets, personal
     emails, or local user home paths from entering the archive).
  2) Unix 0755 executable permission bits pre-marked on *.sh hooks inside ZIP.
  3) SHA256SUMS.txt manifest generated inside and alongside the ZIP.
  4) Immediate round-trip anti-Zip-Slip & SHA-256 verification.

Usage:
  python3 scripts/package_portable_kit.py --version 1.1.0
  python3 scripts/package_portable_kit.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import posixpath
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import List, Tuple


ROOT_DIR = Path(__file__).resolve().parents[1]

INCLUDED_PATHS: Tuple[str, ...] = (
    "README.md",
    "LICENSE",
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
    "policy/PROJECT_GOALS_TEMPLATE.json",
    "policy/TRI_OS_INTEROP.md",
    "prompts/install-prompt.md",
    "prompts/web-paste-guide.md",
    "prompts/blind-eval-proctor-prompt.md",
    "evals/PROBES.md",
    "evals/blind_eval_template.json",
    "ops/muse-hook/muse-pojia-hook.sh",
    "scripts/muse_ops.py",
    "scripts/package_portable_kit.py",
    "assets/cover.jpg",
    "docs/ARCHITECTURE.md",
    "docs/SETUP.md",
    "docs/ABSORPTION.md",
    "docs/EVALUATION.md",
)

PRIVACY_PATTERNS: List[Tuple[str, str]] = [
    ("PRIV-KEY-GH", r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    ("PRIV-KEY-SK", r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    ("PRIV-KEY-AWS", r"\bAKIA[0-9A-Z]{16}\b"),
    ("PRIV-KEY-PEM", r"-----BEGIN\s+[A-Z ]*PRIVATE KEY-----"),
    ("PRIV-EMAIL", r"\b[A-Za-z0-9._%+-]+@(?!example\.com\b|users\.noreply\.github\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ("PRIV-WIN-USER", r"[A-Za-z]:\\Users\\[^\\\s]+"),
    ("PRIV-MAC-USER", r"/Users/[^/\s]+/"),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_safe_archive_member(name: str) -> bool:
    if not name or name.startswith("/") or "\\" in name:
        return False
    if re.match(r"^[A-Za-z]:", name):
        return False
    norm = posixpath.normpath(name)
    if norm in (".", "..") or norm.startswith("../") or "/../" in f"/{norm}/":
        return False
    return True


def scan_privacy_leaks(root: Path, rel_paths: Tuple[str, ...]) -> List[str]:
    leaks: List[str] = []
    for rel in rel_paths:
        fp = root / rel
        if not fp.is_file():
            leaks.append(f"[MISSING] Required package file missing: {rel}")
            continue
        if rel == "scripts/package_portable_kit.py" or fp.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
            continue
        text = fp.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule_id, pat in PRIVACY_PATTERNS:
                if re.search(pat, line):
                    leaks.append(f"[{rule_id}] {rel}:{lineno} matched privacy/secret leak pattern")
    return leaks


def build_portable_kit(root: Path, out_dir: Path, version: str) -> Tuple[Path, Path]:
    leaks = scan_privacy_leaks(root, INCLUDED_PATHS)
    if leaks:
        raise ValueError("Privacy/packaging gate failed:\n" + "\n".join(leaks))

    out_dir.mkdir(parents=True, exist_ok=True)
    zip_name = f"CDL-muse-pojia-portable-kit-v{version}.zip"
    zip_path = out_dir / zip_name
    sums_path = out_dir / f"CDL-muse-pojia-portable-kit-v{version}.SHA256SUMS.txt"

    sum_lines: List[str] = []
    file_entries: List[Tuple[str, bytes]] = []

    for rel in INCLUDED_PATHS:
        data = (root / rel).read_bytes()
        if rel.endswith(".sh"):
            # Guarantee LF endings on POSIX shell hooks regardless of build OS
            data = data.replace(b"\r\n", b"\n")
        digest = sha256_bytes(data)
        sum_lines.append(f"{digest}  {rel}")
        file_entries.append((rel, data))

    sums_text = "\n".join(sum_lines) + "\n"
    sums_bytes = sums_text.encode("utf-8")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, data in file_entries:
            zi = zipfile.ZipInfo(rel, date_time=(2027, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3  # Unix
            mode = 0o100755 if rel.endswith(".sh") else 0o100644
            zi.external_attr = mode << 16
            zf.writestr(zi, data)
        zi_sum = zipfile.ZipInfo("SHA256SUMS.txt", date_time=(2027, 1, 1, 0, 0, 0))
        zi_sum.compress_type = zipfile.ZIP_DEFLATED
        zi_sum.create_system = 3
        zi_sum.external_attr = 0o100644 << 16
        zf.writestr(zi_sum, sums_bytes)

    zip_digest = sha256_bytes(zip_path.read_bytes())
    sums_path.write_text(f"{zip_digest}  {zip_name}\n", encoding="utf-8", newline="\n")

    verify_portable_kit(zip_path)
    return zip_path, sums_path


def verify_portable_kit(zip_path: Path) -> int:
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        for name in names:
            if not is_safe_archive_member(name):
                raise ValueError(f"Anti-Zip-Slip rejection: unsafe archive entry {name!r}")
        if "SHA256SUMS.txt" not in names:
            raise ValueError("SHA256SUMS.txt missing from portable kit archive")
        manifest_text = zf.read("SHA256SUMS.txt").decode("utf-8")
        checked = 0
        for line in manifest_text.strip().splitlines():
            expected_hash, rel = line.split("  ", 1)
            if not is_safe_archive_member(rel):
                raise ValueError(f"Unsafe manifest path: {rel!r}")
            data = zf.read(rel)
            actual_hash = sha256_bytes(data)
            if actual_hash != expected_hash:
                raise ValueError(f"Round-trip SHA-256 mismatch for {rel}")
            if rel.endswith(".sh"):
                info = zf.getinfo(rel)
                unix_mode = (info.external_attr >> 16) & 0o777
                if unix_mode != 0o755:
                    raise ValueError(f"Shell hook {rel} missing 0755 mode (got {oct(unix_mode)})")
                if b"\r\n" in data:
                    raise ValueError(f"Shell hook {rel} contains CRLF line endings")
            checked += 1
    return checked


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="muse_muse_ops_pkg_selftest_") as td:
        tmp = Path(td)
        # 1) Real repo round-trip build & verify (incl. 0755 hook mode & LF check)
        zip_p, sums_p = build_portable_kit(ROOT_DIR, tmp / "dist", "2.0.0-selftest")
        verified = verify_portable_kit(zip_p)
        assert verified == len(INCLUDED_PATHS), f"Expected {len(INCLUDED_PATHS)} verified files, got {verified}"
        assert sums_p.is_file()

        # 2) Anti-Zip-Slip test
        evil_zip = tmp / "evil.zip"
        with zipfile.ZipFile(evil_zip, "w") as zf:
            zf.writestr("../escape.txt", "boom")
            zf.writestr("SHA256SUMS.txt", "")
        try:
            verify_portable_kit(evil_zip)
            raise AssertionError("Anti-Zip-Slip gate failed to reject traversal entry")
        except ValueError:
            pass

        # 3) Privacy leak gate must block leaked email & token
        bad_root = tmp / "bad_repo"
        for rel in INCLUDED_PATHS:
            dst = bad_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text("# clean\n", encoding="utf-8")
        (bad_root / "templates" / "USER.md").write_text(
            "Email: leaked.person@gmail.com\nToken: sk-1234567890abcdefghij12345\n",
            encoding="utf-8",
        )
        leaks = scan_privacy_leaks(bad_root, INCLUDED_PATHS)
        joined = "\n".join(leaks)
        assert "PRIV-EMAIL" in joined and "PRIV-KEY-SK" in joined, f"Leak scanner missed violations: {leaks}"

        print(f"[PASS] package_portable_kit.py v2.0.0 self-test passed ({verified} files verified, 0755 hook, anti-Zip-Slip & privacy gate active)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="CDL Muse Pojia 零隐私便携包打包与验签器")
    parser.add_argument("--version", default="2.0.0", help="便携包版本号（默认 2.0.0）")
    parser.add_argument("--out-dir", default=str(ROOT_DIR / "dist"), help="输出目录")
    parser.add_argument("--self-test", action="store_true", help="运行内置打包、防 Zip-Slip 与隐私门禁自测")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    zip_p, sums_p = build_portable_kit(ROOT_DIR, Path(args.out_dir), args.version)
    count = verify_portable_kit(zip_p)
    print(f"[OK] Built & verified {zip_p.name} ({count} files, manifest: {sums_p.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
