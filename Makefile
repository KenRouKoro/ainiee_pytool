.PHONY: help install install-dev test test-cov lint format type-check clean build docs

# 默认目标
help:
	@echo "可用的命令:"
	@echo "  install      - 安装项目依赖"
	@echo "  install-dev  - 安装开发依赖"
	@echo "  test         - 运行测试"
	@echo "  test-cov     - 运行测试并生成覆盖率报告"
	@echo "  lint         - 运行代码检查"
	@echo "  format       - 格式化代码"
	@echo "  type-check   - 运行类型检查"
	@echo "  clean        - 清理临时文件"
	@echo "  build        - 构建项目"
	@echo "  docs         - 生成文档"
	@echo "  setup        - 初始化开发环境"

# 激活虚拟环境
activate:
	@echo "激活虚拟环境..."
	@source venv/bin/activate

# 安装项目依赖
install:
	@echo "安装项目依赖..."
	./activate_venv.sh && pip install -r requirements.txt

# 安装开发依赖
install-dev:
	@echo "安装开发依赖..."
	./activate_venv.sh && pip install -r requirements.txt && pip install -e ".[dev]"

# 运行测试
test:
	@echo "运行测试..."
	./activate_venv.sh && python -m pytest

# 运行测试并生成覆盖率报告
test-cov:
	@echo "运行测试并生成覆盖率报告..."
	./activate_venv.sh && python -m pytest --cov=src --cov-report=html --cov-report=term

# 代码检查
lint:
	@echo "运行代码检查..."
	./activate_venv.sh && python -m flake8 src tests

# 格式化代码
format:
	@echo "格式化代码..."
	./activate_venv.sh && python -m black src tests
	./activate_venv.sh && python -m isort src tests

# 类型检查
type-check:
	@echo "运行类型检查..."
	./activate_venv.sh && python -m mypy src

# 清理临时文件
clean:
	@echo "清理临时文件..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .mypy_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# 构建项目
build: clean
	@echo "构建项目..."
	./activate_venv.sh && python -m build

# 生成文档
docs:
	@echo "生成文档..."
	./activate_venv.sh && cd docs && make html

# 初始化开发环境
setup: install-dev
	@echo "开发环境初始化完成!"
	@echo "使用 'make help' 查看可用命令"

# 运行所有检查
check: lint type-check test
	@echo "所有检查完成!"