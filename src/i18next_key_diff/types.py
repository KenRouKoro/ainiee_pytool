"""类型定义模块。

定义了项目中使用的各种类型别名和数据结构。
"""

from typing import Any, Dict, List, Union
from typing_extensions import TypeAlias

# 翻译数据类型：支持嵌套的字典结构
TranslationData: TypeAlias = Dict[str, Union[str, "TranslationData"]]

# 键路径类型：表示嵌套键的路径，如 ["common", "buttons", "save"]
KeyPath: TypeAlias = List[str]

# 缺失键类型：键路径到值的映射
MissingKeys: TypeAlias = Dict[str, Any]

# 扁平化键类型：将嵌套键转换为点分隔的字符串
FlatKey: TypeAlias = str

# 扁平化翻译数据类型
FlatTranslationData: TypeAlias = Dict[FlatKey, str]