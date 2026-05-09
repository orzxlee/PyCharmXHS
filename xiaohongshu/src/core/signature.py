"""
小红书签名工具类
用于生成 X-s 和 X-t 请求头签名
通过 HTTP 请求调用 Node.js 签名服务（速度快，复用浏览器）
"""
import requests

class XHSSignature:
    """小红书签名生成器"""
    
    # Base64 编码表
    BASE64_TABLE = [
        "Z", "m", "s", "e", "r", "b", "B", "o", "H", "Q", "t", "N", "P", "+", "w", "O",
        "c", "z", "a", "/", "L", "p", "n", "g", "G", "8", "y", "J", "q", "4", "2", "K",
        "W", "Y", "j", "0", "D", "S", "f", "d", "i", "k", "x", "3", "V", "T", "1", "6",
        "I", "l", "U", "A", "F", "M", "9", "7", "h", "E", "C", "v", "u", "R", "X", "5"
    ]
    
    def __init__(self, server_url='http://localhost:3001'):
        """
        初始化签名生成器
        Args:
            server_url: HTTP 签名服务地址
        """
        self.server_url = server_url

    def get_signature(self, api, data):
        """
        获取签名
        Args:
            api: API 路径 (例如：/api/sns/web/v1/homefeed)
                   对于 GET 请求，需要包含查询参数：/api/sns/web/v1/user_posted?num=30&cursor=xxx
            data: 请求数据 (JSON 字符串或 dict，对于 GET 请求可以是参数字典)
        Returns:
            dict: 包含 X-s 和 X-t 的字典，失败返回 None
        """
        # 处理 GET 请求的参数
        if isinstance(data, dict):
            # 如果是字典，转换为 URL 编码字符串（用于 GET 请求签名）
            from urllib.parse import urlencode
            data_str = urlencode(data)
            # 对于 GET 请求，api 需要包含查询参数
            if '?' not in api:
                api = f"{api}?{data_str}"
        
        # 使用 HTTP 模式获取签名
        return self._get_signature_http(api, data)
    
    def _get_signature_http(self, api, data):
        """
        通过 HTTP 请求获取签名
        """
        try:
            response = requests.post(
                f'{self.server_url}/api/sign',
                json={'api': api, 'params': data},
                timeout=10
            )
            result = response.json()
            if result.get('success'):
                return result['data']
            else:
                print(f"❌ HTTP 签名失败: {result.get('error')}")
                return None
        except Exception as e:
            print(f"❌ HTTP 请求失败: {e}")
            print("   请确保签名服务已启动: node src/signature_server/signatureServer.js")
            return None

    def get_headers(self, api, data, base_headers=None):
        """
        获取包含签名的完整请求头
        Args:
            api: API 路径
            data: 请求数据 (JSON 字符串)
            base_headers: 基础请求头 (可选)
        Returns:
            dict: 包含签名的完整请求头，失败返回 None
        """
        signature = self.get_signature(api, data)
        if not signature:
            return None
        headers = base_headers.copy() if base_headers else {}
        headers['x-s'] = signature['X-s']
        headers['x-t'] = str(signature['X-t'])
        return headers
    

# 便捷函数
def get_xhs_signature(api, data, server_url='http://localhost:3001'):
    """
    便捷函数：获取小红书签名
    
    Args:
        api: API 路径
        data: 请求数据 (JSON 字符串)
        server_url: 签名服务地址
        
    Returns:
        dict: 包含 X-s 和 X-t 的字典
    """
    signer = XHSSignature(server_url=server_url)
    return signer.get_signature(api, data)


def get_xhs_headers(api, data, base_headers=None, server_url='http://localhost:3001'):
    """
    便捷函数：获取包含签名的请求头
    
    Args:
        api: API 路径
        data: 请求数据 (JSON 字符串)
        base_headers: 基础请求头 (可选)
        server_url: 签名服务地址
        
    Returns:
        dict: 包含签名的完整请求头
    """
    signer = XHSSignature(server_url=server_url)
    return signer.get_headers(api, data, base_headers)


if __name__ == '__main__':
    # 测试
    api = '/api/sns/web/v1/homefeed'
    data = '{"cursor_score":"1.7521956569380045E9","num":31,"refresh_type":3,"note_index":94,"unread_begin_note_id":"","unread_end_note_id":"","unread_note_count":0,"category":"homefeed_recommend","search_key":"","need_num":6,"image_formats":["jpg","webp","avif"],"need_filter_image":false}'
    
    print("[INFO] 正在生成 X-s / X-t 签名...")
    result = get_xhs_signature(api, data)
    
    if result:
        print(f"[SUCCESS] X-s: {result['X-s']}")
        print(f"[SUCCESS] X-t: {result['X-t']}")
    else:
        print("[ERROR] 签名生成失败")
