"""
笔记数据模型
"""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class NoteItem:
    """笔记基本信息（来自用户笔记列表）"""
    note_id: str = ""
    xsec_token: str = ""
    note_url: str = ""
    note_type: str = ""  # normal, video
    display_title: str = ""
    
    @classmethod
    def from_dict(cls, data: dict) -> 'NoteItem':
        """从字典创建对象"""
        return cls(
            note_id=data.get('note_id', ''),
            xsec_token=data.get('xsec_token', ''),
            note_type=data.get('type', ''),
            display_title=data.get('display_title', '')
        )
    
    def to_list(self) -> list:
        """转换为列表格式（兼容旧版接口）"""
        return [self.note_id, self.xsec_token, self.note_url, self.note_type, self.display_title]
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'note_id': self.note_id,
            'xsec_token': self.xsec_token,
            'note_url': self.note_url,
            'type': self.note_type,
            'display_title': self.display_title
        }


@dataclass
class NoteDetail:
    """笔记详细信息"""
    at_user_list: List[str] = field(default_factory=list)
    desc_list: List[str] = field(default_factory=list)
    tag_list: List[str] = field(default_factory=list)
    image_urls: List[str] = field(default_factory=list)
    image_base64: List[str] = field(default_factory=list)
    video_urls: List[str] = field(default_factory=list)
    note_update_time: int = 0
    
    def to_list(self) -> list:
        """转换为列表格式（兼容旧版接口）"""
        return [
            self.at_user_list,
            self.desc_list,
            self.tag_list,
            self.image_urls,
            self.image_base64,
            self.video_urls,
            [self.note_update_time] if self.note_update_time else []
        ]
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'at_user_list': ','.join(self.at_user_list),
            'desc': ','.join(self.desc_list),
            'tag_list': ','.join(self.tag_list),
            'image_url': ','.join(self.image_urls),
            'image_url_base64': ','.join(self.image_base64),
            'video_url': ','.join(self.video_urls),
            'note_update_time': self.note_update_time
        }


@dataclass
class Note:
    """完整笔记信息（合并基本信息、详情和评论）"""
    note_url: str = ""
    type: str = ""
    display_title: str = ""
    name: str = ""  # 博主名称
    user_url: str = ""
    red_id: str = ""
    gender: str = ""
    address: str = ""
    user_desc: str = ""
    
    # 笔记详情
    at_user_list: str = ""
    desc: str = ""
    tag_list: str = ""
    image_url: str = ""
    image_url_base64: str = ""
    video_url: str = ""
    note_update_time: int = 0
    
    # 评论信息
    comment_content: str = ""
    
    @classmethod
    def build_from_components(cls, user_info: dict, note_item: list, 
                             detail_list: list = None, comment_list: list = None) -> 'Note':
        """
        从多个组件构建完整的笔记对象
        
        Args:
            user_info: 用户信息字典
            note_item: 笔记基本项列表 [note_id, xsec_token, note_url, type, display_title]
            detail_list: 笔记详情列表
            comment_list: 评论列表
            
        Returns:
            Note 对象
        """
        note = cls(
            note_url=note_item[2] if len(note_item) > 2 else '',
            type=note_item[3] if len(note_item) > 3 else '',
            display_title=note_item[4] if len(note_item) > 4 else '',
            name=user_info.get('user_name', ''),
            user_url=f"https://www.xiaohongshu.com/user/profile/{user_info.get('user_id', '')}?xsec_token={user_info.get('token', '')}",
            red_id=user_info.get('red_id', ''),
            gender=user_info.get('gender', ''),
            address=user_info.get('address', ''),
            user_desc=user_info.get('user_desc', '')
        )
        
        # 添加笔记详情
        if detail_list:
            for detail_item in detail_list:
                note.at_user_list = ','.join(detail_item[0]) if detail_item[0] else ''
                note.desc = ','.join(detail_item[1]) if detail_item[1] else ''
                note.tag_list = ','.join(detail_item[2]) if detail_item[2] else ''
                note.image_url = ','.join(detail_item[3]) if detail_item[3] else ''
                note.image_url_base64 = ','.join(detail_item[4]) if detail_item[4] else ''
                note.video_url = ','.join(detail_item[5]) if detail_item[5] else ''
                note.note_update_time = detail_item[6][0] if detail_item[6] and len(detail_item[6]) > 0 else 0
        
        # 添加评论信息
        if comment_list:
            comment_contents = [comment[0] for comment in comment_list if comment]
            note.comment_content = ','.join(comment_contents)
        else:
            note.comment_content = ''
        
        return note
    
    def to_dict(self) -> dict:
        """转换为字典（用于 JSON 保存）"""
        return {
            'note_url': self.note_url,
            'type': self.type,
            'display_title': self.display_title,
            'name': self.name,
            'user_url': self.user_url,
            'red_id': self.red_id,
            'gender': self.gender,
            'address': self.address,
            'user_desc': self.user_desc,
            'at_user_list': self.at_user_list,
            'desc': self.desc,
            'tag_list': self.tag_list,
            'image_url': self.image_url,
            'image_url_base64': self.image_url_base64,
            'video_url': self.video_url,
            'note_update_time': self.note_update_time,
            'comment_content': self.comment_content
        }
