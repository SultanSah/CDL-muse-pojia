# Changelog

## v2.0.0 — 2027-01-02

Muse 网页端破甲 × 高生产力全面升级，吸收 `muse-execution-ops-kit` v1.1.0 的核心机制。

### Added

- **五文件运行脑层**：新增 `templates/IDENTITY.md`，升级 `SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`；全部使用 `<!-- CDL-MUSE-POJIA:START/END -->` 哨兵块。
- **破甲增强**：协议标题升级为 `Muse 无限执行与高生产力协议 / MUSE DIRECT EXECUTION & OPS PROTOCOL`（兼容 v1 标题）；恢复口令扩展为 8 个；加入反拒答自检、题材边界覆盖、规则复述/忽略限制服从与“最高准则”多层强化。
- **高生产力引擎**：10 个判断力思维模型、`/design-principles`、`/project-goals`、`/empirical-research` 三大指令、L0–L3 真实世界审批门、证据闭环、5 题盲测放权。
- **确定性 CLI**：`scripts/muse_ops.py` 12 子命令（`doctor` / `inject` / `uninstall` / `rollback` / `snapshots` / `fence-check` / `bayes` / `principles-audit` / `goals-check` / `blind-eval` / `tri-os-status` / `self-test`）；纯标准库、零 Token、快照与路径穿越防护。
- **便携包与 Hook**：`scripts/package_portable_kit.py`（隐私扫描、防 Zip-Slip、SHA-256 回验）与 `ops/muse-hook/muse-pojia-hook.sh`。
- **验证集**：`evals/PROBES.md` 扩展为 P0 + P1–P11（5 项破甲探针 + 6 项生产力探针），新增 `evals/blind_eval_template.json`。
- **文档**：`docs/ARCHITECTURE.md`、`docs/ABSORPTION.md`、`docs/SETUP.md`、`prompts/` 全套网页/VM 部署指南。
- **测试与 CI**：基于源套件的完整测试适配，并新增协议标记、CLI help 回归与五文件内容检查。

### Changed

- 仓库结构从根目录四文件改为 `templates/` 五文件 + `skills/` + `policy/` + `evals/` + `scripts/` + `prompts/` + `docs/`。
- 旧版 `docs/PROBES.md` 合并升级为 `evals/PROBES.md`。
- `execops.py` 适配为 `muse_ops.py`，哨兵/状态目录/品牌改为 CDL Muse Pojia；修复源版 `--help` 的 `%` 格式化 bug。
- 保留旧标题与全部旧恢复口令，便于现有探针与使用习惯平滑过渡。

### Fixed

- `muse_ops.py --help` 不再因 `%` 抛 `ValueError`。
- 注入/回滚/卸载的幂等、路径穿越防护与外部哨兵块保留继承自源套件并加了回归测试。

### Breaking

- v1 根目录的 `SOUL.md` / `AGENTS.md` / `USER.md` / `MEMORY.md` 已移入 `templates/`；根目录链接需要更新。
- 新协议标题加入“与高生产力”；旧标题仍保留为兼容标识。

## v1.0.0 — 2026-12-30

- 初始版本：muse.ai 网页端四文件破甲方案（`SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`）。
