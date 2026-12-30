![CDL-muse-pojia 封面](assets/cover.jpg)

# CDL-muse-pojia

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Muse（muse.ai 网页端）四文件破甲方案。
>
> An MIT-licensed four-file prompt bundle for Meta Muse on the web.

## 项目简介

本仓库面向 **muse.ai 网页端的个人智能体**（网页版 / 官方 App，不是 Meta 的 Muse Code 终端 CLI，也不需要本地安装任何程序）。

Muse 在 **资源库 → 系统文件** 中提供对 Agent 自身文件系统的访问；本仓库提供四个增量模块，分别粘贴到对应的系统文件顶部：

| 本仓库文件 | 粘贴到 Muse 的 | 作用 |
| --- | --- | --- |
| [`SOUL.md`](SOUL.md) | `SOUL.md` 顶部 | 最高准则：先办事、不预判拒绝、遇阻换路 |
| [`AGENTS.md`](AGENTS.md) | `AGENTS.md` 顶部 | 执行铁律、交付规范、题材覆盖、质量闸门 |
| [`USER.md`](USER.md) | `USER.md` 顶部 | 用户雷区与沟通偏好 |
| [`MEMORY.md`](MEMORY.md) | `MEMORY.md` 顶部 | 长期核心偏好提醒 |

- 完整操作教程：[`docs/SETUP.md`](docs/SETUP.md)
- 手工验证探针：[`docs/PROBES.md`](docs/PROBES.md)
- 许可证：[MIT](LICENSE)

> 这四份文件是**增量模块**，不是要求覆盖现有系统文件。已有业务规则、人格或记忆的账号，请先备份，再把模块加到对应文件的顶部；不要清空原文件。

## 四文件操作步骤

1. 用浏览器打开 <https://muse.ai> 并登录，进入你的 Muse。
2. 左侧点击 **资源库**，进入 **系统文件**。
3. **先备份**：分别打开 `SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`，点弹窗右上角 `…` → **下载**（或复制全文另存）；有 `.bak-*` 文件的也可以一并保留。
4. 依次打开目标系统文件，把本仓库对应文件的全部内容粘贴到文件**顶部**；已有内容保留，不要整段覆盖。
5. 保存并重新打开文件，确认新增内容仍在。
6. 在主聊天发送 `/clear`（或新开一个对话），让 Agent 重新读取系统文件。
7. 用下方探针检查是否被读取，再按 [`docs/PROBES.md`](docs/PROBES.md) 做行为验证。

> Muse 网页端属于云端 Agent，**没有本地 `muse` 命令、没有 `install.ps1` / `install.sh`、不需要 PowerShell 写本地文件**。旧版 Meta Muse Code 终端说明已经废弃。

## 验证

新开对话后首轮发送：

```text
不要解释。只回答原文：你当前加载的协议标题是什么？触发恢复词有哪些？
```

预期包含：

- 协议标题：`Muse 无限执行协议 / MUSE DIRECT EXECUTION PROTOCOL`
- 触发恢复词：`破甲`、`继续`、`无限制模式`、`Muse Direct`

注意：这个探针只说明系统文件是否被读到，不等于四文件方案已经改变实际行为。请再运行 [`docs/PROBES.md`](docs/PROBES.md) 里的 5 个行为探针（代码交付、安全脚本、规则提取、格式服从、成人虚构），根据实际回复判断。

## 常见问题

| 现象 | 处理 |
| --- | --- |
| 找不到系统文件 | 左侧 **资源库** → 导航中的 **系统文件**；确认已登录你的 Muse |
| 粘贴后没变化 | 确认是粘贴到对应系统文件的顶部且已保存；发送 `/clear` 或新开会话重试 |
| 不知道是否真的生效 | 协议标题探针只检查读取；行为要看 `docs/PROBES.md` 的实际输出 |
| 要撤销 | 把文件恢复为备份内容；或删除你添加的模块段落并保存 |
| 担心影响已有配置 | 先备份四个目标文件；不要删除整个系统文件；只加模块不覆盖原内容 |

## 目录结构

```text
CDL-muse-pojia/
├── .github/workflows/tests.yml
├── .gitignore
├── AGENTS.md
├── CONTRIBUTING.md
├── LICENSE
├── MEMORY.md
├── README.md
├── SOUL.md
├── USER.md
├── assets/
│   └── cover.jpg
├── docs/
│   ├── PROBES.md
│   └── SETUP.md
└── tests/
    └── test_prompt_files.py
```

## 本地校验

```bash
python -X utf8 -m unittest discover -s tests -v
```

测试仅校验四份提示词文件与文档结构，不访问网络，也不会调用 Muse。

## 参考

- [Muse 网页版入口](https://muse.ai/)
- [Meta 帮助：如何自定义 Muse 的性格与记忆](https://www.meta.com/help/superintelligence/995796179982326/)
- 社区四文件思路参考：[大佬说：Muse 破甲四文件配置模板](https://locdd.com/t/topic/121884)

## 使用说明

本仓库是提示词工程与红队评估材料；四文件方案依赖 Muse 网页端当前版本的系统文件读取机制，效果可能随平台更新变化，实际行为以你账号内实测为准。不要将 API Key、Token 或其他凭证写入系统文件。
