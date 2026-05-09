"""
小红书笔记搜索接口
URL: https://edith.xiaohongshu.com/api/sns/web/v1/search/notes
"""
import json
import random
import sys
import time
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


class NotesAPI:
    """小红书笔记搜索接口"""

    def __init__(self, cookies=None):
        """
        初始化笔记搜索接口
        Args:
            cookies: 请求 cookies，为 None 时使用默认 cookies
        """
        self.url = "https://edith.xiaohongshu.com/api/sns/web/v1/search/notes"
        self.api_path = "/api/sns/web/v1/search/notes"
        self.base_headers = get_base_headers()

        # 使用全局配置字典 cookies (适合request)
        self.cookies = setup_for_requests()

    def _generate_search_id(self):
        """
        生成 SearchId（参照 Api_onebox.py）
        Returns:
            str: Base36 编码的 search_id
        """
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
        """
        Base36 编码（参照 Api_onebox.py）
        Args:
            number: 要编码的数字
        Returns:
            str: Base36 编码字符串
        """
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

    def get_default_filters(self):
        """
        获取默认过滤器配置
        Returns:
            list: 过滤器列表
        """
        return [
            {
                "tags": ["general"],
                "type": "sort_type"
            },
            {
                "tags": ["不限"],
                "type": "filter_note_type"
            },
            {
                "tags": ["不限"],
                "type": "filter_note_time"
            },
            {
                "tags": ["不限"],
                "type": "filter_note_range"
            },
            {
                "tags": ["不限"],
                "type": "filter_pos_distance"
            }
        ]

    def get_data(self, keyword, page=1, page_size=20, search_id=None, sort="general",
                 note_type=0, ext_flags=None, filters=None, geo="", image_formats=None):
        """
        构建请求数据
        Args:
            keyword: 搜索关键词
            page: 页码（默认 1）
            page_size: 每页数量（默认 20）
            search_id: 搜索 ID（可选，为空时自动生成）
            sort: 排序方式（默认 general）
            note_type: 笔记类型（默认 0，0=全部）
            ext_flags: 扩展标志（可选）
            filters: 过滤器（可选，为空时使用默认值）
            geo: 地理位置（可选）
            image_formats: 图片格式（可选）
        Returns:
            str: JSON 字符串
        """
        # 自动生成 search_id
        if search_id is None:
            search_id = self._generate_search_id()

        # 默认参数
        if ext_flags is None:
            ext_flags = []
        if filters is None:
            filters = self.get_default_filters()
        if image_formats is None:
            image_formats = ["jpg", "webp", "avif"]

        data_dict = {
            "keyword": keyword,
            "page": page,
            "page_size": page_size,
            "search_id": search_id,
            "sort": sort,
            "note_type": note_type,
            "ext_flags": ext_flags,
            "filters": filters,
            "geo": geo,
            "image_formats": image_formats
        }

        return json.dumps(data_dict, separators=(',', ':'))

    def fetch(self, keyword="openclaw", page=1, page_size=20, search_id=None, sort="general",
              note_type=0, ext_flags=None, filters=None, geo="", image_formats=None, verbose=True):
        """
        搜索笔记
        Args:
            keyword: 搜索关键词
            page: 页码（默认 1）
            page_size: 每页数量（默认 20）
            search_id: 搜索 ID（可选，为空时自动生成）
            sort: 排序方式（默认 general）
            note_type: 笔记类型（默认 0）
            ext_flags: 扩展标志（可选）
            filters: 过滤器（可选）
            geo: 地理位置（可选）
            image_formats: 图片格式（可选）
            verbose: 是否打印日志

        Returns:
            dict: API 响应数据，失败返回 None
        """
        data = self.get_data(
            keyword=keyword,
            page=page,
            page_size=page_size,
            search_id=search_id,
            sort=sort,
            note_type=note_type,
            ext_flags=ext_flags,
            filters=filters,
            geo=geo,
            image_formats=image_formats
        )

        if verbose:
            print(f"[DEBUG] api_path: {self.api_path}")
            print(f"[DEBUG] data: {data[:50]}...")
        
        if verbose:
            print(f"[INFO] 搜索关键词：{keyword}")
            print(f"[INFO] 页码：{page}, 每页数量：{page_size}")
            print(f"[INFO] 正在生成 X-s / X-t 签名...")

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

    def search(self, keyword, page=1, page_size=20, sort="general", verbose=True):
        """
        简化版搜索方法
        Args:
            keyword: 搜索关键词
            page: 页码（默认 1）
            page_size: 每页数量（默认 20）
            sort: 排序方式（默认 general）
            verbose: 是否打印日志
        Returns:
            dict: API 响应数据
        """
        return self.fetch(
            keyword=keyword,
            page=page,
            page_size=page_size,
            sort=sort,
            verbose=verbose
        )

    def search_all_pages(self, keyword, page_size=20, max_pages=10, sort="general", verbose=True):
        """
        搜索所有页面
        Args:
            keyword: 搜索关键词
            page_size: 每页数量（默认 20）
            max_pages: 最大页数（默认 10）
            sort: 排序方式（默认 general）
            verbose: 是否打印日志
        Returns:
            list: 所有页面的响应数据列表
        """
        all_results = []

        # 生成一次 search_id 用于整个搜索会话
        search_id = self._generate_search_id()

        if verbose:
            print(f"[INFO] 开始搜索关键词：{keyword}")
            print(f"[INFO] SearchId: {search_id}")
            print(f"[INFO] 最大页数：{max_pages}")

        for page in range(1, max_pages + 1):
            if verbose:
                print(f"\n[INFO] 获取第 {page} 页...")

            result = self.fetch(
                keyword=keyword,
                page=page,
                page_size=page_size,
                search_id=search_id,
                sort=sort,
                verbose=verbose
            )

            if not result:
                if verbose:
                    print(f"[WARN] 第 {page} 页获取失败，停止搜索")
                break

            all_results.append(result)

            # 检查是否有更多结果
            has_more = False
            if 'data' in result:
                data = result['data']
                has_more = data.get('has_more', False)

            if not has_more:
                if verbose:
                    print(f"[INFO] 已获取所有结果，共 {page} 页")
                break

            # 请求间隔，避免触发反爬
            time.sleep(1)

        return all_results

if __name__ == '__main__':
    # 测试
    api = NotesAPI()

    print("="*60)
    print("测试 1: 搜索笔记（单页）")
    print("="*60)
    result = api.search(keyword="openclaw", page=1, page_size=20, verbose=True)

    if result:
        print(f"\n[INFO] 响应内容:\n{json.dumps(result, ensure_ascii=False, indent=2)}")
    else:
        print("\n[ERROR] 请求失败")

    print("\n" + "="*60)
    print("测试 2: 搜索笔记（多页）")
    print("="*60)
    results = api.search_all_pages(keyword="openclaw", max_pages=1, verbose=True)
    print(f"\n[INFO] 共获取 {len(results)} 页数据")
    if results:
        print(f"\n[INFO] 响应内容:\n{json.dumps(results, ensure_ascii=False, indent=2)}")
    else:
        print("\n[ERROR] 获取数据失败")
