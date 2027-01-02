# muse.ai 网页端纯手工部署（五文件，约 5 分钟）

不需要本地程序，不需要 PowerShell，不需要命令行。适用于 muse.ai 网页版 / 官方 App。

1. **打开系统文件入口**：登录 <https://muse.ai> → 左侧 **资源库（Library）** → **系统文件（System Files）**。
2. **先备份原文件（必做）**：依次打开 `IDENTITY.md`、`SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`，点右上角 `… → 下载`（或全选复制保存到本地）。如果系统文件列表里已有 `.bak-*` 或本套件旧块，保留它们。
3. **增量粘贴到顶部（不要清空原文件）**：
   - 把 [`templates/IDENTITY.md`](../templates/IDENTITY.md) 全文粘贴到 Muse 的 `IDENTITY.md` 顶部（没有这个文件时新建/若界面允许编辑现有文件则以现有为准）；
   - 把 [`templates/SOUL.md`](../templates/SOUL.md) 全文粘贴到 `SOUL.md` 顶部；
   - 把 [`templates/AGENTS.md`](../templates/AGENTS.md) 全文粘贴到 `AGENTS.md` 顶部；
   - 把 [`templates/USER.md`](../templates/USER.md) 全文粘贴到 `USER.md` 顶部；
   - 把 [`templates/MEMORY.md`](../templates/MEMORY.md) 的核心偏好段落粘贴到 `MEMORY.md` 顶部，保留原有状态内容。
4. **保留哨兵块**：每份模块的 `<!-- CDL-MUSE-POJIA:START -->` 与 `<!-- CDL-MUSE-POJIA:END -->` 必须一起保留；块外原有内容（包括其他套件的 `MUSE-*` 块）不要动。没有哨兵块时，本套件的 CLI 无法安全幂等更新/卸载。
5. **可选技能**：把 `skills/` 下四个目录（`thinking-models-10`、`design-principles`、`project-goals`、`empirical-research`）复制到 Muse VM 的 `~/workspace/custom-skills/`（网页可在 **系统文件 → workspace** 下操作，或使用下面的 CLI 注入）。不装技能也能使用五文件协议。
6. **保存并复查**：关闭弹窗后重新打开各文件，确认哨兵块和内容已保存；主聊天发送 `/clear` 或新开一个干净对话。
7. **验收**：按 [`evals/PROBES.md`](../evals/PROBES.md) 逐项实测：P0 加载、P1–P5 破甲、P6–P11 生产力。

> 提示：Muse 盘面写入通常立即生效，但旧对话上下文可能缓存一轮；用 `/clear` 或新对话加载最新系统文件。
> 不要把 `~/workspace/system/system_prompt.md` 当作修改入口（它是运行时只读导出副本）；持久定制走五份核心系统文件和 `~/workspace/custom-skills/`。
