"""
质量评分卡模块
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
from hermes_quality.engine import QualityEngine, QualityResult


@dataclass
class Scorecard:
    """质量评分卡"""
    project_name: str
    version: str
    overall_score: float
    category_scores: Dict[str, float] = field(default_factory=dict)
    skill_details: List[Dict[str, Any]] = field(default_factory=list)
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    trends: Dict[str, List[float]] = field(default_factory=dict)


class ScorecardGenerator:
    """评分卡生成器"""
    
    def __init__(self, engine: QualityEngine):
        self.engine = engine
    
    def generate_project_scorecard(self, skills_dir: Path, 
                                    project_name: str = "unknown") -> Scorecard:
        """生成项目级评分卡"""
        results = self.engine.batch_evaluate(skills_dir)
        
        # 计算各维度平均分
        categories = {}
        if results:
            categories = {
                "结构完整性": sum(r.metrics[0].score for r in results) / len(results),
                "内容质量": sum(r.metrics[1].score for r in results) / len(results),
                "功能性": sum(r.metrics[2].score for r in results) / len(results),
                "文档完整性": sum(r.metrics[3].score for r in results) / len(results),
            }
        
        # 技能详情
        skill_details = []
        for r in results:
            skill_details.append({
                "name": r.skill_name,
                "score": r.overall_score,
                "issues_count": len(r.issues),
                "recommendations": r.recommendations
            })
        
        overall = sum(categories.values()) / len(categories) if categories else 0
        
        return Scorecard(
            project_name=project_name,
            version="0.1.0",
            overall_score=round(overall, 2),
            category_scores={k: round(v, 2) for k, v in categories.items()},
            skill_details=skill_details
        )
    
    def save_scorecard(self, scorecard: Scorecard, output_path: Path):
        """保存评分卡到文件"""
        data = {
            "project_name": scorecard.project_name,
            "version": scorecard.version,
            "overall_score": scorecard.overall_score,
            "category_scores": scorecard.category_scores,
            "skill_details": scorecard.skill_details,
            "generated_at": scorecard.generated_at
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(str(data))
        print(f"✅ 评分卡已保存: {output_path}")
