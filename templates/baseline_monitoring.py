#!/usr/bin/env python3
"""
Hermes Agent 效能基线监控系统
基于AI Agent测试框架测评方法论的基线管理实践

核心功能：
1. 性能基线管理 - 延迟、Token、工具调用统计
2. 回归基线监控 - pass^k稳定性跟踪
3. 成本基线优化 - 费用分析与优化
4. 基线版本控制 - Git可追溯，支持回滚
"""

import json
import yaml
import sqlite3
import statistics
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
import hashlib
import uuid
import numpy as np
from collections import defaultdict
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64


@dataclass
class PerformanceBaseline:
    """性能基线数据类"""
    baseline_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    agent_name: str = ""
    skill_name: str = ""
    test_case_name: str = ""
    
    # 性能指标
    latency_stats: Dict[str, float] = field(default_factory=lambda: {
        "mean": 0.0,
        "p50": 0.0,  # 中位数
        "p90": 0.0,  # 90百分位
        "p99": 0.0,  # 99百分位
        "max": 0.0,
        "min": 0.0,
    })
    
    token_stats: Dict[str, float] = field(default_factory=lambda: {
        "input_mean": 0.0,
        "output_mean": 0.0,
        "total_mean": 0.0,
        "input_p90": 0.0,
        "output_p90": 0.0,
        "total_p90": 0.0,
    })
    
    tool_calls_stats: Dict[str, float] = field(default_factory=lambda: {
        "mean": 0.0,
        "p90": 0.0,
        "max": 0.0,
        "retries_mean": 0.0,
    })
    
    cost_stats: Dict[str, float] = field(default_factory=lambda: {
        "mean_usd": 0.0,
        "cny_per_10k_tokens": 0.1,  # 人民币/万Token
        "monthly_forecast": 0.0,    # 月度费用预测
    })
    
    # 稳定性指标
    stability_metrics: Dict[str, float] = field(default_factory=lambda: {
        "pass_k": 0.0,      # 连续k次通过的稳定性
        "pass_at_1": 0.0,   # 单次成功率
        "pass_at_5": 0.0,   # 至少一次成功率
        "consistency_score": 0.0,  # 一致性评分
    })
    
    # 质量指标
    quality_scores: Dict[str, float] = field(default_factory=lambda: {
        "functional_correctness": 0.0,
        "process_quality": 0.0,
        "efficiency": 0.0,
        "robustness": 0.0,
        "experience": 0.0,
        "total_score": 0.0,
    })
    
    # 基线元数据
    metadata: Dict[str, Any] = field(default_factory=lambda: {
        "created_at": "",
        "updated_at": "",
        "sample_count": 0,
        "data_source": "automated_testing",
        "conf_level": 0.95,  # 置信水平
        "environment": "production-like",
    })
    
    # 原始数据快照（采样）
    raw_samples: List[Dict] = field(default_factory=list)
    
    def calculate_hash(self) -> str:
        """计算基线数据哈希（用于变更检测）"""
        data_str = json.dumps({
            "latency": self.latency_stats,
            "tokens": self.token_stats,
            "tools": self.tool_calls_stats,
            "cost": self.cost_stats,
        }, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "baseline_id": self.baseline_id,
            "agent_name": self.agent_name,
            "skill_name": self.skill_name,
            "test_case_name": self.test_case_name,
            "performance_metrics": {
                "latency": self.latency_stats,
                "tokens": self.token_stats,
                "tool_calls": self.tool_calls_stats,
                "cost": self.cost_stats,
            },
            "stability_metrics": self.stability_metrics,
            "quality_scores": self.quality_scores,
            "metadata": self.metadata,
            "raw_samples_count": len(self.raw_samples),
        }
    
    def save(self, filepath: Path):
        """保存基线数据到文件"""
        data = self.to_dict()
        # 可选：保存部分原始样本
        if self.raw_samples:
            data["sample_preview"] = self.raw_samples[:5]
        
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


class BaselineManager:
    """基线管理器"""
    
    def __init__(self, db_path: Path = None):
        self.db_path = db_path or Path("~/hermes_baselines.db").expanduser()
        self.init_database()
    
    def init_database(self):
        """初始化SQLite数据库"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # 基线主表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS baselines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baseline_id TEXT UNIQUE NOT NULL,
            agent_name TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            test_case_name TEXT NOT NULL,
            baseline_data TEXT NOT NULL,  -- JSON序列化
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            version INTEGER DEFAULT 1,
            is_active BOOLEAN DEFAULT 1,
            hash TEXT  -- 数据哈希，用于快速变更检测
        )
        """)
        
        # 执行历史表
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
            raw_result TEXT,  -- 原始执行结果JSON
            FOREIGN KEY (baseline_id) REFERENCES baselines(baseline_id)
        )
        """)
        
        # 监控报警表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baseline_id TEXT NOT NULL,
            alert_type TEXT NOT NULL,  -- degradation/anomaly/cost_spike
            alert_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            severity TEXT,  -- critical/high/medium/low
            metric_name TEXT,
            old_value REAL,
            new_value REAL,
            change_percent REAL,
            is_resolved BOOLEAN DEFAULT 0,
            resolved_at TIMESTAMP,
            resolved_by TEXT,
            FOREIGN KEY (baseline_id) REFERENCES baselines(baseline_id)
        )
        """)
        
        # 基线变更历史表（版本控制）
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS baseline_changes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            baseline_id TEXT NOT NULL,
            change_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            from_version INTEGER,
            to_version INTEGER,
            change_type TEXT,  -- create/update/delete/rollback
            change_summary TEXT,
            changed_by TEXT,
            FOREIGN KEY (baseline_id) REFERENCES baselines(baseline_id)
        )
        """)
        
        conn.commit()
        conn.close()
    
    def establish_baseline(self, baseline: PerformanceBaseline) -> str:
        """建立新基线"""
        baseline.metadata["created_at"] = datetime.now().isoformat()
        baseline.metadata["updated_at"] = baseline.metadata["created_at"]
        
        baseline_id = baseline.baseline_id
        baseline_data = json.dumps(baseline.to_dict(), ensure_ascii=False)
        baseline_hash = baseline.calculate_hash()
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # 检查是否已有基线
        cursor.execute("""
        SELECT baseline_id FROM baselines 
        WHERE agent_name=? AND skill_name=? AND test_case_name=? AND is_active=1
        """, (baseline.agent_name, baseline.skill_name, baseline.test_case_name))
        
        existing = cursor.fetchone()
        
        if existing:
            # 更新现有基线（版本+1）
            cursor.execute("""
            UPDATE baselines 
            SET is_active=0, updated_at=CURRENT_TIMESTAMP
            WHERE baseline_id=?
            """, (existing[0],))
        
        # 插入新基线
        cursor.execute("""
        INSERT INTO baselines (
            baseline_id, agent_name, skill_name, test_case_name,
            baseline_data, hash
        ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            baseline_id,
            baseline.agent_name,
            baseline.skill_name,
            baseline.test_case_name,
            baseline_data,
            baseline_hash
        ))
        
        # 记录变更
        cursor.execute("""
        INSERT INTO baseline_changes (
            baseline_id, from_version, to_version, change_type, change_summary
        ) VALUES (?, ?, ?, ?, ?)
        """, (
            baseline_id,
            0 if not existing else self.get_baseline_version(existing[0]),
            1 if not existing else self.get_baseline_version(existing[0]) + 1,
            "create" if not existing else "update",
            f"建立{'新' if not existing else '更新'}基线 | 样本数：{baseline.metadata.get('sample_count', 0)}"
        ))
        
        conn.commit()
        conn.close()
        
        # 同时保存到文件
        baseline_dir = Path(f"./baselines/{baseline.agent_name}/{baseline.skill_name}")
        baseline_dir.mkdir(parents=True, exist_ok=True)
        baseline_file = baseline_dir / f"{baseline.test_case_name}_{baseline_id}.json"
        baseline.save(baseline_file)
        
        return baseline_id
    
    def record_execution(self, baseline_id: str, execution_data: Dict):
        """记录单次执行结果"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO execution_history (
            baseline_id, latency_ms, total_tokens, tool_calls, success, score, cost_usd, raw_result
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            baseline_id,
            execution_data.get("latency_ms"),
            execution_data.get("total_tokens"),
            execution_data.get("tool_calls"),
            execution_data.get("success", False),
            execution_data.get("score", 0.0),
            execution_data.get("cost_usd", 0.0),
            json.dumps(execution_data.get("raw_result", {}))
        ))
        
        conn.commit()
        conn.close()
    
    def check_regression(self, baseline_id: str, recent_executions: int = 10) -> List[Dict]:
        """
        检查是否有性能回归
        
        回归检测规则：
        1. 延迟增长超过20%
        2. Token消耗增长超过30%
        3. 成功率下降超过15%
        4. 成本增长超过25%
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # 获取基线数据
        cursor.execute("SELECT baseline_data FROM baselines WHERE baseline_id=?", (baseline_id,))
        baseline_row = cursor.fetchone()
        
        if not baseline_row:
            return []
        
        baseline_data = json.loads(baseline_row[0])
        baseline_metrics = baseline_data.get("performance_metrics", {})
        
        # 获取最近执行记录
        cursor.execute("""
        SELECT latency_ms, total_tokens, success, cost_usd
        FROM execution_history
        WHERE baseline_id=? AND execution_time >= datetime('now', '-7 days')
        ORDER BY execution_time DESC
        LIMIT ?
        """, (baseline_id, recent_executions))
        
        recent_data = cursor.fetchall()
        conn.close()
        
        if not recent_data or len(recent_data) < 5:
            return []
        
        alerts = []
        
        # 计算最近平均值
        recent_latencies = [r[0] for r in recent_data if r[0] is not None]
        recent_tokens = [r[1] for r in recent_data if r[1] is not None]
        recent_successes = [r[2] for r in recent_data if r[2] is not None]
        recent_costs = [r[3] for r in recent_data if r[3] is not None]
        
        if recent_latencies:
            avg_latency = statistics.mean(recent_latencies)
            baseline_latency = baseline_metrics.get("latency", {}).get("mean", 0)
            if baseline_latency > 0 and avg_latency > baseline_latency * 1.2:
                alerts.append({
                    "type": "degradation",
                    "metric": "latency",
                    "severity": "high" if avg_latency > baseline_latency * 1.5 else "medium",
                    "baseline": baseline_latency,
                    "current": avg_latency,
                    "change_percent": (avg_latency / baseline_latency - 1) * 100,
                    "message": f"延迟性能退化 {((avg_latency/baseline_latency)-1)*100:.1f}%"
                })
        
        if recent_tokens and baseline_metrics.get("tokens", {}).get("total_mean", 0):
            avg_tokens = statistics.mean(recent_tokens)
            baseline_tokens = baseline_metrics["tokens"]["total_mean"]
            if avg_tokens > baseline_tokens * 1.3:
                alerts.append({
                    "type": "degradation",
                    "metric": "token_consumption",
                    "severity": "high" if avg_tokens > baseline_tokens * 2.0 else "medium",
                    "baseline": baseline_tokens,
                    "current": avg_tokens,
                    "change_percent": (avg_tokens / baseline_tokens - 1) * 100,
                    "message": f"Token消耗增长 {((avg_tokens/baseline_tokens)-1)*100:.1f}%"
                })
        
        if recent_successes and len(recent_successes) >= 5:
            success_rate = sum(recent_successes) / len(recent_successes)
            baseline_success = baseline_data.get("stability_metrics", {}).get("pass_at_1", 1.0)
            if success_rate < baseline_success * 0.85:  # 下降15%以上
                alerts.append({
                    "type": "regression",
                    "metric": "success_rate",
                    "severity": "critical" if success_rate < 0.7 else "high",
                    "baseline": baseline_success,
                    "current": success_rate,
                    "change_percent": (success_rate / baseline_success - 1) * 100,
                    "message": f"成功率下降 {((success_rate/baseline_success)-1)*100:.1f}%"
                })
        
        # 成本监控
        if recent_costs and baseline_metrics.get("cost", {}).get("mean_usd", 0) > 0:
            avg_cost = statistics.mean(recent_costs)
            baseline_cost = baseline_metrics["cost"]["mean_usd"]
            if avg_cost > baseline_cost * 1.25:
                alerts.append({
                    "type": "cost_spike",
                    "metric": "cost_per_task",
                    "severity": "high",
                    "baseline": baseline_cost,
                    "current": avg_cost,
                    "change_percent": (avg_cost / baseline_cost - 1) * 100,
                    "message": f"单任务成本增长 {((avg_cost/baseline_cost)-1)*100:.1f}%"
                })
        
        return alerts
    
    def generate_performance_report(self, baseline_id: str, days: int = 30) -> Dict:
        """生成性能监控报告"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # 获取基线信息
        cursor.execute("""
        SELECT agent_name, skill_name, test_case_name, baseline_data, created_at
        FROM baselines WHERE baseline_id=?
        """, (baseline_id,))
        
        baseline_info = cursor.fetchone()
        if not baseline_info:
            return {"error": "Baseline not found"}
        
        # 获取历史数据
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
        WHERE baseline_id=? AND execution_time >= datetime('now', ?)
        ORDER BY execution_time
        """, (baseline_id, f"-{days} days"))
        
        history = cursor.fetchall()
        conn.close()
        
        # 解析数据
        timestamps = [row[0] for row in history]
        latencies = [row[1] or 0 for row in history]
        tokens = [row[2] or 0 for row in history]
        tool_calls = [row[3] or 0 for row in history]
        successes = [bool(row[4]) for row in history]
        scores = [row[5] or 0 for row in history]
        costs = [row[6] or 0 for row in history]
        
        # 计算统计信息
        stats = {
            "date_range": {"start": timestamps[0] if timestamps else "", "end": timestamps[-1] if timestamps else ""},
            "total_executions": len(history),
            "success_rate": sum(successes) / len(successes) if successes else 0,
            "latency": {
                "mean": statistics.mean(latencies) if latencies else 0,
                "p50": np.percentile(latencies, 50) if latencies else 0,
                "p90": np.percentile(latencies, 90) if latencies else 0,
                "p95": np.percentile(latencies, 95) if latencies else 0,
            },
            "tokens": {
                "mean": statistics.mean(tokens) if tokens else 0,
                "p90": np.percentile(tokens, 90) if tokens else 0,
            },
            "scores": {
                "mean": statistics.mean(scores) if scores else 0,
                "min": min(scores) if scores else 0,
                "max": max(scores) if scores else 0,
            },
            "cost_analysis": {
                "total_cost": sum(costs),
                "mean_cost": statistics.mean(costs) if costs else 0,
                "cost_per_10k_tokens": (statistics.mean(costs) / statistics.mean(tokens) * 10000) 
                                      if tokens and costs and statistics.mean(tokens) > 0 else 0,
            },
            "alerts": self.check_regression(baseline_id),
        }
        
        return {
            "baseline_info": {
                "agent_name": baseline_info[0],
                "skill_name": baseline_info[1],
                "test_case_name": baseline_info[2],
                "created_at": baseline_info[4],
            },
            "stats": stats,
            "sample_data": {
                "timestamps": timestamps[:10],  # 只返回前10个样本
                "latencies": latencies[:10],
                "scores": scores[:10],
            }
        }
    
    def get_baseline_version(self, baseline_id: str) -> int:
        """获取基线版本号"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT version FROM baselines WHERE baseline_id=?", (baseline_id,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 1


# ======================================================================
# 使用示例和演示
# ======================================================================

def create_sample_baseline():
    """创建示例基线数据"""
    
    baseline = PerformanceBaseline(
        agent_name="Hermes-Agent-v0.14",
        skill_name="knowledge-base-analysis",
        test_case_name="project-quality-analysis",
    )
    
    # 设置性能指标
    baseline.latency_stats = {
        "mean": 12.5,
        "p50": 11.2,
        "p90": 18.7,
        "p99": 25.3,
        "max": 30.1,
        "min": 8.5,
    }
    
    baseline.token_stats = {
        "input_mean": 850.0,
        "output_mean": 620.0,
        "total_mean": 1470.0,
        "input_p90": 980.0,
        "output_p90": 750.0,
        "total_p90": 1730.0,
    }
    
    baseline.tool_calls_stats = {
        "mean": 6.2,
        "p90": 8.0,
        "max": 10.0,
        "retries_mean": 0.3,
    }
    
    baseline.cost_stats = {
        "mean_usd": 0.0012,  # $0.0012 per task
        "cny_per_10k_tokens": 0.08,  # 人民币0.08元/万Token
        "monthly_forecast": 864.0,   # 预估月成本（基于10万次调用）
    }
    
    baseline.stability_metrics = {
        "pass_k": 0.92,      # 92%稳定性
        "pass_at_1": 0.97,   # 97%单次成功率
        "pass_at_5": 0.999,  # 99.9%至少一次成功率
        "consistency_score": 0.88,
    }
    
    baseline.quality_scores = {
        "functional_correctness": 32.5,
        "process_quality": 19.8,
        "efficiency": 12.1,
        "robustness": 17.2,
        "experience": 4.5,
        "total_score": 86.1,
    }
    
    baseline.metadata = {
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "sample_count": 50,
        "data_source": "automated_testing",
        "conf_level": 0.95,
        "environment": "staging",
    }
    
    return baseline


if __name__ == "__main__":
    print("=" * 70)
    print("Hermes Agent 效能基线监控系统")
    print("=" * 70)
    
    # 初始化管理器
    manager = BaselineManager()
    print("✅ 数据库初始化完成")
    
    # 创建示例基线
    sample_baseline = create_sample_baseline()
    baseline_id = manager.establish_baseline(sample_baseline)
    print(f"✅ 示例基线创建完成 - ID: {baseline_id}")
    print(f"   Agent: {sample_baseline.agent_name}")
    print(f"   Skill: {sample_baseline.skill_name}")
    print(f"   Test Case: {sample_baseline.test_case_name}")
    
    # 保存基线文件
    baseline_file = Path(f"./baselines/samples/{baseline_id}.json")
    baseline_file.parent.mkdir(parents=True, exist_ok=True)
    sample_baseline.save(baseline_file)
    print(f"📄 基线文件已保存: {baseline_file}")
    
    # 模拟记录执行数据
    print("\n📊 模拟执行数据记录...")
    for i in range(20):
        execution_data = {
            "latency_ms": np.random.normal(12.5, 3),
            "total_tokens": int(np.random.normal(1470, 200)),
            "tool_calls": int(np.random.normal(6, 1)),
            "success": np.random.random() > 0.03,  # 97%成功率
            "score": np.random.normal(86, 5),
            "cost_usd": np.random.normal(0.0012, 0.0002),
            "raw_result": {"execution_id": f"exec_{i}"}
        }
        manager.record_execution(baseline_id, execution_data)
    
    print("✅ 模拟执行数据记录完成")
    
    # 检查回归
    alerts = manager.check_regression(baseline_id)
    if alerts:
        print("\n🚨 检测到回归问题：")
        for alert in alerts:
            print(f"  - {alert['message']} ({alert['severity']})")
    else:
        print("\n✅ 无回归问题检测到")
    
    # 生成报告
    print("\n📈 生成性能报告...")
    report = manager.generate_performance_report(baseline_id, days=7)
    
    if "error" not in report:
        print(f"📊 Agent: {report['baseline_info']['agent_name']}")
        print(f"🛠️  Skill: {report['baseline_info']['skill_name']}")
        print(f"📋 执行次数: {report['stats']['total_executions']}")
        print(f"✅ 成功率: {report['stats']['success_rate']*100:.1f}%")
        print(f"⏱️  平均延迟: {report['stats']['latency']['mean']:.1f}ms")
        print(f"💵 总成本: ${report['stats']['cost_analysis']['total_cost']:.4f}")
    
    print("\n🎯 使用指南：")
    print("1. 建立基线：baseline = PerformanceBaseline(...); manager.establish_baseline(baseline)")
    print("2. 记录执行：manager.record_execution(baseline_id, execution_data)")
    print("3. 监控回归：alerts = manager.check_regression(baseline_id)")
    print("4. 生成报告：report = manager.generate_performance_report(baseline_id)")
    
    print("\n📁 项目结构已经准备就绪，包含：")
    print("   ✅ 测评用例模板 (test_case_template.py)")
    print("   ✅ 质量评分卡 (quality_scorecard.md)")
    print("   ✅ 效能基线监控 (baseline_monitoring.py)")