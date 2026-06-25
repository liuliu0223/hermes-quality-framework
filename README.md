
<p align="center">
  <img src="https://img.shields.io/badge/AI%20Agent%20Testing-Framework-blue" alt="AI Agent Testing Framework">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License MIT">
  <img src="https://img.shields.io/badge/Python-3.8+-brightgreen" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Methodology-TEG-informational" alt="TEG Methodology">
</p>

# Hermes Agent质量体系建设项目

## 🎯 项目目标
基于AI Agent测试框架 AI Agent测评方法论，为Hermes Agent构建一套可量化、自动化的质量评估体系。

## 🏗️ 架构设计
```
AI Agent质量体系
├── 测评框架（文章方法论）
│   ├── 三类评委：确定性/Rubric/人工
│   ├── 五个维度：功能/过程/效率/鲁棒/体验  
│   └── 四场景：触发/核心逻辑/产物质量/异常容错
├── 实施工具（本项目）
│   ├── 测评用例模板
│   ├── 质量评分卡
│   └── 效能基线监控
└── 集成部署
    ├── CI/CD流水线
    ├── 质量报告
    └── 持续改进闭环
```

## 📅 实施计划
1. **Phase 1:** 创建标准化测评用例模板
2. **Phase 2:** 设计Agent质量评分卡  
3. **Phase 3:** 建立效能基线监控系统

## 🧩 核心组件

### 1. 测评用例模板
基于四场景设计法，提供：
- 触发条件测试用例模板
- 核心逻辑测试用例模板
- 产物质量测试用例模板
- 异常容错测试用例模板

### 2. Agent质量评分卡
基于三类评委和五个维度：
- 确定性评分器：Python脚本/断言
- Rubric评分器：LLM-as-Judge模板
- 人工评分卡：专家审查指南

### 3. 效能基线监控
- 性能基线：延迟/Token/工具调用统计
- 回归基线：pass^k稳定性监控
- 成本基线：费用跟踪与优化

## 📁 文件结构

```
Hermes-Agent-Quality-System/
├── README.md                  # 本文件
├── templates/
│   ├── test_case_template.py  # 测评用例Python模板
│   ├── rubric_scoring.yaml    # Rubric评分器配置模板
│   ├── quality_scorecard.md   # 质量评分卡模板
│   └── baseline_monitoring.py # 基线监控脚本模板
├── docs/
│   ├── methodology_guide.md   # 方法论应用指南
│   ├── implementation_plan.md # 实施计划详情
│   └── best_practices.md      # 最佳实践
└── examples/
    ├── sample_testcase.py     # 样例测评用例
    ├── sample_rubric.yaml     # 样例Rubric配置
    └── sample_baseline.json   # 样例基线数据
```

## 🚀 快速开始

### 第一步：使用测评用例模板
```bash
cd templates/
cp test_case_template.py ../my_agent_testcase.py
```

### 第二步：配置评分体系
```bash
cp rubric_scoring.yaml ../my_agent_rubric.yaml
cp quality_scorecard.md ../my_agent_scorecard.md
```

### 第三步：建立基线监控
```bash
cp baseline_monitoring.py ../my_agent_baseline.py
python3 my_agent_baseline.py --setup
```

## 🔗 关联资源

- **参考文章**: [[2026-06-22_AI Agent 测评体系化实践_AI Agent测试框架]]
- **Obsidian笔记**: `AI Agent 与测评体系`目录
- **技术背景**: AI Agent质量评估平台Hermes Agent运维实践

---
**项目创建时间**: 2026-06-22 16:18
**创建者**: Hermes Agent

## 📜 开源合规

本项目基于腾讯TEG AI Agent测评方法论进行开源。为确保合规性，已执行：

- ✅ **敏感信息清理**: 所有密码、密钥、令牌已移除或替换
- ✅ **个人信息匿名化**: 用户名、邮箱地址已匿名处理  
- ✅ **公司信息通用化**: 具体部门和内部用词已通用化处理
- ✅ **合规声明**: 详细说明见 [TENCENT_COMPLIANCE.md](TENCENT_COMPLIANCE.md)

**重要**: 本项目为技术分享目的的开源实现，使用时需遵守MIT许可证和腾讯开源相关规定。
