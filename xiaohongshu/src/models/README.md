# 数据模型模块

本模块定义了小红书 API 接口返回的数据结构，使用 Python dataclass 实现类型安全的对象。

## 目录结构

```
models/
├── __init__.py      # 导出所有模型
├── user.py          # 用户相关模型
├── note.py          # 笔记相关模型
├── comment.py       # 评论相关模型
└── example.py       # 使用示例
```

## 模型分类

### 1. 用户模型 (user.py)

#### UserInfo
用户基本信息，来自 Onebox 接口。

```python
from src.models import UserInfo

user_info = UserInfo(
    user_id="59b62f1550c4b47fbfa368d9",
    red_id="papi酱",
    user_name="Papi酱",
    xsec_token="ABaNgpq7Wx-LYy1HlCZWtuNWgl_aZ1R05KWwwsB1bu1R0="
)
```

**字段说明：**
- `user_id`: 用户唯一 ID
- `red_id`: 小红书号
- `user_name`: 用户名称
- `xsec_token`: 安全令牌
- `title`: 标题（备选名称）

#### UserProfile
用户详细资料，从个人主页解析。

```python
from src.models import UserProfile

profile = UserProfile(
    address="上海",
    user_desc="一个集美貌与才华于一身的女子",
    gender="女",
    red_id="papi酱"
)
```

**字段说明：**
- `address`: IP 属地
- `user_desc`: 个人简介
- `gender`: 性别（男/女）
- `red_id`: 小红书号

#### User
完整用户信息，合并 UserInfo 和 UserProfile。

```python
from src.models import User, UserInfo, UserProfile

# 从 API 响应创建
user = User.from_api_response(user_info, profile_info)

# 转换为字典
user_dict = user.to_dict()
```

**字段说明：**
- 包含 UserInfo 和 UserProfile 的所有字段
- `token`: 安全令牌（同 xsec_token）
- `user_url`: 用户主页 URL（自动生成）

#### OneboxUser
Onebox 接口返回的用户信息。

```python
from src.models import OneboxUser

onebox_user = OneboxUser.from_dict(api_data)
```

### 2. 笔记模型 (note.py)

#### NoteItem
笔记基本信息，来自用户笔记列表接口。

```python
from src.models import NoteItem

note_item = NoteItem(
    note_id="69df51f1000000001d01f242",
    xsec_token="ABxYHhSOZe6pM62TjnTti_VZTRicpZmidud5OBcq59gS8=",
    note_type="video",
    display_title="我的视频笔记"
)

# 转换为列表格式（兼容旧版接口）
note_list = note_item.to_list()
# [note_id, xsec_token, note_url, type, display_title]
```

**字段说明：**
- `note_id`: 笔记唯一 ID
- `xsec_token`: 安全令牌
- `note_url`: 笔记 URL
- `note_type`: 笔记类型（normal/video）
- `display_title`: 显示标题

#### NoteDetail
笔记详细信息，来自 Feed 接口。

```python
from src.models import NoteDetail

detail = NoteDetail(
    at_user_list=["@用户1", "@用户2"],
    desc_list=["这是笔记描述"],
    tag_list=["标签1", "标签2"],
    image_urls=["https://img1.jpg"],
    video_urls=["https://video.mp4"],
    note_update_time=1234567890
)

# 转换为列表格式（兼容旧版接口）
detail_list = detail.to_list()
```

**字段说明：**
- `at_user_list`: @的用户列表
- `desc_list`: 描述文本列表
- `tag_list`: 标签列表
- `image_urls`: 图片 URL 列表
- `image_base64`: 图片 Base64 编码列表
- `video_urls`: 视频 URL 列表
- `note_update_time`: 更新时间戳

#### Note
完整笔记信息，合并基本信息、详情和评论。

```python
from src.models import Note

# 从多个组件构建
note = Note.build_from_components(
    user_info=user_info_dict,
    note_item=note_item_list,
    detail_list=detail_list,
    comment_list=comment_list
)

# 转换为字典（用于 JSON 保存）
note_dict = note.to_dict()
```

**字段说明：**
- 基础信息：`note_url`, `type`, `display_title`, `name`, `user_url`, `red_id`, `gender`, `address`, `user_desc`
- 笔记详情：`at_user_list`, `desc`, `tag_list`, `image_url`, `image_url_base64`, `video_url`, `note_update_time`
- 评论信息：`comment_content`

### 3. 评论模型 (comment.py)

#### CommentUserInfo
评论用户信息。

```python
from src.models import CommentUserInfo

comment_user = CommentUserInfo(
    user_id="user_123",
    nickname="用户名",
    avatar="https://avatar.jpg"
)
```

#### Comment
评论信息。

```python
from src.models import Comment

comment = Comment(
    content="这是一条评论",
    comment_id="comment_123",
    create_time=1234567890,
    like_count=10
)

# 转换为列表格式（兼容旧版接口）
comment_list = comment.to_list()
# [content]
```

**字段说明：**
- `content`: 评论内容
- `comment_id`: 评论 ID
- `create_time`: 创建时间戳
- `like_count`: 点赞数
- `user_info`: 评论用户信息（CommentUserInfo）
- `sub_comments`: 子评论列表

#### CommentPage
评论分页数据。

```python
from src.models import CommentPage

# 从 API 响应创建
comment_page = CommentPage.from_api_response(api_data)

# 转换为字典
page_dict = comment_page.to_dict()
```

**字段说明：**
- `comments`: 评论列表
- `cursor`: 游标（用于分页）
- `has_more`: 是否有更多评论
- `total_count`: 评论总数

## 使用示例

### 基本用法

```python
from src.models import User, Note, Comment

# 创建用户
user = User(
    user_id="123",
    user_name="测试用户",
    red_id="test_user"
)

# 转换为字典
user_dict = user.to_dict()
```

### 从 API 响应创建

```python
from src.models import UserInfo, UserProfile, User

# 模拟 API 响应
api_user_info = {
    'id': '59b62f1550c4b47fbfa368d9',
    'red_id': 'papi酱',
    'title': 'Papi酱',
    'xsec_token': 'ABaNgpq7Wx-LYy1HlCZWtuNWgl_aZ1R05KWwwsB1bu1R0='
}

api_profile = {
    'address': '上海',
    'user_desc': '一个集美貌与才华于一身的女子',
    'gender': '女'
}

# 创建对象
user_info = UserInfo(
    user_id=api_user_info['id'],
    red_id=api_user_info['red_id'],
    title=api_user_info['title'],
    xsec_token=api_user_info['xsec_token']
)

profile_info = UserProfile(
    address=api_profile['address'],
    user_desc=api_profile['user_desc'],
    gender=api_profile['gender']
)

# 合并为完整用户
user = User.from_api_response(user_info, profile_info)
```

### 运行示例代码

```bash
cd C:\Users\orzxlee\PyCharmMiscProject\xiaohongshu
python src/models/example.py
```

## 设计原则

1. **类型安全**：使用 dataclass 提供类型提示
2. **兼容性**：保留 `to_list()` 方法兼容旧版接口
3. **灵活性**：提供 `from_dict()` 和 `to_dict()` 方法方便序列化
4. **可扩展**：使用默认值和可选字段便于扩展

## 注意事项

1. 所有字段都有默认值（空字符串、0 或空列表），避免 None 值错误
2. `to_dict()` 方法用于 JSON 序列化，`to_list()` 方法用于兼容旧版数组格式
3. 使用 `@classmethod` 的 `from_dict()` 或 `from_api_response()` 方法从 API 响应创建对象
4. 跨平台兼容：所有路径处理使用 `pathlib.Path`

## 更新日志

- 2026-05-08: 初始版本，包含 User、Note、Comment 三大类模型
- 支持从 API 响应创建对象
- 支持转换为字典和列表格式
- 完整的类型提示和文档字符串
