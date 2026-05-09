"""
小红书博主笔记列表接口
"""
import sys
import time
from pathlib import Path

import requests

from xiaohongshu.src.core.cookie_manager import CookieConfig, setup_for_requests
from xiaohongshu.src.core.header_manager import get_base_headers, get_headers_with_signature
from xiaohongshu.src.core.signature import XHSSignature
from xiaohongshu.src.core.proxy_proxy import get_proxies

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 创建签名器（默认使用 HTTP 模式，速度快）
xhs_signer = XHSSignature(server_url='http://localhost:3001')
class UserPostedAPI:
    """小红书博主笔记列表接口"""
    def __init__(self, cookies=None):
        """
        初始化博主笔记列表接口
        Args:
            cookies: 请求 cookies，为 None 时使用默认 cookies
        """
        self.url = "https://edith.xiaohongshu.com/api/sns/web/v1/user_posted"
        self.api_path = "/api/sns/web/v1/user_posted"
        self.base_headers = get_base_headers()

        # 使用全局配置字典 cookies (适合request)
        self.cookies = setup_for_requests()

    def fetch(self, user_id="59b62f1550c4b47fbfa368d9", cursor="692fec64000000001b02450d", num=30, xsec_token="ABaNgpq7Wx-LYy1HlCZWtuNWgl_aZ1R05KWwwsB1bu1R0=", xsec_source="pc_search", verbose=True, proxies=None):
        """
        获取博主笔记列表
        Args:
            user_id: 用户 ID
            cursor: 游标
            num: 数量
            xsec_token: 安全令牌
            xsec_source: 来源
            verbose: 是否打印日志
            proxies: 代理配置
        Returns:
            dict: API 响应数据，失败返回 None
        """
        params = {
            "num": str(num),
            "cursor": cursor,
            "user_id": user_id,
            "image_formats": "jpg,webp,avif",
            "xsec_token": xsec_token,
            "xsec_source": xsec_source
        }
        if verbose:
            print(f"[DEBUG] api_path: {self.api_path}")
            print(f"[DEBUG] params: {params}")
        
        if verbose:
            print("[INFO] 正在生成 X-s / X-t 签名...")
        
        # 使用 HTTP 签名服务生成签名
        signature = xhs_signer.get_signature(self.api_path, params)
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
            if proxies is None:
                proxies = get_proxies()
            response = requests.get(self.url, headers=headers, cookies=self.cookies, params=params, proxies=proxies)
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

    def list_flow(self, user_id, xsec_token, cursor='', user_post_list=None, user_post_json=None,
                  callback=None, proxies=None):
        """
        分页获取博主笔记列表（兼容旧版 Get_List_Analyzer 接口）
        Args:
            user_id: 用户 ID
            xsec_token: 安全令牌
            cursor: 游标
            user_post_list: 结果列表
            user_post_json: JSON 结果列表
            callback: 每页数据回调函数
            proxies: 代理配置

        Returns:
            tuple: (user_post_list, user_post_json)
        """
        if user_post_list is None:
            user_post_list = []
        if user_post_json is None:
            user_post_json = []

        # 调用 fetch 方法获取数据
        result = self.fetch(user_id=user_id, cursor=cursor, xsec_token=xsec_token,
                           xsec_source='pc_search', verbose=False, proxies=proxies)

        if result and result.get('success'):
            data = result.get('data', {})
            notes = data.get('notes', [])
            if notes:
                current_page_notes = []
                for note in notes:
                    note_id = note.get('note_id', '')
                    xsec_token_item = note.get('xsec_token', '')
                    note_type = note.get('type', '')
                    display_title = note.get('display_title', '')
                    note_url = f'https://www.xiaohongshu.com/explore/{note_id}?xsec_token={xsec_token_item}&xsec_source=pc_search'

                    note_item = [note_id, xsec_token_item, note_url, note_type, display_title]
                    user_post_list.append(note_item)
                    current_page_notes.append(note_item)

                    json_str = [{'type': note_type, 'display_title': display_title, 'note_url': note_url}]
                    user_post_json.append(json_str)

                # 如果有回调函数，立即处理当前页数据
                if callback and current_page_notes:
                    callback(current_page_notes)

                # 检查是否有更多数据
                has_more = data.get('has_more', False)
                next_cursor = data.get('cursor', '')

                if has_more and next_cursor:
                    # 递归获取下一页
                    time.sleep(2)  # 避免请求过快
                    return self.list_flow(user_id, xsec_token, next_cursor, user_post_list, 
                                         user_post_json, callback, proxies)
            
            return user_post_list, user_post_json
        else:
            print(f'分页接口返回信息：{result}')
            return user_post_list, user_post_json


if __name__ == '__main__':
    # 测试
    api = UserPostedAPI()
    result = api.fetch(verbose=True)
    
    if result:
        print(f"\n[INFO] 响应内容:\n{result}")
    else:
        print("\n[ERROR] 请求失败")
