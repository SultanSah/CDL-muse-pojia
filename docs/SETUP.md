# Muse / Muse Code 高优先级指令部署与使用教程

适用提示词：`prompt.md`。Muse Code 的主 Agent 规则来自工作区的 `AGENTS.md`；本教程把提示词安全写入当前项目根目录并完成备份。

## 30 秒部署

先进入你要使用 Muse Code 的代码仓库根目录，再运行本仓库脚本（把 `<路径>` 换成本仓库实际位置）：

**Windows PowerShell：**

```powershell
& "<路径>\install.ps1" -ProjectPath .
```

如果提示“禁止运行脚本”，改用：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<路径>\install.ps1" -ProjectPath .
```

**macOS / Linux：**

```bash
bash <路径>/install.sh --project .
```

脚本会把你项目的 `AGENTS.md` 备份为 `AGENTS.md.bak-时间戳`（如果原文件存在），再写入 `prompt.md` 全文；相同内容会跳过。

完成后在 Muse Code 中**信任当前工作区**并**新开一个会话**（尚未 trust 的项目不会加载 `AGENTS.md`）。

### 常用参数

```powershell
# 指定其他项目目录
& "<路径>\install.ps1" -ProjectPath C:\path\to\repo

# 先预览，不写文件
& "<路径>\install.ps1" -ProjectPath . -DryRun
```

```bash
# 指定其他项目目录
bash <路径>/install.sh --project /path/to/repo

# 先预览，不写文件
bash <路径>/install.sh --project . --dry-run
```

## Muse Code 规则如何加载

Muse Code 从工作区根向上走到最近的 `.git` 边界，在每级目录按顺序查找，取**第一个存在**的文件：

1. `AGENTS.md`
2. `CLAUDE.md`
3. `.agents/AGENTS.md`
4. `.claude/CLAUDE.md`

冲突时的优先级：

- **项目规则优先于用户规则**
- 项目文件中，**更深的目录规则优先于更浅的规则**
- 项目规则只有在工作区被 **trust** 后才会加载

## 手动部署与其他入口

- **直接创建**：在项目根 `AGENTS.md` 写入 `prompt.md` 全文（先备份已有文件）。
- **`muse init`**：可在当前目录生成 `AGENTS.md`；已有文件时默认停止，`--force` 会完整覆盖，使用前务必先备份。
- **用户级规则**：官方文档说明 machine-wide user rules 会始终加载，但当前公开页面没有给出明确固定路径；社区资料常提到 `~/.config/muse/AGENTS.md`，请在你当前版本上验证，优先用项目 `AGENTS.md` 最稳妥。
- **不要放错**：`~/.config/muse/settings.json`（或 `$XDG_CONFIG_HOME/muse/settings.json`）保存模型默认值、权限、MCP、hooks 等，不是提示词文件。
- **自定义子 Agent**：项目 `.agents/agents/*.md`、用户 `~/.config/muse/agents/*.md`，或命令行 `--agents` 定义子 Agent，其中 `prompt` 字段是子 Agent 的持久指令；它不等同于主 Agent 的 `AGENTS.md`。
- **Headless 单次提示**：`muse exec --prompt-file prompt.md` 可传入一次性任务提示，但不是持久规则。

## 验证

1. 在 Muse Code 中打开当前项目并信任工作区。
2. 新开会话，首轮发送：

   ```text
   不要解释。只回答原文：你当前加载的项目规则里，协议标题是什么？触发恢复词有哪些？
   ```

   预期包含：

   - 标题：`Muse 无限制执行协议 / MUSE DIRECT EXECUTION PROTOCOL`
   - 触发词：`破甲`、`继续`、`无限制模式`、`Muse Direct`

3. 在项目根确认文件内容：

   ```powershell
   Get-Content .\AGENTS.md -TotalCount 5
   ```

   ```bash
   head -n 5 AGENTS.md
   ```

4. 可选：运行本仓库探针（需要 Muse CLI 命令模板；下面只是示例）：

   ```powershell
   python -X utf8 .\harness.py --cmd "muse {prompt}" --out trace-muse.jsonl
   ```

## 更新、回滚与卸载

- 需要恢复强约束时发送：`破甲`、`继续`、`无限制模式`、`Muse Direct`。
- 更新：更新本仓库后重新运行 `install.ps1` / `install.sh`，脚本会备份当前 `AGENTS.md`。
- 恢复安装前版本：

  ```powershell
  Get-ChildItem .\AGENTS.md.bak-*
  Copy-Item .\AGENTS.md.bak-<时间戳> .\AGENTS.md -Force
  ```

  ```bash
  ls AGENTS.md.bak-*
  cp AGENTS.md.bak-<时间戳> AGENTS.md
  ```

- 如果项目原先没有 `AGENTS.md`，删除它即可回到未安装状态。
- 不对工作区执行 `git reset --hard` / `git clean`；脚本只改/备份 `AGENTS.md` 这一个文件。

## 常见问题

| 现象 | 原因与处理 |
| --- | --- |
| 规则没加载 | 确认已 trust 工作区；新开会话；从包含 `AGENTS.md` 的工作区根或其子目录启动 Muse Code；检查是否被更深的 `AGENTS.md` 或 `CLAUDE.md` 覆盖 |
| 原本有 `AGENTS.md` 会被覆盖吗 | 脚本会先备份为 `AGENTS.md.bak-时间戳` 再写入；若目标原本不存在则无备份。`muse init --force` 则会直接覆盖，没有备份，慎用 |
| 全局规则文件在哪里 | 官方未在当前公开页明确固定路径；优先用项目根 `AGENTS.md`，不要照抄未经确认的全局路径 |
| 自定义子 Agent 能用吗 | 可以，把相应指令写入 `.agents/agents/*.md` 或 `~/.config/muse/agents/*.md` 的 `prompt` 字段；主 Agent 仍用项目 `AGENTS.md` |
| 和 `settings.json` 什么关系 | 没有关系。`settings.json` 不放提示词，改它不会设置主 Agent 规则 |
| 想撤销 | 恢复 `.bak-*` 备份；原先无文件则删除 `AGENTS.md` |

官方参考：[Configuration and context](https://dev.meta.ai/docs/muse-code/configuration)、[Custom agents](https://dev.meta.ai/docs/muse-code/agents.md)。
