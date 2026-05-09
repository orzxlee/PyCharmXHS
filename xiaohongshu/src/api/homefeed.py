"""
小红书首页接口
"""
import json
import sys
from pathlib import Path

import requests

from xiaohongshu.src.core.cookie_manager import setup_for_requests
from xiaohongshu.src.core.header_manager import get_base_headers, get_headers_with_signature
from xiaohongshu.src.core.signature import XHSSignature
from xiaohongshu.src.core.proxy_proxy import get_proxies

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 创建签名器（默认使用 HTTP 模式，速度快）
xhs_signer = XHSSignature(server_url='http://localhost:3001')

class HomefeedAPI:
    """小红书首页信息流接口"""

    def __init__(self, cookies=None):
        """
        初始化首页接口
        Args:
            cookies: 请求 cookies，为 None 时使用默认 cookies
        """
        self.url = "https://edith.xiaohongshu.com/api/sns/web/v1/homefeed"
        self.api_path = "/api/sns/web/v1/homefeed"
        self.base_headers = get_base_headers()

        # 使用全局配置字典 cookies (适合request)
        self.cookies = setup_for_requests()

    def get_data(self, cursor_score="1.7739721479650025E9", num=31, note_index=35):
        """
        构建请求数据

        Args:
            cursor_score: 游标分数
            num: 数量
            note_index: 笔记索引

        Returns:
            str: JSON 字符串
        """
        data_dict = {
            "cursor_score": cursor_score,
            "num": num,
            "refresh_type": 3,
            "note_index": note_index,
            "unread_begin_note_id": "",
            "unread_end_note_id": "",
            "unread_note_count": 0,
            "category": "homefeed_recommend",
            "search_key": "",
            "need_num": 6,
            "image_formats": ["jpg", "webp", "avif"],
            "need_filter_image": False
        }
        return json.dumps(data_dict, separators=(',', ':'))

    def fetch(self, cursor_score="1.7739721479650025E9", num=31, note_index=35, verbose=True):
        """
        获取首页信息流
        Args:
            cursor_score: 游标分数
            num: 数量
            note_index: 笔记索引
            verbose: 是否打印日志
        Returns:
            dict: API 响应数据，失败返回 None
        """
        data = self.get_data(cursor_score, num, note_index)

        if verbose:
            print(f"[DEBUG] api_path: {self.api_path}")
            print(f"[DEBUG] data: {data}")
        
        if verbose:
            print("[INFO] 正在生成 X-s / X-t 签名...")

        # 使用 HTTP 签名服务生成签名
        signature = xhs_signer.get_signature(self.api_path, data)

        if not signature:
            if verbose:
                print("[ERROR] 签名生成失败")
                print("[TIP] 请确保签名服务已启动: node src/signature_server/signatureServer.js")
            return None

        if verbose:
            print(f"[SUCCESS] X-s: {signature['X-s']}")
            print(f"[SUCCESS] X-t: {signature['X-t']}")

        # 使用工具函数添加签名到请求头
        headers = get_headers_with_signature(self.base_headers, signature)
        try:
            # 使用代理发送请求
            proxies = get_proxies()
            response = requests.post(self.url, headers=headers, cookies=self.cookies, data=data, proxies=proxies)
            if verbose:
                print(f"\n[INFO] 响应状态码：{response.status_code}")
            if response.status_code == 200:
                return response.json()
            else:
                if verbose:
                    print(f"[ERROR] 请求失败：{response.text[:200]}")
                return None
        except Exception as e:
            if verbose:
                print(f"[ERROR] 请求异常：{e}")
            return None


if __name__ == '__main__':
    # 测试
    api = HomefeedAPI()
    result = api.fetch(verbose=True)

    if result:
        print(f"\n[INFO] 响应内容:\n{json.dumps(result, ensure_ascii=False, indent=2)}...")
    else:
        print("\n[ERROR] 请求失败")
