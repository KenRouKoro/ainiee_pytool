"""核心功能测试模块。"""

import json
import tempfile
from pathlib import Path
from typing import Dict, Any

import pytest

from i18next_key_diff.core import I18nextKeyDiff, TranslationFile
from i18next_key_diff.exceptions import (
    FileNotFoundError,
    InvalidTranslationFileError,
    KeyComparisonError,
)


class TestTranslationFile:
    """翻译文件类测试。"""
    
    def create_temp_json_file(self, data: Dict[str, Any]) -> Path:
        """创建临时JSON文件。"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(data, temp_file, ensure_ascii=False, indent=2)
        temp_file.close()
        return Path(temp_file.name)
    
    def test_load_valid_file(self):
        """测试加载有效文件。"""
        data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save",
                    "cancel": "Cancel"
                }
            }
        }
        
        temp_file = self.create_temp_json_file(data)
        
        try:
            translation_file = TranslationFile(temp_file)
            
            assert translation_file.data == data
            assert len(translation_file.flat_data) == 3
            assert translation_file.flat_data["common.hello"] == "Hello"
            assert translation_file.flat_data["common.buttons.save"] == "Save"
            assert translation_file.flat_data["common.buttons.cancel"] == "Cancel"
        finally:
            temp_file.unlink()
    
    def test_load_nonexistent_file(self):
        """测试加载不存在的文件。"""
        with pytest.raises(FileNotFoundError):
            TranslationFile("/nonexistent/file.json")
    
    def test_load_invalid_json(self):
        """测试加载无效JSON文件。"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        temp_file.write("invalid json content")
        temp_file.close()
        
        try:
            with pytest.raises(InvalidTranslationFileError):
                TranslationFile(temp_file.name)
        finally:
            Path(temp_file.name).unlink()
    
    def test_load_non_object_root(self):
        """测试加载根元素非对象的文件。"""
        temp_file = self.create_temp_json_file(["not", "an", "object"])
        
        try:
            with pytest.raises(InvalidTranslationFileError):
                TranslationFile(temp_file)
        finally:
            temp_file.unlink()
    
    def test_get_all_keys(self):
        """测试获取所有键。"""
        data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save"
                }
            },
            "pages": {
                "home": "Home"
            }
        }
        
        temp_file = self.create_temp_json_file(data)
        
        try:
            translation_file = TranslationFile(temp_file)
            keys = translation_file.get_all_keys()
            
            expected_keys = {
                "common.hello",
                "common.buttons.save",
                "pages.home"
            }
            
            assert keys == expected_keys
        finally:
            temp_file.unlink()
    
    def test_has_key(self):
        """测试检查键是否存在。"""
        data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        temp_file = self.create_temp_json_file(data)
        
        try:
            translation_file = TranslationFile(temp_file)
            
            assert translation_file.has_key("common.hello")
            assert not translation_file.has_key("common.goodbye")
        finally:
            temp_file.unlink()
    
    def test_has_key_path(self):
        """测试检查键路径是否存在。"""
        data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save"
                }
            }
        }
        
        temp_file = self.create_temp_json_file(data)
        
        try:
            translation_file = TranslationFile(temp_file)
            
            assert translation_file.has_key_path(["common", "hello"])
            assert translation_file.has_key_path(["common", "buttons", "save"])
            assert not translation_file.has_key_path(["common", "goodbye"])
            assert not translation_file.has_key_path(["common", "buttons", "delete"])
        finally:
            temp_file.unlink()
    
    def test_get_value(self):
        """测试获取键值。"""
        data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        temp_file = self.create_temp_json_file(data)
        
        try:
            translation_file = TranslationFile(temp_file)
            
            assert translation_file.get_value("common.hello") == "Hello"
            assert translation_file.get_value("common.goodbye") is None
        finally:
            temp_file.unlink()
    
    def test_get_value_by_path(self):
        """测试根据路径获取键值。"""
        data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save"
                }
            }
        }
        
        temp_file = self.create_temp_json_file(data)
        
        try:
            translation_file = TranslationFile(temp_file)
            
            assert translation_file.get_value_by_path(["common", "hello"]) == "Hello"
            assert translation_file.get_value_by_path(["common", "buttons", "save"]) == "Save"
            assert translation_file.get_value_by_path(["common", "goodbye"]) is None
            # 测试中间节点（应该返回None，因为不是叶子节点）
            assert translation_file.get_value_by_path(["common", "buttons"]) is None
        finally:
            temp_file.unlink()


class TestI18nextKeyDiff:
    """I18next键差异计算器测试。"""
    
    def create_temp_json_file(self, data: Dict[str, Any]) -> Path:
        """创建临时JSON文件。"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(data, temp_file, ensure_ascii=False, indent=2)
        temp_file.close()
        return Path(temp_file.name)
    
    def test_set_base_file(self):
        """测试设置基础文件。"""
        data = {"common": {"hello": "Hello"}}
        temp_file = self.create_temp_json_file(data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.set_base_file(temp_file)
            
            assert diff_calculator.base_file is not None
            assert diff_calculator.base_file.data == data
        finally:
            temp_file.unlink()
    
    def test_add_target_file(self):
        """测试添加目标文件。"""
        data = {"common": {"hello": "Hello"}}
        temp_file = self.create_temp_json_file(data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.add_target_file(temp_file)
            
            assert len(diff_calculator.target_files) == 1
            assert diff_calculator.target_files[0].data == data
        finally:
            temp_file.unlink()
    
    def test_find_missing_keys(self):
        """测试查找缺失键。"""
        base_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye",
                "buttons": {
                    "save": "Save",
                    "cancel": "Cancel"
                }
            }
        }
        
        target_data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save"
                }
            }
        }
        
        base_file = self.create_temp_json_file(base_data)
        target_file = self.create_temp_json_file(target_data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.set_base_file(base_file)
            
            target_translation = TranslationFile(target_file)
            missing_keys = diff_calculator.find_missing_keys(target_translation)
            
            expected_missing = {
                "common.goodbye",
                "common.buttons.cancel"
            }
            
            assert missing_keys == expected_missing
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_find_missing_keys_nested(self):
        """测试查找缺失键（嵌套结构）。"""
        base_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye",
                "buttons": {
                    "save": "Save",
                    "cancel": "Cancel"
                }
            }
        }
        
        target_data = {
            "common": {
                "hello": "Hello",
                "buttons": {
                    "save": "Save"
                }
            }
        }
        
        base_file = self.create_temp_json_file(base_data)
        target_file = self.create_temp_json_file(target_data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.set_base_file(base_file)
            
            target_translation = TranslationFile(target_file)
            missing_keys = diff_calculator.find_missing_keys_nested(target_translation)
            
            expected_missing = {
                "common": {
                    "goodbye": "Goodbye",
                    "buttons": {
                        "cancel": "Cancel"
                    }
                }
            }
            
            assert missing_keys == expected_missing
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_find_missing_keys_without_base_file(self):
        """测试在没有设置基础文件时查找缺失键。"""
        target_data = {"common": {"hello": "Hello"}}
        target_file = self.create_temp_json_file(target_data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            target_translation = TranslationFile(target_file)
            
            with pytest.raises(KeyComparisonError):
                diff_calculator.find_missing_keys(target_translation)
        finally:
            target_file.unlink()
    
    def test_compare_all_targets(self):
        """测试比较所有目标文件。"""
        base_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye"
            }
        }
        
        target1_data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        target2_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye"
            }
        }
        
        base_file = self.create_temp_json_file(base_data)
        target1_file = self.create_temp_json_file(target1_data)
        target2_file = self.create_temp_json_file(target2_data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.set_base_file(base_file)
            diff_calculator.add_target_file(target1_file)
            diff_calculator.add_target_file(target2_file)
            
            results = diff_calculator.compare_all_targets()
            
            assert len(results) == 2
            assert "common.goodbye" in results[str(target1_file)]
            assert len(results[str(target2_file)]) == 0
        finally:
            base_file.unlink()
            target1_file.unlink()
            target2_file.unlink()
    
    def test_get_statistics(self):
        """测试获取统计信息。"""
        base_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye",
                "welcome": "Welcome"
            }
        }
        
        target_data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        base_file = self.create_temp_json_file(base_data)
        target_file = self.create_temp_json_file(target_data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.set_base_file(base_file)
            diff_calculator.add_target_file(target_file)
            
            stats = diff_calculator.get_statistics()
            
            assert len(stats) == 2
            
            base_stats = stats[str(base_file)]
            assert base_stats['total_keys'] == 3
            assert base_stats['missing_keys'] == 0
            assert base_stats['coverage_percentage'] == 100
            
            target_stats = stats[str(target_file)]
            assert target_stats['total_keys'] == 1
            assert target_stats['missing_keys'] == 2
            assert target_stats['coverage_percentage'] == 33  # 1/3 * 100 = 33
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_generate_missing_keys_file(self):
        """测试生成缺失键文件。"""
        base_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye"
            }
        }
        
        target_data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        base_file = self.create_temp_json_file(base_data)
        target_file = self.create_temp_json_file(target_data)
        
        try:
            diff_calculator = I18nextKeyDiff()
            diff_calculator.set_base_file(base_file)
            
            target_translation = TranslationFile(target_file)
            
            # 生成缺失键文件
            output_file = tempfile.NamedTemporaryFile(suffix='.json', delete=False)
            output_file.close()
            
            diff_calculator.generate_missing_keys_file(target_translation, output_file.name)
            
            # 验证输出文件
            with open(output_file.name, 'r', encoding='utf-8') as f:
                output_data = json.load(f)
            
            expected_output = {
                "common": {
                    "goodbye": "Goodbye"
                }
            }
            
            assert output_data == expected_output
            
            Path(output_file.name).unlink()
        finally:
            base_file.unlink()
            target_file.unlink()