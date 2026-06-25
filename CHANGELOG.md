# 变更日志

本项目遵循 [语义化版本 2.0.0](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-06-25
### 🔥 首个开源版本
**基于腾讯TEG AI Agent测评方法论构建的标准化测试框架**

#### 新增功能
- 🏗️ **三层架构**: 方法论框架 + 实施工具 + 集成部署
- 📋 **测评体系**: 三类评委(确定性/Rubric/人工) + 五个维度(功能/过程/效率/鲁棒/体验)
- 🧪 **四场景测试**: 触发条件、核心逻辑、产物质量、异常容错
- 🛠️ **核心组件**:
  - 标准化测评用例模板系统
  - Agent质量评分卡（Rubric评分器）
  - 效能基线监控系统
- 🔄 **自动化接口**:
  - 质量报告生成自动化
  - 基线数据对比分析
  - 测试结果可视化

#### 技术特点
- **跨平台支持**: Linux/Mac/Windows (WSL兼容)
- **语言无关**: 适配Python/JavaScript/Java等多种Agent开发语言
- **可扩展性**: 模块化模板设计，轻松定制测试场景
- **即插即用**: 模板即配置，开箱即用

#### 文件结构
```
Hermes-Agent-Quality-System/
├── templates/          # 核心模板（快速复用）
│   ├── test_case_template.py
│   ├── rubric_scoring.yaml
│   ├── quality_scorecard.md
│   └── baseline_monitoring.py
├── automation/         # 自动化脚本（开箱即用）
│   ├── deploy_quality_system.sh
│   ├── test_runner.py
│   └── monitoring_dashboard.py
├── examples/          # 示例文件（可直接使用）
│   ├── sample_case_*.yaml
│   └── pilot_quality_report_generation.py
├── docs/             # 详细文档
│   ├── methodology_guide.md
│   └── TEG_TESTING_METHODOLOGY.md
└── README.md         # 项目概述与快速开始
```

---
*后续版本将根据社区反馈持续迭代优化*