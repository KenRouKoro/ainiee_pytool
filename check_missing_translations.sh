#!/bin/bash

# 翻译键缺失检查脚本
# 用于检查 tran 文件夹下各语言文件相对于 en_US.json 的缺失翻译键
# 现在使用新的 report 命令，提供更好的报告功能

set -e

echo "🔍 开始翻译键缺失分析..."
echo "基准文件: tran/en_US.json（自动检测）"
echo "输出目录: missintran/"
echo ""

# 激活虚拟环境
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✅ 虚拟环境已激活"
else
    echo "❌ 未找到虚拟环境，请先运行 ./activate_venv.sh"
    exit 1
fi

echo "🔄 执行翻译键差异分析..."
echo "使用新的 report 命令生成详细的 Markdown 报告"
echo ""

# 使用新的 report 命令
i18next-key-diff report \
  --directory tran \
  --base en_US.json \
  --output missintran \
  --verbose



echo "✅ 分析完成！"
echo "📄 生成的文件:"
ls -la missintran/
echo ""
echo "📊 查看 Markdown 报告:"
echo "cat missintran/translation_analysis_report.md"
echo ""
echo "💡 提示: 新的 report 命令提供了更详细的分析和更美观的报告格式！"