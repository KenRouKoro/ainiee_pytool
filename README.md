# I18next翻译键补集计算工具

一个用于计算I18next标准JSON翻译文件之间缺失翻译键的Python工具。

## 项目简介

本工具专门用于对比I18next标准的多个JSON翻译文件，找出前提翻译文件相较于基本翻译文件遗失的翻译键。支持嵌套键结构的深度比较，帮助开发者快速识别和补充缺失的翻译内容。

## 核心功能

- ✅ 解析I18next标准的JSON翻译文件
- ✅ 比较多个翻译文件的键结构
- ✅ 计算翻译键的补集（缺失的键）
- ✅ 生成详细的缺失键报告
- ✅ 支持嵌套键结构的深度比较
- ✅ 命令行界面，易于集成到CI/CD流程
- ✅ 彩色输出，提升用户体验

## 安装

### 环境要求

- Python 3.12+
- 虚拟环境（推荐）

### 快速开始

1. 克隆项目
```bash
git clone <repository-url>
cd ainiee_pytool
```

2. 激活虚拟环境
```bash
./activate_venv.sh
# 或者
source venv/bin/activate
```

3. 安装依赖
```bash
make install
# 或者
pip install -r requirements.txt
```

4. 开发环境设置（可选）
```bash
make setup
```

## 使用方法

### 命令行使用

#### 1. 比较单个或多个翻译文件

```bash
# 比较单个文件
i18next-key-diff compare --base base.json --target target.json

# 比较多个文件
i18next-key-diff compare --base base.json -t target1.json -t target2.json

# 指定输出格式和目录
i18next-key-diff compare --base base.json --target target.json --output ./output --format json --stats --verbose
```

#### 2. 生成翻译键缺失分析报告（推荐）

```bash
# 从目录生成报告（自动检测基础文件）
i18next-key-diff report --directory ./translations

# 指定基础文件和输出目录
i18next-key-diff report -d ./translations -b en_US.json -o ./reports --verbose

# 使用当前项目的翻译文件
i18next-key-diff report -d tran -v
```

#### 3. 生成缺失键文件

```bash
# 生成包含缺失键的翻译文件
i18next-key-diff generate --base base.json --target target.json --output missing.json
```

#### 4. 验证翻译文件格式

```bash
# 验证单个或多个文件
i18next-key-diff validate translation1.json translation2.json
```

### Python API使用

```python
from i18next_key_diff import I18nextKeyDiff

# 创建比较器实例
diff = I18nextKeyDiff()

# 加载翻译文件
base_keys = diff.load_translation_file('base.json')
target_keys = diff.load_translation_file('target.json')

# 计算缺失的键
missing_keys = diff.find_missing_keys(base_keys, target_keys)

# 生成报告
report = diff.generate_report(missing_keys)
print(report)
```

## 开发

### 开发环境设置

```bash
# 安装开发依赖
make install-dev

# 运行测试
make test

# 代码格式化
make format

# 代码检查
make lint

# 类型检查
make type-check

# 运行所有检查
make check
```

### 项目结构

```
ainiee_pytool/
├── src/i18next_key_diff/     # 源代码
│   ├── __init__.py
│   ├── core.py               # 核心逻辑
│   ├── cli.py                # 命令行界面
│   ├── utils.py              # 工具函数
│   └── exceptions.py         # 自定义异常
├── tests/                    # 测试文件
├── examples/                 # 示例文件
│   └── translations/         # 示例翻译文件
├── docs/                     # 文档
├── requirements.txt          # 依赖列表
├── pyproject.toml           # 项目配置
├── Makefile                 # 开发任务
└── README.md                # 项目说明
```

### 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

### 代码规范

- 遵循 PEP 8 代码风格
- 使用类型提示（Type Hints）
- 编写完整的文档字符串
- 保持测试覆盖率 > 90%
- 所有公共API必须有单元测试

## 示例

### 翻译文件示例

**base.json** (基础翻译文件)
```json
{
  "common": {
    "hello": "Hello",
    "goodbye": "Goodbye",
    "buttons": {
      "save": "Save",
      "cancel": "Cancel",
      "delete": "Delete"
    }
  },
  "pages": {
    "home": {
      "title": "Home Page",
      "welcome": "Welcome to our site"
    }
  }
}
```

**target.json** (目标翻译文件)
```json
{
  "common": {
    "hello": "你好",
    "buttons": {
      "save": "保存",
      "cancel": "取消"
    }
  }
}
```

### 输出结果

```
缺失的翻译键:
├── common.goodbye
├── common.buttons.delete
├── pages.home.title
└── pages.home.welcome

总计: 4个缺失的键
```

## 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 更新日志

### v0.1.0
- 初始版本
- 基本的键比较功能
- 命令行界面
- JSON格式支持