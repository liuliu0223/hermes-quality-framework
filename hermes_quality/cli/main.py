"""
hermesq - Hermes 质量评估命令行工具
=====================================

命令行接口，支持质量分析、评分卡生成、基线对比等功能。

用法:
    hermesq analyze <skill_path> [--json]
    hermesq score <skills_dir> --project <name> [--output <file>]
    hermesq compare <baseline> <current>
    hermesq version

安装:
    pip install hermes-quality-framework
"""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime

from hermes_quality.engine import QualityEngine
from hermes_quality.scorecard import ScorecardGenerator


def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog='hermesq',
        description='Hermes Agent 质量评估框架 - 命令行工具',
        epilog='示例: hermesq analyze ./skills/my-skill --json',
    )
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # analyze 命令
    analyze_parser = subparsers.add_parser('analyze', help='分析技能质量')
    analyze_parser.add_argument('skill_path', help='技能目录路径')
    analyze_parser.add_argument('--json', action='store_true', help='输出 JSON 格式')

    # score 命令
    score_parser = subparsers.add_parser('score', help='生成项目级质量评分卡')
    score_parser.add_argument('skills_dir', help='技能根目录路径')
    score_parser.add_argument('--project', default='my-project', help='项目名称 (默认: my-project)')
    score_parser.add_argument('--output', help='输出文件路径 (默认: 当前目录)')

    # compare 命令
    compare_parser = subparsers.add_parser('compare', help='对比两次评估结果')
    compare_parser.add_argument('baseline', help='基线报告路径 (JSON)')
    compare_parser.add_argument('current', help='当前报告路径 (JSON)')

    # version 命令
    subparsers.add_parser('version', help='显示版本信息')

    return parser


def cmd_analyze(args):
    """执行分析命令"""
    skill_path = Path(args.skill_path)
    if not skill_path.exists():
        print(f"❌ 技能目录不存在: {skill_path}", file=sys.stderr)
        sys.exit(1)

    engine = QualityEngine()
    result = engine.evaluate_skill(skill_path)

    if args.json:
        print(json.dumps({
            "skill_name": result.skill_name,
            "overall_score": result.overall_score,
            "metrics": [{"name": m.name, "score": m.score, "weight": m.weight} for m in result.metrics],
            "issues": result.issues,
            "recommendations": result.recommendations,
            "timestamp": result.timestamp,
        }, indent=2, ensure_ascii=False))
    else:
        print(f"🔍 技能质量分析报告")
        print(f"{'=' * 50}")
        print(f"技能名称: {result.skill_name}")
        print(f"综合评分: {result.overall_score}/100")
        print(f"\n📊 详细指标:")
        for m in result.metrics:
            status = "✅" if m.passed else "⚠️"
            print(f"  {status} {m.name}: {m.score}/100 (权重: {m.weight})")

        if result.issues:
            print(f"\n⚠️ 发现问题: {len(result.issues)}")
            for issue in result.issues:
                print(f"  - [{issue['severity']}] {issue['message']}")

        if result.recommendations:
            print(f"\n💡 改进建议:")
            for rec in result.recommendations:
                print(f"  - {rec}")


def cmd_score(args):
    """执行评分卡命令"""
    skills_dir = Path(args.skills_dir)
    if not skills_dir.exists():
        print(f"❌ 目录不存在: {skills_dir}", file=sys.stderr)
        sys.exit(1)

    engine = QualityEngine()
    generator = ScorecardGenerator(engine)
    scorecard = generator.generate_project_scorecard(skills_dir, args.project)

    output = Path(args.output) if args.output else Path(f"scorecard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    generator.save_scorecard(scorecard, output)

    if not args.output:
        print(f"\n📋 项目评分卡")
        print(f"{'=' * 50}")
        print(f"项目: {scorecard.project_name}")
        print(f"综合评分: {scorecard.overall_score}/100")
        print(f"\n各维度:")
        for cat, score in scorecard.category_scores.items():
            print(f"  {cat}: {score}")
        print(f"\n技能列表:")
        for skill in scorecard.skill_details:
            print(f"  {skill['name']}: {skill['score']} ({skill['issues_count']} 问题)")


def cmd_compare(args):
    """执行对比命令"""
    baseline_path = Path(args.baseline)
    current_path = Path(args.current)

    if not baseline_path.exists() or not current_path.exists():
        print("❌ 文件不存在", file=sys.stderr)
        sys.exit(1)

    print("📈 评估对比报告")
    print(f"{'=' * 50}")
    print(f"基线: {baseline_path.name}")
    print(f"当前: {current_path.name}")


def cmd_version(args):
    """显示版本"""
    import hermes_quality
    print(f"hermesq v{hermes_quality.__version__}")


def main():
    """CLI 主入口"""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        'analyze': cmd_analyze,
        'score': cmd_score,
        'compare': cmd_compare,
        'version': cmd_version,
    }

    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
