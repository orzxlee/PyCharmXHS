"""
动态代理配置模块
支持 SOCKS5 代理认证
"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 代理配置（来自用户）
PROXY_CONFIG = {
    "username": "t16654001461352",
    "password": "bfb04zqh",
    "tunnel": "g916.kdltps.com:15818"
}

# 全局代理开关
PROXY_ENABLED = True


def get_proxy_url():
    """
    获取代理 URL
    Returns:
        str: SOCKS5 代理 URL
    """
    if not PROXY_ENABLED:
        return None
    
    return "socks5h://%(user)s:%(pwd)s@%(proxy)s/" % {
        "user": PROXY_CONFIG["username"],
        "pwd": PROXY_CONFIG["password"],
        "proxy": PROXY_CONFIG["tunnel"]
    }


def get_proxies():
    """
    获取代理配置字典
    Returns:
        dict: 代理配置，如果禁用则返回 None
    """
    if not PROXY_ENABLED:
        return None
    
    proxy_url = get_proxy_url()
    return {
        "http": proxy_url,
        "https": proxy_url
    }
def create_session(retries=3, timeout=30):
    """
    创建带重试和代理的 Session
    Args:
        retries: 重试次数
        timeout: 超时时间（秒）
    Returns:
        requests.Session: 配置好的 Session 对象
    """
    session = requests.Session()
    
    # 配置重试策略
    retry_strategy = Retry(
        total=retries,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "POST", "PUT", "DELETE", "OPTIONS", "TRACE"]
    )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    # 设置代理
    proxies = get_proxies()
    if proxies:
        session.proxies.update(proxies)
    
    # 设置默认超时
    session.request = lambda method, url, **kwargs: \
        requests.Session.request(session, method, url, timeout=timeout, **kwargs)
    
    return session

def enable_proxy():
    """启用代理"""
    global PROXY_ENABLED
    PROXY_ENABLED = True
    print("[INFO] 代理已启用")


def disable_proxy():
    """禁用代理"""
    global PROXY_ENABLED
    PROXY_ENABLED = False
    print("[INFO] 代理已禁用")


def test_proxy(test_url="https://httpbin.org/ip", timeout=10):
    """
    测试代理连接
    
    Args:
        test_url: 测试用的URL，默认使用httpbin获取IP信息
        timeout: 超时时间（秒）
    
    Returns:
        dict: 测试结果，包含状态、响应时间、错误信息等
    """
    result = {
        "success": False,
        "response_time": None,
        "status_code": None,
        "ip_address": None,
        "error": None
    }
    
    try:
        proxies = get_proxies()
        if not proxies:
            print("[WARN] 代理未启用")
            result["error"] = "代理未启用"
            return result
        
        import time
        start_time = time.time()
        
        # 测试连接
        response = requests.get(
            test_url,
            proxies=proxies,
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        )
        end_time = time.time()
        
        result["response_time"] = round(end_time - start_time, 3)
        result["status_code"] = response.status_code
        
        if response.status_code == 200:
            result["success"] = True
            
            # 尝试解析JSON（仅对httpbin等API有效）
            try:
                data = response.json()
                ip_address = data.get('origin', 'unknown')
                result["ip_address"] = ip_address
                print(f"[SUCCESS] 代理测试成功！")
                print(f"   代理 IP: {ip_address}")
                print(f"   响应时间: {result['response_time']}秒")
                print(f"   状态码: {result['status_code']}")
            except:
                # 对于普通网页（百度、小红书等），只检查是否能访问
                content_length = len(response.content)
                print(f"[SUCCESS] 网站访问成功！")
                print(f"   响应时间: {result['response_time']}秒")
                print(f"   状态码: {result['status_code']}")
                print(f"   内容长度: {content_length} bytes")
            
            return result
        else:
            error_msg = f"HTTP {response.status_code}"
            result["error"] = error_msg
            print(f"[ERROR] 代理测试失败：{error_msg}")
            return result
            
    except requests.exceptions.ProxyError as e:
        error_msg = f"代理错误: {str(e)}"
        result["error"] = error_msg
        print(f"[ERROR] {error_msg}")
        return result
    except requests.exceptions.Timeout:
        error_msg = f"连接超时 ({timeout}秒)"
        result["error"] = error_msg
        print(f"[ERROR] {error_msg}")
        return result
    except requests.exceptions.ConnectionError as e:
        error_msg = f"连接错误: {str(e)}"
        result["error"] = error_msg
        print(f"[ERROR] {error_msg}")
        return result
    except Exception as e:
        error_msg = f"未知错误: {str(e)}"
        result["error"] = error_msg
        print(f"[ERROR] {error_msg}")
        return result


def get_proxy_info():
    """
    获取代理信息
    
    Returns:
        dict: 代理配置信息
    """
    return {
        "enabled": PROXY_ENABLED,
        "username": PROXY_CONFIG["username"],
        "tunnel": PROXY_CONFIG["tunnel"],
        "proxy_url": get_proxy_url() if PROXY_ENABLED else None
    }


def test_proxy_connectivity(timeout=10):
    """
    快速测试代理连通性（不获取详细信息）
    
    Args:
        timeout: 超时时间（秒）
    
    Returns:
        bool: 代理是否可用
    """
    result = test_proxy(timeout=timeout)
    return result["success"]


def test_multiple_urls(urls=None, timeout=10):
    """
    使用多个URL测试代理（更全面）
    
    Args:
        urls: 测试URL列表，默认为常用网站
        timeout: 每个请求的超时时间（秒）
    
    Returns:
        list: 每个URL的测试结果
    """
    if urls is None:
        urls = [
            ("https://httpbin.org/ip", "IP查询"),
            ("https://www.baidu.com", "百度"),
            ("https://www.xiaohongshu.com", "小红书"),
        ]
    
    print("\n" + "=" * 60)
    print("多URL代理测试")
    print("=" * 60)
    
    results = []
    success_count = 0
    
    for url, name in urls:
        print(f"\n测试: {name} ({url})")
        print("-" * 60)
        
        result = test_proxy(test_url=url, timeout=timeout)
        result["url"] = url
        result["name"] = name
        results.append(result)
        
        if result["success"]:
            success_count += 1
    
    # 统计结果
    print("\n" + "=" * 60)
    print(f"测试总结: {success_count}/{len(results)} 成功")
    print("=" * 60)
    
    for r in results:
        status = "✓" if r["success"] else "✗"
        name = r.get("name", "Unknown")
        if r["success"]:
            print(f"{status} {name}: 成功 (IP: {r['ip_address']}, 耗时: {r['response_time']}s)")
        else:
            print(f"{status} {name}: 失败 - {r['error']}")
    
    return results


# 便捷函数
def request_with_proxy(method, url, **kwargs):
    """
    使用代理发送请求
    
    Args:
        method: HTTP 方法
        url: 请求 URL
        **kwargs: 其他参数
        
    Returns:
        requests.Response: 响应对象
    """
    proxies = get_proxies()
    if proxies:
        kwargs['proxies'] = proxies
    return requests.request(method, url, **kwargs)


def get_with_proxy(url, **kwargs):
    """使用代理发送 GET 请求"""
    return request_with_proxy('GET', url, **kwargs)


def post_with_proxy(url, **kwargs):
    """使用代理发送 POST 请求"""
    return request_with_proxy('POST', url, **kwargs)


# 模块初始化时打印代理状态
if __name__ == '__main__':
    print("=" * 60)
    print("代理配置信息")
    print("=" * 60)
    info = get_proxy_info()
    status = "[OK] Enabled" if info['enabled'] else "[OFF] Disabled"
    print(f"Enable Status: {status}")
    if info['enabled']:
        print(f"Tunnel: {info['tunnel']}")
        print(f"Username: {info['username']}")
        print(f"Proxy URL: {info['proxy_url']}")
    print("=" * 60)
    
    # 如果代理未启用，询问是否启用并测试
    if not info['enabled']:
        print("\n代理当前已禁用，是否启用并测试？(y/n): ", end="")
        try:
            choice = input().strip().lower()
            if choice in ['y', 'yes', '是']:
                enable_proxy()
                print()
            else:
                print("跳过测试")
                exit(0)
        except EOFError:
            # 如果是非交互式环境，自动启用
            enable_proxy()
            print()
    
    # 测试代理连通性（快速测试）
    print("\n[1/3] 快速连通性测试...")
    print("-" * 60)
    is_connected = test_proxy_connectivity(timeout=10)
    
    if is_connected:
        # 测试详细信息
        print("\n[2/3] 详细代理信息测试...")
        print("-" * 60)
        result = test_proxy(timeout=10)
        
        # 多URL测试（测试小红书等目标网站）
        print("\n[3/3] 多网站访问测试...")
        print("-" * 60)
        test_urls = [
            ("https://httpbin.org/ip", "IP查询"),
            ("https://www.baidu.com", "百度"),
            ("https://www.xiaohongshu.com", "小红书"),
        ]
        test_multiple_urls(urls=test_urls, timeout=10)
    else:
        print("\n✗ 代理连接失败，无法继续测试")
        print("\n可能的原因：")
        print("  1. 代理服务器不可用")
        print("  2. 用户名或密码错误")
        print("  3. 网络连接问题")
        print("  4. 防火墙阻止连接")
