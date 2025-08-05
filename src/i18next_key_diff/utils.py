"""工具函数模块。

提供键路径处理、数据扁平化等辅助功能。
"""

from typing import Any, Dict, Iterator, List, Union

from .types import FlatKey, FlatTranslationData, KeyPath, TranslationData


def flatten_translation_data(
    data: TranslationData, separator: str = ".", prefix: str = ""
) -> FlatTranslationData:
    """将嵌套的翻译数据扁平化为点分隔的键值对。
    
    Args:
        data: 嵌套的翻译数据
        separator: 键分隔符，默认为"."
        prefix: 键前缀
        
    Returns:
        扁平化后的翻译数据
        
    Example:
        >>> data = {"common": {"hello": "Hello", "buttons": {"save": "Save"}}}
        >>> flatten_translation_data(data)
        {"common.hello": "Hello", "common.buttons.save": "Save"}
    """
    result: FlatTranslationData = {}
    
    for key, value in data.items():
        new_key = f"{prefix}{separator}{key}" if prefix else key
        
        if isinstance(value, dict):
            # 递归处理嵌套字典
            result.update(flatten_translation_data(value, separator, new_key))
        else:
            # 叶子节点，直接添加
            result[new_key] = str(value)
    
    return result


def unflatten_translation_data(
    flat_data: FlatTranslationData, separator: str = "."
) -> TranslationData:
    """将扁平化的翻译数据还原为嵌套结构。
    
    Args:
        flat_data: 扁平化的翻译数据
        separator: 键分隔符，默认为"."
        
    Returns:
        嵌套的翻译数据
        
    Example:
        >>> flat_data = {"common.hello": "Hello", "common.buttons.save": "Save"}
        >>> unflatten_translation_data(flat_data)
        {"common": {"hello": "Hello", "buttons": {"save": "Save"}}}
    """
    result: TranslationData = {}
    
    for flat_key, value in flat_data.items():
        keys = flat_key.split(separator)
        current = result
        
        # 遍历键路径，创建嵌套结构
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            elif not isinstance(current[key], dict):
                # 如果当前键对应的值不是字典，说明数据结构有冲突
                raise ValueError(f"Key conflict at '{key}' in path '{flat_key}'")
            current = current[key]  # type: ignore
        
        # 设置叶子节点的值
        current[keys[-1]] = value
    
    return result


def get_nested_value(data: TranslationData, key_path: KeyPath) -> Any:
    """根据键路径获取嵌套数据中的值。
    
    Args:
        data: 嵌套的翻译数据
        key_path: 键路径列表
        
    Returns:
        对应路径的值
        
    Raises:
        KeyError: 当键路径不存在时
        
    Example:
        >>> data = {"common": {"buttons": {"save": "Save"}}}
        >>> get_nested_value(data, ["common", "buttons", "save"])
        "Save"
    """
    current = data
    
    for key in key_path:
        if not isinstance(current, dict) or key not in current:
            raise KeyError(f"Key path {key_path} not found")
        current = current[key]
    
    return current


def set_nested_value(data: TranslationData, key_path: KeyPath, value: Any) -> None:
    """根据键路径在嵌套数据中设置值。
    
    Args:
        data: 嵌套的翻译数据
        key_path: 键路径列表
        value: 要设置的值
        
    Example:
        >>> data = {}
        >>> set_nested_value(data, ["common", "buttons", "save"], "Save")
        >>> data
        {"common": {"buttons": {"save": "Save"}}}
    """
    current = data
    
    # 遍历键路径，创建嵌套结构
    for key in key_path[:-1]:
        if key not in current:
            current[key] = {}
        elif not isinstance(current[key], dict):
            raise ValueError(f"Cannot create nested structure: '{key}' is not a dict")
        current = current[key]  # type: ignore
    
    # 设置最终值
    current[key_path[-1]] = value


def get_all_key_paths(data: TranslationData, prefix: KeyPath = None) -> Iterator[KeyPath]:
    """获取翻译数据中所有键的路径。
    
    Args:
        data: 嵌套的翻译数据
        prefix: 键路径前缀
        
    Yields:
        所有键的路径
        
    Example:
        >>> data = {"common": {"hello": "Hello", "buttons": {"save": "Save"}}}
        >>> list(get_all_key_paths(data))
        [["common", "hello"], ["common", "buttons", "save"]]
    """
    if prefix is None:
        prefix = []
    
    for key, value in data.items():
        current_path = prefix + [key]
        
        if isinstance(value, dict):
            # 递归处理嵌套字典
            yield from get_all_key_paths(value, current_path)
        else:
            # 叶子节点
            yield current_path


def key_path_to_string(key_path: KeyPath, separator: str = ".") -> FlatKey:
    """将键路径转换为字符串。
    
    Args:
        key_path: 键路径列表
        separator: 分隔符，默认为"."
        
    Returns:
        键路径字符串
        
    Example:
        >>> key_path_to_string(["common", "buttons", "save"])
        "common.buttons.save"
    """
    return separator.join(key_path)


def string_to_key_path(key_string: FlatKey, separator: str = ".") -> KeyPath:
    """将字符串转换为键路径。
    
    Args:
        key_string: 键路径字符串
        separator: 分隔符，默认为"."
        
    Returns:
        键路径列表
        
    Example:
        >>> string_to_key_path("common.buttons.save")
        ["common", "buttons", "save"]
    """
    return key_string.split(separator) if key_string else []