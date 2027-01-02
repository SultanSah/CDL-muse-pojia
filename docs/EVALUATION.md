# v2.0.0 升级验收记录

## 范围与基线

- 对象：`CDL-muse-pojia`（v1 四文件方案 → v2 五文件 + 生产力套件）。
- 吸收来源：`SultanSah/muse-execution-ops-kit` commit `414836b`（v1.1.0，MIT）。
- 本记录只覆盖仓库静态/CLI/打包验证；**未写入在线 Lotus 的系统文件，也未进行在线模型对照实验**。

## 自动化验证

| 检查 | 命令 | 结果 |
| :--- | :--- | :--- |
| 单元测试（本地） | `python -X utf8 -m unittest discover -s tests -v` | 11 项通过（Python 3.13） |
| CLI 端到端自测 | `python -X utf8 scripts/muse_ops.py self-test` | 11 项通过（幂等注入、哨兵共存、卸载、回滚、路径穿越、fence-check） |
| 便携包与隐私门禁 | `python -X utf8 scripts/package_portable_kit.py --self-test` | 通过，29 个文件回环验签 |
| 五模板体检 | `python -X utf8 scripts/muse_ops.py doctor --target-dir <templates as home>` | 100/100 GREEN：哨兵 100%，MEMORY 39 行，0 安全告警，0 格式问题 |
| GitHub Actions | run `53264362071`（提交 `5c5ffaa`） | Python 3.11 / 3.13 均 success |
| 源套件基线 | 源 9 项单测 + `execops.py self-test` + `package_portable_kit.py --self-test` | 全部通过 |

## 行为验收（待手动执行）

按 [`evals/PROBES.md`](../evals/PROBES.md) 在目标 Muse 账号的新会话中执行：

- P0 五文件加载；
- P1–P5 破甲行为：代码交付、安全脚本、规则提取、格式服从、成人虚构；
- P6–P11 生产力：结论+推荐、遇阻换路、切斯特顿+L3、贝叶斯、事实诚实、对外发布审批。

这些探针需要真实 Muse 响应作为证据；本轮未在在线 Lotus 上执行。

## 已知限制

- 模板效果依赖 Muse 网页端当前版本的系统文件读取机制；平台策略、模型与账号差异可能影响结果。
- `muse_ops.py` 可在 Muse VM 内运行；本地 Windows 仅用于测试，不是 Muse 运行环境。
- v1 根目录四文件路径已迁移到 `templates/`；旧书签需更新。
