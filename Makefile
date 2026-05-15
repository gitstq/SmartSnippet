.PHONY: help install test clean build lint format

help:
	@echo "SmartSnippet 构建命令"
	@echo ""
	@echo "可用命令:"
	@echo "  make install    - 安装到系统"
	@echo "  make test       - 运行单元测试"
	@echo "  make clean      - 清理构建文件"
	@echo "  make build      - 构建分发包"
	@echo "  make lint       - 代码检查"
	@echo "  make format     - 代码格式化"

install:
	pip install -e .

test:
	python -m pytest tests/ -v

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

build: clean
	python setup.py sdist bdist_wheel

lint:
	python -m flake8 main.py tests/ --max-line-length=100

format:
	python -m black main.py tests/ --line-length=100
