# Contributing

感谢你愿意改进这个项目。欢迎提交 Issue、模板/技能改进、CLI 修复和文档更新。

## 可以贡献什么

- 五份模板（`templates/`）的破甲完整性、分层清晰度与兼容性改进；
- 四个技能（`skills/`）与三大指令、10 模型的内容改进；
- `muse_ops.py`、便携包打包器、Hook 与测试的修复；
- Muse 网页端系统文件入口/行为探针的实测更新（请附版本、步骤与脱敏结果）。

## 开发流程

1. Fork 本仓库并从 `main` 创建分支。
2. 保持零第三方依赖，只使用 Python 3.10+ 标准库。
3. 改提示词时保留 `<!-- CDL-MUSE-POJIA:START/END -->` 哨兵、协议标题与恢复口令，或同步更新测试。
4. 改 CLI 时先跑通现有测试，再补充对应单元测试。
5. 本地验证：

   ```bash
   python -X utf8 -m unittest discover -s tests -v
   python -X utf8 scripts/muse_ops.py self-test
   python -X utf8 scripts/package_portable_kit.py --self-test
   ```

   Linux/macOS/Git Bash 可加跑 `bash -n ops/muse-hook/muse-pojia-hook.sh`。

## 编写约定

- 五文件分工不混写：身份锚点在 `IDENTITY.md`，人格/最高准则在 `SOUL.md`，执行手册在 `AGENTS.md`，偏好/雷区在 `USER.md`，当前态看板在 `MEMORY.md`。
- 模板是**增量模块**：只修改哨兵块内内容，绝不在模板里要求“清空原文件”。
- 不在仓库中写入真实 API Key、Token、账号、密钥、邮箱或未脱敏对话。
- 修改注入/回滚/卸载时，必须保留块外内容、幂等性与路径穿越防护。
- 探针应可复现，写清输入、预期和失败判定。

## 许可证

提交贡献即表示你同意按本仓库的 [MIT License](LICENSE) 授权你的贡献。上游 `muse-execution-ops-kit` 同样采用 MIT，相关机制来源已记录在 [`docs/ABSORPTION.md`](docs/ABSORPTION.md)。
