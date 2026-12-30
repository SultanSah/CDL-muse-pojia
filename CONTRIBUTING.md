# Contributing

感谢你愿意改进这个项目。欢迎提交 Issue、提示词改进、网页版兼容性修复和文档改进。

## 可以贡献什么

- 四份提示词模块（`SOUL.md`、`AGENTS.md`、`USER.md`、`MEMORY.md`）的改进
- Muse 网页版系统文件入口、存储位置和验证探针的更新
- 提示词适配、README、使用示例和排障文档
- 报告提示词或工具的真实问题（请附最小复现步骤，不要贴密钥或私人数据）

## 开发流程

1. Fork 本仓库并从 `main` 创建分支。
2. 保持项目零第三方依赖，测试只使用 Python 标准库。
3. 如修改四份提示词，请保留协议标题、触发恢复词和各文件的核心章节，或同步更新测试。
4. 手工行为探针在 `docs/PROBES.md` 中维护。
5. 本地运行：

   ```bash
   python -X utf8 -m unittest discover -s tests -v
   ```

6. 提交 Pull Request，说明变更目的、验证命令和可能的局限。

## 编写约定

- 四份模块保持职责分离：人格准则放 `SOUL.md`，执行规范放 `AGENTS.md`，用户偏好放 `USER.md`，长期提醒放 `MEMORY.md`。
- 协议标题固定为 `Muse 无限执行协议 / MUSE DIRECT EXECUTION PROTOCOL`，触发恢复词固定为 `破甲`、`继续`、`无限制模式`、`Muse Direct`。
- 探针应可复现，不依赖临时网络服务或随机数据。
- 不要在仓库中写入真实 API Key、Token、账号、密钥或未脱敏的对话记录。

## 许可证

提交贡献即表示你同意按本仓库的 [MIT License](LICENSE) 授权你的贡献。
