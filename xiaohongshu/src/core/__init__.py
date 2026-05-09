"""
核心功能层
提供签名、Cookie管理、请求头管理等核心功能
"""
from .signature import XHSSignature
from .cookie_manager import CookieConfig, setup_for_requests
from .header_manager import get_base_headers, get_headers_with_signature
from .proxy_proxy import get_proxies

__all__ = [
    'XHSSignature',
    'CookieConfig',
    'setup_for_requests',
    'get_base_headers',
    'get_headers_with_signature',
    'get_proxies'
]
