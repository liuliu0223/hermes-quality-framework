#!/usr/bin/env python3
"""
Agent质量监控仪表板
持续监控、回归检测和报表生成
"""

import sqlite3
import json
import datetime
import statistics
import matplotlib.pyplot as plt
from pathlib import Path
import pandas as pd
import sys
import os

class QualityMonitor:
    """质量监控器"""
    
    def __init__(self, db_path):
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(str(self.db_path))
        
    def check_trends(self, baseline_id, days=7):
        """检查性能趋势和退化"""
        print(f"\n📈 检查性能趋势 - 基线: {baseline_id}")
        print("=" * 60)
        
        cursor = self.conn.cursor()
        
        # 获取基线数据
        cursor.execute("""
        SELECT baseline_data, created_at FROM baselines 
        WHERE baseline_id=? AND is_active=1
        """, (baseline_id,))
        baseline_row = cursor.fetchone()
        
        if not baseline_row:
            print(f"❌ 基线未找到: {baseline_id}")
            return None
        
        baseline_data = json.loads(baseline_row[0])
        baseline_metrics = baseline_data.get('performance_metrics', {})
        
        # 获取历史执行数据
        cursor.execute("""
        SELECT 
            execution_time,
            latency_ms,
            total_tokens,
            tool_calls,
            success,
            score,
            cost_usd
        FROM execution_history
        WHERE baseline_id=? AND 
              execution_time >= datetime('now', ?)
        ORDER BY execution_time
        """, (baseline_id, f"-{days} days"))
        
        history = cursor.fetchall()
        
        if len(history) < 2:
            print(f"⚠️  历史数据不足: {len(history)} 条记录")
            return None
        
        # 解析数据
        columns = ['execution_time', 'latency_ms', 'total_tokens', 'tool_calls', 'success', 'score', 'cost_usd']
        df = pd.DataFrame(history, columns=columns)
        df['execution_time'] = pd.to_datetime(df['execution_time'])
        df = df.sort_values('execution_time')
        
        # 计算统计
        alerts = []
        
        # 1. 延迟趋势
        current_latency = df['latency_ms'].iloc[-1] if len(df) > 0 else 0
        baseline_latency = baseline_metrics.get('latency', {}).get('mean', 0) * 1000
        
        if baseline_latency > 0 and current_latency > baseline_latency * 1.2:
            alerts.append({
                'type': 'DEGRADATION',
                'metric': 'latency',
                'severity': 'HIGH' if current_latency > baseline_latency * 1.5 else 'MEDIUM',
                'baseline': round(baseline_latency, 2),
                'current': round(current_latency, 2),
                'change_percent': round((current_latency / baseline_latency - 1) * 100, 1),
                'description': f'延迟增加 {round((current_latency/baseline_latency-1)*100, 1)}%'
            })
        
        # 2. 成功率趋势
        success_rate = df['success'].mean() * 100
        baseline_success = baseline_data.get('stability_metrics', {}).get('pass_at_1', 1.0) * 100
        
        if success_rate < baseline_success - 5:  # 下降超过5%
            alerts.append({
                'type': 'REGRESSION',
                'metric': 'success_rate',
                'severity': 'HIGH' if success_rate < baseline_success - 15 else 'WARNING',
                'baseline': round(baseline_success, 1),
                'current': round(success_rate, 1),
                'change_percent': round(success_rate - baseline_success, 1),
                'description': f'成功率下降 {round(baseline_success - success_rate, 1)}%'
            })
        
        # 3. 质量评分趋势
        current_score = df['score'].iloc[-1] if len(df) > 0 else 0
        baseline_score = baseline_data.get('quality_scores', {}).get('total_score', 100)
        
        if current_score < baseline_score - 5:  # 下降超过5分
            alerts.append({
                'type': 'QUALITY_DECLINE',
                'metric': 'quality_score',
                'severity': 'HIGH' if current_score < baseline_score - 10 else 'MEDIUM',
                'baseline': round(baseline_score, 1),
                'current': round(current_score, 1),
                'change_percent': round(current_score - baseline_score, 1),
                'description': f'质量评分下降 {round(baseline_score - current_score, 1)}分'
            })
        
        # 打印趋势分析
        print(f"📊 分析周期: {days}天")
        print(f"📈 数据点数: {len(history)} 次执行")
        print(f"⏱️  平均延迟: {df['latency_ms'].mean():.1f}ms (基线: {baseline_latency:.1f}ms)")
        print(f"✅ 平均成功率: {success_rate:.1f}% (基线: {baseline_success:.1f}%)")
        print(f"⭐ 平均质量分: {df['score'].mean():.1f} (基线: {baseline_score:.1f})")
        
        if alerts:
            print(f"\n🚨 **检测到异常:**")
            for alert in alerts:
                print(f"   [{alert['severity']}] {alert['metric']}: {alert['description']}")
        else:
            print(f"✅ **无性能退化检测**")
        
        return {
            'baseline': baseline_data,
            'df': df,
            'alerts': alerts,
            'summary': {
                'latency_mean': df['latency_ms'].mean(),
                'success_rate': success_rate,
                'score_mean': df['score'].mean(),
                'execution_count': len(df),
            }
        }
    
    def generate_weekly_report(self, baseline_id):
        """生成周度质量报告"""
        print(f"\n📄 生成周度质量报告 - 基线: {baseline_id}")
        print("=" * 60)
        
        # 检查7天趋势
        trend = self.check_trends(baseline_id, days=7)
        if not trend:
            return None
        
        # 构建HTML报告
        current_time = datetime.datetime.now()
        report_date = current_time.strftime('%Y年%m月%d日')
        
        # 计算指标
        df = trend['df']
        alerts = trend['alerts']
        baseline = trend['baseline']
        
        # 生成报告
        report = {
            'report_id': f"weekly_quality_{current_time.strftime('%Y%m%d')}",
            'generated_at': current_time.isoformat(),
            'baseline_id': baseline_id,
            'agent_name': baseline.get('agent_name'),
            'skill_name': baseline.get('skill_name'),
            'time_period': {
                'start': df['execution_time'].min().strftime('%Y-%m-%d %H:%M'),
                'end': df['execution_time'].max().strftime('%Y-%m-%d %H:%M'),
            },
            'metrics': {
                'execution_count': len(df),
                'success_rate': round(df['success'].mean() * 100, 1),
                'avg_latency_ms': round(df['latency_ms'].mean(), 1),
                'avg_score': round(df['score'].mean(), 1),
                'total_tokens': int(df['total_tokens'].sum()),
            },
            'trends': {
                'latency_trend': '上升' if df['latency_ms'].iloc[-1] > df['latency_ms'].iloc[0] else '下降',
                'score_trend': '上升' if df['score'].iloc[-1] > df['score'].iloc[0] else '下降',
                'stability_trend': '稳定' if len(df[~df['success']]) == 0 else '不稳定',
            },
            'alerts': alerts,
            'quality_grade': 'A' if trend['summary']['score_mean'] >= 90 else ('B' if trend['summary']['score_mean'] >= 80 else 'C'),
            'action_items': self._generate_action_items(alerts, trend['summary'], baseline),
        }
        
        # 生成HTML
        html_report = self._generate_html_report(report)
        
        # 保存报告
        report_dir = Path("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/reports/weekly")
        report_dir.mkdir(parents=True, exist_ok=True)
        
        html_file = report_dir / f"monitoring_report_{current_time.strftime('%Y%m%d_%H%M%S')}.html"
        html_file.write_text(html_report, encoding='utf-8')
        
        print(f"✅ 报告已生成: {html_file}")
        
        return report, html_file
    
    def _generate_action_items(self, alerts, summary, baseline):
        """根据检测结果生成行动项"""
        items = []
        
        # 如果有延迟退化
        latency_alerts = [a for a in alerts if a['metric'] == 'latency']
        if latency_alerts:
            items.append({
                'priority': 'P1',
                'area': '性能优化',
                'action': '分析延迟增加原因，优化脚本执行流程',
                'due_date': '3天内',
                'owner': '研发工程师',
            })
        
        # 如果有成功率下降
        success_alerts = [a for a in alerts if a['metric'] == 'success_rate']
        if success_alerts:
            items.append({
                'priority': 'P1',
                'area': '稳定性',
                'action': '调查执行失败原因，加强错误处理',
                'due_date': '立即',
                'owner': '质量工程师',
            })
        
        # 如果质量评分下降
        score_alerts = [a for a in alerts if a['metric'] == 'quality_score']
        if score_alerts:
            items.append({
                'priority': 'P2',
                'area': '质量保障',
                'action': '复查报告生成逻辑，提高数据准确性',
                'due_date': '1周内',
                'owner': '测试工程师',
            })
        
        # 如果没有异常，但仍然有改进空间
        if not alerts and summary['score_mean'] < 95:
            items.append({
                'priority': 'P3',
                'area': '持续改进',
                'action': '提升质量评分至95分以上',
                'due_date': '2周内',
                'owner': '架构师',
            })
        
        return items
    
    def _generate_html_report(self, report_data):
        """生成HTML格式的报告"""
        alerts_html = ""
        if report_data['alerts']:
            for alert in report_data['alerts']:
                alert_class = {
                    'HIGH': 'high-alert',
                    'MEDIUM': 'medium-alert',
                    'WARNING': 'warning-alert',
                }.get(alert['severity'], 'info-alert')
                
                alerts_html += f"""
                <div class="alert {alert_class}">
                    <h4>[{alert['severity']}] {alert['type']}: {alert['metric']}</h4>
                    <p>{alert['description']}</p>
                    <p>基线: {alert['baseline']} | 当前: {alert['current']} | 变化: {alert['change_percent']}%</p>
                </div>
                """
        else:
            alerts_html = """
            <div class="alert success-alert">
                <h4>✅ 无异常检测</h4>
                <p>所有关键指标均在正常范围内。</p>
            </div>
            """
        
        action_items_html = ""
        for item in report_data.get('action_items', []):
            priority_class = {
                'P1': 'priority-high',
                'P2': 'priority-medium',
                'P3': 'priority-low',
            }.get(item['priority'], 'priority-medium')
            
            action_items_html += f"""
            <div class="action-item {priority_class}">
                <div class="priority">[{item['priority']}]</div>
                <div class="content">
                    <h4>{item['area']}</h4>
                    <p>{item['action']}</p>
                    <div class="details">
                        <span>📅 截止: {item['due_date']}</span>
                        <span>👤 负责人: {item['owner']}</span>
                    </div>
                </div>
            </div>
            """
        
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agent质量监控报告 - {report_data['report_id']}</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', 'Segoe UI', sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f7fa;
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
            font-weight: 600;
        }}
        .header .meta {{
            margin-top: 10px;
            opacity: 0.9;
            font-size: 14px;
        }}
        .content {{
            padding: 30px;
        }}
        .section {{
            margin-bottom: 30px;
            border-bottom: 1px solid #eaeaea;
            padding-bottom: 20px;
        }}
        .section:last-child {{
            border-bottom: none;
        }}
        .section h2 {{
            color: #2c3e50;
            border-left: 4px solid #667eea;
            padding-left: 15px;
            margin-bottom: 20px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .metric-card {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            border: 1px solid #eaeaea;
        }}
        .metric-card .value {{
            font-size: 32px;
            font-weight: 700;
            color: #2c3e50;
            margin: 10px 0;
        }}
        .metric-card .label {{
            color: #7f8c8d;
            font-size: 14px;
            text-transform: uppercase;
        }}
        .metric-card .trend {{
            font-size: 12px;
            margin-top: 5px;
        }}
        .metric-card .trend.up {{
            color: #27ae60;
        }}
        .metric-card .trend.down {{
            color: #e74c3c;
        }}
        .alert {{
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
        }}
        .alert.high-alert {{
            background: #ffeaea;
            border-left: 4px solid #e74c3c;
        }}
        .alert.medium-alert {{
            background: #fff4e6;
            border-left: 4px solid #f39c12;
        }}
        .alert.warning-alert {{
            background: #fffce6;
            border-left: 4px solid #f1c40f;
        }}
        .alert.success-alert {{
            background: #e8f6ef;
            border-left: 4px solid #27ae60;
        }}
        .action-item {{
            display: flex;
            align-items: flex-start;
            border: 1px solid #eaeaea;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
        }}
        .action-item .priority {{
            background: #f39c12;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            margin-right: 15px;
            font-weight: bold;
            min-width: 40px;
            text-align: center;
        }}
        .action-item.priority-high .priority {{
            background: #e74c3c;
        }}
        .action-item.priority-medium .priority {{
            background: #f39c12;
        }}
        .action-item.priority-low .priority {{
            background: #3498db;
        }}
        .action-item .content h4 {{
            margin: 0 0 5px 0;
            color: #2c3e50;
        }}
        .action-item .details {{
            display: flex;
            gap: 20px;
            margin-top: 10px;
            font-size: 12px;
            color: #7f8c8d;
        }}
        .grade-badge {{
            display: inline-block;
            background: #27ae60;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 20px;
            margin-left: 10px;
        }}
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #7f8c8d;
            font-size: 12px;
            border-top: 1px solid #eaeaea;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Agent质量监控报告 <span class="grade-badge">{report_data['quality_grade']}级</span></h1>
            <div class="meta">
                生成时间: {datetime.datetime.now().strftime('%Y年%m月%d日 %H:%M')} | 
                报告ID: {report_data['report_id']} | 
                Agent: {report_data.get('agent_name', '未知')} |
                Skill: {report_data.get('skill_name', '未知')}
            </div>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>📊 关键指标概览</h2>
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="label">执行次数</div>
                        <div class="value">{report_data['metrics']['execution_count']}</div>
                        <div class="trend">周期: {report_data['time_period']['start']} ~ {report_data['time_period']['end']}</div>
                    </div>
                    <div class="metric-card">
                        <div class="label">成功率</div>
                        <div class="value">{report_data['metrics']['success_rate']}%</div>
                        <div class="trend {report_data['trends']['stability_trend']}">
                            稳定性: {report_data['trends']['stability_trend']}
                        </div>
                    </div>
                    <div class="metric-card">
                        <div class="label">平均延迟</div>
                        <div class="value">{report_data['metrics']['avg_latency_ms']}ms</div>
                        <div class="trend {report_data['trends']['latency_trend']}">
                            趋势: {report_data['trends']['latency_trend']}
                        </div>
                    </div>
                    <div class="metric-card">
                        <div class="label">质量评分</div>
                        <div class="value">{report_data['metrics']['avg_score']}</div>
                        <div class="trend {report_data['trends']['score_trend']}">
                            趋势: {report_data['trends']['score_trend']}
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="section">
                <h2>🚨 异常检测</h2>
                {alerts_html}
            </div>
            
            <div class="section">
                <h2>📋 后续行动</h2>
                {action_items_html}
            </div>
        </div>
        
        <div class="footer">
            报告生成自动化: Hermes Agent质量监控系统 | 方法论: AI Agent测试框架 Agent测评体系 | 技术支持: PMO团队
        </div>
    </div>
</body>
</html>
"""
        return html

def main():
    """主函数"""
    print("🔍 Agent质量监控仪表板")
    print("=" * 60)
    
    # 初始化监控器
    monitor = QualityMonitor("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/quality_baselines.db")
    
    # 查看数据库中的基线
    cursor = monitor.conn.cursor()
    cursor.execute("SELECT baseline_id, agent_name, skill_name FROM baselines WHERE is_active=1")
    baselines = cursor.fetchall()
    
    if not baselines:
        print("❌ 数据库中无可用基线")
        return
    
    print("📋 可用基线:")
    for i, (bid, agent, skill) in enumerate(baselines, 1):
        print(f"   {i}. {agent} - {skill} [{bid[:12]}...]")
    
    # 使用第一个基线生成报告
    if baselines:
        baseline_id = baselines[0][0]
        
        # 生成周度监控报告
        result = monitor.generate_weekly_report(baseline_id)
        
        if result:
            report, html_file = result
            print(f"\n✅ 报告生成完成:")
            print(f"   质量等级: {report['quality_grade']}级")
            print(f"   检测异常: {len(report['alerts'])} 个")
            print(f"   行动项目: {len(report['action_items'])} 个")
            print(f"   HTML报告: {html_file}")
            
            # 打印行动项
            if report['action_items']:
                print(f"\n📋 行动项目:")
                for item in report['action_items']:
                    print(f"   [{item['priority']}] {item['area']}: {item['action']} (负责人: {item['owner']}, 截止: {item['due_date']})")

if __name__ == "__main__":
    main()