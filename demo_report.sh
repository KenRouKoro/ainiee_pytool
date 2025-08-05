#!/bin/bash

# 翻译键缺失分析报告演示脚本
# 展示新的 report 命令功能

set -e

echo "🚀 I18next翻译键缺失分析报告演示"
echo "======================================"
echo ""

# 激活虚拟环境
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✅ 虚拟环境已激活"
else
    echo "❌ 未找到虚拟环境，请先运行 ./activate_venv.sh"
    exit 1
fi

echo ""
echo "📋 演示1: 分析完整的翻译项目（tran目录）"
echo "------------------------------------------"
i18next-key-diff report -d tran -v

echo ""
echo "📋 演示2: 分析有缺失键的示例项目（examples/translations目录）"
echo "----------------------------------------------------------"
i18next-key-diff report -d examples/translations -v

echo ""
echo "📄 生成的报告文件:"
echo "------------------"
ls -la reports/

echo ""
echo "📊 查看报告内容（前20行）:"
echo "---------------------------"
head -20 reports/translation_analysis_report.md

echo ""
echo "🎯 演示完成！"
echo "============"
echo "💡 提示:"
echo "  - 使用 'i18next-key-diff report --help' 查看完整帮助"
echo "  - 报告文件保存在 reports/ 目录中"
echo "  - 缺失键文件（如有）也保存在同一目录中"
echo ""