"""异常定义模块。

定义了项目中使用的自定义异常类。
"""


class I18nextKeyDiffError(Exception):
    """I18next键差异计算工具的基础异常类。
    
    所有项目相关的异常都应该继承自这个基类。
    """
    pass


class InvalidTranslationFileError(I18nextKeyDiffError):
    """无效翻译文件异常。
    
    当翻译文件格式不正确、无法解析或不符合I18next标准时抛出。
    
    Attributes:
        file_path: 出错的文件路径
        message: 错误详细信息
    """
    
    def __init__(self, file_path: str, message: str) -> None:
        """初始化异常。
        
        Args:
            file_path: 出错的文件路径
            message: 错误详细信息
        """
        self.file_path = file_path
        self.message = message
        super().__init__(f"Invalid translation file '{file_path}': {message}")


class KeyComparisonError(I18nextKeyDiffError):
    """键比较异常。
    
    当进行键比较操作时发生错误时抛出。
    """
    pass


class FileNotFoundError(I18nextKeyDiffError):
    """文件未找到异常。
    
    当指定的翻译文件不存在时抛出。
    
    Attributes:
        file_path: 未找到的文件路径
    """
    
    def __init__(self, file_path: str) -> None:
        """初始化异常。
        
        Args:
            file_path: 未找到的文件路径
        """
        self.file_path = file_path
        super().__init__(f"Translation file not found: '{file_path}'")