"""
Hermes Quality Framework
=========================
独立质量评估框架，用于 Hermes Agent 技能系统的质量保障。

核心功能:
- 命令行质量分析 (hermesq)
- Python SDK 可编程评估
- 标准技能模板
- 质量评分卡
- 基线监控

安装:
    pip install hermes-quality-framework

使用:
    hermesq analyze --skill my-skill
    hermesq score --project .
"""

__version__ = "0.1.0"
__author__ = "Hermes Community"
__email__ = "community@hermes-agent.dev"

from hermes_quality.engine import QualityEngine, QualityMetric, QualityResult
from hermes_quality.scorecard import Scorecard, ScorecardGenerator
from hermes_quality.sdk import QualitySDK

__all__ = [
    "__version__",
    "QualityEngine",
    "QualityMetric",
    "QualityResult",
    "Scorecard",
    "ScorecardGenerator",
    "QualitySDK",
    "analyze",
    "score",
    "templates",
]
