"""
数据模型使用示例
展示如何使用 models 模块中的数据模型
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from xiaohongshu.src.models import User, UserInfo, UserProfile, Note, NoteItem, Comment


def example_user():
    """用户模型使用示例"""
    print("=" * 50)
    print("用户模型示例")
    print("=" * 50)
    
    # 创建用户基本信息
    user_info = UserInfo(
        user_id="59b62f1550c4b47fbfa368d9",
        red_id="papi酱",
        user_name="Papi酱",
        xsec_token="ABaNgpq7Wx-LYy1HlCZWtuNWgl_aZ1R05KWwwsB1bu1R0="
    )
    print(f"\n用户基本信息: {user_info.to_dict()}")
    
    # 创建用户详细资料
    profile_info = UserProfile(
        address="上海",
        user_desc="一个集美貌与才华于一身的女子",
        gender="女",
        red_id="papi酱"
    )
    print(f"用户详细资料: {profile_info.to_dict()}")
    
    # 合并为完整用户信息
    user = User.from_api_response(user_info, profile_info)
    print(f"完整用户信息: {user.to_dict()}")


def example_note():
    """笔记模型使用示例"""
    print("\n" + "=" * 50)
    print("笔记模型示例")
    print("=" * 50)
    
    # 创建笔记基本项
    note_item = NoteItem(
        note_id="69df51f1000000001d01f242",
        xsec_token="ABxYHhSOZe6pM62TjnTti_VZTRicpZmidud5OBcq59gS8=",
        note_type="video",
        display_title="我的视频笔记"
    )
    note_item.note_url = f"https://www.xiaohongshu.com/explore/{note_item.note_id}"
    print(f"\n笔记基本项: {note_item.to_dict()}")
    print(f"列表格式: {note_item.to_list()}")
    
    # 构建完整笔记（模拟从 API 获取的数据）
    user_info = {
        'user_id': '59b62f1550c4b47fbfa368d9',
        'user_name': 'Papi酱',
        'red_id': 'papi酱',
        'token': 'ABaNgpq7Wx-LYy1HlCZWtuNWgl_aZ1R05KWwwsB1bu1R0=',
        'gender': '女',
        'address': '上海',
        'user_desc': '一个集美貌与才华于一身的女子'
    }
    
    note_item_list = note_item.to_list()
    
    # 模拟详情数据
    detail_list = [
        [
            ['@用户1', '@用户2'],  # at_user_list
            ['这是笔记描述'],       # desc_list
            ['标签1', '标签2'],     # tag_list
            ['https://img1.jpg', 'https://img2.jpg'],  # image_urls
            [],                     # image_base64
            ['https://video.mp4'],  # video_urls
            [1234567890]           # note_update_time
        ]
    ]
    
    # 模拟评论数据
    comment_list = [['很好的内容'], ['赞']]
    
    # 构建完整笔记
    note = Note.build_from_components(
        user_info=user_info,
        note_item=note_item_list,
        detail_list=detail_list,
        comment_list=comment_list
    )
    
    print(f"\n完整笔记信息:")
    for key, value in note.to_dict().items():
        print(f"  {key}: {value}")


def example_comment():
    """评论模型使用示例"""
    print("\n" + "=" * 50)
    print("评论模型示例")
    print("=" * 50)
    
    # 创建评论
    comment = Comment(
        content="这是一条评论",
        comment_id="comment_123",
        create_time=1234567890,
        like_count=10
    )
    print(f"\n评论内容: {comment.to_dict()}")
    print(f"列表格式: {comment.to_list()}")


def main():
    """运行所有示例"""
    example_user()
    example_note()
    example_comment()
    
    print("\n" + "=" * 50)
    print("所有示例运行完成！")
    print("=" * 50)


if __name__ == '__main__':
    main()
