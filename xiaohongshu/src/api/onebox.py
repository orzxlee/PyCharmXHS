"""
小红书博主信息接口
"""
import requests
import json
import sys
import math
import random
import time
from pathlib import Path

from xiaohongshu.src.core.cookie_manager import setup_for_requests
from xiaohongshu.src.core.signature import XHSSignature
from xiaohongshu.src.core.proxy_proxy import get_proxies
from xiaohongshu.src.core.header_manager import get_base_headers, get_headers_with_signature


# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 创建签名器（默认使用 HTTP 模式，速度快）
xhs_signer = XHSSignature(server_url='http://localhost:3001')


class OneboxAPI:
    """小红书博主信息接口"""
    def __init__(self, cookies=None):
        """
        初始化博主信息接口
        Args:
            cookies: 请求 cookies，为 None 时使用全局配置 cookies
        """
        self.url = "https://edith.xiaohongshu.com/api/sns/web/v1/search/onebox"
        self.api_path = "/api/sns/web/v1/search/onebox"
        self.base_headers = get_base_headers()

        # 使用全局配置字典 cookies (适合request)
        self.cookies = setup_for_requests()

    def _generate_search_id(self):
        """生成 SearchId"""
        try:
            timestamp = int(time.time() * 1000)
            random_num = int(random.random() * 0x7ffffffe) + 1
            timestamp_bigint = timestamp << 64
            result = timestamp_bigint + random_num
            return self._base36encode(result)
        except OverflowError:
            timestamp = int(time.time() * 1000)
            random_num = int(random.random() * 0x7ffffffe) + 1
            combined_str = str(timestamp) + str(random_num)
            combined_int = int(combined_str)
            return self._base36encode(combined_int)

    def _base36encode(self, number):
        """Base36 编码"""
        alphabet = '0123456789abcdefghijklmnopqrstuvwxyz'
        base36 = ''
        if number < 0:
            number = -number
            sign = '-'
        else:
            sign = ''
        while number:
            number, i = divmod(number, 36)
            base36 = alphabet[i] + base36
        return sign + (base36 or '0')

    def _generate_request_id(self):
        """生成 RequestId"""
        try:
            t = int(time.time() * 1000)
            n = math.ceil(0x7ffffffe * random.random())
            return f"{n}-{t}"
        except OverflowError:
            return ""

    def fetch(self, keyword="papi酱", verbose=True):
        """
        获取博主信息
        Args:
            keyword: 搜索关键词
            verbose: 是否打印日志
        Returns:
            dict: API 响应数据，失败返回 None
        """
        search_id = self._generate_search_id()
        request_id = self._generate_request_id()
        param = '{"keyword":"' + keyword + '","search_id":"' + search_id + '","biz_type":"web_search_user","request_id":"' + request_id + '"}'

        if verbose:
            print(f"[DEBUG] api_path: {self.api_path}")
            print(f"[DEBUG] param: {param}")
        
        if verbose:
            print("[INFO] 正在生成 X-s / X-t 签名...")
        
        # 使用 HTTP 签名服务生成签名
        signature = xhs_signer.get_signature(self.api_path, param)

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
            response = requests.post(self.url, headers=headers, cookies=self.cookies, data=param, proxies=proxies)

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
    api = OneboxAPI()
    result = api.fetch(keyword="papi 酱", verbose=True)
    if result:
        print(f"\n[INFO] 响应内容:\n{json.dumps(result, ensure_ascii=False, indent=2)}...")
    else:
        print("\n[ERROR] 请求失败")
