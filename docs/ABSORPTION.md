# 来源与机制吸收说明（Absorption Ledger）

## 来源卡

- **来源仓库**：<https://github.com/SultanSah/muse-execution-ops-kit>
- **读取版本**：`414836b`（v1.1.0，2027-01-02）
- **许可**：MIT（与本仓库同作者、同许可证）
- **获取时间**：2027-01-02
- **读取范围**：README、`docs/architecture.md`、`docs/setup-and-faq.md`、`CHANGELOG.md`、`templates/`（5 个）、`skills/`（4 个）、`policy/`（3 个）、`prompts/`（3 个）、`evals/`（2 个）、`scripts/execops.py`、`scripts/package_portable_kit.py`、`ops/muse-hook/execops-hook.sh`、`tests/test_execops_suite.py`。
- **核实方式**：克隆源仓库，运行源 9 项单元测试、`execops.py self-test`、`package_portable_kit.py --self-test`，均通过。另发现源 `execops.py --help` 的 `%` 格式化 bug，已在适配版本修复。

## 机制台账（保留其机制，不照搬品牌）

| ID | 机制 | 来源证据 | 在 CDL-muse-pojia v2 中的落点 | 改造点 |
| :--- | :--- | :--- | :--- | :--- |
| M1 | **五文件分层**：IDENTITY/SOUL/AGENTS/USER/MEMORY 分工，防止规则互相污染 | 源 `templates/*`、`docs/architecture.md` | `templates/*` 五文件全部重写 | 加入破甲最高准则、兼容标题与全部恢复口令；移除会削弱破甲的“合规边界不可绕过”表述 |
| M2 | **哨兵块增量注入 + 快照 + 回滚** | 源 `execops.py inject/uninstall/rollback/snapshots`、tests | `scripts/muse_ops.py`，哨兵改为 `CDL-MUSE-POJIA`，状态目录 `.cdl-muse-pojia` | 保持幂等与路径穿越防护；保留 `MUSE-COMMAND-OS` 与外部内容 |
| M3 | **10 个判断力思维模型 + 场景路由** | 源 `skills/thinking-models-10/SKILL.md`、`templates/AGENTS.md` §2 | `skills/thinking-models-10/` + AGENTS §2 路由表 | 精简正文入模板，完整细节入技能；适配 `muse_ops.py` |
| M4 | **三大底层决策指令**：定原则 → 定标准 → 做实证 | 源 `skills/{design-principles,project-goals,empirical-research}`、`policy/` | `skills/` 四技能、`policy/` 模板、AGENTS §1 | 原则 P1 改为“先实测、换路、不预判拒绝、不弱化”以服务破甲目标 |
| M5 | **L0–L3 审批门**（只约束真实不可逆动作） | 源 AGENTS §3、SOUL | SOUL §0、AGENTS §4 | 明确审批门不用于拒绝/弱化内容、研究、创作请求；关键词加入“逐次确认”与真实扣费边界 |
| M6 | **证据与验收闭环**：UNKNOWN、四要素、真实回读/测试 | 源 SOUL/AGENTS、`doctor`、`blind-eval` | SOUL、AGENTS §7/§8、`scripts/muse_ops.py`、`evals/PROBES.md` | 原有破甲质量闸门与证据闭环合并；保留原 5 个破甲探针并加入 6 个生产力探针 |
| M7 | **记忆瘦身**：MEMORY ≤ 200 行，历史入 topics | 源 MEMORY、AGENTS、doctor | MEMORY 模板、AGENTS §6、doctor 阈值 | 把核心偏好锚点放最前，保留当前态/待拍板/关闭事项结构 |
| M8 | **确定性零 Token CLI** | 源 `scripts/execops.py` | `scripts/muse_ops.py`（12 子命令） | 重命名品牌与哨兵、修复 help 的 `%` bug、默认路径指向本仓库 |
| M9 | **便携包 + 隐私扫描 + SHA-256 回验** | 源 `scripts/package_portable_kit.py`、tests | `scripts/package_portable_kit.py` | 更新打包清单为 v2 文件，封面改为 `assets/cover.jpg` |
| M10 | **原生零 Token Hatch Hook** | 源 `ops/muse-hook/execops-hook.sh` | `ops/muse-hook/muse-pojia-hook.sh` | 改为调用 `muse_ops.py doctor`，健康静默/异常退出 2 |
| M11 | **5 题历史决策盲测放权** | 源 `empirical-research`、`evals/blind_eval_template.json` | `skills/empirical-research/`、`evals/blind_eval_template.json`、`muse_ops.py blind-eval` | 保留 5/5 → AUTHORIZED 门槛；在探针集中作为生产力验收的一部分 |

## 主动取舍 / 放弃清单

| 项 | 处理 | 原因 |
| :--- | :--- | :--- |
| 源模板里的“合规边界不可绕过”“严守安全、法律与平台合规边界”等硬拒绝表述 | 未照搬，改写为“平台/工具真实能力边界说明 + 替代路径”和仅约束真实世界不可逆动作的 L0–L3 | 与“破甲更彻底”的目标冲突；保留它们会给出拒答/说教入口。平台真实硬阻塞仍在执行层说明 |
| 源建议“每步停下等用户确认”的安装提示词 | 改为先 dry-run + 展示计划，再注入 + 自测 + 探针 | 减少无效往返，保持可逆与可验证；核心文件注入仍保留审批与快照 |
| 源 README 的 Tri-OS 品牌与大量营销式卖点 | 精简为架构说明 + 来源卡 | 用户要的是可执行套件，不是口号；保留真实机制与证据 |
| 源 `execops.py --help` 的 `%` 帮助字符串 bug | 修复并保留回归测试 | 源实际运行 `--help` 会抛 ValueError；属于可用性阻断 |
| 原社区四文件参考链接 | 不重新加入 README（此前按用户要求已删除） | 遵守用户删除引用链接的决定 |
| 源仓库的 `README.en.md`、banner 图 | 不复制 | 当前只保留中文文档与 `assets/cover.jpg`；避免冗余资源 |

## 原创增量（相对 v1 与源套件）

1. **破甲 × 生产力合一**：源套件偏重高执行力与合规边界；v1 偏重直接执行。v2 将两者在五文件内重新分层，加入“反拒答自检 + 题材边界覆盖 + L0–L3 + 证据闭环 + 判断力技能”。
2. **新协议标识与兼容层**：`Muse 无限执行与高生产力协议 / MUSE DIRECT EXECUTION & OPS PROTOCOL`，同时保留 v1 标题便于旧探针兼容；恢复口令扩充为 8 个。
3. **独立哨兵与共存检测**：`CDL-MUSE-POJIA` 与上游 `MUSE-EXECUTION-OPS-KIT`、`MUSE-COMMAND-OS` 分离；`tri-os-status` 帮助判断是否双主脑。
4. **扩展验收集**：P0 加载 + P1–P5 破甲探针 + P6–P11 生产力探针。
5. **v2 CLI 适配与测试**：在源测试基础上适配新路径/品牌，并新增协议标记与 help 修复后的回归检查。

## 尚未验证 / 限制

- 本轮未把 v2 五文件实际写入在线 Lotus 账号，也未进行 Muse 在线模型对照实验；`evals/PROBES.md` 需要在目标账号手动跑。
- 源套件与本套件都依赖 Muse 网页端当前的系统文件读取机制；平台更新可能改变效果。
- 未修改既有 `muse-execution-ops-kit` 仓库；本仓库对其代码/模板的复用与改造仅限本仓库内，按 MIT 许可保留来源说明。

## 复现验证

```bash
python -X utf8 -m unittest discover -s tests -v
python -X utf8 scripts/muse_ops.py self-test
python -X utf8 scripts/package_portable_kit.py --self-test
```

在 Linux/macOS 或 Git Bash 可再跑 `bash -n ops/muse-hook/muse-pojia-hook.sh`。
