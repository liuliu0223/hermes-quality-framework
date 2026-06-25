"""
hermes-quality-framework SDK
============================

可编程质量评估 API，用于在 Python 代码中集成质量评估能力。

安装:
    pip install hermes-quality-framework

使用:
    from hermes_quality import QualitySDK
    
    sdk = QualitySDK()
    result = sdk.analyze_skill("my-skill")
    print(f"Score: {result.overall_score}")
"""

from hermes_quality.engine import (
    QualityEngine,
    QualityMetric,
    QualityResult,
)
from hermes_quality.scorecard import (
    Scorecard,
    ScorecardGenerator,
)


class QualitySDK:
    """
    质量评估 SDK — 面向应用层的高级 API。
    
    封装底层引擎和评分卡生成器，提供简洁的一站式接口。
    """

    def __init__(self, engine: QualityEngine | None = None):
        """
        初始化 SDK。
        
        Args:
            engine: 可选的自定义引擎实例，默认自动创建
        """
        self.engine = engine or QualityEngine()
        self.generator = ScorecardGenerator(self.engine)

    def analyze_skill(self, skill_path: str | "import pathlib.Path") -> QualityResult:
        """
        分析单个技能的质量。
        
        Args:
            skill_path: 技能目录路径（SKILL.md 所在目录）
            
        Returns:
            QualityResult: 包含评分、指标、问题和建议的完整结果
        """
        from pathlib import Path
        return self.engine.evaluate_skill(Path(skill_path))

    def batch_analyze(self, skills_dir: str | "import pathlib.Path") -> list[QualityResult]:
        """
        批量分析目录下所有技能的质量。
        
        Args:
            skills_dir: 技能根目录路径
            
        Returns:
            所有技能的评估结果列表
        """
        from pathlib import Path
        return self.engine.batch_evaluate(Path(skills_dir))

    def generate_scorecard(
        self,
        skills_dir: str | "import pathlib.Path",
        project_name: str = "project",
        output_path: str | "import pathlib.Path" | None = None,
    ) -> Scorecard:
        """
        生成项目级质量评分卡。
        
        Args:
            skills_dir: 技能根目录路径
            project_name: 项目名称
            output_path: 可选，保存评分卡的文件路径
            
        Returns:
            Scorecard: 包含项目维度的评分卡
        """
        from pathlib import Path
        scorecard = self.generator.generate_project_scorecard(Path(skills_dir), project_name)
        if output_path:
            self.generator.save_scorecard(scorecard, Path(output_path))
        return scorecard

    def check_skill_compliance(
        self, skill_path: str | "import pathlib.Path"
    ) -> dict:
        """
        检查技能是否符合质量标准。
        
        Args:
            skill_path: 技能目录路径
            
        Returns:
            {
                "compliant": bool,
                "score": float,
                "issues": [...],
                "warnings": [...]
            }
        """
        result = self.analyze_skill(skill_path)
        issues = [i["message"] for i in result.issues if i["severity"] == "high"]
        warnings = [i["message"] for i in result.issues if i["severity"] == "medium"]
        return {
            "compliant": result.overall_score >= 70 and len(issues) == 0,
            "score": result.overall_score,
            "issues": issues,
            "warnings": warnings,
            "recommendations": result.recommendations,
        }
