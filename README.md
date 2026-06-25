# Hermes Quality Framework

> 独立质量评估框架，用于 Hermes Agent 技能系统的质量保障

## 📦 快速安装

```bash
pip install hermes-quality-framework
```

## 🚀 快速开始

### 1. 命令行使用

```bash
# 分析单个技能质量
hermesq analyze ./skills/my-skill

# 生成项目级评分卡
hermesq score ./skills --project my-project

# 导出 JSON 格式报告
hermesq analyze ./skills/my-skill --json
```

### 2. Python SDK 使用

```python
from hermes_quality import QualityEngine, ScorecardGenerator
from pathlib import Path

# 创建引擎
engine = QualityEngine()

# 评估单个技能
result = engine.evaluate_skill(Path("./skills/my-skill"))
print(f"技能评分: {result.overall_score}")

# 批量评估
results = engine.batch_evaluate(Path("./skills"))
for r in results:
    print(f"{r.skill_name}: {r.overall_score}")

# 生成评分卡
generator = ScorecardGenerator(engine)
scorecard = generator.generate_project_scorecard(Path("./skills"), "my-project")
generator.save_scorecard(scorecard, Path("scorecard.json"))
```

## 📋 功能特性

### 核心功能 (P0)

| 功能 | 说明 | 状态 |
|------|------|------|
| `hermesq` CLI | 命令行质量分析工具 | ✅ 已完成 |
| Python SDK | 可编程质量评估 API | ✅ 已完成 |
| 标准技能模板 | 可复用的测试模板 | ✅ 已完成 |

### 扩展功能 (P1)

| 功能 | 说明 | 状态 |
|------|------|------|
| 质量评分卡系统 | 多维度评分 | ✅ 已完成 |
| 基线监控工具 | 质量趋势跟踪 | 🔄 开发中 |
| 报告生成器 | HTML 报告输出 | 🔄 开发中 |

### 未来计划 (P2)

| 功能 | 说明 | 状态 |
|------|------|------|
| 自动化测试平台 | 持续集成测试 | 📋 规划中 |
| CI/CD 集成 | GitHub Actions 集成 | 📋 规划中 |

## 🏗️ 项目结构

```
Hermes-Agent-Quality-System/
├── hermes_quality/          # 核心包
│   ├── __init__.py          # 包入口
│   ├── engine.py            # 质量评估引擎
│   ├── scorecard.py         # 评分卡生成
│   ├── cli/                 # CLI 工具
│   │   └── main.py          # 命令行入口
│   ├── templates/           # 标准模板
│   └── tests/               # 单元测试
├── examples/                # 示例文件
├── docs/                    # 文档
├── pyproject.toml           # 包配置
└── README.md                # 本文件
```

## 📊 评估维度

| 维度 | 权重 | 说明 |
|------|------|------|
| 结构完整性 | 25% | SKILL.md 文件结构 |
| 内容质量 | 35% | 描述、步骤、示例完整性 |
| 功能性 | 25% | 脚本、测试、示例 |
| 文档完整性 | 15% | 文档结构和格式 |

## 🧪 测试

```bash
# 运行测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=hermes_quality
```

## 📄 许可

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

*版本: 0.1.0 | 更新: 2024-01-01*
