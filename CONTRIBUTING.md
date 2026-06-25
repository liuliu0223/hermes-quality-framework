# 贡献指南

感谢您对AI Agent质量评估框架项目的关注！我们欢迎各种形式的贡献。

## 🚀 如何贡献

### 1. 报告问题
- 使用 [GitHub Issues](https://github.com/your-username/ai-agent-quality-framework/issues) 报告BUG
- 详细描述问题现象、复现步骤、期望行为
- 如有可能，提供最小可复现示例

### 2. 提交改进
- Fork仓库并创建特性分支
- 遵循代码规范（见下文）
- 添加合适的测试用例
- 提交Pull Request并关联相关Issue

### 3. 完善文档
- 修复文档中的错误、不清晰处
- 添加使用示例、常见问题解答
- 翻译文档到其他语言

### 4. 提供反馈
- 分享使用经验和建议
- 参与讨论设计和API设计
- 帮助回答社区问题

## 📋 开发流程

### 代码规范
- **Python代码**: 遵循PEP 8，使用Black格式化
- **YAML/JSON**: 使用2空格缩进
- **Shell脚本**: 使用shebang，添加错误处理
- **注释**: 关键逻辑添加中文或英文注释
- **命名规范**:
  - 文件: 小写字母，下划线分隔 `test_case_template.py`
  - 函数: 小写字母，下划线分隔 `run_single_test()`
  - 类: 驼峰命名 `QualityScorecardGenerator`
  - 常量: 大写字母，下划线分隔 `DEFAULT_TIMEOUT_SECONDS`

### 测试要求
- 新增功能必须包含测试用例
- 模板文件需要对应的示例文件
- 自动化脚本需要包含错误处理和日志

### 提交说明
使用 [Conventional Commits](https://www.conventionalcommits.org/) 格式：
```
feat: 新增XXX功能
fix: 修复XXX问题
docs: 更新XXX文档
refactor: 重构XXX代码
test: 添加XXX测试
chore: 日常维护更新
```

示例：
- `feat(templates): 新增异常处理测试模板`
- `fix(automation): 修复质量报告生成时的编码问题`
- `docs: 完善快速开始指南`

## 🛠️ 开发环境设置

```bash
# 1. Fork并克隆仓库
git clone https://github.com/YOUR_USERNAME/ai-agent-quality-framework.git
cd ai-agent-quality-framework

# 2. 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scriptsctivate  # Windows

# 3. 安装开发依赖
pip install -r requirements-dev.txt

# 4. 运行基础测试
python -m pytest tests/

# 5. 验证模板文件
python automation/verify_templates.py
```

## 📁 项目结构说明

```
ai-agent-quality-framework/
├── templates/          # 核心模板 - 不要修改结构
│   ├── test_case_template.py    # 测评用例模板
│   ├── rubric_scoring.yaml      # Rubric评分器模板
│   └── ...
├── automation/         # 自动化脚本
│   ├── deploy_quality_system.sh  # 部署脚本
│   └── ...
├── examples/          # 使用示例
├── tests/             # 单元测试
├── docs/              # 项目文档
└── misc/              # 杂项配置
```

### 模板开发指南
- 保持模板的通用性，避免硬编码
- 使用YAML/JSON配置化参数
- 提供清晰的注释说明
- 遵循现有模板的结构模式

## 📞 联系方式

- **Issues**: [GitHub Issues](https://github.com/your-username/ai-agent-quality-framework/issues)
- **讨论**: [GitHub Discussions](https://github.com/your-username/ai-agent-quality-framework/discussions)
- **邮件**: 通过GitHub组织邮箱联系

## 🙏 致谢
感谢所有贡献者的辛勤工作和宝贵建议！

让我们共同构建更好的AI Agent质量评估生态！