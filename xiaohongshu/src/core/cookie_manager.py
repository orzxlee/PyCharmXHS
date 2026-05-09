"""
小红书 API 全局 Cookie 配置模块

支持字典格式（requests）：{"name": "value", ...}
"""
import json
import os
from pathlib import Path


class CookieConfig:
    """全局 Cookie 配置类"""
    
    _cookies_dict = None
    _initialized = False  # 标记是否已初始化
    
    @classmethod
    def get_cookies_dict(cls):
        """获取 cookies 字典（requests 格式）"""
        if cls._cookies_dict is None:
            cls._cookies_dict = {}
        return cls._cookies_dict
    
    @classmethod
    def set_cookies(cls, cookies):
        """设置 cookies（字典格式）"""
        if isinstance(cookies, dict):
            cls._cookies_dict = cookies.copy()
        else:
            raise TypeError("cookies 必须是 dict 类型")
    
    @classmethod
    def load_from_file(cls, file_path, verbose=True):
        """从文件加载 cookies（仅支持字典格式）"""
        try:
            abs_path = file_path
            if not os.path.isabs(file_path):
                abs_path = os.path.join(os.getcwd(), file_path)
                if not os.path.exists(abs_path):
                    config_dir = Path(__file__).parent
                    abs_path = os.path.join(config_dir.parent, file_path)
            
            with open(abs_path, 'r', encoding='utf-8') as f:
                cookies_data = json.load(f)
            
            # 确保是字典格式
            if not isinstance(cookies_data, dict):
                raise ValueError("Cookie 文件必须是字典格式 {\"name\": \"value\", ...}")
            
            # 处理布尔值
            for key in cookies_data:
                val = cookies_data[key]
                if isinstance(val, str):
                    lv = val.lower()
                    if lv == 'false': cookies_data[key] = False
                    elif lv == 'true': cookies_data[key] = True
                    elif lv == 'unspecified': cookies_data[key] = None
            
            cls.set_cookies(cookies_data)
            if verbose:
                print(f"[INFO] 已从 {abs_path} 加载 cookies")
            return True
        except Exception as e:
            if verbose:
                print(f"[ERROR] 加载失败：{e}")
            return False
    
    @classmethod
    def update_cookie(cls, name, value):
        """更新单个 cookie"""
        if cls._cookies_dict is None:
            cls.get_cookies_dict()
        cls._cookies_dict[name] = value
    
    @classmethod
    def get_cookie(cls, name, default=None):
        """获取单个 cookie"""
        return cls.get_cookies_dict().get(name, default)
    
    @classmethod
    def clear(cls):
        """清除所有 cookies"""
        cls._cookies_dict = None


# ============ 便捷函数 ============

def get_cookies():
    return CookieConfig.get_cookies_dict()



def set_cookies(cookies):
    CookieConfig.set_cookies(cookies)

def load_cookies(file_path='src/credentials/cookies.requests.json'):
    return CookieConfig.load_from_file(file_path)

def update_cookie(name, value):
    CookieConfig.update_cookie(name, value)

def get_cookie(name, default=None):
    return CookieConfig.get_cookie(name, default)

def clear_cookies():
    CookieConfig.clear()

# ============ 一键配置函数 ============
def setup_api_cookies(verbose=True):
    """
    一键配置 API Cookies
    优先加载 src/credentials/ 目录下的配置文件
    """
    # 获取项目根目录（xiaohongshu/）
    project_root = Path(__file__).parent.parent.parent
    
    cookie_files = [
        project_root / 'src' / 'credentials' / 'cookies.requests.json',
    ]
    
    for filepath in cookie_files:
        if filepath.exists():
            if CookieConfig.load_from_file(str(filepath), verbose=False):
                if verbose:
                    print(f"[SUCCESS] 已从 {filepath.name} 加载 cookies")
                    print(f"[INFO] 共加载 {len(CookieConfig.get_cookies_dict())} 个 cookies")
                return True
    
    if verbose:
        print("[ERROR] 未找到配置文件")
        print(f"[INFO] 项目根目录: {project_root}")
        print("[INFO] 请创建以下文件（任一）:")
        print("  - src/credentials/cookies.requests.json")
    return False

def setup_for_requests(verbose=True):
    """为 requests 配置（返回字典格式）"""
    # 如果已初始化，直接返回缓存，不打印日志
    if CookieConfig._initialized and CookieConfig._cookies_dict:
        return CookieConfig.get_cookies_dict()
    
    # 获取项目根目录（xiaohongshu/）
    project_root = Path(__file__).parent.parent.parent
    files = [
        project_root / 'src' / 'credentials' / 'cookies.requests.json',
    ]

    for fp in files:
        if fp.exists():
            if verbose:
                print(f"[INFO] 从 {fp.name} 加载...")
            if CookieConfig.load_from_file(str(fp), verbose=False):
                CookieConfig._initialized = True
                if verbose:
                    print(f"[SUCCESS] 加载成功，共 {len(CookieConfig.get_cookies_dict())} 个 cookies")
                return CookieConfig.get_cookies_dict()

    result = setup_api_cookies(verbose=verbose)
    CookieConfig._initialized = True
    return result


