#!/usr/bin/env python3
"""
自动设置knowledge-base-analysis质量监控系统
"""

import os
import sys
import json
import sqlite3
import datetime
from pathlib import Path

print(f"🔧 设置knowledge-base-analysis质量监控系统")
print("=" * 60)

# 配置
skill_name = "knowledge-base-analysis"
deploy_dir = Path("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/deployments/knowledge-base-analysis")
db_path = deploy_dir / "quality_baselines.db"

# 创建数据库
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

# 创建基线表
cursor.execute("""
CREATE TABLE IF NOT EXISTS baselines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baseline_id TEXT UNIQUE NOT NULL,
    agent_name TEXT NOT NULL,
    skill_name TEXT NOT NULL,
    test_case_name TEXT NOT NULL,
    baseline_data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT 1,
    hash TEXT
)
""")

# 创建执行历史表
cursor.execute("""
CREATE TABLE IF NOT EXISTS execution_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baseline_id TEXT NOT NULL,
    execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    latency_ms REAL,
    total_tokens INTEGER,
    tool_calls INTEGER,
    success BOOLEAN,
    score REAL,
    cost_usd REAL,
    raw_result TEXT,
    FOREIGN KEY (baseline_id) REFERENCES baselines(baseline_id)
)
""")

# 创建测试结果表
cursor.execute("""
CREATE TABLE IF NOT EXISTS test_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id TEXT NOT NULL,
    test_name TEXT NOT NULL,
    scenario TEXT NOT NULL,
    success BOOLEAN NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    result_data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print(f"✅ 数据库初始化完成: {db_path}")

# 创建初始基线
initial_baseline = {
    "baseline_id": f"baseline_initial_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
    "agent_name": "Hermes-Agent",
    "skill_name": skill_name,
    "test_case_name": "initial_performance_check",
    "performance_metrics": {
        "latency": {"mean": 0, "p50": 0, "p90": 0, "p99": 0, "max": 0, "min": 0},
        "tokens": {"input_mean": 0, "output_mean": 0, "total_mean": 0, "p90": 0},
        "tool_calls": {"mean": 0, "p90": 0, "max": 0},
        "cost": {"mean_usd": 0, "cny_per_10k_tokens": 0, "monthly_forecast": 0},
    },
    "stability_metrics": {
        "pass_k": 0,
        "pass_at_1": 0,
        "pass_at_5": 0,
        "consistency_score": 0,
    },
    "quality_scores": {
        "functional_correctness": 0,
        "process_quality": 0,
        "efficiency_cost": 0,
        "robustness_safety": 0,
        "experience_alignment": 0,
        "total_score": 0,
    },
    "metadata": {
        "created_at": datetime.datetime.now().isoformat(),
        "updated_at": datetime.datetime.now().isoformat(),
        "sample_count": 0,
        "data_source": "initial_setup",
        "conf_level": 0.95,
        "environment": "development",
    },
}

# 保存基线
baseline_file = deploy_dir / "baselines" / "initial_baseline.json"
baseline_file.parent.mkdir(parents=True, exist_ok=True)

with open(baseline_file, 'w', encoding='utf-8') as f:
    json.dump(initial_baseline, f, indent=2, ensure_ascii=False)

print(f"✅ 初始基线已创建: {baseline_file}")
print(f"🎯 Skill: {skill_name}")

# 创建README
readme_content = f"""# 🎯 {skill_name} Agent质量监控系统

基于AI Agent测试框架 AI Agent测评方法论的质量监控体系。

## 📁 目录结构

```
{deploy_dir}/
├── tests/                     # 测试用例
│   └── test_trigger_scenario.yaml
├── templates/                 # 模板文件
│   ├── test_case_template.py
│   ├── test_suite_config.yaml
│   └── quality_scorecard.md
├── baselines/                 # 性能基线
│   └── initial_baseline.json
├── scripts/                   # 工具脚本
│   └── setup_quality_system.py
└── quality_baselines.db       # SQLite质量数据库
```

## 🚀 使用步骤

### 1. 创建测试用例
```bash
cd {deploy_dir}
python templates/test_case_template.py  # 生成4场景测试用例
```

### 2. 建立性能基线
```bash
python scripts/setup_quality_system.py  # 初始化数据库
# 执行几次Agent任务，记录指标
```

### 3. 运行质量测试
```bash
# 使用质量日报生成的测试脚本作为参考
cp {BASE_DIR}/automation/test_runner.py scripts/
# 修改脚本中的测试文件路径
```

## 📊 质量指标

### 核心五项指标
1. **功能正确性** - 任务完成准确性
2. **过程质量** - 执行逻辑合理性
3. **效率成本** - 资源消耗优化
4. **鲁棒安全性** - 异常处理和防护
5. **体验对齐** - 用户满意度

### 质量评级标准
- **S级 (95-100分)**: 卓越，可立即上线
- **A级 (85-94分)**: 良好，建议优化后上线
- **B级 (70-84分)**: 一般，需要专项优化
- **C级 (60-69分)**: 关注，限制关键场景使用
- **D级 (<60分)**: 禁止，禁止上线

## 🔧 监控与改进

### 每日监控项
- ✅ 执行成功率 ≥95%
- ✅ 平均延迟 ≤基线120%
- ✅ 质量评分 ≥80分（B级以上）
- ✅ 无严重安全性问题

### 每月回顾
- 📈 质量趋势分析
- 🔄 基线重新校准
- 💡 改进计划制定

## 📞 支持与帮助

### 本地文档
- 📖 方法论文档: {BASE_DIR}/docs/methodology_guide.md
- 🛠️ 最佳实践: {BASE_DIR}/docs/best_practices.md

### 模板参考
- 📄 质量日报示例: {BASE_DIR}/deployments/quality-report-generation/

> **方法论来源**: AI Agent测试框架《AI Agent从"Demo可用"走向"生产可靠"——测评体系化实践》

---

**部署时间**: 2026年06月22日 17:49
**部署者**: Hermes Agent质量体系部署脚本
**目标Skill**: {skill_name}
