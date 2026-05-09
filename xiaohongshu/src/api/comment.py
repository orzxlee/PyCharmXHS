"""
小红书笔记评论接口
"""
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


class CommentAPI:
    """小红书笔记评论接口"""

    def __init__(self, cookies=None):
        """
        初始化评论接口
        Args:
            cookies: 请求 cookies，为 None 时使用默认 cookies
        """
        self.url = "https://edith.xiaohongshu.com/api/sns/web/v2/comment/page"
        self.api_path = "/api/sns/web/v2/comment/page"
        self.base_headers = get_base_headers()

        # 使用全局配置字典 cookies (适合request)
        self.cookies = setup_for_requests()

    def Comment_flow(self, note_id, xsec_token_list, user_id, proxies=None):
        """
        兼容旧版 Get_Comment_Analyzer 接口的包装方法
        Args:
            cookies: cookies
            note_id: 笔记 ID
            xsec_token_list: 安全令牌
            user_id: 用户 ID
            proxies: 代理配置
        Returns:
            list: 评论数据列表
        """
        result = self.fetch(note_id=note_id, xsec_token=xsec_token_list, verbose=False, proxies=proxies)
        note_comment_list = []
        if result and result.get('success'):
            data = result.get('data', {})
            comments = data.get('comments', [])
            if comments and len(comments) > 0:
                sub_comments = comments[0].get('sub_comments', [])
                if sub_comments and len(sub_comments) > 0:
                    first_comment_user_id = sub_comments[0].get('user_info', {}).get('user_id', '')
                    if user_id == first_comment_user_id:
                        content = sub_comments[0].get('content', '')
                        if content is False:
                            content = ''
                        note_comment_list.append([content])
                        return note_comment_list

            # 如果没有找到评论，返回空列表
            note_comment_list.append([''])
            return note_comment_list

        return note_comment_list

    def fetch(self, note_id="69edd9e3000000003503bb3d", cursor="", top_comment_id="",
              xsec_token="ABo8SdrAFv64Tlq6GhLF4_fqiSxXoQaNzJSN_gRt8cN-U%3D", verbose=True, proxies=None):
        """
        获取笔记评论
        Args:
            note_id: 笔记 ID
            cursor: 游标
            top_comment_id: 顶部评论 ID
            xsec_token: 安全令牌
            verbose: 是否打印日志
        Returns:
            dict: API 响应数据，失败返回 None
        """
        params = {
            "note_id": note_id,
            "cursor": cursor,
            "top_comment_id": top_comment_id,
            "image_formats": "jpg,webp,avif",
            "xsec_token": xsec_token
        }
        # GET 请求，data 为空字符串用于签名
        data = params

        # 调试信息：检查参数
        if verbose:
            print(f"[DEBUG] api_path: {self.api_path}")
            print(f"[DEBUG] data: {data}")

        # 验证参数完整性
        if not self.api_path:
            if verbose:
                print("[ERROR] api_path 为空")
            return None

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


if __name__ == '__main__':
    # 测试
    api = CommentAPI()
    result = api.fetch(verbose=True)

    if result:
        print(f"\n[INFO] 响应内容:\n{str(result)[:500]}...")
    else:
        print("\n[ERROR] 请求失败")
