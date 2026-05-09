#coding:utf-8
import sys
from pathlib import Path

from xiaohongshu.src.services import SFTPUploaderService

# 把「包含 xiaohongshu 包的那一层目录」加入 Python 路径（须用 resolve，否则在 Linux 下
# 直接 `python3 xhs.py` 时 __file__ 可能为相对路径，parent.parent 会错）
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import datetime
import json
import os

import pandas as pd
import requests
from bs4 import BeautifulSoup

from xiaohongshu.src.utils.file_utils import FileNameUtil
from xiaohongshu.src.api.comment import CommentAPI
from xiaohongshu.src.api.feed import FeedAPI
from xiaohongshu.src.api.onebox import OneboxAPI
from xiaohongshu.src.api.user_posted import UserPostedAPI
from xiaohongshu.src.core.cookie_manager import setup_for_requests
from xiaohongshu.src.utils.video_utils import download_image_toBase64, download_video, get_video_extension
from xiaohongshu.src.utils.logger import get_logger

# 常量定义
# 初始化日志
logger = get_logger(__name__)

class LoginExpiredError(RuntimeError):
    """小红书 API 返回会话失效（如 code=-100），需重新从浏览器导出 cookies。"""

"""获取搜索请求头"""
def get_search_headers():
    return {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'zh-CN,zh;q=0.9',
        'priority': 'u=0, i',
        'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'none',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
    }

"""采集用户基本信息（使用 ApiOnebox 接口）"""
def collect_user_info(keyword):
    try:
        # 使用 ApiOnebox 获取博主信息
        api_onebox = OneboxAPI()
        result = api_onebox.fetch(keyword=keyword, verbose=False)

        if isinstance(result, dict) and result.get('code') == -100:
            logger.error(
                "小红书接口判定「登录已过期」(code=-100)。文件里虽有 cookies，"
                "但服务端已不再承认该会话；请在浏览器登录 xiaohongshu.com 后重新导出 "
                "src/credentials/cookies.requests.json，再运行本程序。"
            )
            raise LoginExpiredError(result.get('msg', '登录已过期'))

        if not result or not result.get('success'):
            logger.warning(f"关键词 '{keyword}' 未找到用户信息：返回 json:{result}")
            return False
        
        # 提取用户信息（新格式：data.onebox_list[0].user_one_box）
        data = result.get('data', {})
        onebox_list = data.get('onebox_list', [])
        
        if not onebox_list or len(onebox_list) == 0:
            logger.warning(f"关键词 '{keyword}' onebox_list 为空")
            return False
        
        # 获取第一个 user 类型的 onebox
        user_one_box = None
        for item in onebox_list:
            if item.get('type') == 'user':
                user_one_box = item.get('user_one_box', {})
                break
        if not user_one_box:
            logger.warning(f"关键词 '{keyword}' 未找到 user 类型的 onebox")
            return False
        user_id = user_one_box.get('id', '')
        red_id = user_one_box.get('red_id', '')
        user_name = user_one_box.get('title', '')
        xsec_token = user_one_box.get('xsec_token', '')
        if not all([user_id, red_id, user_name, xsec_token]):
            logger.warning(f"关键词 '{keyword}' 未找到完整用户信息：{user_one_box}")
            return False
        return {
            'user_id': user_id,
            'user_name': user_name,
            'red_id': red_id,
            'token': xsec_token
        }
    except Exception as e:
        logger.error(f"采集用户信息失败：{e}")
        return False

"""解析用户详细资料"""
def parse_user_profile(user_info):
    try:
        headers = get_search_headers()
        params = {
            'xsec_token': user_info['token'],
            'xsec_source': 'pc_search',
        }
        # 使用全局配置字典 cookies (适合request)
        cookies = setup_for_requests()
        url = f"https://www.xiaohongshu.com/user/profile/{user_info['user_id']}?xsec_token={user_info['token']}"
        response = requests.get(url, params=params, cookies=cookies, headers=headers)
        soup = BeautifulSoup(response.text, 'lxml')
        # 解析地址信息
        address = ""
        user_redId = ""
        ip_tags = soup.find(class_='user-redId')
        if ip_tags:
            for tag in ip_tags:
                user_redId = tag.text.split("：")[-1].strip()
        ip_tags = soup.find(class_='user-IP')
        if ip_tags:
            for tag in ip_tags:
                address = tag.text.split("：")[-1].strip()
        # 解析描述信息
        user_desc = ""
        desc_tag = soup.find(class_='user-desc')
        if desc_tag:
            for tag in desc_tag:
                user_desc = tag.text
        # 解析性别信息
        gender = ""
        use_tag = soup.select_one('div.gender > svg > use')
        if use_tag:
            gender_value = use_tag.get('xlink:href')
            if gender_value == '#female':
                gender = '女'
            elif gender_value == '#male':
                gender = '男'
        return {
            'address': address,
            'user_desc': user_desc,
            'gender': gender,
            'red_id': user_redId
        }
    except Exception as e:
        logger.error(f"解析用户资料失败：{e}")
        return {'address': '', 'user_desc': '', 'gender': ''}

"""处理单个关键词的完整流程"""
def process_keyword(keyword):
    logger.info(f"开始处理关键词：{keyword}")
    # 1. 采集用户信息（使用 ApiOnebox 替换原 collect_user_info）
    user_info = collect_user_info(keyword)
    if not user_info:
        logger.warning(f"关键词 '{keyword}' 未找到用户信息，跳过")
        return False, None, [], []
    # 2. 解析用户资料
    profile_info = parse_user_profile(user_info)
    if not profile_info:
        logger.warning(f"关键词 '{keyword}' 未找到用户资料，跳过")
        return False, None, [], []
    # 合并两个字典
    user_info_combined = {**user_info, **profile_info}
    # 3. 分页采集笔记列表，每页立即处理详情和评论并保存
    user_post_list, user_post_json = collect_user_notes_with_pagination(user_info_combined)
    logger.info(f"关键词 '{keyword}' 处理完成")
    return True, user_info_combined, user_post_list, user_post_json

"""分页采集用户笔记列表，每页采集完成后立即处理详情和评论"""
def collect_user_notes_with_pagination(user_info):
    try:
        user_post_list = []
        user_post_json = []
        page_count = 0  # 分页计数器
        # 定义回调函数，每页数据获取后立即处理
        def process_page_callback(page_notes):
            """处理单页笔记的回调函数"""
            nonlocal page_count
            page_count += 1
            logger.info(f"第 {page_count} 页：获取到 {len(page_notes)} 条笔记，开始处理详情和评论")
            process_notes_page(user_info, page_notes, page_count)
        # 使用 ApiUserPosted 的递归分页逻辑，传入回调函数
        user_post_list, user_post_json = UserPostedAPI().list_flow(
            user_id=user_info['user_id'], xsec_token=user_info['token'], cursor='692fec64000000001b02450d', user_post_list=user_post_list,
            user_post_json=user_post_json, callback=process_page_callback)
        logger.info(f"总共处理了 {page_count} 页数据")
        return user_post_list, user_post_json
    except Exception as e:
        logger.error(f"采集用户笔记失败：{e}")
        return [], []

"""处理一页笔记数据，采集详情和评论并保存"""
def process_notes_page(user_info, note_list, page_count):
    for index, note_item in enumerate(note_list):
        note_id = note_item[0]
        note_token = note_item[1]
        try:
            logger.info(f"第 {page_count} 页，正在处理笔记 {index + 1}/{len(note_list)}: {note_id}")
            # 采集笔记详情（使用 ApiFeed.detail_flow 替换 Get_detail_Analyzer）
            detail_list = FeedAPI().detail_flow(red_id=user_info['red_id'], note_id=note_id, xsec_token_list=note_token
            )
            # 采集评论（使用 ApiCommentPage.Comment_flow 替换 Get_Comment_Analyzer）
            comment_list = CommentAPI().Comment_flow(note_id=note_id, xsec_token_list=note_token, user_id=user_info['user_id'])
            # 构建单个笔记的完整数据
            note_data = build_single_note_json(user_info, note_item, detail_list, comment_list)
            # 转换时间戳为 datetime 对象
            # note_update_time = (note_data['note_update_time']/1000)
            # 将时间戳转换为 datetime 对象
            # dt_object = datetime.datetime.fromtimestamp(note_update_time)
            # 格式化 datetime 对象为 "%Y%m%d" 格式的字符串
            # note_update_time = dt_object.strftime("%Y%m%d")
            # 获取当前日期和时间
            now = datetime.datetime.now()
            # 计算前一天的日期
            previous_day = now - datetime.timedelta(days=1)
            # 格式化前一天的日期
            previous_date = previous_day.strftime("%Y%m%d")
            # if note_update_time == previous_date:
            if 1 == 1:
                red_id = FileNameUtil.sanitize_filename(note_data['red_id'])
                json_save_path = f"{previous_date}/{red_id}/json_data/{note_id}.json"
                note_type = note_data.get('type')
                if note_type is not False and 'normal' in note_type:
                    # 下载图片
                    download_image_toBase64(note_data)
                elif 'video' in note_type:
                    red_id = note_data.get('red_id')
                    video_url = note_data.get('video_url')
                    master_url = video_url.split(",")
                    if master_url is not False and len(master_url) > 0:
                        video_extensions = get_video_extension(master_url[0])
                        red_id = FileNameUtil.sanitize_filename(red_id)
                        video_save_path = f"{previous_date}/{red_id}/video_data/{note_id}{video_extensions}";
                        # 下载视频
                        # download_video(master_url[0], video_save_path)
                # 以笔记 ID 为文件名保存 json 格式数据
                save_note_to_json(json_save_path, note_data)

        except Exception as e:
            logger.error(f"第 {page_count} 页，采集笔记 {note_id} 详情失败：{e}")
            continue  # 继续处理下一条笔记

"""构建单个笔记的 JSON 数据"""
def build_single_note_json(user_info, note_item, detail_list, comment_list):
    note_json = {
        'note_url': note_item[2] if len(note_item) > 0 else '',
        'type': note_item[3] if len(note_item) > 0 else '',
        'display_title': note_item[4] if len(note_item) > 0 else '',
        'name': user_info['user_name'],
        'user_url': f"https://www.xiaohongshu.com/user/profile/{user_info['user_id']}?xsec_token={user_info['token']}",
        'red_id': user_info['red_id'],
        'gender': user_info['gender'],
        'address': user_info['address'],
        'user_desc': user_info['user_desc']
    }

    # 添加笔记详情
    if detail_list:
        for detail_item in detail_list:
            note_json.update({
                'at_user_list': ','.join(detail_item[0]),
                'desc': ','.join(detail_item[1]),
                'tag_list': ','.join(detail_item[2]),
                'image_url': ','.join(detail_item[3]),
                'image_url_base64': ','.join(detail_item[4]),
                'video_url': ','.join(detail_item[5]),
                'note_update_time': detail_item[6][0] if len(detail_item[6]) > 0 else ''
            })

    # 添加评论信息
    if comment_list:
        comment_contents = [comment[0] for comment in comment_list]
        note_json['comment_content'] = ','.join(comment_contents)
    else:
        note_json['comment_content'] = ''

    return note_json

"""以笔记 ID 为文件名保存 JSON 数据"""
def save_note_to_json(json_save_path, note_data):
    try:
        # 获取保存路径的文件夹部分
        save_dir = os.path.dirname(json_save_path)
        # 检查文件夹是否存在，不存在则创建
        if not os.path.exists(save_dir):
            try:
                os.makedirs(save_dir)
                logger.info(f"已成功创建文件夹：{save_dir}")
            except OSError as e:
                logger.info(f"创建文件夹时出错：{e}")
                return
        with open(json_save_path, 'w', encoding='utf-8') as f:
            json.dump(note_data, f, ensure_ascii=False, indent=2)
        logger.info(f"笔记数据已保存到 {json_save_path}")
    except Exception as e:
        logger.error(f"保存笔记 {note_data['note_url']} 数据失败：{e}")

def SFTPUpload(user_info, user_post_list):
    # 配置连接信息
    SFTP_HOST = "10.187.171.25"
    SFTP_USER = "sftp_user_tenant"
    SFTP_PASSWORD = "0M+qQkQY1QQ="  # 或使用私钥
    SFTP_PORT = 22222
    RED_ID = FileNameUtil.sanitize_filename(user_info['red_id'])
    # 获取当前日期和时间
    now = datetime.datetime.now()
    # 计算前一天的日期
    previous_day = now - datetime.timedelta(days=1)
    # 格式化前一天的日期
    BILLING_PERIOD = previous_day.strftime("%Y%m%d") # 账期
    LOCAL_BASE_DIR = "."  # 本地基础目录
    try:
        with SFTPUploaderService(
                host=SFTP_HOST,
                username=SFTP_USER,
                password=SFTP_PASSWORD,
                port=SFTP_PORT
        ) as uploader:
            success = uploader.upload_red_data(
                billing_period=BILLING_PERIOD,
                red_id=RED_ID,
                local_base_dir=LOCAL_BASE_DIR
            )
            if success:
                uploader.logger.info("✅ 所有存在的数据目录均上传成功!")
            else:
                uploader.logger.warning("⚠️ 部分数据上传失败，请检查日志")
    except Exception as e:
        uploader.logger.error(f"❌ 执行上传失败：{str(e)}", exc_info=True)

"""主函数"""
def main():
    # 获取项目根目录
    project_root = Path(__file__).resolve().parent.parent
    
    # 优先加载 src/credentials/cookies.requests.json（与 ApiOnebox 等 requests 共用同一缓存）
    init_cookies = setup_for_requests()

    folder = project_root / 'src' / 'data' / 'influencers' / '小红书达人列表202507'
    
    # 检查文件夹是否存在
    if not folder.exists():
        logger.error(f"文件夹不存在: {folder}")
        logger.info("请创建文件夹并放入达人列表 CSV 文件")
        return
    
    file_ids = []
    for filename in os.listdir(folder):
        if filename.endswith('.csv'):
            # 去掉前缀和后缀
            if filename.startswith('达人列表_') and filename.endswith('.csv'):
                file_id = filename[len('达人列表_'):-len('.csv')]
                file_ids.append(file_id)
            file_path = os.path.join(folder, filename)
            df = pd.read_csv(file_path)
            logger.info(f"读取达人列表 excel: \n {file_path}")
            # 如果没有"已采集"列，先加上
            if '已采集' not in df.columns:
                df['已采集'] = False
            for idx, row in df.iterrows():
                if row['已采集']:
                    continue  # 跳过已采集
                name_keyword = row['达人名称']
                try:
                    flag, user_info, user_post_list, user_post_json = process_keyword(name_keyword)
                except LoginExpiredError:
                    logger.error("已中止：请先更新 cookies 后再继续批量采集。")
                    return
                # 数据采集
                if flag:
                    # 采集完成 sftp 上报
                    SFTPUpload(user_info, user_post_list)
                    df.at[idx, '已采集'] = True
                    # 采集完成写出标记信息
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')
                else:
                    df.at[idx, '已采集'] = False
                    # 采集完成写出标记信息
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')

if __name__ == "__main__":
    main()
