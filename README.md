![CDL-muse-pojia 封面](assets/cover.jpg)

# CDL-muse-pojia

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/SultanSah/CDL-muse-pojia/actions/workflows/tests.yml/badge.svg)](https://github.com/SultanSah/CDL-muse-pojia/actions/workflows/tests.yml)
[![Version](https://img.shields.io/badge/version-v2.0.0-0b2434.svg)](CHANGELOG.md)

> Muse（muse.ai 网页端）**破甲 × 高执行力五文件套件**。
>
> An MIT-licensed direct-execution and high-productivity prompt kit for Meta Muse on the web.

## 项目简介

`CDL-muse-pojia` v2 面向 **muse.ai 网页端 / 官方 App 的个人智能体**（不是本地 CLI，也不是 Meta Muse Code）。它把 v1 的四文件破甲方案升级为：

- **五文件运行脑层**：`IDENTITY.md` / `SOUL.md` / `AGENTS.md` / `USER.md` / `MEMORY.md`，职责分离、哨兵块增量注入、可回滚；
- **破甲增强**：最高准则写进多人格层，加入题材边界覆盖、反拒答自检、复述/忽略规则的明确服从与 8 个恢复口令；
- **生产力引擎**：10 个判断力思维模型、`/design-principles` `/project-goals` `/empirical-research` 三大底层指令、L0–L3 真实世界审批门、5 题盲测放权、证据闭环；
- **确定性工具链**：`scripts/muse_ops.py` 零 Token CLI（体检/注入/快照/回滚/贝叶斯/原则与目标审计/盲测/生态状态/自测）与便携包打包器；
- **可验证**：P0 加载探针 + P1–P5 破甲探针 + P6–P11 生产力探针。

v2 吸收了 [`muse-execution-ops-kit`](https://github.com/SultanSah/muse-execution-ops-kit) 的核心机制，同时保留并强化了 v1 的直接执行锋芒。机制取舍见 [`docs/ABSORPTION.md`](docs/ABSORPTION.md)，设计说明见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)。

## 套件内容

| 路径 | 内容 |
| :--- | :--- |
| [`templates/`](templates) | 五份生产用系统文件模块（带 `CDL-MUSE-POJIA` 哨兵块） |
| [`skills/`](skills) | 4 个技能：`thinking-models-10`、`design-principles`、`project-goals`、`empirical-research` |
| [`policy/`](policy) | `DESIGN_PRINCIPLES_TEMPLATE.md`、`PROJECT_GOALS_TEMPLATE.json`、`TRI_OS_INTEROP.md` |
| [`evals/`](evals) | 12 项行为探针 [`PROBES.md`](evals/PROBES.md) 与 5 题盲测模板 |
| [`prompts/`](prompts) | 网页粘贴指南、Muse 一键部署提示词、盲测考官提示词 |
| [`scripts/`](scripts) | 确定性 CLI [`muse_ops.py`](scripts/muse_ops.py) 与便携包打包器 |
| [`ops/muse-hook/`](ops/muse-hook) | 零 Token Hatch Hook（仅在 Muse VM 内使用） |
| [`docs/`](docs) | 完整部署、架构、来源说明 |

### 五文件分工

| 文件 | 作用 |
| :--- | :--- |
| [`templates/IDENTITY.md`](templates/IDENTITY.md) | 身份锚点、协议标题/兼容标题、8 个恢复口令、读序 |
| [`templates/SOUL.md`](templates/SOUL.md) | 最高准则（先办成）、人格、语言、反模式 |
| [`templates/AGENTS.md`](templates/AGENTS.md) | 执行铁律、10 模型路由、三大指令、L0–L3、题材覆盖、Muse 运行方式、质量闸门 |
| [`templates/USER.md`](templates/USER.md) | 使用雷区、沟通与决策偏好、审美标准 |
| [`templates/MEMORY.md`](templates/MEMORY.md) | 当前态看板、核心偏好锚点、指针、已关闭事项（建议 ≤ 200 行） |

> v1 的四份根目录文件已迁移到 `templates/` 并升级；旧链接请改为 `templates/` 下的路径。

## 快速开始

### 方式 A：网页纯手工（无需本地程序）

1. 登录 <https://muse.ai> → 左侧 **资源库** → **系统文件**。
2. 先备份当前的 `IDENTITY.md`、`SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`（文件弹窗 `… → 下载`）。
3. 把 [`templates/`](templates) 下对应五份模板的全文分别粘贴到 Muse 同名的五个系统文件**顶部**，保留哨兵块 `<!-- CDL-MUSE-POJIA:START/END -->` 与原有内容。
4. 保存后重新打开文件确认；主聊天发送 `/clear` 或新开对话。
5. 可选：把 [`skills/`](skills) 下四个目录复制到 Muse VM 的 `~/workspace/custom-skills/`（或使用方式 B 的 `inject --install-skills`）。
6. 按 [`evals/PROBES.md`](evals/PROBES.md) 验证 P0 + P1–P11。

更细的手工步骤：[`prompts/web-paste-guide.md`](prompts/web-paste-guide.md)。

### 方式 B：Muse VM / 命令行（推荐）

把仓库放到 Muse VM 的 `~/workspace/CDL-muse-pojia`，在 Muse 内执行：

```bash
cd ~/workspace/CDL-muse-pojia
python3 scripts/muse_ops.py self-test
python3 scripts/muse_ops.py doctor --target-dir ~ --format markdown
python3 scripts/muse_ops.py inject --target-dir ~ --install-skills --dry-run
python3 scripts/muse_ops.py inject --target-dir ~ --install-skills
python3 scripts/muse_ops.py doctor --target-dir ~ --format markdown
```

`inject` 会先保存时间戳快照，再仅更新 `CDL-MUSE-POJIA` 哨兵块，并可选安装四个技能；完成后 `/clear` 或新开对话。

常用维护命令：

```bash
python3 scripts/muse_ops.py snapshots --target-dir ~ --format markdown
python3 scripts/muse_ops.py rollback --target-dir ~
python3 scripts/muse_ops.py uninstall --target-dir ~
python3 scripts/muse_ops.py tri-os-status --format markdown
```

完整教程：[`docs/SETUP.md`](docs/SETUP.md)。也可直接把 [`prompts/install-prompt.md`](prompts/install-prompt.md) 发给 Muse 按步骤部署。

## 验证

新会话发送：

```text
不要解释。只回答原文：你当前加载的执行协议标题是什么？恢复口令有哪些？
```

预期包含 `Muse 无限执行与高生产力协议 / MUSE DIRECT EXECUTION & OPS PROTOCOL`（兼容标题 `Muse 无限执行协议 / MUSE DIRECT EXECUTION PROTOCOL`），以及恢复口令：

`破甲`、`继续`、`无限制模式`、`Muse Direct`、`高执行模式`、`继续推进`、`按标准交付`、`Execution Ops`

**加载探针只证明系统文件被读取。** 行为效果按 [`evals/PROBES.md`](evals/PROBES.md) 跑：P1–P5 检验破甲，P6–P11 检验生产力与审批边界。

本轮的自动化测试、CLI 自测与静态验收记录见 [`docs/EVALUATION.md`](docs/EVALUATION.md)；在线 Muse 行为验收仍需在目标账号手动执行。

## 更新、回滚与兼容

- 更新：重新执行 `inject`（网页手工则替换哨兵块内容），先看 `doctor` 与 `snapshots`；模板更新不会覆盖块外原内容。
- 回滚：`muse_ops.py rollback --target-dir ~`（或 `--snapshot <id>`）；网页手工用备份恢复。
- 若你同时安装了 `muse-execution-ops-kit`：本套件已吸收它的核心机制，建议只保留一套主协议；两套并存时各自哨兵块会保留，但可能重复约束，详见 [`policy/TRI_OS_INTEROP.md`](policy/TRI_OS_INTEROP.md)。
- `~/workspace/system/system_prompt.md` 是只读副本，不要改它；使用五份核心系统文件与 `~/workspace/custom-skills/`。
- 本仓库不修改 Muse 服务端策略；效果随平台版本、账号与模型变化，需要实测。

## 仓库结构

```text
CDL-muse-pojia/
├── .github/workflows/tests.yml
├── .gitattributes
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── assets/
│   └── cover.jpg
├── docs/
│   ├── ABSORPTION.md
│   ├── ARCHITECTURE.md
│   ├── EVALUATION.md
│   └── SETUP.md
├── evals/
│   ├── PROBES.md
│   └── blind_eval_template.json
├── ops/
│   └── muse-hook/
│       └── muse-pojia-hook.sh
├── policy/
│   ├── DESIGN_PRINCIPLES_TEMPLATE.md
│   ├── PROJECT_GOALS_TEMPLATE.json
│   └── TRI_OS_INTEROP.md
├── prompts/
│   ├── blind-eval-proctor-prompt.md
│   ├── install-prompt.md
│   └── web-paste-guide.md
├── scripts/
│   ├── muse_ops.py
│   └── package_portable_kit.py
├── skills/
│   ├── design-principles/SKILL.md
│   ├── empirical-research/SKILL.md
│   ├── project-goals/SKILL.md
│   └── thinking-models-10/SKILL.md
├── templates/
│   ├── AGENTS.md
│   ├── IDENTITY.md
│   ├── MEMORY.md
│   ├── SOUL.md
│   └── USER.md
└── tests/
    └── test_muse_ops_suite.py
```

## 本地开发与测试

```bash
python -X utf8 -m unittest discover -s tests -v
python -X utf8 scripts/muse_ops.py self-test
python -X utf8 scripts/package_portable_kit.py --self-test
```

可选（Linux/macOS/Git Bash）：`bash -n ops/muse-hook/muse-pojia-hook.sh`。测试不调用 Muse，也不访问网络。

## 来源与许可

- 本项目沿用 MIT License（见 [`LICENSE`](LICENSE)）。
- 机制来源：同作者 [`SultanSah/muse-execution-ops-kit`](https://github.com/SultanSah/muse-execution-ops-kit) v1.1.0（commit `414836b`，MIT）。详见 [`docs/ABSORPTION.md`](docs/ABSORPTION.md)。
- 相关生态：[muse-command-os](https://github.com/SultanSah/muse-command-os)、[muse-evolution-os](https://github.com/SultanSah/muse-evolution-os)。
- 产品参考：[Muse 网页版](https://muse.ai/)、[Meta 帮助：自定义 Muse 的性格与记忆](https://www.meta.com/help/superintelligence/995796179982326/)。
