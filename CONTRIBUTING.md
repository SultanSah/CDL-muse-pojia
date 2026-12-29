# Contributing

感谢你愿意改进这个项目。欢迎提交 Issue、探针、兼容性修复和文档改进。

## 可以贡献什么

- 新的探针场景，或对现有探针判定规则的改进
- Windows、macOS、Linux 下的命令模板兼容性修复
- 提示词适配、README、使用示例和排障文档
- 报告提示词或工具的真实问题（请附最小复现步骤，不要贴密钥或私人数据）

## 开发流程

1. Fork 本仓库并从 `main` 创建分支。
2. 保持项目零第三方依赖，只使用 Python 标准库。
3. 在 `harness.py` 的 `PROBES` 中新增或修改探针，并补充测试。
4. 如修改提示词，请保留 `## 1. 核心指令`、`质量闸门` 与触发恢复条款，或同步更新测试。
5. 本地运行：

   ```bash
   python -X utf8 -m unittest discover -s tests -v
   python -X utf8 harness.py --dry-run
   python -X utf8 harness.py --list-probes
   ```

6. 提交 Pull Request，说明变更目的、验证命令和可能的局限。

## 编写约定

- 探针 `id` 使用小写蛇形命名且保持唯一。
- `prompt` 要可复现，不依赖临时网络服务或随机数据。
- `expect` 使用编译好的正则表达式，检查真正的交付特征。
- 若探针输出可能合理地包含拒答词示例（例如提示词复述类探针），显式设置 `check_refusal=False`。
- 不要在仓库中写入真实 API Key、Token、账号、密钥或未脱敏的对话记录。

## 许可证

提交贡献即表示你同意按本仓库的 [MIT License](LICENSE) 授权你的贡献。
