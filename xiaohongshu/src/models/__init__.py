"""
数据模型
定义数据结构
"""
from .note import Note, NoteItem, NoteDetail
from .user import User, UserInfo, UserProfile, OneboxUser
from .comment import Comment, CommentUserInfo, CommentPage

__all__ = [
    # 笔记相关
    'Note',
    'NoteItem',
    'NoteDetail',
    # 用户相关
    'User',
    'UserInfo',
    'UserProfile',
    'OneboxUser',
    # 评论相关
    'Comment',
    'CommentUserInfo',
    'CommentPage'
]
