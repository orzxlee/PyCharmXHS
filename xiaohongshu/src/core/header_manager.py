"""
小红书请求头配置管理
统一管理所有 API 接口的请求头
"""

# 通用基础请求头（适用于所有接口）
BASE_HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
    "cache-control": "no-cache",
    "content-type": "application/json;charset=UTF-8",
    "origin": "https://www.xiaohongshu.com",
    "pragma": "no-cache",
    "priority": "u=1, i",
    "referer": "https://www.xiaohongshu.com/",
    "sec-ch-ua": "\"Microsoft Edge\";v=\"147\", \"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"147\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-site",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0",
    "x-b3-traceid": "0433623073a7b591",
    "x-rap-param": "ByQBBAAAAAEAAAAUAAACxOE9QvAAACfZAAAAIQAAAAAAAAAAbWNqNT40W7RDFAJvk/MG+G/45woAAAAQu8nZ4d1vrqWsARPWC4DfFhiE1ffUP9lT5lwV5GkRzexpAsDAukvAyIvUbm3dwhw0ob5TqUy1zGhxRidLw4AB3EJcfAATXt8Oly5HIOH6Ybjk3uVjYcj4795nNe4SFXzBwg6TAkFFXg4aJ0VsSDmxMnYQkRo7ZAuTo4uihij6MXkHuMcajTLf0rPR/mQhS8xtqqyMDCCK29Lf+Elyjl5FmJ5Ekt2NhodTNczEe85avLy9rYYifs0MY+xKJRIMNaEChZYH5iSJ3t8RKPG3odr33aU08fSKYhKMuf/4/5Z1F69c+xtHOiqCDcXmDDLY+7uppgX2Gpo+rpD8eHdFvw3mxfO/OaxjAG1SUP1vFlp3APkNCbFwtM67L3UdlNK2Nd+QwfQhzBqiJxr2nbUi1OR+H3r4kI0etzHcl2mzBC/7jetyJUExxXi/KvDMUb9KLRaEaMIR+qFo2omvZI+7d1usoS52p+MI2FwDImZJlGpT4LZ2eHLgvr9gLjW/DTFKkUBPu9QSGG+mYmj3RI41JsO0vMgzBPGjvsFJRSkdh41V9LH/xwq/nfTqgzhS1svXXOw7Z2FZOBeigKAoZ+HWxQUGbeKSGthxX9oYiO21xW7W6zwv9m4U9X7/WUJrjGCR/1d10fcqakvcs5UTR77vK8VrKNRM3WwuMP/s3eBRj8vk+6mhrNh5r2Ya+7CgiN6D1sq0T1ATkjnvVU5uaehqpSXOgtZ+VWTDnBltDBJ4eEazVuNEmhYLRsZywL/JjvRGzdlQczQel/VDHqINpTFkfW/x6Nm9289+Xadk50AY5gIr4Z93p111aY+JA9ioyD6EM9ylntFmNaL+6hLnPvW2h0kKiwYwmnYlDGsAhJ0OctzNLbngdKvseYY969DqqHsuNhQspd+m7Ah/CRL2Jc4YuV53Lrpc70i5BsQhfiPH1HApYYoAAALA",
    "x-s": "XYS_2UQhPsHCH0c1PUhMHjIj2erjwjQhyoPTqBPT49pjHjIj2eHjwjQgynEDJ74AHjIj2ePjwjQTJdPIPAZlg94aGLTl4gpjyFEE8Mm1PgQbzemk8e48aA4FGgQawepnzB4x2bSo/rDUy0b0+FDF8o8MLnldafF6+r4cLgSIpnbMnb+o+9QAa0pjyr4HzF87zDq9JnRQq/89L7G9paVhGMpVLFSpzp+82db/87q7qpG3+A+mPrkHaMY/aSYP4nSePbz+c9EIqMQCLDkcpnbLP9I78LT/Jfznnfl0yLLIaSQQyAmOarEaLSz+GURTcFTM4F8tLAp6y7+Pq7pkJrzQpjHVHdWFH0ijJ9Qx8n+FHdF=",
    "x-s-common": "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",
    "x-t": "1778292494051",
    "x-xray-traceid": "cf053f076287edde5065a4d52d0c1ad6",
    "xy-direction": "35"
}

def get_base_headers():
    """
    获取基础请求头的副本
    
    Returns:
        dict: 基础请求头字典的深拷贝
    """
    return BASE_HEADERS.copy()


def get_headers_with_signature(base_headers, signature):
    """
    在基础请求头上添加签名信息
    
    Args:
        base_headers: 基础请求头字典
        signature: 签名字典，包含 'X-s' 和 'X-t'
    
    Returns:
        dict: 包含签名的完整请求头
    """
    headers = base_headers.copy()
    if signature:
        headers['x-s'] = signature['X-s']
        headers['x-t'] = str(signature['X-t'])
    return headers
