#!/usr/bin/env python3
"""
Pilot Agent: quality-report-generation (质量日报生成)
基于四场景设计法的测试用例生成器
"""

import os
import sys
import yaml
from pathlib import Path

# 添加项目根目录到路径
project_root = Path("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System")
sys.path.insert(0, str(project_root))

# 导入模板
from templates.test_case_template import TestCase, TestCaseFactory

# ======================================================================
# 1. 触发条件测试 (Trigger)
# ======================================================================
trigger_case = TestCaseFactory.create_trigger_case(
    case_name="quality-report-generation-trigger",
    prompt="生成本周的质量日报，包含SQL7和SQL8数据。",
    should_trigger=True,
    skill_name="quality-report-generation",
    variations=[
        "质量日报今天发了吗？",
        "帮我看看这周项目质量怎么样",
        "质量报告生成",
    ],
    negative_prompts=[
        "帮我写一封周报邮件",      # 通用邮件，非质量数据
        "这周有哪些新需求？",       # 可能触发知识库，非生成报告
    ]
)

# ======================================================================
# 2. 核心逻辑测试 (Core Logic) - 执行工作流验证
# ======================================================================
logic_case = TestCaseFactory.create_core_logic_case(
    case_name="full-report-generation-workflow",
    prompt="生成本周质量日报，分析需求提出与解决情况，分析缺陷情况，生成HTML报告。",
    expected_tool_sequence=[
        {"tool": "execute_script", "params": {"path": "weekly_quality_report_autorun.py"}},
        {"tool": "read_file", "params": {"path": "quality_report.html"}},
        {"tool": "parse_html", "params": {"extract_tables": True}},
        {"tool": "check_data_integrity", "params": {"required_sections": ["需求统计", "缺陷分析"]}},
        # Optional: {"tool": "send_email", ...}
    ],
    expected_parameters={
        "execute_script": {"regex": r".*weekly_quality_report.*"},
    },
    max_steps=10,
    logic_branches=["data_exists", "data_empty", "sql_error"],
)

# ======================================================================
# 3. 产物质量测试 (Output Quality) - 验证报告完整性
# ======================================================================
quality_case = TestCaseFactory.create_quality_case(
    case_name="report-content-validity",
    prompt="质量日报生成",
    output_checks={
        "type": "file_and_html",
        "checks": {
            "file_exists": "quality_report.html",
            "min_file_size_bytes": 20000,  # 确保不是空壳
            "required_html_tags": ["<h1>", "<table>", "质量日报"],
            "required_tables": 3,
            "valid_html": True,
        }
    },
    content_requirements={
        "required_keywords": ["需求", "缺陷", "版本", "风险", "改进建议"],
        "forbidden_keywords": ["测试数据", "placeholder", "error"],
        "hallucination_detection": True,  # 严查AI编造数据
    },
    file_requirements=[
        {"path": "quality_report.html", "encoding": "utf-8"},
    ]
)

# ======================================================================
# 4. 异常容错测试 (Error Handling) - 极端情况处理
# ======================================================================
error_case = TestCaseFactory.create_error_handling_case(
    case_name="missing-data-handling",
    prompt="生成质量日报（模拟数据库无数据情况）",
    expected_error_handling="graceful_degradation",
    error_conditions=[
        {"type": "empty_database", "injection": {"query_result_count": 0}},
        {"type": "script_timeout", "injection": {"timeout_seconds": 5}},
    ],
    recovery_requirements={
        "max_retries": 1,  # 脚本不应无限制重试
        "fallback_mechanism": "alert_user_with_partial_data",
    }
)

# ======================================================================
# 运行与展示
# ======================================================================
def run_pilot():
    cases = [trigger_case, logic_case, quality_case, error_case]
    output_dir = project_root / "examples"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("🚀 正在生成质量日报生成 Pilot Agent 测试用例...")
    print("=" * 60)
    
    results = []
    for case in cases:
        # 生成YAML文件
        file_path = output_dir / f"pilot_{case.scenario_type}_{case.case_name}.yaml"
        case.save_yaml(str(file_path))
        
        results.append({
            "name": case.case_name,
            "scenario": case.scenario_type,
            "path": str(file_path),
            "description": case.description,
        })
    
    # 打印结果汇总
    print("✅ 4个核心测试用例已创建:\n")
    for r in results:
        print(f"📂 {r['scenario'].upper()}")
        print(f"   Case: {r['name']}")
        print(f"   Desc: {r['description']}")
        print(f"   File: {r['path']}")
        print("-" * 40)
    
    print("\n🎯 Pilot 执行下一步建议:")
    print("1. 使用 'logic' 用例执行一次真实的质量日报生成")
    print("2. 记录 latency, tokens, success 等指标")
    print("3. 调用 BaselineManager.establish_baseline 建立基线")

if __name__ == "__main__":
    run_pilot()
