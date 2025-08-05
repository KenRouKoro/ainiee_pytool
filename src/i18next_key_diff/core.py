"""核心功能模块。

提供翻译文件处理和键差异计算的核心功能。
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Set, Union

from .exceptions import FileNotFoundError, InvalidTranslationFileError, KeyComparisonError
from .types import FlatTranslationData, KeyPath, MissingKeys, TranslationData
from .utils import (
    flatten_translation_data,
    get_all_key_paths,
    get_nested_value,
    key_path_to_string,
    set_nested_value,
    unflatten_translation_data,
)


class TranslationFile:
    """翻译文件类。
    
    用于加载、解析和操作I18next标准的JSON翻译文件。
    
    Attributes:
        file_path: 翻译文件路径
        data: 翻译数据
        flat_data: 扁平化的翻译数据
    """
    
    def __init__(self, file_path: Union[str, Path]) -> None:
        """初始化翻译文件。
        
        Args:
            file_path: 翻译文件路径
            
        Raises:
            FileNotFoundError: 文件不存在
            InvalidTranslationFileError: 文件格式无效
        """
        self.file_path = Path(file_path)
        self.data: TranslationData = {}
        self.flat_data: FlatTranslationData = {}
        
        self._load_file()
    
    def _load_file(self) -> None:
        """加载翻译文件。
        
        Raises:
            FileNotFoundError: 文件不存在
            InvalidTranslationFileError: 文件格式无效
        """
        if not self.file_path.exists():
            raise FileNotFoundError(str(self.file_path))
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except json.JSONDecodeError as e:
            raise InvalidTranslationFileError(
                str(self.file_path), f"Invalid JSON format: {e}"
            )
        except Exception as e:
            raise InvalidTranslationFileError(
                str(self.file_path), f"Failed to read file: {e}"
            )
        
        # 验证数据格式
        self._validate_data()
        
        # 生成扁平化数据
        self.flat_data = flatten_translation_data(self.data)
    
    def _validate_data(self) -> None:
        """验证翻译数据格式。
        
        Raises:
            InvalidTranslationFileError: 数据格式无效
        """
        if not isinstance(self.data, dict):
            raise InvalidTranslationFileError(
                str(self.file_path), "Root element must be a JSON object"
            )
        
        # 递归验证数据结构
        self._validate_nested_data(self.data, [])
    
    def _validate_nested_data(self, data: TranslationData, path: KeyPath) -> None:
        """递归验证嵌套数据结构。
        
        Args:
            data: 要验证的数据
            path: 当前路径
            
        Raises:
            InvalidTranslationFileError: 数据格式无效
        """
        for key, value in data.items():
            if not isinstance(key, str):
                raise InvalidTranslationFileError(
                    str(self.file_path), 
                    f"Key at path {key_path_to_string(path)} must be string"
                )
            
            current_path = path + [key]
            
            if isinstance(value, dict):
                # 递归验证嵌套对象
                self._validate_nested_data(value, current_path)
            elif not isinstance(value, str):
                raise InvalidTranslationFileError(
                    str(self.file_path),
                    f"Value at path {key_path_to_string(current_path)} must be string or object"
                )
    
    def get_all_keys(self) -> Set[str]:
        """获取所有翻译键（扁平化格式）。
        
        Returns:
            所有翻译键的集合
        """
        return set(self.flat_data.keys())
    
    def get_all_key_paths(self) -> List[KeyPath]:
        """获取所有翻译键路径。
        
        Returns:
            所有翻译键路径的列表
        """
        return list(get_all_key_paths(self.data))
    
    def has_key(self, key: str) -> bool:
        """检查是否包含指定的翻译键。
        
        Args:
            key: 翻译键（扁平化格式）
            
        Returns:
            是否包含该键
        """
        return key in self.flat_data
    
    def has_key_path(self, key_path: KeyPath) -> bool:
        """检查是否包含指定的键路径。
        
        Args:
            key_path: 键路径
            
        Returns:
            是否包含该键路径
        """
        try:
            get_nested_value(self.data, key_path)
            return True
        except KeyError:
            return False
    
    def get_value(self, key: str) -> Optional[str]:
        """获取指定键的翻译值。
        
        Args:
            key: 翻译键（扁平化格式）
            
        Returns:
            翻译值，如果键不存在则返回None
        """
        return self.flat_data.get(key)
    
    def get_value_by_path(self, key_path: KeyPath) -> Optional[str]:
        """根据键路径获取翻译值。
        
        Args:
            key_path: 键路径
            
        Returns:
            翻译值，如果路径不存在则返回None
        """
        try:
            value = get_nested_value(self.data, key_path)
            return str(value) if not isinstance(value, dict) else None
        except KeyError:
            return None
    
    def save(self, file_path: Optional[Union[str, Path]] = None) -> None:
        """保存翻译文件。
        
        Args:
            file_path: 保存路径，如果为None则保存到原文件
        """
        target_path = Path(file_path) if file_path else self.file_path
        
        # 确保目录存在
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(target_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def __str__(self) -> str:
        """字符串表示。"""
        return f"TranslationFile({self.file_path}, {len(self.flat_data)} keys)"
    
    def __repr__(self) -> str:
        """详细字符串表示。"""
        return f"TranslationFile(file_path='{self.file_path}', keys={len(self.flat_data)})"


class I18nextKeyDiff:
    """I18next键差异计算器。
    
    用于比较多个翻译文件并计算键的补集（缺失的键）。
    """
    
    def __init__(self) -> None:
        """初始化键差异计算器。"""
        self.base_file: Optional[TranslationFile] = None
        self.target_files: List[TranslationFile] = []
    
    def set_base_file(self, file_path: Union[str, Path]) -> None:
        """设置基础翻译文件。
        
        Args:
            file_path: 基础翻译文件路径
        """
        self.base_file = TranslationFile(file_path)
    
    def add_target_file(self, file_path: Union[str, Path]) -> None:
        """添加目标翻译文件。
        
        Args:
            file_path: 目标翻译文件路径
        """
        target_file = TranslationFile(file_path)
        self.target_files.append(target_file)
    
    def clear_target_files(self) -> None:
        """清空所有目标翻译文件。"""
        self.target_files.clear()
    
    def find_missing_keys(self, target_file: TranslationFile) -> Set[str]:
        """找出目标文件中缺失的翻译键。
        
        Args:
            target_file: 目标翻译文件
            
        Returns:
            缺失的翻译键集合（扁平化格式）
            
        Raises:
            KeyComparisonError: 基础文件未设置
        """
        if self.base_file is None:
            raise KeyComparisonError("Base file not set")
        
        base_keys = self.base_file.get_all_keys()
        target_keys = target_file.get_all_keys()
        
        return base_keys - target_keys
    
    def find_missing_keys_nested(self, target_file: TranslationFile) -> MissingKeys:
        """找出目标文件中缺失的翻译键（保持嵌套结构）。
        
        Args:
            target_file: 目标翻译文件
            
        Returns:
            缺失的翻译键（嵌套结构）
            
        Raises:
            KeyComparisonError: 基础文件未设置
        """
        missing_flat_keys = self.find_missing_keys(target_file)
        
        if not missing_flat_keys:
            return {}
        
        # 构建缺失键的嵌套结构
        missing_nested: MissingKeys = {}
        
        for flat_key in missing_flat_keys:
            # 获取基础文件中的值
            value = self.base_file.get_value(flat_key)  # type: ignore
            if value is not None:
                # 将扁平键转换为嵌套结构
                key_parts = flat_key.split('.')
                current = missing_nested
                
                for part in key_parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]  # type: ignore
                
                current[key_parts[-1]] = value
        
        return missing_nested
    
    def compare_all_targets(self) -> Dict[str, Set[str]]:
        """比较所有目标文件与基础文件。
        
        Returns:
            文件路径到缺失键集合的映射
            
        Raises:
            KeyComparisonError: 基础文件未设置或没有目标文件
        """
        if self.base_file is None:
            raise KeyComparisonError("Base file not set")
        
        if not self.target_files:
            raise KeyComparisonError("No target files added")
        
        results: Dict[str, Set[str]] = {}
        
        for target_file in self.target_files:
            missing_keys = self.find_missing_keys(target_file)
            results[str(target_file.file_path)] = missing_keys
        
        return results
    
    def compare_all_targets_nested(self) -> Dict[str, MissingKeys]:
        """比较所有目标文件与基础文件（保持嵌套结构）。
        
        Returns:
            文件路径到缺失键嵌套结构的映射
            
        Raises:
            KeyComparisonError: 基础文件未设置或没有目标文件
        """
        if self.base_file is None:
            raise KeyComparisonError("Base file not set")
        
        if not self.target_files:
            raise KeyComparisonError("No target files added")
        
        results: Dict[str, MissingKeys] = {}
        
        for target_file in self.target_files:
            missing_keys = self.find_missing_keys_nested(target_file)
            results[str(target_file.file_path)] = missing_keys
        
        return results
    
    def generate_missing_keys_file(
        self, 
        target_file: TranslationFile, 
        output_path: Union[str, Path]
    ) -> None:
        """生成缺失键的翻译文件。
        
        Args:
            target_file: 目标翻译文件
            output_path: 输出文件路径
        """
        missing_keys = self.find_missing_keys_nested(target_file)
        
        output_file_path = Path(output_path)
        output_file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file_path, 'w', encoding='utf-8') as f:
            json.dump(missing_keys, f, ensure_ascii=False, indent=2)
    
    def get_statistics(self) -> Dict[str, Dict[str, int]]:
        """获取比较统计信息。
        
        Returns:
            包含各文件统计信息的字典
            
        Raises:
            KeyComparisonError: 基础文件未设置
        """
        if self.base_file is None:
            raise KeyComparisonError("Base file not set")
        
        stats: Dict[str, Dict[str, int]] = {}
        base_key_count = len(self.base_file.get_all_keys())
        
        # 基础文件统计
        stats[str(self.base_file.file_path)] = {
            'total_keys': base_key_count,
            'missing_keys': 0,
            'coverage_percentage': 100
        }
        
        # 目标文件统计
        for target_file in self.target_files:
            target_key_count = len(target_file.get_all_keys())
            missing_key_count = len(self.find_missing_keys(target_file))
            coverage_percentage = int(
                ((target_key_count) / base_key_count) * 100
            ) if base_key_count > 0 else 0
            
            stats[str(target_file.file_path)] = {
                'total_keys': target_key_count,
                'missing_keys': missing_key_count,
                'coverage_percentage': coverage_percentage
            }
        
        return stats