"""命令行界面测试模块。"""

import json
import tempfile
from pathlib import Path
from typing import Dict, Any

import pytest
from click.testing import CliRunner

from i18next_key_diff.cli import cli


class TestCLI:
    """CLI测试类。"""
    
    def create_temp_json_file(self, data: Dict[str, Any]) -> Path:
        """创建临时JSON文件。"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(data, temp_file, ensure_ascii=False, indent=2)
        temp_file.close()
        return Path(temp_file.name)
    
    def test_compare_command_basic(self):
        """测试基本比较命令。"""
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
            runner = CliRunner()
            result = runner.invoke(cli, [
                'compare',
                '--base', str(base_file),
                '--target', str(target_file)
            ])
            
            # 应该有缺失键，所以退出码为1
            assert result.exit_code == 1
            assert "发现" in result.output
            assert "缺失的键" in result.output
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_compare_command_no_missing_keys(self):
        """测试没有缺失键的情况。"""
        base_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye"
            }
        }
        
        target_data = {
            "common": {
                "hello": "Hello",
                "goodbye": "Goodbye"
            }
        }
        
        base_file = self.create_temp_json_file(base_data)
        target_file = self.create_temp_json_file(target_data)
        
        try:
            runner = CliRunner()
            result = runner.invoke(cli, [
                'compare',
                '--base', str(base_file),
                '--target', str(target_file)
            ])
            
            # 没有缺失键，所以退出码为0
            assert result.exit_code == 0
            assert "没有缺失的键" in result.output
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_compare_command_with_stats(self):
        """测试带统计信息的比较命令。"""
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
            runner = CliRunner()
            result = runner.invoke(cli, [
                'compare',
                '--base', str(base_file),
                '--target', str(target_file),
                '--stats'
            ])
            
            assert result.exit_code == 1
            assert "统计信息" in result.output
            assert "总键数" in result.output
            assert "覆盖率" in result.output
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_compare_command_with_output(self):
        """测试带输出目录的比较命令。"""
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
        
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                runner = CliRunner()
                result = runner.invoke(cli, [
                    'compare',
                    '--base', str(base_file),
                    '--target', str(target_file),
                    '--output', temp_dir
                ])
                
                assert result.exit_code == 1
                assert "缺失键已保存到" in result.output
                
                # 检查输出文件是否存在
                output_files = list(Path(temp_dir).glob("*_missing_keys.json"))
                assert len(output_files) == 1
                
                # 检查输出文件内容
                with open(output_files[0], 'r', encoding='utf-8') as f:
                    output_data = json.load(f)
                
                expected_output = {
                    "common": {
                        "goodbye": "Goodbye"
                    }
                }
                
                assert output_data == expected_output
            finally:
                base_file.unlink()
                target_file.unlink()
    
    def test_compare_command_multiple_targets(self):
        """测试多个目标文件的比较命令。"""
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
            runner = CliRunner()
            result = runner.invoke(cli, [
                'compare',
                '--base', str(base_file),
                '--target', str(target1_file),
                '--target', str(target2_file)
            ])
            
            assert result.exit_code == 1  # 因为target1有缺失键
            assert "发现" in result.output
            assert "没有缺失的键" in result.output
        finally:
            base_file.unlink()
            target1_file.unlink()
            target2_file.unlink()
    
    def test_compare_command_flat_format(self):
        """测试扁平化格式输出。"""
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
            runner = CliRunner()
            result = runner.invoke(cli, [
                'compare',
                '--base', str(base_file),
                '--target', str(target_file),
                '--format', 'flat',
                '--verbose'
            ])
            
            assert result.exit_code == 1
            assert "common.goodbye" in result.output
        finally:
            base_file.unlink()
            target_file.unlink()
    
    def test_compare_command_nonexistent_base_file(self):
        """测试基础文件不存在的情况。"""
        runner = CliRunner()
        result = runner.invoke(cli, [
            'compare',
            '--base', '/nonexistent/file.json',
            '--target', '/another/nonexistent/file.json'
        ])
        
        assert result.exit_code == 2  # Click的参数验证错误
        assert "does not exist" in result.output
    
    def test_compare_command_no_target_files(self):
        """测试没有目标文件的情况。"""
        base_data = {"hello": "Hello"}
        base_file = self.create_temp_json_file(base_data)
        
        try:
            runner = CliRunner()
            result = runner.invoke(cli, [
                'compare',
                '--base', str(base_file)
            ])
            
            assert result.exit_code == 1
            assert "至少需要指定一个目标文件" in result.output
        finally:
            base_file.unlink()
    
    def test_generate_command(self):
        """测试生成命令。"""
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
        
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as output_file:
            try:
                runner = CliRunner()
                result = runner.invoke(cli, [
                    'generate',
                    '--base', str(base_file),
                    '--target', str(target_file),
                    '--output', output_file.name
                ])
                
                assert result.exit_code == 0
                assert "缺失键文件已生成" in result.output
                assert "发现 1 个缺失的键" in result.output
                
                # 检查输出文件内容
                with open(output_file.name, 'r', encoding='utf-8') as f:
                    output_data = json.load(f)
                
                expected_output = {
                    "common": {
                        "goodbye": "Goodbye"
                    }
                }
                
                assert output_data == expected_output
            finally:
                base_file.unlink()
                target_file.unlink()
                Path(output_file.name).unlink()
    
    def test_validate_command(self):
        """测试验证命令。"""
        valid_data = {
            "common": {
                "hello": "Hello"
            }
        }
        
        valid_file = self.create_temp_json_file(valid_data)
        
        # 创建无效JSON文件
        invalid_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        invalid_file.write("invalid json")
        invalid_file.close()
        
        try:
            runner = CliRunner()
            result = runner.invoke(cli, [
                'validate',
                str(valid_file),
                invalid_file.name
            ])
            
            assert result.exit_code == 1
            assert "格式正确" in result.output
            assert "Invalid JSON format" in result.output
        finally:
            valid_file.unlink()
            Path(invalid_file.name).unlink()
    
    def test_validate_command_all_valid(self):
        """测试所有文件都有效的验证命令。"""
        valid_data1 = {"hello": "Hello"}
        valid_data2 = {"goodbye": "Goodbye"}
        
        valid_file1 = self.create_temp_json_file(valid_data1)
        valid_file2 = self.create_temp_json_file(valid_data2)
        
        try:
            runner = CliRunner()
            result = runner.invoke(cli, [
                'validate',
                str(valid_file1),
                str(valid_file2)
            ])
            
            assert result.exit_code == 0
            assert "所有文件格式都正确" in result.output
        finally:
            valid_file1.unlink()
            valid_file2.unlink()
    
    def test_version_option(self):
        """测试版本选项。"""
        runner = CliRunner()
        result = runner.invoke(cli, ['--version'])
        
        assert result.exit_code == 0
        assert "version" in result.output.lower()
    
    def test_help_option(self):
        """测试帮助选项。"""
        runner = CliRunner()
        result = runner.invoke(cli, ['--help'])
        
        assert result.exit_code == 0
        assert "I18next翻译键补集计算工具" in result.output
        assert "compare" in result.output
        assert "generate" in result.output
        assert "validate" in result.output