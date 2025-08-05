"""命令行界面模块。

提供用户友好的命令行工具来执行翻译键差异计算。
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import click
from colorama import Fore, Style, init

from . import __version__
from .core import I18nextKeyDiff
from .exceptions import I18nextKeyDiffError

# 初始化colorama
init(autoreset=True)


def print_success(message: str) -> None:
    """打印成功消息。"""
    click.echo(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")


def print_error(message: str) -> None:
    """打印错误消息。"""
    click.echo(f"{Fore.RED}✗ {message}{Style.RESET_ALL}", err=True)


def print_warning(message: str) -> None:
    """打印警告消息。"""
    click.echo(f"{Fore.YELLOW}⚠ {message}{Style.RESET_ALL}")


def print_info(message: str) -> None:
    """打印信息消息。"""
    click.echo(f"{Fore.CYAN}ℹ {message}{Style.RESET_ALL}")


def print_header(title: str) -> None:
    """打印标题。"""
    click.echo(f"\n{Fore.BLUE}{Style.BRIGHT}=== {title} ==={Style.RESET_ALL}")


def validate_file_path(ctx: click.Context, param: click.Parameter, value: str) -> Path:
    """验证文件路径。"""
    if not value:
        return value
    
    path = Path(value)
    if not path.exists():
        raise click.BadParameter(f"File does not exist: {value}")
    
    if not path.is_file():
        raise click.BadParameter(f"Path is not a file: {value}")
    
    return path


def validate_directory_path(ctx: click.Context, param: click.Parameter, value: str) -> Path:
    """验证目录路径。"""
    if not value:
        return value
    
    path = Path(value)
    if not path.exists():
        raise click.BadParameter(f"Directory does not exist: {value}")
    
    if not path.is_dir():
        raise click.BadParameter(f"Path is not a directory: {value}")
    
    return path


@click.group()
@click.version_option(version=__version__, prog_name="i18next-diff")
@click.pass_context
def cli(ctx: click.Context) -> None:
    """I18next翻译键补集计算工具。
    
    用于比较I18next标准的JSON翻译文件，找出目标文件中缺失的翻译键。
    """
    ctx.ensure_object(dict)


@cli.command()
@click.option(
    "-b", "--base",
    required=True,
    callback=validate_file_path,
    help="基础翻译文件路径"
)
@click.option(
    "-t", "--target",
    multiple=True,
    callback=lambda ctx, param, value: [validate_file_path(ctx, param, v) for v in value],
    help="目标翻译文件路径（可指定多个）"
)
@click.option(
    "-o", "--output",
    type=click.Path(),
    help="输出目录路径"
)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "flat", "nested"]),
    default="nested",
    help="输出格式：json(完整JSON文件), flat(扁平化键列表), nested(嵌套结构)"
)
@click.option(
    "--stats",
    is_flag=True,
    help="显示统计信息"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="详细输出"
)
def compare(base: Path, target: List[Path], output: Optional[str], output_format: str, stats: bool, verbose: bool) -> None:
    """比较翻译文件并找出缺失的键。"""
    if not target:
        print_error("至少需要指定一个目标文件")
        sys.exit(1)
    
    try:
        # 初始化差异计算器
        diff_calculator = I18nextKeyDiff()
        
        if verbose:
            print_info(f"加载基础文件: {base}")
        diff_calculator.set_base_file(base)
        
        # 添加目标文件
        for target_file in target:
            if verbose:
                print_info(f"添加目标文件: {target_file}")
            diff_calculator.add_target_file(target_file)
        
        print_header("翻译键差异分析结果")
        
        # 执行比较
        if output_format == "flat":
            results = diff_calculator.compare_all_targets()
        else:
            results = diff_calculator.compare_all_targets_nested()
        
        # 输出结果
        has_missing_keys = False
        for file_path, missing_keys in results.items():
            file_name = Path(file_path).name
            
            if missing_keys:
                has_missing_keys = True
                print_warning(f"{file_name}: 发现 {len(missing_keys)} 个缺失的键")
                
                if verbose:
                    if output_format == "flat":
                        for key in sorted(missing_keys):
                            click.echo(f"  - {key}")
                    else:
                        click.echo(json.dumps(missing_keys, ensure_ascii=False, indent=2))
            else:
                print_success(f"{file_name}: 没有缺失的键")
        
        # 保存输出文件
        if output:
            output_dir = Path(output)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            for file_path, missing_keys in results.items():
                if missing_keys:
                    file_name = Path(file_path).stem
                    output_file = output_dir / f"{file_name}_missing_keys.json"
                    
                    with open(output_file, 'w', encoding='utf-8') as f:
                        json.dump(missing_keys, f, ensure_ascii=False, indent=2)
                    
                    print_info(f"缺失键已保存到: {output_file}")
        
        # 显示统计信息
        if stats:
            print_header("统计信息")
            statistics = diff_calculator.get_statistics()
            
            for file_path, stat in statistics.items():
                file_name = Path(file_path).name
                total_keys = stat['total_keys']
                missing_keys = stat['missing_keys']
                coverage = stat['coverage_percentage']
                
                if missing_keys == 0:
                    status_color = Fore.GREEN
                elif coverage >= 80:
                    status_color = Fore.YELLOW
                else:
                    status_color = Fore.RED
                
                click.echo(
                    f"{status_color}{file_name}:{Style.RESET_ALL} "
                    f"总键数: {total_keys}, 缺失: {missing_keys}, 覆盖率: {coverage}%"
                )
        
        # 设置退出码
        if has_missing_keys:
            sys.exit(1)
        else:
            print_success("所有目标文件都包含完整的翻译键")
            sys.exit(0)
    
    except I18nextKeyDiffError as e:
        print_error(f"处理错误: {e}")
        sys.exit(1)
    except Exception as e:
        print_error(f"未知错误: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option(
    "-b", "--base",
    required=True,
    callback=validate_file_path,
    help="基础翻译文件路径"
)
@click.option(
    "-t", "--target",
    required=True,
    callback=validate_file_path,
    help="目标翻译文件路径"
)
@click.option(
    "-o", "--output",
    required=True,
    type=click.Path(),
    help="输出文件路径"
)
def generate(base: Path, target: Path, output: str) -> None:
    """生成包含缺失键的翻译文件。"""
    try:
        # 初始化差异计算器
        diff_calculator = I18nextKeyDiff()
        diff_calculator.set_base_file(base)
        
        # 加载目标文件
        from .core import TranslationFile
        target_file = TranslationFile(target)
        
        # 生成缺失键文件
        diff_calculator.generate_missing_keys_file(target_file, output)
        
        print_success(f"缺失键文件已生成: {output}")
        
        # 显示统计信息
        missing_keys = diff_calculator.find_missing_keys(target_file)
        if missing_keys:
            print_info(f"发现 {len(missing_keys)} 个缺失的键")
        else:
            print_info("没有发现缺失的键")
    
    except I18nextKeyDiffError as e:
        print_error(f"处理错误: {e}")
        sys.exit(1)
    except Exception as e:
        print_error(f"未知错误: {e}")
        sys.exit(1)


@cli.command()
@click.argument("files", nargs=-1, required=True)
def validate(files: List[str]) -> None:
    """验证翻译文件格式。"""
    from .core import TranslationFile
    
    print_header("翻译文件格式验证")
    
    all_valid = True
    
    for file_path in files:
        try:
            translation_file = TranslationFile(file_path)
            key_count = len(translation_file.get_all_keys())
            print_success(f"{Path(file_path).name}: 格式正确 ({key_count} 个键)")
        except I18nextKeyDiffError as e:
            print_error(f"{Path(file_path).name}: {e}")
            all_valid = False
        except Exception as e:
            print_error(f"{Path(file_path).name}: 未知错误 - {e}")
            all_valid = False
    
    if all_valid:
        print_success("所有文件格式都正确")
        sys.exit(0)
    else:
        sys.exit(1)


@cli.command()
@click.option(
    "-d", "--directory",
    required=True,
    callback=validate_directory_path,
    help="翻译文件目录路径"
)
@click.option(
    "-b", "--base",
    help="基础翻译文件名（如果不指定，将自动检测或使用第一个文件）"
)
@click.option(
    "-o", "--output",
    type=click.Path(),
    help="输出目录路径（默认为当前目录下的 reports）"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="详细输出"
)
def report(directory: Path, base: Optional[str], output: Optional[str], verbose: bool) -> None:
    """生成翻译键缺失分析报告。
    
    从指定目录中读取所有JSON翻译文件，生成详细的Markdown分析报告。
    """
    try:
        # 获取目录中的所有JSON文件
        json_files = list(directory.glob("*.json"))
        
        if not json_files:
            print_error(f"在目录 {directory} 中未找到JSON文件")
            sys.exit(1)
        
        if verbose:
            print_info(f"在目录 {directory} 中找到 {len(json_files)} 个JSON文件")
        
        # 确定基础文件
        base_file = None
        if base:
            base_file_path = directory / base
            if not base_file_path.exists():
                print_error(f"指定的基础文件不存在: {base}")
                sys.exit(1)
            base_file = base_file_path
        else:
            # 自动检测基础文件（优先选择en_US.json，否则选择第一个）
            for file_path in json_files:
                if file_path.name in ["en_US.json", "en.json", "base.json"]:
                    base_file = file_path
                    break
            
            if not base_file:
                base_file = json_files[0]
                print_warning(f"未找到标准基础文件，使用 {base_file.name} 作为基础文件")
        
        if verbose:
            print_info(f"使用基础文件: {base_file.name}")
        
        # 获取目标文件（排除基础文件）
        target_files = [f for f in json_files if f != base_file]
        
        if not target_files:
            print_warning("没有找到需要比较的目标文件")
            sys.exit(0)
        
        # 初始化差异计算器
        diff_calculator = I18nextKeyDiff()
        diff_calculator.set_base_file(base_file)
        
        # 添加目标文件
        for target_file in target_files:
            if verbose:
                print_info(f"添加目标文件: {target_file.name}")
            diff_calculator.add_target_file(target_file)
        
        print_header("生成翻译键缺失分析报告")
        
        # 执行比较
        results = diff_calculator.compare_all_targets()
        statistics = diff_calculator.get_statistics()
        
        # 设置输出目录
        if output:
            output_dir = Path(output)
        else:
            output_dir = Path("reports")
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成报告
        _generate_markdown_report(
            base_file=base_file,
            directory=directory,
            results=results,
            statistics=statistics,
            output_dir=output_dir,
            verbose=verbose
        )
        
        # 保存缺失键文件
        for file_path, missing_keys in results.items():
            if missing_keys:
                file_name = Path(file_path).stem
                output_file = output_dir / f"{file_name}_missing_keys.json"
                
                # 将set转换为sorted list以便JSON序列化
                missing_keys_list = sorted(list(missing_keys))
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(missing_keys_list, f, ensure_ascii=False, indent=2)
                
                if verbose:
                    print_info(f"缺失键已保存到: {output_file}")
        
        print_success(f"报告已生成到: {output_dir}")
        
    except I18nextKeyDiffError as e:
        print_error(f"处理错误: {e}")
        sys.exit(1)
    except Exception as e:
        print_error(f"未知错误: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def _generate_markdown_report(
    base_file: Path,
    directory: Path,
    results: dict,
    statistics: dict,
    output_dir: Path,
    verbose: bool
) -> None:
    """生成Markdown分析报告。"""
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    base_stats = statistics[str(base_file)]
    total_base_keys = base_stats['total_keys']
    
    # 检查是否有缺失键
    has_missing_keys = any(missing_keys for missing_keys in results.values())
    
    # 生成报告内容
    report_content = f"""# 翻译键缺失分析报告

## 分析概述

本报告基于 `{base_file}` 作为基准文件，对目录 `{directory}` 中的所有其他语言翻译文件进行了缺失键分析。

**分析时间**: {current_time}
**基准文件**: {base_file.name}
**总翻译键数**: {total_base_keys}
**分析目录**: {directory}

## 分析结果

"""
    
    if not has_missing_keys:
        report_content += """### 🎉 完美结果！

所有语言文件都包含完整的翻译键，没有发现任何缺失的翻译键。

"""
    else:
        report_content += """### ⚠️ 发现缺失键

以下文件存在缺失的翻译键，需要进行补充：

"""
        for file_path, missing_keys in results.items():
            if missing_keys:
                file_name = Path(file_path).name
                report_content += f"- **{file_name}**: {len(missing_keys)} 个缺失键\n"
        
        report_content += "\n"
    
    # 详细统计表格
    report_content += """### 详细统计

| 语言文件 | 总键数 | 缺失键数 | 覆盖率 | 状态 |
|---------|--------|----------|--------|------|
"""
    
    # 添加基础文件行
    report_content += f"| {base_file.name} | {total_base_keys} | 0 | 100% | 🟢 基准文件 |\n"
    
    # 添加其他文件行
    for file_path, stat in statistics.items():
        if file_path != str(base_file):
            file_name = Path(file_path).name
            total_keys = stat['total_keys']
            missing_keys = stat['missing_keys']
            coverage = stat['coverage_percentage']
            
            if missing_keys == 0:
                status = "✅ 完整"
            elif coverage >= 80:
                status = "🟡 基本完整"
            else:
                status = "🔴 需要补充"
            
            report_content += f"| {file_name} | {total_keys} | {missing_keys} | {coverage}% | {status} |\n"
    
    # 添加支持的语言部分
    report_content += "\n## 支持的语言\n\n本项目目前支持以下语言：\n\n"
    
    # 语言映射
    language_map = {
        "de_DE.json": "🇩🇪 德语 (de_DE)",
        "en_US.json": "🇺🇸 英语 (en_US)",
        "es_ES.json": "🇪🇸 西班牙语 (es_ES)",
        "fr_FR.json": "🇫🇷 法语 (fr_FR)",
        "ja_JP.json": "🇯🇵 日语 (ja_JP)",
        "ko_KR.json": "🇰🇷 韩语 (ko_KR)",
        "pt_BR.json": "🇧🇷 葡萄牙语 (pt_BR)",
        "ru_RU.json": "🇷🇺 俄语 (ru_RU)",
        "th_TH.json": "🇹🇭 泰语 (th_TH)",
        "tr_TR.json": "🇹🇷 土耳其语 (tr_TR)",
        "zh_CN.json": "🇨🇳 简体中文 (zh_CN)",
        "zh_TW.json": "🇹🇼 繁体中文 (zh_TW)"
    }
    
    # 添加基础文件
    base_lang = language_map.get(base_file.name, f"📄 {base_file.stem}")
    if base_file.name in language_map:
        report_content += f"- {base_lang} - 基准语言\n"
    else:
        report_content += f"- {base_lang} - 基准语言\n"
    
    # 添加其他语言
    for file_path in statistics.keys():
        if file_path != str(base_file):
            file_name = Path(file_path).name
            lang_display = language_map.get(file_name, f"📄 {Path(file_path).stem}")
            report_content += f"- {lang_display}\n"
    
    # 添加报告尾部
    report_content += f"""
## 分析工具

本分析使用了项目内置的 `i18next-key-diff` 工具，该工具专门用于 I18next 翻译文件的键差异分析。

## 结论

"""
    
    if not has_missing_keys:
        report_content += "🎊 **恭喜！** 您的翻译项目维护得非常好，所有语言文件都保持了与基准文件的完全同步。\n"
    else:
        report_content += "📋 **需要关注！** 发现了一些缺失的翻译键，建议及时补充以保持翻译的完整性。\n"
    
    report_content += """
## 建议

1. **定期检查**: 在添加新功能或翻译键时，定期运行此分析
2. **自动化检查**: 考虑将此检查集成到 CI/CD 流程中
3. **翻译质量**: 除了键的完整性，也要关注翻译内容的质量和准确性
4. **版本控制**: 建议将翻译文件纳入版本控制，跟踪变更历史

---

*此报告由 i18next-key-diff 工具自动生成*
"""
    
    # 写入报告文件
    report_file = output_dir / "translation_analysis_report.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    if verbose:
        print_info(f"Markdown报告已生成: {report_file}")


def main() -> None:
    """主入口函数。"""
    cli()


if __name__ == "__main__":
    main()