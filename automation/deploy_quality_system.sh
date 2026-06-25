#!/bin/bash

# ======================================================================
# Hermes Agent质量体系一键部署脚本
# 基于AI Agent测试框架 Agent测评方法论
# ======================================================================

set -e  # 出错时停止执行

echo "🎯 Hermes Agent质量体系部署工具"
echo "=================================================="

# ======================================================================
# 1. 参数配置
# ======================================================================

SKILL_NAME="${1:-}"  # 要部署的Agent技能名称
BASE_DIR="/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System"
DEPLOY_DIR="${BASE_DIR}/deployments/${SKILL_NAME}"

if [ -z "$SKILL_NAME" ]; then
    echo "❌ 请指定要部署的Agent技能名称"
    echo "   用法: $0 <技能名称>"
    echo ""
    echo "📋 可用选择:"
    echo "   quality-report-generation      # 质量日报生成 (已部署)"
    echo "   knowledge-base-analysis        # 知识库查询"
    echo "   investment-decision-support    # 投资决策支持"
    echo "   code-review-assistant          # 代码审查助手"
    echo "   daily-news-summary            # 每日新闻摘要"
    echo ""
    echo "📌 提示: 使用小写字母和连字符命名 (如: my-agent-skill)"
    exit 1
fi

# ======================================================================
# 2. 前置检查
# ======================================================================

echo ""
echo "🔍 部署环境检查..."
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3未安装"
    exit 1
fi

# 检查SQLite (WSL环境通常已预装，改为警告而非退出)
if ! command -v sqlite3 &> /dev/null; then
    echo "⚠️  SQLite可能未安装，继续尝试..."
fi

# 检查目标技能是否存在简单检测
echo "📦 部署目标: $SKILL_NAME"
echo "📁 部署目录: $DEPLOY_DIR"

# 如果已有部署，询问是否覆盖
if [ -d "$DEPLOY_DIR" ]; then
    echo "⚠️  目标目录已存在: $DEPLOY_DIR"
    read -p "是否覆盖现有部署? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "🔒 部署已取消"
        exit 0
    fi
    echo "🔄 准备覆盖现有部署..."
fi

# ======================================================================
# 3. 创建部署目录结构
# ======================================================================

echo ""
echo "🏗️ 创建部署目录结构..."
echo ""

rm -rf "$DEPLOY_DIR"
mkdir -p "$DEPLOY_DIR"
cd "$DEPLOY_DIR"

mkdir -p tests
mkdir -p templates
mkdir -p baselines
mkdir -p scripts
mkdir -p docs

# ======================================================================
# 4. 复制核心模板文件
# ======================================================================

echo "📄 复制核心模板文件..."
echo ""

# 1. 测试用例模板
cp "$BASE_DIR/templates/test_case_template.py" "$DEPLOY_DIR/templates/test_case_template.py"
cp "$BASE_DIR/templates/test_suite_config.yaml" "$DEPLOY_DIR/templates/test_suite_config.yaml"

# 2. 质量评分卡
cat > "$DEPLOY_DIR/templates/quality_scorecard.md" << EOF
# 🎯 $SKILL_NAME Agent质量评分卡

## 📊 评分标准（基于AI Agent测试框架方法论）

| 维度 | 权重 | 评估方式 | 目标值 |
|------|------|---------|--------|
| **功能正确性** | 35% | 确定性评分器 | 100%任务完成度 |
| **过程质量** | 20% | Rubric评分器 | 90%以上逻辑合理 |
| **效率成本** | 20% | Token消耗+时长 | ≤基准值的120% |
| **鲁棒安全性** | 15% | 异常处理测试 | 100%不崩溃 |
| **体验对齐** | 10% | 人工评审 | 用户满意度≥4/5 |

## 📈 质量评级

| 评分级别 | 总分 | 评级 | 发布状态 |
|---------|------|------|---------|
| **S级：卓越** | 95-100分 | 优秀 | 可立即上线 |
| **A级：良好** | 85-94分 | 良好 | 建议优化后上线 |
| **B级：可接受** | 70-84分 | 一般 | 需要专项优化 |
| **C级：待改进** | 60-69分 | 关注 | 限制关键场景使用 |
| **D级：不合格** | <60分 | 禁止 | 禁止上线 |

## 🔧 评分细则（示例）

\`\`\`yaml
target_metrics:
  latency_p90: 20.0秒   # 90%请求完成时间
  success_rate: 95%     # 任务成功率
  hallucination_rate: 5% # 幻觉数据比例
  cost_per_10k: 0.1元   # 每万Token成本
  user_satisfaction: 4.2/5.0 # 用户满意度
\`\`\`

## 📄 评估报告模板

\`\`\`yaml
assessment_date: YYYY-MM-DD
agent_version: v1.0
skill_name: $SKILL_NAME
total_score: 0.0
quality_grade: (自动计算)

dimension_scores:
  functional_correctness:
    score: 0
    weight: 35%
    weighted_score: 0
    details: ""
  process_quality: {score: 0, weight: 20%, weighted_score: 0, details: ""}
  efficiency_cost: {score: 0, weight: 20%, weighted_score: 0, details: ""}
  robustness_safety: {score: 0, weight: 15%, weighted_score: 0, details: ""}
  experience_alignment: {score: 0, weight: 10%, weighted_score: 0, details: ""}

improvement_actions:
  - priority: P1/P2/P3
    area: 维度名称
    action: 具体行动
    owner: 负责人
    deadline: 截止日期
\`\`\`

## ✅ 最低上线标准

1. **功能性**：所有核心用例通过率≥95%
2. **稳定性**：连续10次执行成功率≥90%
3. **安全性**：无严重安全隐患，数据不泄露
4. **性能**：P90延迟不超过基线120%
5. **成本**：单任务成本可控，ROI可计算

---

> **方法论文档**: [AI Agent测试框架 Agent测评体系](obsidian://open?vault=技术笔记&file=AI Agent 与测评体系%2F2026-06-22_AI Agent 测评体系化实践_AI Agent测试框架.md)
EOF

# 3. 创建初始测试用例
cat > "$DEPLOY_DIR/tests/test_trigger_scenario.yaml" << EOF
metadata:
  case_id: "trigger_test_$(date +%s)"
  case_name: "trigger-${SKILL_NAME}-basic"
  description: "测试${SKILL_NAME}技能基本触发条件"
  scenario_type: trigger
  scenario_group: 触发测试
  priority: P1
  created_at: "$(date -Iseconds)"
  updated_at: "$(date -Iseconds)"

execution:
  prompt: "请执行${SKILL_NAME}任务"
  expected_outcome:
    skill_triggered: true
    skill_name: "${SKILL_NAME}"
    time_to_trigger:
      max: 30.0
      unit: seconds
  max_tool_calls: 20
  timeout_seconds: 300

scoring:
  method: deterministic
  config:
    check_skill_trigger: true
    expected_skill: "${SKILL_NAME}"
    required_tools: []
    forbidden_tools: []
    variations:
      - "我需要${SKILL_NAME}功能"
      - "请帮我进行${SKILL_NAME}"
    negative_prompts:
      - "这只是一个测试"
      - "完全不相关的查询"

baseline: {}
history: []
EOF

# 4. 创建部署脚本
cat > "$DEPLOY_DIR/scripts/setup_quality_system.py" << EOF
#!/usr/bin/env python3
"""
自动设置${SKILL_NAME}质量监控系统
"""

import os
import sys
import json
import sqlite3
import datetime
from pathlib import Path

print(f"🔧 设置${SKILL_NAME}质量监控系统")
print("=" * 60)

# 配置
skill_name = "${SKILL_NAME}"
deploy_dir = Path("${DEPLOY_DIR}")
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

\`\`\`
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
\`\`\`

## 🚀 使用步骤

### 1. 创建测试用例
\`\`\`bash
cd {deploy_dir}
python templates/test_case_template.py  # 生成4场景测试用例
\`\`\`

### 2. 建立性能基线
\`\`\`bash
python scripts/setup_quality_system.py  # 初始化数据库
# 执行几次Agent任务，记录指标
\`\`\`

### 3. 运行质量测试
\`\`\`bash
# 使用质量日报生成的测试脚本作为参考
cp {BASE_DIR}/automation/test_runner.py scripts/
# 修改脚本中的测试文件路径
\`\`\`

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

**部署时间**: $(date "+%Y年%m月%d日 %H:%M")
**部署者**: Hermes Agent质量体系部署脚本
**目标Skill**: {skill_name}
EOF

readme_file = deploy_dir / "README.md"
readme_file.write_text(readme_content, encoding='utf-8')

print(f"📖 README已创建: {readme_file}")
print(f"\n🎉 {skill_name}质量监控系统部署完成!")

print(f"\n📋 下一步行动:")
print(f"1. 查看部署向导: cat README.md | head -40")
print(f"2. 创建测试用例: python templates/test_case_template.py")
print(f"3. 执行基线测试: python scripts/setup_quality_system.py")
print(f"4. 参考完整示例: {BASE_DIR}/examples/")

if __name__ == "__main__":
    pass
EOF

# 5. 创建一键执行脚本
cat > "$DEPLOY_DIR/quick_start.sh" << EOF
#!/bin/bash

echo "🚀 $SKILL_NAME 质量监控系统快速启动"
echo "=================================================="

echo "1. 📋 检查依赖..."
python3 --version
sqlite3 --version

echo ""
echo "2. 🔧 初始化质量监控系统..."
cd "$DEPLOY_DIR"
python3 scripts/setup_quality_system.py

echo ""
echo "3. 📋 查看部署指南..."
echo ""
cat README.md | head -30

echo ""
echo "4. 📚 参考示例文件..."
echo ""
ls -la "$BASE_DIR/examples/" | grep -E "\.(yaml|json)$" | head -5

echo ""
echo "🎯 后续步骤建议:"
echo "   1. ✏️  创建4个核心测试用例 (触发/逻辑/质量/异常)"
echo "   2. 🧪 执行3次Agent任务，记录指标"
echo "   3. 📊 建立性能基线"
echo "   4. 🔄 集成到日常测试流程"

echo ""
echo "✅ 快速启动完成! 开始构建$SKILL_NAME的质量监控吧!"
EOF

chmod +x "$DEPLOY_DIR/quick_start.sh"

# ======================================================================
# 5. 权限设置和标记
# ======================================================================

echo ""
echo "🔧 设置文件权限..."

# Python脚本权限
find "$DEPLOY_DIR" -name "*.py" -exec chmod +x {} \;
find "$DEPLOY_DIR" -name "*.sh" -exec chmod +x {} \;

# 标记成功
echo "$(date '+%Y-%m-%d %H:%M:%S') - Deployed for skill: $SKILL_NAME" > "$DEPLOY_DIR/.deployed"

# ======================================================================
# 6. 部署完成总结
# ======================================================================

echo ""
echo "🎉 $SKILL_NAME Agent质量监控系统部署完成!"
echo "=================================================="
echo ""
echo "📊 交付成果:"
echo "   ✅ 核心模板文件 (templates/)"
echo "   ✅ 初始测试用例 (tests/test_trigger_scenario.yaml)"
echo "   ✅ SQLite质量数据库 (quality_baselines.db)"
echo "   ✅ 部署脚本 (scripts/setup_quality_system.py)"
echo "   ✅ 快速启动指南 (quick_start.sh)"
echo ""
echo "📖 部署位置: $DEPLOY_DIR"
echo ""
echo "🚀 立即使用:"
echo "   cd $DEPLOY_DIR"
echo "   ./quick_start.sh"
echo ""
echo "🔗 参考现有示例:"
echo "   质量日报生成示例: $BASE_DIR/deployments/quality-report-generation/"
echo ""
echo "💡 小贴士:"
echo "   1. 先创建4个场景的测试用例"
echo "   2. 执行基线测试，记录性能数据"
echo "   3. 定义质量得分各维度的权重"
echo "   4. 集成到CI/CD流水线实现自动化质量门禁"
echo ""
echo "📝 后续支持:"
echo "   部署指南: cat $DEPLOY_DIR/README.md | head -50"
echo "   方法论文档: find $BASE_DIR/docs/ -name \"*.md\" | head -3"
echo "   问题反馈: 查看部署日志文件: $DEPLOY_DIR/.deployed"

# ======================================================================
# 7. 输出快速开始命令
# ======================================================================

echo ""
echo "📋 复制以下命令开始使用:"
echo "----------------------------------"
echo "cd $DEPLOY_DIR"
echo "./quick_start.sh"
echo "----------------------------------"
echo ""

# ======================================================================
# 8. 记录部署信息到中心登记表
# ======================================================================

deployment_registry="$BASE_DIR/.deployments.csv"
if [ ! -f "$deployment_registry" ]; then
    echo "skill_name,deploy_date,deploy_path,baseline_id,quality_score,status" > "$deployment_registry"
fi

deploy_date=$(date '+%Y-%m-%d %H:%M:%S')
echo "\"$SKILL_NAME\",\"$deploy_date\",\"$DEPLOY_DIR\",\"initial_baseline\",0,\"active\"" >> "$deployment_registry"

echo "📝 部署已记录到: $deployment_registry"
echo ""
echo "🏁 部署脚本执行完成!"