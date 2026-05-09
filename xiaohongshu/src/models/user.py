"""
用户数据模型
"""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class UserInfo:
    """用户基本信息"""
    user_id: str = ""
    red_id: str = ""
    user_name: str = ""
    xsec_token: str = ""
    title: str = ""
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'user_id': self.user_id,
            'red_id': self.red_id,
            'user_name': self.user_name,
            'xsec_token': self.xsec_token,
            'title': self.title
        }


@dataclass
class UserProfile:
    """用户详细资料"""
    address: str = ""
    user_desc: str = ""
    gender: str = ""
    red_id: str = ""
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'address': self.address,
            'user_desc': self.user_desc,
            'gender': self.gender,
            'red_id': self.red_id
        }


@dataclass
class User:
    """完整用户信息（合并基本信息和详细资料）"""
    user_id: str = ""
    user_name: str = ""
    red_id: str = ""
    token: str = ""
    address: str = ""
    user_desc: str = ""
    gender: str = ""
    user_url: str = ""
    
    @classmethod
    def from_api_response(cls, user_info: UserInfo, profile_info: UserProfile) -> 'User':
        """从 API 响应创建用户对象"""
        return cls(
            user_id=user_info.user_id,
            user_name=user_info.user_name or user_info.title,
            red_id=user_info.red_id,
            token=user_info.xsec_token,
            address=profile_info.address,
            user_desc=profile_info.user_desc,
            gender=profile_info.gender,
            user_url=f"https://www.xiaohongshu.com/user/profile/{user_info.user_id}?xsec_token={user_info.xsec_token}"
        )
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'user_id': self.user_id,
            'user_name': self.user_name,
            'red_id': self.red_id,
            'token': self.token,
            'address': self.address,
            'user_desc': self.user_desc,
            'gender': self.gender,
            'user_url': self.user_url
        }


@dataclass
class OneboxUser:
    """Onebox 接口返回的用户信息"""
    id: str = ""
    red_id: str = ""
    title: str = ""
    xsec_token: str = ""
    type: str = "user"
    
    @classmethod
    def from_dict(cls, data: dict) -> 'OneboxUser':
        """从字典创建对象"""
        return cls(
            id=data.get('id', ''),
            red_id=data.get('red_id', ''),
            title=data.get('title', ''),
            xsec_token=data.get('xsec_token', '')
        )
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'id': self.id,
            'red_id': self.red_id,
            'title': self.title,
            'xsec_token': self.xsec_token,
            'type': self.type
        }
