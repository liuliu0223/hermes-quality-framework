"""
质量评估核心引擎
"""
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


@dataclass
class QualityMetric:
    """单一质量指标"""
    name: str
    score: float  # 0-100
    weight: float  # 权重
    details: str = ""
    passed: bool = True


@dataclass
class QualityResult:
    """质量评估结果"""
    skill_name: str
    overall_score: float
    metrics: List[QualityMetric] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    issues: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    raw_data: Dict[str, Any] = field(default_factory=dict)


class QualityEngine:
    """质量评估引擎"""
    
    def __init__(self):
        self.metrics_registry = {}
    
    def register_metric(self, name: str, weight: float, threshold: float = 80):
        """注册质量指标"""
        self.metrics_registry[name] = {
            "weight": weight,
            "threshold": threshold
        }
    
    def evaluate_skill(self, skill_dir: Path) -> QualityResult:
        """评估单个技能质量"""
        metrics = []
        
        # 1. 结构完整性检查
        structure_score = self._check_structure(skill_dir)
        metrics.append(QualityMetric(
            name="结构完整性",
            score=structure_score,
            weight=0.25,
            details=f"得分: {structure_score}/100"
        ))
        
        # 2. 内容质量评估
        content_score = self._check_content_quality(skill_dir)
        metrics.append(QualityMetric(
            name="内容质量",
            score=content_score,
            weight=0.35,
            details=f"得分: {content_score}/100"
        ))
        
        # 3. 功能性评估
        functional_score = self._check_functionality(skill_dir)
        metrics.append(QualityMetric(
            name="功能性",
            score=functional_score,
            weight=0.25,
            details=f"得分: {functional_score}/100"
        ))
        
        # 4. 文档完整性
        docs_score = self._check_documentation(skill_dir)
        metrics.append(QualityMetric(
            name="文档完整性",
            score=docs_score,
            weight=0.15,
            details=f"得分: {docs_score}/100"
        ))
        
        # 计算总分
        overall = sum(m.score * m.weight for m in metrics)
        
        # 生成问题和建议
        issues = []
        recommendations = []
        
        if structure_score < 80:
            issues.append({"type": "structure", "severity": "high", "message": "技能结构不完整"})
            recommendations.append("确保包含 SKILL.md 和必要的脚本文件")
        
        if content_score < 70:
            issues.append({"type": "content", "severity": "medium", "message": "内容质量待提升"})
            recommendations.append("增加详细说明和执行步骤")
        
        if functional_score < 85:
            issues.append({"type": "functionality", "severity": "high", "message": "功能性不足"})
            recommendations.append("添加测试用例和示例")
        
        return QualityResult(
            skill_name=skill_dir.name,
            overall_score=round(overall, 2),
            metrics=metrics,
            issues=issues,
            recommendations=recommendations
        )
    
    def _check_structure(self, skill_dir: Path) -> float:
        """检查技能结构"""
        score = 0
        required_files = ["SKILL.md"]
        optional_files = ["scripts/", "templates/", "references/"]
        
        if skill_dir.exists():
            score = 50  # 基础分
            
            # 检查必需文件
            if (skill_dir / "SKILL.md").exists():
                score += 30
            
            # 检查可选文件/目录
            for opt in optional_files:
                if (skill_dir / opt).exists():
                    score += 10
            
            # 检查文件数量
            file_count = len(list(skill_dir.rglob("*")))
            if file_count > 5:
                score += 10
        
        return min(score, 100)
    
    def _check_content_quality(self, skill_dir: Path) -> float:
        """检查内容质量"""
        score = 0
        skill_md = skill_dir / "SKILL.md"
        
        if skill_md.exists():
            content = skill_md.read_text()
            
            # 检查必要字段
            if "description" in content.lower():
                score += 20
            if "trigger" in content.lower():
                score += 20
            if "steps" in content.lower() or "step" in content.lower():
                score += 20
            if "example" in content.lower():
                score += 20
            
            # 检查长度
            if len(content) > 500:
                score += 20
        
        return min(score, 100)
    
    def _check_functionality(self, skill_dir: Path) -> float:
        """检查功能性"""
        score = 0
        
        # 检查是否有脚本
        scripts_dir = skill_dir / "scripts"
        if scripts_dir.exists():
            script_files = list(scripts_dir.glob("*.py")) + list(scripts_dir.glob("*.sh"))
            if script_files:
                score += 40
        
        # 检查是否有测试
        tests_dir = skill_dir / "tests"
        if tests_dir.exists():
            test_files = list(tests_dir.glob("test_*.py"))
            if test_files:
                score += 40
        
        # 检查示例
        examples_dir = skill_dir / "examples"
        if examples_dir.exists():
            examples = list(examples_dir.glob("*"))
            if examples:
                score += 20
        
        return min(score, 100)
    
    def _check_documentation(self, skill_dir: Path) -> float:
        """检查文档"""
        score = 0
        skill_md = skill_dir / "SKILL.md"
        
        if skill_md.exists():
            content = skill_md.read_text()
            
            # 检查文档结构
            if content.startswith("#"):
                score += 25
            if "##" in content:
                score += 25
            if "- " in content:  # 列表
                score += 25
            if "```" in content:  # 代码块
                score += 25
        
        return min(score, 100)
    
    def batch_evaluate(self, skills_dir: Path) -> List[QualityResult]:
        """批量评估技能"""
        results = []
        
        if not skills_dir.exists():
            return results
        
        for skill_dir in skills_dir.iterdir():
            if skill_dir.is_dir() and not skill_dir.name.startswith('.'):
                result = self.evaluate_skill(skill_dir)
                results.append(result)
        
        return results
