"""工具函数测试模块。"""

import pytest

from i18next_key_diff.utils import (
    flatten_translation_data,
    unflatten_translation_data,
    get_nested_value,
    set_nested_value,
    get_all_key_paths,
    key_path_to_string,
    string_to_key_path,
)


class TestFlattenTranslationData:
    """扁平化翻译数据测试。"""
    
    def test_simple_flatten(self):
        """测试简单扁平化。"""
        data = {
            "hello": "Hello",
            "goodbye": "Goodbye"
        }
        
        result = flatten_translation_data(data)
        
        expected = {
            "hello": "Hello",
            "goodbye": "Goodbye"
        }
        
        assert result == expected
    
    def test_nested_flatten(self):
        """测试嵌套扁平化。"""
        data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save",
                    "cancel": "Cancel"
                }
            },
            "pages": {
                "home": "Home"
            }
        }
        
        result = flatten_translation_data(data)
        
        expected = {
            "common.hello": "Hello",
            "common.buttons.save": "Save",
            "common.buttons.cancel": "Cancel",
            "pages.home": "Home"
        }
        
        assert result == expected
    
    def test_custom_separator(self):
        """测试自定义分隔符。"""
        data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        result = flatten_translation_data(data, separator="/")
        
        expected = {
            "common/hello": "Hello"
        }
        
        assert result == expected
    
    def test_with_prefix(self):
        """测试带前缀的扁平化。"""
        data = {
            "hello": "Hello"
        }
        
        result = flatten_translation_data(data, prefix="common")
        
        expected = {
            "common.hello": "Hello"
        }
        
        assert result == expected
    
    def test_empty_data(self):
        """测试空数据。"""
        result = flatten_translation_data({})
        assert result == {}


class TestUnflattenTranslationData:
    """反扁平化翻译数据测试。"""
    
    def test_simple_unflatten(self):
        """测试简单反扁平化。"""
        flat_data = {
            "hello": "Hello",
            "goodbye": "Goodbye"
        }
        
        result = unflatten_translation_data(flat_data)
        
        expected = {
            "hello": "Hello",
            "goodbye": "Goodbye"
        }
        
        assert result == expected
    
    def test_nested_unflatten(self):
        """测试嵌套反扁平化。"""
        flat_data = {
            "common.hello": "Hello",
            "common.buttons.save": "Save",
            "common.buttons.cancel": "Cancel",
            "pages.home": "Home"
        }
        
        result = unflatten_translation_data(flat_data)
        
        expected = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save",
                    "cancel": "Cancel"
                }
            },
            "pages": {
                "home": "Home"
            }
        }
        
        assert result == expected
    
    def test_custom_separator(self):
        """测试自定义分隔符。"""
        flat_data = {
            "common/hello": "Hello"
        }
        
        result = unflatten_translation_data(flat_data, separator="/")
        
        expected = {
            "common": {
                "hello": "Hello"
            }
        }
        
        assert result == expected
    
    def test_key_conflict(self):
        """测试键冲突。"""
        flat_data = {
            "common": "Hello",
            "common.hello": "Hello"
        }
        
        with pytest.raises(ValueError, match="Key conflict"):
            unflatten_translation_data(flat_data)
    
    def test_empty_data(self):
        """测试空数据。"""
        result = unflatten_translation_data({})
        assert result == {}


class TestGetNestedValue:
    """获取嵌套值测试。"""
    
    def test_simple_get(self):
        """测试简单获取。"""
        data = {
            "hello": "Hello"
        }
        
        result = get_nested_value(data, ["hello"])
        assert result == "Hello"
    
    def test_nested_get(self):
        """测试嵌套获取。"""
        data = {
            "common": {
                "buttons": {
                    "save": "Save"
                }
            }
        }
        
        result = get_nested_value(data, ["common", "buttons", "save"])
        assert result == "Save"
    
    def test_get_intermediate_object(self):
        """测试获取中间对象。"""
        data = {
            "common": {
                "buttons": {
                    "save": "Save"
                }
            }
        }
        
        result = get_nested_value(data, ["common", "buttons"])
        expected = {"save": "Save"}
        assert result == expected
    
    def test_key_not_found(self):
        """测试键不存在。"""
        data = {
            "hello": "Hello"
        }
        
        with pytest.raises(KeyError):
            get_nested_value(data, ["goodbye"])
    
    def test_path_not_found(self):
        """测试路径不存在。"""
        data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        with pytest.raises(KeyError):
            get_nested_value(data, ["common", "buttons", "save"])
    
    def test_empty_path(self):
        """测试空路径。"""
        data = {"hello": "Hello"}
        result = get_nested_value(data, [])
        assert result == data


class TestSetNestedValue:
    """设置嵌套值测试。"""
    
    def test_simple_set(self):
        """测试简单设置。"""
        data = {}
        set_nested_value(data, ["hello"], "Hello")
        
        expected = {"hello": "Hello"}
        assert data == expected
    
    def test_nested_set(self):
        """测试嵌套设置。"""
        data = {}
        set_nested_value(data, ["common", "buttons", "save"], "Save")
        
        expected = {
            "common": {
                "buttons": {
                    "save": "Save"
                }
            }
        }
        assert data == expected
    
    def test_set_existing_path(self):
        """测试在已存在路径上设置。"""
        data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        set_nested_value(data, ["common", "goodbye"], "Goodbye")
        
        expected = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye"
            }
        }
        assert data == expected
    
    def test_overwrite_value(self):
        """测试覆盖值。"""
        data = {
            "hello": "Hello"
        }
        
        set_nested_value(data, ["hello"], "Hi")
        
        expected = {"hello": "Hi"}
        assert data == expected
    
    def test_conflict_with_existing_value(self):
        """测试与已存在值冲突。"""
        data = {
            "common": "Hello"
        }
        
        with pytest.raises(ValueError, match="Cannot create nested structure"):
            set_nested_value(data, ["common", "hello"], "Hello")


class TestGetAllKeyPaths:
    """获取所有键路径测试。"""
    
    def test_simple_paths(self):
        """测试简单路径。"""
        data = {
            "hello": "Hello",
            "goodbye": "Goodbye"
        }
        
        paths = list(get_all_key_paths(data))
        
        expected = [
            ["hello"],
            ["goodbye"]
        ]
        
        assert sorted(paths) == sorted(expected)
    
    def test_nested_paths(self):
        """测试嵌套路径。"""
        data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save",
                    "cancel": "Cancel"
                }
            },
            "pages": {
                "home": "Home"
            }
        }
        
        paths = list(get_all_key_paths(data))
        
        expected = [
            ["common", "hello"],
            ["common", "buttons", "save"],
            ["common", "buttons", "cancel"],
            ["pages", "home"]
        ]
        
        assert sorted(paths) == sorted(expected)
    
    def test_with_prefix(self):
        """测试带前缀。"""
        data = {
            "hello": "Hello"
        }
        
        paths = list(get_all_key_paths(data, prefix=["common"]))
        
        expected = [
            ["common", "hello"]
        ]
        
        assert paths == expected
    
    def test_empty_data(self):
        """测试空数据。"""
        paths = list(get_all_key_paths({}))
        assert paths == []


class TestKeyPathConversion:
    """键路径转换测试。"""
    
    def test_key_path_to_string(self):
        """测试键路径转字符串。"""
        key_path = ["common", "buttons", "save"]
        result = key_path_to_string(key_path)
        assert result == "common.buttons.save"
    
    def test_key_path_to_string_custom_separator(self):
        """测试自定义分隔符。"""
        key_path = ["common", "buttons", "save"]
        result = key_path_to_string(key_path, separator="/")
        assert result == "common/buttons/save"
    
    def test_empty_key_path_to_string(self):
        """测试空键路径。"""
        result = key_path_to_string([])
        assert result == ""
    
    def test_single_key_path_to_string(self):
        """测试单个键路径。"""
        key_path = ["hello"]
        result = key_path_to_string(key_path)
        assert result == "hello"
    
    def test_string_to_key_path(self):
        """测试字符串转键路径。"""
        key_string = "common.buttons.save"
        result = string_to_key_path(key_string)
        assert result == ["common", "buttons", "save"]
    
    def test_string_to_key_path_custom_separator(self):
        """测试自定义分隔符。"""
        key_string = "common/buttons/save"
        result = string_to_key_path(key_string, separator="/")
        assert result == ["common", "buttons", "save"]
    
    def test_empty_string_to_key_path(self):
        """测试空字符串。"""
        result = string_to_key_path("")
        assert result == []
    
    def test_single_string_to_key_path(self):
        """测试单个字符串。"""
        key_string = "hello"
        result = string_to_key_path(key_string)
        assert result == ["hello"]
    
    def test_roundtrip_conversion(self):
        """测试往返转换。"""
        original_path = ["common", "buttons", "save"]
        
        # 路径 -> 字符串 -> 路径
        key_string = key_path_to_string(original_path)
        converted_path = string_to_key_path(key_string)
        
        assert converted_path == original_path
        
        # 字符串 -> 路径 -> 字符串
        original_string = "common.buttons.save"
        key_path = string_to_key_path(original_string)
        converted_string = key_path_to_string(key_path)
        
        assert converted_string == original_string