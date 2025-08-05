#!/bin/bash
# 激活Python 3.12虚拟环境的便捷脚本

echo "正在激活Python 3.12虚拟环境..."
source venv/bin/activate
echo "虚拟环境已激活！"
echo "Python版本: $(python --version)"
echo "pip版本: $(pip --version)"
echo ""
echo "使用 'deactivate' 命令退出虚拟环境"