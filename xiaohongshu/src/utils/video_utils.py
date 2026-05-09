import base64
import os
import requests
from .logger import get_logger

# 初始化日志
logger = get_logger(__name__)

def get_video_extension(url):
    video_extensions = ['.mp4', '.avi', '.mov', '.flv', '.mkv', '.webm', '.wmv', '.mpeg', '.mpg', '.3gp']
    # 找到最后一个'/'之后的部分
    filename = url.split('/')[-1]
    # 分割文件名和参数
    filename = filename.split('?')[0]
    # 获取扩展名
    ext = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
    return ext if ext in video_extensions else None

def download_video(url, save_path,proxies=None):
    # 获取保存路径的文件夹部分
    save_dir = os.path.dirname(save_path)
    # 检查文件夹是否存在，不存在则创建
    if not os.path.exists(save_dir):
        try:
            os.makedirs(save_dir)
            logger.info(f"已成功创建文件夹: {save_dir}")
        except OSError as e:
            logger.info(f"创建文件夹时出错: {e}")
            return
    response = requests.get(url, stream=True, proxies=proxies)
    if response.status_code == 200:
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=16384):
                if chunk:
                    f.write(chunk)
        logger.info(f"视频已成功下载到 {save_path}")
    else:
        logger.info(f"视频请求失败，状态码: {response.status_code}")

def download_image_toBase64(note_detail_list,proxies=None):
    image_url_list = note_detail_list.get('image_url').split(',');
    base64_list = []
    if image_url_list is not False and len(image_url_list) > 0:
        for index, item in enumerate(image_url_list):
            # 发送请求获取图片数据
            response = requests.get(item,proxies=proxies)
            if response.status_code == 200:
                # 将图片数据编码为Base64
                image_base64 = base64.b64encode(response.content).decode('utf-8')
                base64_list.append(image_base64)
                logger.info(f" 第{index+1}张image下载转成Base64编码")
            else:
                logger.info(f" 第{index+1}张image请求失败, 状态码: {response.status_code}, 图片URL: {item}")
    else:
        logger.info(f"未获取到图片URL")
    # 合并Base64编码后的图片URL字符串 ,号分割
    note_detail_list['image_url_base64'] = ','.join(base64_list)
