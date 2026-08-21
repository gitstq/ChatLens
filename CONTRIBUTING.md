# 贡献指南

感谢你对 ChatLens 的关注！我们欢迎各种形式的贡献。

## 🚀 如何贡献

### 1. 提交 Issue
- 使用 Issue 模板报告 Bug 或提出功能建议
- 详细描述复现步骤、预期行为和实际行为
- 附上相关的导出文件样例（脱敏后）

### 2. 提交 Pull Request
1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/your-feature-name`
3. 提交代码：`git commit -m 'feat: 添加新功能描述'`
4. 推送分支：`git push origin feat/your-feature-name`
5. 发起 Pull Request

## 📝 提交规范

遵循 [Angular Commit Message Conventions](https://github.com/angular/angular/blob/main/CONTRIBUTING.md#-commit-message-format)：

- `feat:` 新功能
- `fix:` 修复 Bug
- `docs:` 文档更新
- `style:` 代码格式（不影响功能）
- `refactor:` 代码重构
- `perf:` 性能优化
- `test:` 测试相关
- `chore:` 构建/工具相关

## 🧪 测试要求

- 新增功能必须配套单元测试
- 运行 `python -m pytest tests/ -v` 确保所有测试通过
- 确保代码在 Python 3.8+ 环境下兼容

## 🏷️ 新增平台支持

如果要添加新的 AI 平台解析器：
1. 在 `SUPPORTED_PLATFORMS` 中添加平台标识
2. 在 `PLATFORM_LABELS` 中添加显示名称
3. 在 `ConversationParser` 中添加 `_parse_xxx` 方法
4. 在 `_detect_platform` 中添加自动检测逻辑
5. 添加对应的测试用例和示例文件

## 📄 许可证

提交代码即表示你同意你的贡献在 MIT 许可证下发布。
