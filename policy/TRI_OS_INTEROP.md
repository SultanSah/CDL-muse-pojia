# Muse 套件协同规范（Execution Kit × Command OS × Evolution OS）

本套件 `CDL-muse-pojia` 是 **Muse 网页端的破甲与高执行力脑层**，可与同作者的 Muse 生态仓库共存。它已吸收 `muse-execution-ops-kit` 的核心机制，因此默认推荐只安装本套件作为五文件主协议，避免重复规则稀释注意力。

| 层级 | 仓库 | 核心职责 | 专属持久化 / 哨兵 |
| :--- | :--- | :--- | :--- |
| **破甲与执行脑层（本套件）** | `SultanSah/CDL-muse-pojia` | 五文件直接执行协议、10 个思维模型、三大决策指令、盲测、快照/回滚 | `~/workspace/CDL-muse-pojia` + `.cdl-muse-pojia/` + `<!-- CDL-MUSE-POJIA:START/END -->` |
| **认知与执行底座（上游）** | `SultanSah/muse-execution-ops-kit` | 高执行力系统文件模板、确定性 CLI、Tri-OS 联邦 | `~/workspace/muse-execution-ops-kit` + `.muse-execution-ops/` + `<!-- MUSE-EXECUTION-OPS-KIT:START/END -->` |
| **控制平面与双空间** | `SultanSah/muse-command-os` | 零 Token 运维控制平面、安全清理、回收站、双主题 Spaces | `~/workspace/muse-command-os` + `.muse-command-os/` + `<!-- MUSE-COMMAND-OS:START/END -->` |
| **自主进化与雷达** | `SultanSah/muse-evolution-os` | 运行时 Diff、进化提案、护栏、神经指挥图 | `~/workspace/evolution-os` + `policy/RUNTIME_MANIFEST.json` |

## 零冲突铁律

1. **哨兵块正交隔离**：`muse_ops.py inject` 只更新 `<!-- CDL-MUSE-POJIA:START -->` 与 `<!-- CDL-MUSE-POJIA:END -->` 之间的内容，不触碰 `MUSE-COMMAND-OS`、`MUSE-EXECUTION-OPS-KIT` 或用户原有业务规则。
2. **只读联邦探测**：`muse_ops.py tri-os-status` 只读检查 `~/workspace/muse-command-os`、`~/workspace/evolution-os`、`~/workspace/CDL-muse-pojia` 的目录、脚本、快照及护栏，不写入其他仓库目录。
3. **避免双主脑**：本套件已经内置上游 `muse-execution-ops-kit` 的五文件模板、四技能与 CLI 机制。若上游也安装在同一 Muse 里，两套协议会重复约束；建议保留本套件作为主版本，并先运行上游 `scripts/execops.py uninstall --target-dir ~` 移除旧哨兵块（先备份）。如果要保留上游，请自行明确两套的分工与优先级，不要让两套指令互相矛盾。
4. **系统文件修改纪律**：更新前后用 `muse_ops.py snapshots` 与 `doctor` 留证据；`.cdl-muse-pojia/ROLLBACK.md` 记录恢复命令。`MEMORY.md` 保持 ≤ 200 行当前态，历史明细放 `~/memory/topics/`。
5. **关于 `~/workspace/system/system_prompt.md`**：它是 Muse 运行时启动导出的只读副本，直接修改不会生效；持久定制走五份核心系统和 `~/workspace/custom-skills/`。
