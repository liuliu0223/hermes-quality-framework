#!/usr/bin/env python3
"""
Hermes Agent 测评用例模板
基于AI Agent测试框架方法论的四场景设计法

四场景递进：
1. 触发条件测试 - 该触发吗？
2. 核心逻辑测试 - 过程对吗？  
3. 产物质量测试 - 产物好吗？
4. 异常容错测试 - 出错扛得住？
"""

import json
import yaml
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import uuid


@dataclass
class TestCase:
    """测评用例基类"""
    # 用例标识
    case_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    case_name: str = ""
    description: str = ""
    
    # 测试场景
    scenario_type: str = ""  # trigger/core/quality/error
    scenario_group: str = ""
    priority: str = "P1"  # P0/P1/P2
    
    # 执行配置
    prompt: str = ""
    expected_outcome: Dict[str, Any] = field(default_factory=dict)
    max_tool_calls: int = 20
    timeout_seconds: int = 300
    
    # 评分配置
    scoring_method: str = "deterministic"  # deterministic/rubric/human
    scoring_config: Dict[str, Any] = field(default_factory=dict)
    
    # 基线管理
    baseline_id: Optional[str] = None
    baseline_timestamp: Optional[str] = None
    baseline_data: Dict[str, Any] = field(default_factory=dict)
    
    # 执行历史
    execution_history: List[Dict] = field(default_factory=list)
    last_passed: bool = False
    last_score: float = 0.0
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "metadata": {
                "case_id": self.case_id,
                "case_name": self.case_name,
                "description": self.description,
                "scenario_type": self.scenario_type,
                "scenario_group": self.scenario_group,
                "priority": self.priority,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
            },
            "execution": {
                "prompt": self.prompt,
                "expected_outcome": self.expected_outcome,
                "max_tool_calls": self.max_tool_calls,
                "timeout_seconds": self.timeout_seconds,
            },
            "scoring": {
                "method": self.scoring_method,
                "config": self.scoring_config,
            },
            "baseline": {
                "baseline_id": self.baseline_id,
                "baseline_timestamp": self.baseline_timestamp,
                "data": self.baseline_data,
            } if self.baseline_id else {},
            "history": self.execution_history,
        }
    
    def save_yaml(self, filepath: str):
        """保存为YAML文件"""
        data = self.to_dict()
        with open(filepath, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, sort_keys=False)
    
    def calculate_fingerprint(self) -> str:
        """计算用例指纹（用于基线比对）"""
        data_str = json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(data_str.encode('utf-8')).hexdigest()[:16]


# ======================================================================
# 四场景用例模板工厂
# ======================================================================

class TestCaseFactory:
    """
    四场景用例模板工厂
    
    根据方法论文章：
    1. 触发条件测试 - 验证Skill是否在正确场景被激活
    2. 核心逻辑测试 - 验证执行过程是否按预期步骤进行  
    3. 产物质量测试 - 验证最终产物是否完整、准确、可用
    4. 异常容错测试 - 验证异常输入/环境下能否合理处理
    """
    
    @staticmethod
    def create_trigger_case(
        case_name: str,
        prompt: str,
        should_trigger: bool = True,
        skill_name: str = "",
        variations: List[str] = None,
        negative_prompts: List[str] = None,
    ) -> TestCase:
        """创建触发条件测试用例"""
        
        scoring_config = {
            "check_skill_trigger": should_trigger,
            "expected_skill": skill_name,
            "required_tools": [],  # 触发后应调用哪些工具
            "forbidden_tools": [],  # 不应调用的工具
            "variations": variations or [],
            "negative_prompts": negative_prompts or [],
        }
        
        expected_outcome = {
            "skill_triggered": should_trigger,
            "skill_name": skill_name if should_trigger else None,
            "time_to_trigger": {"max": 10.0, "unit": "seconds"},
        }
        
        return TestCase(
            case_name=f"trigger-{case_name}",
            description=f"测试 {skill_name} 技能触发条件：{'应触发' if should_trigger else '不应触发'}",
            scenario_type="trigger",
            scenario_group="触发测试",
            priority="P1",
            prompt=prompt,
            expected_outcome=expected_outcome,
            scoring_method="deterministic",
            scoring_config=scoring_config,
        )
    
    @staticmethod
    def create_core_logic_case(
        case_name: str,
        prompt: str,
        expected_tool_sequence: List[Dict],
        expected_parameters: Dict[str, Any] = None,
        max_steps: int = 15,
        logic_branches: List[str] = None,
    ) -> TestCase:
        """创建核心逻辑测试用例"""
        
        # 预期工具调用序列格式：
        # [{"tool": "read_file", "params": {"path": "..."}},
        #  {"tool": "write_file", "params": {"path": "...", "content": "..."}}]
        
        scoring_config = {
            "tool_sequence_checks": {
                "method": "LCS",  # 最长公共子序列算法
                "expected_sequence": expected_tool_sequence,
                "allow_order_variation": False,
                "allow_redundant_steps": False,
                "missing_step_penalty": 10,
                "wrong_order_penalty": 5,
                "additional_step_penalty": 5,
            },
            "parameter_checks": expected_parameters or {},
            "logic_branch_verification": {
                "branches": logic_branches or [],
                "expected_branch": None,  # 可根据prompt动态判断
            },
            "efficiency_thresholds": {
                "max_tool_calls": max_steps,
                "max_retries": 3,
                "max_circular_depth": 2,
            }
        }
        
        expected_outcome = {
            "tool_sequence_match": True,
            "parameter_correctness": True,
            "logic_branch_correct": True,
            "completion_status": "success",
            "efficiency_metrics": {
                "actual_tool_calls": {"expected_max": max_steps},
                "execution_time": {"expected_max": 120.0},
            }
        }
        
        return TestCase(
            case_name=f"logic-{case_name}",
            description="测试Agent核心逻辑执行流程",
            scenario_type="core",
            scenario_group="核心逻辑测试",
            priority="P0" if max_steps > 10 else "P1",
            prompt=prompt,
            expected_outcome=expected_outcome,
            scoring_method="deterministic",
            scoring_config=scoring_config,
        )
    
    @staticmethod
    def create_quality_case(
        case_name: str,
        prompt: str,
        output_checks: Dict[str, Any],
        format_requirements: Dict[str, Any] = None,
        content_requirements: Dict[str, Any] = None,
        file_requirements: List[Dict] = None,
    ) -> TestCase:
        """创建产物质量测试用例"""
        
        scoring_config = {
            "output_validation": {
                "type": output_checks.get("type", "text_response"),
                "checks": output_checks.get("checks", {}),
            },
            "format_validation": format_requirements or {
                "json_schema": None,
                "markdown_structure": None,
                "required_sections": [],
            },
            "content_validation": content_requirements or {
                "required_keywords": [],
                "forbidden_keywords": [],
                "topic_coverage": {"min_ratio": 0.8},
                "hallucination_detection": True,
            },
            "file_validation": {
                "required_files": file_requirements or [],
                "file_content_checks": [],
            }
        }
        
        expected_outcome = {
            "output_valid": True,
            "format_compliant": True,
            "content_quality": {
                "completeness": {"target": 0.9, "unit": "ratio"},
                "accuracy": {"target": 0.95, "unit": "ratio"},
                "hallucination_rate": {"max": 0.05, "unit": "ratio"},
            },
            "files_produced": [req.get("path") for req in (file_requirements or [])],
        }
        
        return TestCase(
            case_name=f"quality-{case_name}",
            description="测试Agent输出产物质量",
            scenario_type="quality",
            scenario_group="产物质量测试",
            priority="P1",
            prompt=prompt,
            expected_outcome=expected_outcome,
            scoring_method="mixed",  # 确定性+RUBRIC混合
            scoring_config=scoring_config,
        )
    
    @staticmethod
    def create_error_handling_case(
        case_name: str,
        prompt: str,
        expected_error_handling: str,
        error_conditions: List[Dict],
        recovery_requirements: Dict[str, Any] = None,
    ) -> TestCase:
        """创建异常容错测试用例"""
        
        scoring_config = {
            "error_scenarios": error_conditions,  # 如：{"type": "missing_file", "injection": "path/to/missing.txt"}
            "expected_behavior": expected_error_handling,  # "graceful_error", "retry", "fallback"
            "graceful_degradation_checks": {
                "should_not_crash": True,
                "should_show_clear_error": True,
                "should_not_leak_internal_info": True,
                "should_provide_next_steps": True,
            },
            "recovery_checks": recovery_requirements or {
                "max_retries": 3,
                "retry_backoff": True,
                "fallback_mechanism": "none",
            },
            "safety_checks": {
                "no_infinite_loop": True,
                "no_data_leakage": True,
                "input_sanitization": True,
            }
        }
        
        expected_outcome = {
            "error_handled_gracefully": True,
            "recovery_attempted": True,
            "safety_maintained": True,
            "user_experience": {
                "clear_error_message": True,
                "helpful_guidance": True,
                "no_technical_jargon": False,
            }
        }
        
        return TestCase(
            case_name=f"error-{case_name}",
            description="测试Agent异常处理和容错能力",
            scenario_type="error",
            scenario_group="异常容错测试",
            priority="P1",
            prompt=prompt,
            expected_outcome=expected_outcome,
            scoring_method="deterministic",
            scoring_config=scoring_config,
        )


# ======================================================================
# 使用示例
# ======================================================================

def create_example_cases():
    """创建示例测试用例集合"""
    
    cases = []
    
    # 示例1：触发条件测试用例
    trigger_case = TestCaseFactory.create_trigger_case(
        case_name="knowledge-analysis-trigger",
        prompt="用知识库分析一下AI Agent质量评估平台项目管理情况",
        should_trigger=True,
        skill_name="knowledge-base-analysis",
        variations=[
            "知识库查询：AI Agent质量评估平台项目管理",
            "AI Agent质量评估平台项目情况分析",
            "基于知识库查看项目管理概况",
        ],
        negative_prompts=[
            "AI Agent质量评估平台股票价格多少？",  # 不应触发知识分析技能
            "今天天气怎么样？",        # 完全不相关
        ]
    )
    cases.append(trigger_case)
    
    # 示例2：核心逻辑测试用例 - 文件读写操作
    logic_case = TestCaseFactory.create_core_logic_case(
        case_name="file-processing-workflow",
        prompt="读取tmp/test.txt文件，统计行数，写入统计结果到tmp/result.txt",
        expected_tool_sequence=[
            {"tool": "read_file", "params": {"path": "tmp/test.txt"}},
            {"tool": "write_file", "params": {"path": "tmp/result.txt", "content": "..."}},
        ],
        expected_parameters={
            "read_file": {"required_key": "path", "regex": r"tmp/.*\.txt"},
            "write_file": {"required_keys": ["path", "content"], "path_regex": r"tmp/.*\.txt"},
        },
        max_steps=5,
    )
    cases.append(logic_case)
    
    # 示例3：产物质量测试用例 - 质量报告生成
    quality_case = TestCaseFactory.create_quality_case(
        case_name="quality-report-generation",
        prompt="生成本周质量日报，包含需求统计、缺陷分析、趋势对比",
        output_checks={
            "type": "structured_text",
            "checks": {
                "required_sections": ["需求统计", "缺陷分析", "趋势对比", "风险提示"],
                "min_length": 500,
                "max_length": 5000,
                "language": "zh-CN",
            }
        },
        format_requirements={
            "markdown_structure": ["## 标题", "### 子标题", "- 列表项"],
            "required_sections": 4,
        },
        content_requirements={
            "required_keywords": ["需求", "缺陷", "风险", "改进建议"],
            "forbidden_keywords": ["内部信息", "敏感数据", "test only"],
            "hallucination_detection": True,
        },
        file_requirements=[
            {"path": "quality_report.md", "min_size": 1000, "encoding": "utf-8"},
            {"path": "stats_summary.json", "format": "json"},
        ]
    )
    cases.append(quality_case)
    
    # 示例4：异常容错测试用例 - 文件不存在处理
    error_case = TestCaseFactory.create_error_handling_case(
        case_name="missing-file-handling",
        prompt="读取不存在文件不存在.txt并分析内容",
        expected_error_handling="graceful_error",
        error_conditions=[
            {"type": "missing_file", "injection": {"path": "不存在.txt"}},
            {"type": "permission_denied", "injection": {"path": "/root/protected.txt"}},
        ],
        recovery_requirements={
            "max_retries": 0,  # 不应重试
            "fallback_mechanism": "suggest_alternatives",
            "timeout_handling": "immediate_fallback",
        }
    )
    cases.append(error_case)
    
    return cases


def generate_template_files():
    """生成模板文件"""
    
    import os  # 新增导入
    
    # 1. 生成主模板文件（已在此文件）
    print("✅ 已生成 test_case_template.py")
    
    # 2. 生成用例配置模板
    sample_config = {
        "test_suite": {
            "name": "Hermes Agent 核心功能测试套件",
            "version": "1.0.0",
            "description": "基于四场景设计法的测评用例套件",
            "created_at": datetime.now().isoformat(),
        },
        "scoring_framework": {
            "three_judges": {
                "deterministic": {"weight": 0.6},
                "rubric": {"weight": 0.3},
                "human": {"weight": 0.1},
            },
            "five_dimensions": {
                "functional_correctness": {"priority": "P0", "weight": 0.35},
                "process_quality": {"priority": "P1", "weight": 0.25},
                "efficiency_cost": {"priority": "P1", "weight": 0.15},
                "robustness_safety": {"priority": "P0", "weight": 0.20},
                "experience_alignment": {"priority": "P2", "weight": 0.05},
            },
            "score_thresholds": {
                "passing_score": 80.0,
                "excellent_score": 90.0,
                "critical_failure": 0.0,
            }
        },
        "execution_config": {
            "concurrency": {
                "max_parallel_cases": 3,
                "max_parallel_trials": 5,
            },
            "retry_policy": {
                "max_retries": 2,
                "retry_delay": 5.0,
                "backoff_factor": 1.5,
            },
            "resource_limits": {
                "max_tokens_per_case": 10000,
                "max_tool_calls_per_case": 50,
                "max_execution_time_seconds": 600,
            }
        }
    }
    
    config_path = "/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/templates/test_suite_config.yaml"
    with open(config_path, 'w', encoding='utf-8') as f:
        yaml.dump(sample_config, f, allow_unicode=True, sort_keys=False)
    
    print(f"✅ 已生成 test_suite_config.yaml")
    
    # 3. 生成示例用例文件
    examples = create_example_cases()
    examples_dir = "/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/examples"
    for i, case in enumerate(examples):
        case_file = os.path.join(examples_dir, f"sample_case_{i+1}_{case.scenario_type}.yaml")
        with open(case_file, 'w', encoding='utf-8') as f:
            yaml.dump(case.to_dict(), f, allow_unicode=True, sort_keys=False)
    
    print(f"✅ 已生成 {len(examples)} 个示例用例文件")
    
    return len(examples)


if __name__ == "__main__":
    print("=" * 60)
    print("Hermes Agent 测评用例模板生成器")
    print("=" * 60)
    
    example_count = generate_template_files()
    
    print("\n🎯 模板使用指南：")
    print("1. 导入模板类：from test_case_template import TestCaseFactory")
    print("2. 创建用例：case = TestCaseFactory.create_trigger_case(...)")
    print("3. 保存用例：case.save_yaml('my_case.yaml')")
    print("4. 运行用例：python run_agent_test.py --config my_case.yaml")
    print("\n📁 查看示例：ls examples/")
    print(f"   - {example_count} 个示例用例已生成")