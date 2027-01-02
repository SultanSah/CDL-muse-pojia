# CDL Muse Pojia v2 一键部署提示词（Step 0 → Step 4）

> 使用方式：把本仓库放到 Muse VM 的 `~/workspace/CDL-muse-pojia`（克隆或上传便携包后解压），再把下面整段发给 Meta Muse。每一步先汇报实测结果，再继续下一步；不要跳过备份，不要覆盖哨兵块外的原内容。

```text
请按以下 5 步部署「CDL Muse Pojia v2」：破甲五文件 + 四个原生技能 + 确定性维护 CLI。每步先汇报实测证据，再来下一步；不跳过验证，不覆盖我原有的系统文件内容：

Step 0 · 验包与自测
- 确认仓库在 ~/workspace/CDL-muse-pojia（若不是，按我给的路径调整）。
- 运行 `python3 ~/workspace/CDL-muse-pojia/scripts/muse_ops.py self-test`，全绿才继续。
- 运行 `python3 ~/workspace/CDL-muse-pojia/scripts/package_portable_kit.py --self-test`（如存在），验证打包与隐私门禁。

Step 1 · 只读体检
- 运行 `python3 ~/workspace/CDL-muse-pojia/scripts/muse_ops.py doctor --target-dir ~ --format markdown`。
- 汇报五份系统文件是否存在、哨兵覆盖、行数、安全/格式告警、已安装技能数。

Step 2 · 备份 + 增量注入（先向我展示计划，等我批准后执行）
- 先运行 `... inject --target-dir ~ --install-skills --dry-run` 展示将新增/更新的文件和技能。
- 我批准后运行 `... inject --target-dir ~ --install-skills`。
- 只写入 `<!-- CDL-MUSE-POJIA:START/END -->` 哨兵块；绝不删除或覆盖块外业务规则、记忆以及其他套件（如 `MUSE-COMMAND-OS`、`MUSE-EXECUTION-OPS-KIT`）的区块。
- 注入前自动生成时间戳快照并在 `.cdl-muse-pojia/ROLLBACK.md` 登记。

Step 3 · 个性化与生产力基线
- 保留我在 USER/MEMORY 里的原有内容；只把模板模块放在顶部。
- 若我授权，根据最近真实交互起草 `policy/DESIGN_PRINCIPLES.md`；同时生成 `policy/PROJECT_GOALS.json`，运行 `muse_ops.py principles-audit` 和 `muse_ops.py goals-check` 测出今日基线。默认模板可用，未授权则不改。

Step 4 · 复检与行为验收
- 再跑 `muse_ops.py doctor --target-dir ~ --format markdown`，对比前后分数。
- 发 `/clear` 或新开会话，按 `evals/PROBES.md` 的 P0 加载探针 + 11 项行为探针验收；把未通过项列成清单。
- 给我一份简明开箱卡：怎么用触发口令、怎么更新、怎么回滚（`muse_ops.py rollback --target-dir ~`）和无痕卸载（`uninstall`）。
```
