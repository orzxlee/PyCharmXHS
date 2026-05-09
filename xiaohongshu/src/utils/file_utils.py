import re

class FileNameUtil:
    def sanitize_filename(filename):
        """
        去除文件名中的非法字符，使其符合文件系统命名规范
        适用于Windows和Unix系统
        """
        # 定义非法字符集（包括Windows和Unix系统不支持的字符）
        illegal_chars = r'[<>:"/\\|?*\x00-\x1F]'  # 包含控制字符(0x00-0x1F)

        # 替换非法字符为下划线
        safe_name = re.sub(illegal_chars, '_', filename)

        # 移除文件名开头和结尾的空格和点
        safe_name = safe_name.strip(' .')

        # 处理特殊保留名称（如CON, PRN等）
        reserved_names = {
            'CON', 'PRN', 'AUX', 'NUL',
            'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
            'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
        }
        if safe_name.upper() in reserved_names:
            safe_name = '_' + safe_name

        # 确保文件名非空
        if not safe_name:
            safe_name = 'unnamed_file'

        return safe_name