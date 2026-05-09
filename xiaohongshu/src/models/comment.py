"""
评论数据模型
"""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class CommentUserInfo:
    """评论用户信息"""
    user_id: str = ""
    nickname: str = ""
    avatar: str = ""
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CommentUserInfo':
        """从字典创建对象"""
        if not data:
            return cls()
        return cls(
            user_id=data.get('user_id', ''),
            nickname=data.get('nickname', ''),
            avatar=data.get('avatar', '')
        )
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'user_id': self.user_id,
            'nickname': self.nickname,
            'avatar': self.avatar
        }


@dataclass
class Comment:
    """评论信息"""
    content: str = ""
    comment_id: str = ""
    create_time: int = 0
    like_count: int = 0
    user_info: CommentUserInfo = field(default_factory=CommentUserInfo)
    sub_comments: List['Comment'] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Comment':
        """从字典创建对象"""
        if not data:
            return cls()
        
        comment = cls(
            content=data.get('content', ''),
            comment_id=data.get('id', ''),
            create_time=data.get('create_time', 0),
            like_count=data.get('like_count', 0),
            user_info=CommentUserInfo.from_dict(data.get('user_info', {}))
        )
        
        # 处理子评论
        sub_comments_data = data.get('sub_comments', [])
        if sub_comments_data:
            comment.sub_comments = [cls.from_dict(sub) for sub in sub_comments_data]
        
        return comment
    
    def to_list(self) -> list:
        """转换为列表格式（兼容旧版接口）"""
        return [self.content]
    
    def to_dict(self) -> dict:
        """转换为字典"""
        result = {
            'content': self.content,
            'comment_id': self.comment_id,
            'create_time': self.create_time,
            'like_count': self.like_count,
            'user_info': self.user_info.to_dict()
        }
        
        if self.sub_comments:
            result['sub_comments'] = [sub.to_dict() for sub in self.sub_comments]
        
        return result


@dataclass
class CommentPage:
    """评论分页数据"""
    comments: List[Comment] = field(default_factory=list)
    cursor: str = ""
    has_more: bool = False
    total_count: int = 0
    
    @classmethod
    def from_api_response(cls, data: dict) -> 'CommentPage':
        """从 API 响应创建对象"""
        if not data:
            return cls()
        
        comments_data = data.get('comments', [])
        comments = [Comment.from_dict(c) for c in comments_data] if comments_data else []
        
        return cls(
            comments=comments,
            cursor=data.get('cursor', ''),
            has_more=data.get('has_more', False),
            total_count=len(comments)
        )
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'comments': [c.to_dict() for c in self.comments],
            'cursor': self.cursor,
            'has_more': self.has_more,
            'total_count': self.total_count
        }
