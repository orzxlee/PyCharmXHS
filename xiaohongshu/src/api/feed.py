"""
小红书笔记详情接口
"""
import json
import sys
from pathlib import Path

import requests


from xiaohongshu.src.core.proxy_proxy import get_proxies
from xiaohongshu.src.core.signature import XHSSignature
from xiaohongshu.src.core.cookie_manager import CookieConfig, setup_for_requests
from xiaohongshu.src.core.header_manager import get_base_headers, get_headers_with_signature

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 创建签名器（默认使用 HTTP 模式，速度快）
xhs_signer = XHSSignature(server_url='http://localhost:3001')


class FeedAPI:
    """小红书笔记详情接口"""

    def __init__(self, cookies=None):
        """
        初始化笔记详情接口

        Args:
            cookies: 请求 cookies，为 None 时使用全局配置 cookies
        """
        self.url = "https://edith.xiaohongshu.com/api/sns/web/v1/feed"
        self.api_path = "/api/sns/web/v1/feed"
        self.base_headers = get_base_headers()

        # 使用全局配置字典 cookies (适合request)
        self.cookies = setup_for_requests()

    def get_data(self, source_note_id, xsec_token=""):
        """
        构建请求数据
        Args:1
            source_note_id: 笔记 ID
            xsec_token: 安全令牌

        Returns:
            str: JSON 字符串
        """
        data_dict = {
            "source_note_id": source_note_id,
            "image_formats": ["jpg", "webp", "avif"],
            "extra": {"need_body_topic": "1"},
            "xsec_source": "pc_feed",
            "xsec_token": xsec_token
        }
        return json.dumps(data_dict, separators=(',', ':'))

    def detail_flow(self, red_id, note_id, xsec_token_list, proxies=None):
        """
        兼容旧版 Get_detail_Analyzer 接口的包装方法
        Args:
            red_id: 博主 red_id
            note_id: 笔记 ID
            xsec_token_list: 安全令牌
            proxies: 代理配置

        Returns:
            list: 笔记详情数据列表
        """
        result = self.fetch(source_note_id=note_id, xsec_token=xsec_token_list, verbose=False, proxies=proxies)

        note_detail_list = []
        if result and result.get('success'):
            data = result.get('data', {})
            items = data.get('items', [])

            if items:
                item = items[0]
                note_content = item.get('note_card', {})

                # 提取图片 URL
                image_list = note_content.get('image_list', [])
                url_default = [img.get('url_default', '') for img in image_list]

                # 提取视频 URL
                video_info = note_content.get('video', {})
                media = video_info.get('media', {})
                stream_info = media.get('stream', {})
                h264_info = stream_info.get('h264', [{}])
                master_url = [h264_info[0].get('master_url', '')] if h264_info else ['']

                # 提取其他字段
                at_user_list = ['']
                desc_list = ['']
                tag_list = ['']

                if note_content.get('desc'):
                    desc_list = [note_content.get('desc', '')]

                if note_content.get('tag_list'):
                    tag_list = [tag.get('name', '') for tag in note_content.get('tag_list', [])]

                # 提取时间戳
                note_update_time = [note_content.get('time', 0)]

                note_detail_list.append([at_user_list, desc_list, tag_list, url_default, [], master_url, note_update_time])

        return note_detail_list

    def fetch(self, source_note_id="69df51f1000000001d01f242", xsec_token="ABxYHhSOZe6pM62TjnTti_VZTRicpZmidud5OBcq59gS8=", verbose=True, proxies=None):
        """
        获取笔记详情
        Args:
            source_note_id: 笔记 ID
            xsec_token: 安全令牌
            verbose: 是否打印日志
        Returns:
            dict: API 响应数据，失败返回 None
        """
        data = self.get_data(source_note_id, xsec_token)
        
        # 调试信息：检查参数
        if verbose:
            print(f"[DEBUG] api_path: {self.api_path}")
            print(f"[DEBUG] data: {data}...")
        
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
    api = FeedAPI()
    result = api.fetch(verbose=True)

    if result:
        print(f"\n[INFO] 响应内容:\n{json.dumps(result, ensure_ascii=False, indent=2)}...")
    else:
        print("\n[ERROR] 请求失败")
