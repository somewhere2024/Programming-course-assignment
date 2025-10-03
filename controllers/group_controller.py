from models.group import Group, GroupMember, GroupMessage
from controllers.user_controller import user_controller


class GroupController:
    def create_group(self, group_name, description=None, max_members=500):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", None
        
        # 验证群组名称
        if not group_name or len(group_name.strip()) == 0:
            return False, "群组名称不能为空", None
        
        if len(group_name) > 50:
            return False, "群组名称不能超过50个字符", None
        
        # 创建群组
        group_id = Group.create(group_name, current_user.id, description, max_members)
        
        if group_id:
            return True, "群组创建成功", group_id
        else:
            return False, "创建群组失败", None
    
    def get_my_groups(self):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        groups = Group.get_user_groups(current_user.id)
        return True, "", groups
    
    def get_group_info(self, group_id):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", None
        
        # 检查是否是群成员
        if not GroupMember.is_member(group_id, current_user.id):
            return False, "你不是该群成员", None
        
        group_info = Group.get_by_id(group_id)
        if group_info:
            return True, "", group_info
        else:
            return False, "群组不存在", None
    
    def add_member(self, group_id, user_id):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        # 检查当前用户是否有权限（群主或管理员）
        role = GroupMember.get_role(group_id, current_user.id)
        if role is None:
            return False, "你不是该群成员"
        if role == 0:
            return False, "只有群主和管理员可以添加成员"
        
        # 添加成员
        if GroupMember.add_member(group_id, user_id):
            return True, "成员添加成功"
        else:
            return False, "添加成员失败（可能已经是成员或群已满）"
    
    def remove_member(self, group_id, user_id):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        # 检查权限
        role = GroupMember.get_role(group_id, current_user.id)
        if role is None:
            return False, "你不是该群成员"
        if role == 0:
            return False, "只有群主和管理员可以移除成员"
        
        # 移除成员
        if GroupMember.remove_member(group_id, user_id):
            return True, "成员已移除"
        else:
            return False, "移除成员失败"
    
    def quit_group(self, group_id):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        # 检查是否是群主
        role = GroupMember.get_role(group_id, current_user.id)
        if role == 2:
            return False, "群主不能退出群组，请先转让群主或解散群组"
        
        # 退出群组
        if GroupMember.remove_member(group_id, current_user.id):
            return True, "已退出群组"
        else:
            return False, "退出群组失败"
    
    def dissolve_group(self, group_id):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        # 检查是否是群主
        role = GroupMember.get_role(group_id, current_user.id)
        if role != 2:
            return False, "只有群主可以解散群组"
        
        # 解散群组
        if Group.delete_group(group_id):
            return True, "群组已解散"
        else:
            return False, "解散群组失败"
    
    def get_members(self, group_id):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        # 检查是否是群成员
        if not GroupMember.is_member(group_id, current_user.id):
            return False, "你不是该群成员", []
        
        members = GroupMember.get_members(group_id)
        return True, "", members
    
    def send_message(self, group_id, content):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", None
        
        # 检查是否是群成员
        if not GroupMember.is_member(group_id, current_user.id):
            return False, "你不是该群成员", None
        
        if not content or len(content.strip()) == 0:
            return False, "消息内容不能为空", None
        
        # 发送消息
        message_id = GroupMessage.send_message(group_id, current_user.id, content)
        
        if message_id:
            return True, "发送成功", message_id
        else:
            return False, "发送失败", None
    
    def get_messages(self, group_id, limit=50):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        # 检查是否是群成员
        if not GroupMember.is_member(group_id, current_user.id):
            return False, "你不是该群成员", []
        
        messages = GroupMessage.get_messages(group_id, limit)
        return True, "", messages
    
    def update_group(self, group_id, group_name=None, description=None):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        # 检查权限
        role = GroupMember.get_role(group_id, current_user.id)
        if role is None:
            return False, "你不是该群成员"
        if role == 0:
            return False, "只有群主和管理员可以修改群信息"
        
        # 更新群组
        if Group.update_group(group_id, group_name, description):
            return True, "群组信息已更新"
        else:
            return False, "更新失败"
    
    def search_groups(self, keyword):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        if not keyword or len(keyword.strip()) == 0:
            return False, "搜索关键词不能为空", []
        
        groups = Group.search_groups(keyword)
        return True, f"找到 {len(groups)} 个群组", groups

group_controller = GroupController()

