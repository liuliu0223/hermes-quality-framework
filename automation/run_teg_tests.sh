#!/usr/bin/env bash
#!/usr/bin/env bash
# AI Agent测试框架测试脚本启动器
# 自动准备测试环境并执行27个完整测试用例

echo "🎯 AI Agent测试框架测试环境准备..."
echo "=" * 60

# 创建必要的目录结构
mkdir -p /home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/results/teg_reports
mkdir -p /home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/examples/teg_tests
mkdir -p /home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/logs

echo "📁 目录结构准备完成"

# 检查必要的文件
echo "🔍 检查必要的配置文件..."
if [ -f "/mnt/d/myprogram/aiagent/QualityControl/dist/text.txt" ]; then
    echo "✅ 质量报告配置文件存在"
else
    echo "⚠️  警告: 质量报告配置文件不存在"
fi

if [ -f "/home/[ANONYMIZED_USER]/.hermes/config/email_recipients.yaml" ]; then
    echo "✅ 邮件配置文件存在"
else
    echo "⚠️  警告: 邮件配置文件不存在"
fi

# 准备测试数据库
echo "🗄️  准备测试数据库..."
sqlite3 /home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/quality_baselines.db "
CREATE TABLE IF NOT EXISTS teg_test_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_id TEXT NOT NULL,
    test_name TEXT NOT NULL,
    category TEXT NOT NULL,
    success BOOLEAN NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    execution_time REAL,
    metrics_data TEXT,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
" || echo "⚠️  数据库操作可能失败，继续执行..."

echo "🚀 开始执行AI Agent测试框架 27个完整测试用例..."
echo "=" * 60

# 执行TEG测试脚本
cd /home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System
python3 automation/teg_test_runner.py

EXIT_CODE=$?

echo "=" * 60
echo "🎯 AI Agent测试框架测试执行完成!"

# 根据退出码提供建议
case $EXIT_CODE in
    0)
        echo "✅ 测试通过，可以继续部署流程"
        ;;
    1)
        echo "⚠️  测试部分通过，建议修复问题后再部署"
        ;;
    2)
        echo "❌ 测试失败较多，需要紧急修复"
        ;;
    *)
        echo "🔍 测试执行完成，退出码: $EXIT_CODE"
        ;;
esac

# 查找最新生成的报告
LATEST_REPORT=$(find /home/[ANONYMIZED_USER]/Hermes-Agent-Quality-System/results/teg_reports -name "TEG_test_report_*.html" -type f | sort -r | head -1)

if [ -n "$LATEST_REPORT" ]; then
    echo "📄 最新TEG测试报告: $LATEST_REPORT"
    echo "🔗 报告路径: file://$LATEST_REPORT"
else
    echo "⚠️  未找到TEG测试报告"
fi

exit $EXIT_CODE