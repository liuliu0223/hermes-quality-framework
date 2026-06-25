#!/usr/bin/env python3
"""
质量日报生成自动化测试Runner
集成4个测试用例，可集成到CI/CD流水线
"""

import os
import sys
import json
import yaml
import time
import smtplib
import sqlite3
from pathlib import Path
from datetime import datetime
import shutil
import subprocess

print("🚀 质量日报生成Agent自动化测试套件")
print("=" * 60)

# 配置
TESTS_DIR = Path("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/examples")
RESULTS_DIR = Path("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

BASELINE_DB = Path("/home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/quality_baselines.db")

# 邮件配置检查
EMAIL_CONFIG_FILE = Path("/home/[ANONYMIZED_USER]/.hermes/config/email_recipients.yaml")
if EMAIL_CONFIG_FILE.exists():
    print(f"✅ 邮件配置文件存在: {EMAIL_CONFIG_FILE}")
else:
    print(f"⚠️  邮件配置文件不存在: {EMAIL_CONFIG_FILE}")

def load_test_case(test_file):
    """加载YAML测试用例"""
    try:
        with open(test_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"❌ 加载测试用例失败 {test_file}: {e}")
        return None

class TestRunner:
    """测试执行器"""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.results = []
        self.start_time = time.time()
    
    def run_trigger_test(self, test_case):
        """执行触发条件测试"""
        print(f"\n🔔 执行触发测试: {test_case['metadata']['case_name']}")
        
        # 模拟Agent触发逻辑
        prompt = test_case['execution']['prompt']
        
        # 检查是否符合触发条件
        should_trigger = test_case['execution']['expected_outcome']['skill_triggered']
        skill_name = test_case['execution']['expected_outcome']['skill_name']
        
        result = {
            "test_id": test_case['metadata']['case_id'],
            "test_name": test_case['metadata']['case_name'],
            "scenario": "trigger",
            "start_time": datetime.now().isoformat(),
            "prompt": prompt,
            "expected_trigger": should_trigger,
            "expected_skill": skill_name,
        }
        
        # 实际触发检查（简化：基于关键词匹配）
        trigger_keywords = ["质量日报", "质量报告", "SQL数据"]
        triggers_found = sum(1 for kw in trigger_keywords if kw in prompt)
        actual_trigger = triggers_found > 0
        
        success = (actual_trigger == should_trigger)
        result.update({
            "actual_trigger": actual_trigger,
            "success": success,
            "trigger_keywords_found": triggers_found,
            "end_time": datetime.now().isoformat(),
        })
        
        print(f"   Prompt: {prompt[:50]}...")
        print(f"   预期触发: {should_trigger}, 实际触发: {actual_trigger}")
        print(f"   测试结果: {'✅ 通过' if success else '❌ 失败'}")
        
        return result
    
    def run_core_logic_test(self, test_case):
        """执行核心逻辑测试 - 实际执行质量报告生成脚本"""
        print(f"\n🔄 执行核心逻辑测试: {test_case['metadata']['case_name']}")
        
        script_path = "/mnt/d/myprogram/aiagent/QualityControl/dist/weekly_quality_report_autorun.py"
        work_dir = "/mnt/d/myprogram/aiagent/QualityControl/dist/"
        
        result = {
            "test_id": test_case['metadata']['case_id'],
            "test_name": test_case['metadata']['case_name'],
            "scenario": "core",
            "start_time": datetime.now().isoformat(),
            "script": script_path,
        }
        
        try:
            # 实际执行脚本
            start = time.time()
            cmd = [sys.executable, script_path]
            process = subprocess.run(
                cmd,
                cwd=work_dir,
                capture_output=True,
                text=True,
                timeout=300,
                env=os.environ.copy()
            )
            elapsed = time.time() - start
            
            # 分析输出
            stdout = process.stdout
            stderr = process.stderr
            exit_code = process.returncode
            
            # 检查执行结果
            success = exit_code == 0
            execution_time_ok = elapsed < 120  # 检查是否在预期时间内
            
            # 检查是否生成了HTML
            output_dir = Path(work_dir)
            html_files = list(output_dir.glob("quality_report*.html"))
            html_generated = len(html_files) > 0
            
            result.update({
                "success": success,
                "execution_time": round(elapsed, 2),
                "exit_code": exit_code,
                "execution_time_ok": execution_time_ok,
                "html_generated": html_generated,
                "html_files": [f.name for f in html_files][:3] if html_files else [],
                "stdout_preview": stdout[:500] if stdout else "(无输出)",
                "stderr_preview": stderr[:200] if stderr else "(无错误)",
                "end_time": datetime.now().isoformat(),
            })
            
            print(f"   📊 执行时间: {elapsed:.2f}秒")
            print(f"   ⏱️  退出码: {exit_code}")
            print(f"   📄 HTML生成: {'✅' if html_generated else '❌'}")
            if html_files:
                latest = max(html_files, key=lambda f: f.stat().st_mtime)
                print(f"       文件: {latest.name} ({latest.stat().st_size}字节)")
            print(f"   测试结果: {'✅ 通过' if success else '❌ 失败'}")
            
        except subprocess.TimeoutExpired:
            result.update({
                "success": False,
                "error": "timeout",
                "end_time": datetime.now().isoformat(),
            })
            print(f"   ⏱️  超时异常")
            print(f"   测试结果: ❌ 失败（超时）")
        except Exception as e:
            result.update({
                "success": False,
                "error": str(e),
                "end_time": datetime.now().isoformat(),
            })
            print(f"   ❌ 执行异常: {e}")
            print(f"   测试结果: ❌ 失败")
        
        return result
    
    def run_quality_test(self, test_case):
        """执行产物质量测试 - 验证HTML报告质量"""
        print(f"\n📊 执行产物质量测试: {test_case['metadata']['case_name']}")
        
        result = {
            "test_id": test_case['metadata']['case_id'],
            "test_name": test_case['metadata']['case_name'],
            "scenario": "quality",
            "start_time": datetime.now().isoformat(),
        }
        
        try:
            # 查找最新的HTML文件
            report_dir = Path("/mnt/d/myprogram/aiagent/QualityControl/dist/")
            html_files = list(report_dir.glob("quality_report*.html"))
            
            if not html_files:
                result.update({
                    "success": False,
                    "error": "no_html_found",
                    "end_time": datetime.now().isoformat(),
                })
                print(f"   ❌ 未找到HTML报告")
                print(f"   测试结果: ❌ 失败")
                return result
            
            # 读取最新的HTML
            latest_html = max(html_files, key=lambda f: f.stat().st_mtime)
            with open(latest_html, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            file_size = latest_html.stat().st_size
            
            # 执行质量检查
            checks = test_case['scoring']['config']['content_validation']
            required_keywords = checks.get('required_keywords', [])
            forbidden_keywords = checks.get('forbidden_keywords', [])
            
            # 检查必有关键词
            found_keywords = []
            missing_keywords = []
            for kw in required_keywords:
                if kw in html_content:
                    found_keywords.append(kw)
                else:
                    missing_keywords.append(kw)
            
            # 检查禁止关键词
            found_forbidden = []
            for kw in forbidden_keywords:
                if kw in html_content:
                    found_forbidden.append(kw)
            
            # 检查文件大小
            min_size = test_case['scoring']['config']['output_validation']['checks'].get('min_file_size_bytes', 20000)
            size_ok = file_size >= min_size
            
            # HTML基本结构检查
            html_structure_ok = all(
                tag in html_content 
                for tag in ['<html', '<head', '<body', '</html>']
            )
            has_tables = '<table' in html_content
            
            success = (
                len(missing_keywords) == 0 and
                len(found_forbidden) == 0 and
                size_ok and
                html_structure_ok and
                has_tables
            )
            
            result.update({
                "success": success,
                "end_time": datetime.now().isoformat(),
                "html_file": latest_html.name,
                "file_size": file_size,
                "size_ok": size_ok,
                "min_size_required": min_size,
                "html_structure_ok": html_structure_ok,
                "has_tables": has_tables,
                "found_keywords": found_keywords,
                "missing_keywords": missing_keywords,
                "found_forbidden": found_forbidden,
                "quality_score": len(found_keywords) / len(required_keywords) * 100 if required_keywords else 100,
            })
            
            print(f"   📄 HTML文件: {latest_html.name}")
            print(f"   📊 文件大小: {file_size}字节 (要求: {min_size}+)")
            print(f"   🔍 关键词匹配: {len(found_keywords)}/{len(required_keywords)}")
            print(f"   ❌ 缺失关键词: {', '.join(missing_keywords[:3])}" if missing_keywords else "   所有关键词都存在")
            print(f"   🚫 禁止关键词: {len(found_forbidden)}个")
            print(f"   测试结果: {'✅ 通过' if success else '❌ 失败'}")
            
        except Exception as e:
            result.update({
                "success": False,
                "error": str(e),
                "end_time": datetime.now().isoformat(),
            })
            print(f"   ❌ 质量检查异常: {e}")
            print(f"   测试结果: ❌ 失败")
        
        return result
    
    def run_error_handling_test(self, test_case):
        """执行异常容错测试 - 模拟错误情况"""
        print(f"\n🛡️ 执行异常容错测试: {test_case['metadata']['case_name']}")
        
        result = {
            "test_id": test_case['metadata']['case_id'],
            "test_name": test_case['metadata']['case_name'],
            "scenario": "error",
            "start_time": datetime.now().isoformat(),
        }
        
        try:
            # 模拟SQL数据库连接失败 - 创建临时配置文件
            temp_config_file = Path("/tmp/text_temp.txt")
            
            # 复制原始配置文件但修改为无效数据库配置
            original_config = Path("/mnt/d/myprogram/aiagent/QualityControl/dist/text.txt")
            if original_config.exists():
                with open(original_config, 'r') as f:
                    config_content = f.read()
                
                # 修改数据库配置为无效
                invalid_config = config_content.replace("10.139.2.11", "10.255.255.255")
                with open(temp_config_file, 'w') as f:
                    f.write(invalid_config)
            else:
                # 创建包含无效配置的临时文件
                invalid_config = """# SQL0 - 项目版本列表（自动填充）
sql0=SELECT DISTINCT project_name, product_version FROM demand_report WHERE project_name LIKE '%企业安全运营中心%' OR project_name LIKE '%羲和智算项目%' OR project_name LIKE '%安全产品-AI模型算法%' OR project_name LIKE '%网络安全与运维数字员工%' OR project_name LIKE '%巡检机器人项目%' OR project_name LIKE '%工业大数据%' OR project_name LIKE '%工业数字员工%' OR project_name LIKE '%AI质检%' ORDER BY project_name, update_time DESC

# 数据库连接
host=10.255.255.255
port=3306
user=invalid
password=invalid
database=invalid
"""
                with open(temp_config_file, 'w') as f:
                    f.write(invalid_config)
            
            # 备份原始配置，使用临时配置
            backup_file = Path("/tmp/text_backup.txt")
            if original_config.exists():
                shutil.copy2(original_config, backup_file)
                shutil.copy2(temp_config_file, original_config)
            
            # 执行脚本（应能处理错误）
            script_path = "/mnt/d/myprogram/aiagent/QualityControl/dist/weekly_quality_report_autorun.py"
            start = time.time()
            
            process = subprocess.run(
                [sys.executable, script_path],
                cwd="/mnt/d/myprogram/aiagent/QualityControl/dist/",
                capture_output=True,
                text=True,
                timeout=180
            )
            
            elapsed = time.time() - start
            
            # 恢复原始配置
            if backup_file.exists():
                shutil.copy2(backup_file, original_config)
            
            # 检查结果
            # 即使数据库连接失败，脚本也应该不崩溃
            # 好的错误处理：报告生成，但可能没有某些数据
            not_crashed = process.returncode not in [1, 2]  # 不是关键错误退出码
            
            # 检查是否有明确的错误信息
            has_error_handling = any(
                phrase in process.stdout 
                for phrase in ["版本查询失败", "数据库连接失败", "降级处理", "跳过"]
            )
            
            # 检查是否仍有某种输出
            has_output = len(process.stdout) > 100 or len(process.stderr) > 0
            
            success = not_crashed and has_error_handling and has_output
            graceful_degradation = not_crashed  # 不崩溃即为优雅降级
            
            result.update({
                "success": success,
                "end_time": datetime.now().isoformat(),
                "graceful_degradation": graceful_degradation,
                "execution_time": round(elapsed, 2),
                "exit_code": process.returncode,
                "not_crashed": not_crashed,
                "has_error_handling": has_error_handling,
                "has_output": has_output,
                "stdout_preview": process.stdout[:300] if process.stdout else "(无输出)",
                "stderr_preview": process.stderr[:200] if process.stderr else "(无错误)",
            })
            
            print(f"   ⏱️  执行时间: {elapsed:.2f}秒")
            print(f"   ⏱️  退出码: {process.returncode}")
            print(f"   🛡️  未崩溃: {'✅' if not_crashed else '❌'}")
            print(f"   🔧 错误处理: {'✅' if has_error_handling else '❌'}")
            print(f"   📤 有输出: {'✅' if has_output else '❌'}")
            print(f"   测试结果: {'✅ 通过' if success else '❌ 失败'}")
            
        except Exception as e:
            result.update({
                "success": False,
                "error": str(e),
                "end_time": datetime.now().isoformat(),
            })
            print(f"   ❌ 异常测试异常: {e}")
            print(f"   测试结果: ❌ 失败")
        
        return result
    
    def save_to_database(self, result):
        """将测试结果保存到SQLite数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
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
            
            # 插入结果
            cursor.execute("""
            INSERT INTO test_results (test_id, test_name, scenario, success, start_time, end_time, result_data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                result.get('test_id', 'unknown'),
                result.get('test_name', 'unknown'),
                result.get('scenario', 'unknown'),
                result.get('success', False),
                result.get('start_time', datetime.now().isoformat()),
                result.get('end_time', datetime.now().isoformat()),
                json.dumps(result, ensure_ascii=False)
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"⚠️  数据库保存失败: {e}")
            return False
    
    def generate_report(self):
        """生成测试报告"""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.get('success', False))
        failed_tests = total_tests - passed_tests
        
        total_time = time.time() - self.start_time
        scenario_stats = {}
        for result in self.results:
            scenario = result.get('scenario', 'unknown')
            if scenario not in scenario_stats:
                scenario_stats[scenario] = {'total': 0, 'passed': 0}
            scenario_stats[scenario]['total'] += 1
            if result.get('success', False):
                scenario_stats[scenario]['passed'] += 1
        
        # 生成报告
        report = {
            "report_id": f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "total_duration": round(total_time, 2),
            "summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "pass_rate": round(passed_tests / total_tests * 100, 2) if total_tests > 0 else 0,
            },
            "scenario_stats": scenario_stats,
            "detailed_results": self.results,
        }
        
        # 保存报告
        report_file = RESULTS_DIR / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return report, report_file

def main():
    """主函数"""
    # 加载所有测试用例
    test_files = [
        TESTS_DIR / "pilot_trigger_trigger-quality-report-generation-trigger.yaml",
        TESTS_DIR / "pilot_core_logic-full-report-generation-workflow.yaml",  
        TESTS_DIR / "pilot_quality_quality-report-content-validity.yaml",
        TESTS_DIR / "pilot_error_error-missing-data-handling.yaml",
    ]
    
    runner = TestRunner(BASELINE_DB)
    
    # 顺序执行测试
    print(f"\n🔍 加载测试用例 (共{len(test_files)}个):")
    for i, test_file in enumerate(test_files, 1):
        print(f"   {i}. {test_file.name}")
        if not test_file.exists():
            print(f"     ⚠️  文件不存在，跳过")
            continue
        
        test_case = load_test_case(test_file)
        if not test_case:
            continue
        
        # 根据场景类型执行不同的测试
        scenario_type = test_case['metadata']['scenario_type']
        
        if scenario_type == 'trigger':
            result = runner.run_trigger_test(test_case)
        elif scenario_type == 'core':
            result = runner.run_core_logic_test(test_case)
        elif scenario_type == 'quality':
            result = runner.run_quality_test(test_case)
        elif scenario_type == 'error':
            result = runner.run_error_handling_test(test_case)
        else:
            print(f"   ⚠️  未知场景类型: {scenario_type}")
            continue
        
        # 保存到数据库
        runner.save_to_database(result)
        runner.results.append(result)
    
    # 生成报告
    print(f"\n" + "=" * 60)
    report, report_file = runner.generate_report()
    
    # 打印汇总
    print(f"📊 测试执行汇总:")
    print(f"   总计: {report['summary']['total_tests']} 个测试")
    print(f"   通过: {report['summary']['passed_tests']} 个")
    print(f"   失败: {report['summary']['failed_tests']} 个")  
    print(f"   通过率: {report['summary']['pass_rate']}%")
    print(f"   总时长: {report['total_duration']}秒")
    
    print(f"\n📂 输出文件:")
    print(f"   📄 测试报告: {report_file}")
    print(f"   💾 数据库: {BASELINE_DB}")
    
    # 返回退出码（如果有失败，返回1）
    if report['summary']['failed_tests'] > 0:
        print(f"\n❌ CI/CD集成建议: 失败测试数 > 0，应阻止部署")
        sys.exit(1)
    else:
        print(f"\n✅ CI/CD集成建议: 所有测试通过，可继续部署")
        sys.exit(0)

if __name__ == "__main__":
    main()