"""I18next翻译键补集计算工具。

本包提供了对I18next标准的多个JSON翻译文件进行补集计算的功能，
能够找出目标翻译文件相较于基础翻译文件遗失的翻译键。

主要功能：
- 解析I18next标准的JSON翻译文件
- 比较多个翻译文件的键结构
- 计算翻译键的补集（缺失的键）
- 生成缺失键的报告
- 支持嵌套键结构的深度比较
"""

from .core import I18nextKeyDiff, TranslationFile
from .exceptions import I18nextKeyDiffError, InvalidTranslationFileError
from .types import KeyPath, MissingKeys, TranslationData

__version__ = "0.1.0"
__author__ = "Developer"
__email__ = "dev@example.com"

__all__ = [
    "I18nextKeyDiff",
    "TranslationFile",
    "I18nextKeyDiffError",
    "InvalidTranslationFileError",
    "KeyPath",
    "MissingKeys",
    "TranslationData",
]