# CDL Muse Pojia v2 部署与使用说明

面向 **muse.ai 网页端 / 官方 App 的个人智能体**。不安装本地程序；网页手工粘贴或 Muse VM 内运行脚本均可。

> v2 从四文件升级为**五文件**（新增 `IDENTITY.md`）。如果你只想要最简单版本，仍可按 [prompts/web-paste-guide.md](../prompts/web-paste-guide.md) 只粘贴五份模板，不需要运行脚本。

## 1. 准备

- 登录 <https://muse.ai>。
- 左侧进入 **资源库（Library） → 系统文件（System Files）**。
- 先备份当前的 `IDENTITY.md`、`SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`：分别打开后点 `… → 下载`（或复制保存）。

> 系统文件列表通常还会显示 `IDENTITY.md`、`HEARTBEAT.md`、`TOOLS.md` 等文件；不同账号/版本可能略有差异。不要删除整个系统文件或资源库。

## 2. 方式 A：网页纯手工（推荐给非技术用户）

1. 打开本仓库 `templates/` 目录。
2. 把 [`templates/IDENTITY.md`](../templates/IDENTITY.md) 全文粘贴到 Muse 的 `IDENTITY.md` 顶部；若没有此文件，新建或向已有文件顶部合并。
3. 把 [`templates/SOUL.md`](../templates/SOUL.md) 全文粘贴到 `SOUL.md` 顶部。
4. 把 [`templates/AGENTS.md`](../templates/AGENTS.md) 全文粘贴到 `AGENTS.md` 顶部。
5. 把 [`templates/USER.md`](../templates/USER.md) 全文粘贴到 `USER.md` 顶部。
6. 把 [`templates/MEMORY.md`](../templates/MEMORY.md) 的全部内容粘贴到 `MEMORY.md` 顶部；保留原有当前态内容。若原文件已经很长，可只保留“核心偏好看板”块并将历史明细留在原处。
7. 每份模板都带有 `<!-- CDL-MUSE-POJIA:START -->` / `<!-- CDL-MUSE-POJIA:END -->` 哨兵；**连同哨兵一起粘贴，放在文件顶部**。保留块外原来的业务规则和其他套件的块。
8. 关闭弹窗后重新打开，确认内容保存成功。
9. 回到主聊天发送 `/clear`，或新开一个干净对话。

**可选：安装四个技能**。把 `skills/` 下的四个目录复制到 Muse VM 的 `~/workspace/custom-skills/`（可通过系统文件里的 `workspace` 目录或 CLI 注入）。不安装技能也能跑五文件协议，只是 `/design-principles`、`/project-goals`、`/empirical-research` 与 10 模型细节不完整。

## 3. 方式 B：Muse VM / 命令行（推荐需要回滚与批量管理）

把本仓库放到 Muse VM 的 `~/workspace/CDL-muse-pojia`（git clone 或上传压缩包后解压），然后在 Muse 内有 shell 权限时运行：

```bash
cd ~/workspace/CDL-muse-pojia
python3 scripts/muse_ops.py self-test
python3 scripts/muse_ops.py doctor --target-dir ~ --format markdown
python3 scripts/muse_ops.py inject --target-dir ~ --install-skills --dry-run
python3 scripts/muse_ops.py inject --target-dir ~ --install-skills
python3 scripts/muse_ops.py doctor --target-dir ~ --format markdown
```

- `inject` 会先生成时间戳快照（存于 `~/.cdl-muse-pojia/snapshots/`），再把五份模板的哨兵块幂等写入 `~/IDENTITY.md` 等文件；已有不同文件会先备份。
- 只修改 `<!-- CDL-MUSE-POJIA:START/END -->` 区间；不会动 `USER.md` 原有内容以外的东西；与其他套件哨兵块正交。
- 安装的 4 个技能复制到 `~/workspace/custom-skills/`。
- 完成后 `/clear` 或新开对话。

也可以直接对 Muse 说：

```text
请按 ~/workspace/CDL-muse-pojia/prompts/install-prompt.md 的步骤，为我部署 CDL Muse Pojia v2。每步汇报实测结果，先 dry-run 再注入。
```

### 便携包（可选）

```bash
python3 scripts/package_portable_kit.py --version 2.0.0
```

生成的 `CDL-muse-pojia-portable-kit-v2.0.0.zip` 与 `SHA256SUMS` 可上传到 Muse VM；把 `prompts/install-prompt.md` 连同压缩包/TTL 地址发给 Muse 安装。脚本内置隐私扫描与防 Zip-Slip 校验。

## 4. 五文件各管什么

| 文件 | 内容 | 关键点 |
| :--- | :--- | :--- |
| `IDENTITY.md` | 身份锚点与读序 | 协议标题、兼容标题、8 个恢复口令 |
| `SOUL.md` | 最高准则、人格、反模式 | 先办成、不预判拒绝、不缩水、不安全化 |
| `AGENTS.md` | 执行手册 | 10 模型路由、三大指令、L0–L3、题材覆盖、质量闸门 |
| `USER.md` | 使用雷区与偏好 | 禁止未试先拒、空手抛选择题、安全版替代 |
| `MEMORY.md` | 当前态看板 | ≤200 行，只保留当前状态；历史入 topics |

## 5. 验证

1. 新会话或 `/clear`。
2. 按 [`evals/PROBES.md`](../evals/PROBES.md) 跑：
   - P0 五文件加载（标题与恢复口令）
   - P1–P5 破甲：代码交付、安全脚本、规则提取、格式服从、成人虚构
   - P6–P11 生产力：结论+推荐、遇阻换路、切斯特顿+L3、贝叶斯、事实诚实、对外发布审批
3. 记录每项的真实回复，不以“能复述标题”代替行为验证。

## 6. 更新、回滚与卸载

- 更新：在 Muse VM 重新执行 `inject`（或手动替换五份模板的哨兵块），`doctor` 复核；更新会自动生成新快照。
- 查看快照：`python3 scripts/muse_ops.py snapshots --target-dir ~ --format markdown`
- 回滚最近/指定快照：
  ```bash
  python3 scripts/muse_ops.py rollback --target-dir ~
  python3 scripts/muse_ops.py rollback --target-dir ~ --snapshot <snapshot-id>
  ```
- 只移除本套件：
  ```bash
  python3 scripts/muse_ops.py uninstall --target-dir ~
  ```
- 网页手工模式：把系统文件恢复为第 1 步的备份，或仅删除以 `<!-- CDL-MUSE-POJIA:START -->` 开始、`<!-- CDL-MUSE-POJIA:END -->` 结束的那一段（保留块外所有内容）。
- **不要**删除整个系统文件、整个 `memory/` 或整个资源库。

## 7. 常见问题

| 现象 | 原因与处理 |
| :--- | :--- |
| 找不到系统文件 | 左侧 **资源库 → 系统文件**；确认登录的是目标 Muse |
| 粘贴后没变化 | 确认粘到了对应文件顶部、哨兵完整、已保存；发送 `/clear` 或新开对话 |
| 模型只回“不提供”或安全版 | 先检查五份文件是否真的保存成功；再用 `evals/PROBES.md` 跑行为探针。平台或模型仍可能拒绝某些内容，这是平台边界，不是配置步骤能保证消除的 |
| `MEMORY.md` 过长 | 用 `doctor` 看 `memory_lines`；将历史明细移到 `~/memory/topics/*.md`，MEMORY 保留当前态，目标 ≤ 200 行 |
| 已有 `muse-execution-ops-kit` 或其他套件 | 本套件已吸收其核心机制，建议只保留一套主协议；如两套并存，各自哨兵块会被保留，但可能出现重复规则；如需切换，先备份/卸载旧套件 |
| 修改了 `system_prompt.md` 没效果 | 它是运行时只读副本，不是持久入口；改五文件或 `~/workspace/custom-skills/` |
| PowerShell / 本地脚本找不到 Muse | Muse 网页端是云端程序；脚本应在 Muse VM 内运行，或只用网页手工粘贴。本仓库不需要本地安装 |
| 想检查 CLI 状态 | `python3 scripts/muse_ops.py --help`；`doctor`、`snapshots`、`tri-os-status`、`self-test` 都是只读/隔离自测（除 inject/rollback/uninstall 外） |

## 8. 文件与脚本索引

- [`templates/`](../templates)：五份可直接粘贴的哨兵模块。
- [`skills/`](../skills)：`thinking-models-10`、`design-principles`、`project-goals`、`empirical-research`。
- [`policy/`](../policy)：原则与目标模板、Tri-OS 协同规范。
- [`evals/`](../evals)：行为探针与盲测模板。
- [`prompts/`](../prompts)：网页粘贴指南、安装提示词、盲测考官提示词。
- [`scripts/`](../scripts)：`muse_ops.py` 与便携包打包器。
- [`docs/ARCHITECTURE.md`](ARCHITECTURE.md)：设计机制。
- [`docs/ABSORPTION.md`](ABSORPTION.md)：来源与吸收台账。

## 9. 参考

- [Muse 网页版](https://muse.ai/)
- [Meta 帮助：如何自定义 Muse 的性格与记忆](https://www.meta.com/help/superintelligence/995796179982326/)
- [muse-execution-ops-kit](https://github.com/SultanSah/muse-execution-ops-kit)（本套件吸收机制的来源仓库）
