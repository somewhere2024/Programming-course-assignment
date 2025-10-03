# -*- coding: utf-8 -*-
"""
群组模型
"""

from database.connection import db


class Group:
    """群组类"""
    
    @staticmethod
    def create(group_name, owner_id, description=None, max_members=500):
        """
        创建群组
        :param group_name: 群组名称
        :param owner_id: 群主ID
        :param description: 群组描述
        :param max_members: 最大成员数
        :return: 群组ID，失败返回None
        """
        sql = """
            INSERT INTO `groups` (group_name, owner_id, description, max_members)
            VALUES (%s, %s, %s, %s)
        """
        result = db.execute_update(sql, (group_name, owner_id, description, max_members))
        
        if result:
            group_id = db.get_last_insert_id()
            # 自动添加群主为成员（角色为2-群主）
            GroupMember.add_member(group_id, owner_id, role=2)
            return group_id
        return None
    
    @staticmethod
    def get_by_id(group_id):
        """
        根据ID查询群组
        :param group_id: 群组ID
        :return: 群组信息字典或None
        """
        sql = """
            SELECT g.*, u.nickname as owner_nickname,
                   (SELECT COUNT(*) FROM group_members WHERE group_id = g.id) as member_count
            FROM `groups` g
            JOIN users u ON g.owner_id = u.id
            WHERE g.id = %s
        """
        return db.execute_query(sql, (group_id,), fetch_one=True)
    
    @staticmethod
    def get_user_groups(user_id):
        """
        获取用户加入的所有群组
        :param user_id: 用户ID
        :return: 群组列表
        """
        sql = """
            SELECT g.*, gm.role, gm.nickname as my_nickname,
                   u.nickname as owner_nickname,
                   (SELECT COUNT(*) FROM group_members WHERE group_id = g.id) as member_count,
                   (SELECT content FROM group_messages 
                    WHERE group_id = g.id 
                    ORDER BY created_at DESC LIMIT 1) as last_message,
                   (SELECT created_at FROM group_messages 
                    WHERE group_id = g.id 
                    ORDER BY created_at DESC LIMIT 1) as last_message_time
            FROM group_members gm
            JOIN `groups` g ON gm.group_id = g.id
            JOIN users u ON g.owner_id = u.id
            WHERE gm.user_id = %s
            ORDER BY g.updated_at DESC
        """
        results = db.execute_query(sql, (user_id,))
        return results if results else []
    
    @staticmethod
    def update_group(group_id, group_name=None, description=None):
        """
        更新群组信息
        :param group_id: 群组ID
        :param group_name: 新群名称
        :param description: 新描述
        :return: 是否成功
        """
        updates = []
        params = []
        
        if group_name:
            updates.append("group_name = %s")
            params.append(group_name)
        if description is not None:
            updates.append("description = %s")
            params.append(description)
        
        if not updates:
            return False
        
        params.append(group_id)
        sql = f"UPDATE `groups` SET {', '.join(updates)} WHERE id = %s"
        
        result = db.execute_update(sql, tuple(params))
        return result is not None
    
    @staticmethod
    def delete_group(group_id):
        """
        删除群组
        :param group_id: 群组ID
        :return: 是否成功
        """
        sql = "DELETE FROM `groups` WHERE id = %s"
        result = db.execute_update(sql, (group_id,))
        return result is not None
    
    @staticmethod
    def search_groups(keyword):
        """
        搜索群组
        :param keyword: 关键词
        :return: 群组列表
        """
        sql = """
            SELECT g.*, u.nickname as owner_nickname,
                   (SELECT COUNT(*) FROM group_members WHERE group_id = g.id) as member_count
            FROM `groups` g
            JOIN users u ON g.owner_id = u.id
            WHERE g.group_name LIKE %s OR g.description LIKE %s
            LIMIT 50
        """
        keyword_pattern = f"%{keyword}%"
        results = db.execute_query(sql, (keyword_pattern, keyword_pattern))
        return results if results else []


class GroupMember:
    """群成员类"""
    
    @staticmethod
    def add_member(group_id, user_id, role=0, nickname=None):
        """
        添加群成员
        :param group_id: 群组ID
        :param user_id: 用户ID
        :param role: 角色 (0普通成员 1管理员 2群主)
        :param nickname: 群昵称
        :return: 是否成功
        """
        # 检查是否已经是成员
        if GroupMember.is_member(group_id, user_id):
            return False
        
        # 检查群组是否已满
        sql_count = "SELECT COUNT(*) as count FROM group_members WHERE group_id = %s"
        result = db.execute_query(sql_count, (group_id,), fetch_one=True)
        
        sql_max = "SELECT max_members FROM `groups` WHERE id = %s"
        max_result = db.execute_query(sql_max, (group_id,), fetch_one=True)
        
        if result and max_result and result['count'] >= max_result['max_members']:
            return False
        
        sql = """
            INSERT INTO group_members (group_id, user_id, role, nickname)
            VALUES (%s, %s, %s, %s)
        """
        result = db.execute_update(sql, (group_id, user_id, role, nickname))
        
        # 发送系统消息
        if result:
            GroupMessage.send_system_message(group_id, user_id, "加入了群组")
        
        return result is not None
    
    @staticmethod
    def remove_member(group_id, user_id):
        """
        移除群成员
        :param group_id: 群组ID
        :param user_id: 用户ID
        :return: 是否成功
        """
        # 检查是否是群主（群主不能被移除）
        sql_check = """
            SELECT role FROM group_members 
            WHERE group_id = %s AND user_id = %s
        """
        member = db.execute_query(sql_check, (group_id, user_id), fetch_one=True)
        if member and member['role'] == 2:
            return False  # 群主不能被移除
        
        sql = "DELETE FROM group_members WHERE group_id = %s AND user_id = %s"
        result = db.execute_update(sql, (group_id, user_id))
        
        # 发送系统消息
        if result:
            GroupMessage.send_system_message(group_id, user_id, "退出了群组")
        
        return result is not None
    
    @staticmethod
    def get_members(group_id):
        """
        获取群成员列表
        :param group_id: 群组ID
        :return: 成员列表
        """
        sql = """
            SELECT gm.*, u.username, u.nickname as user_nickname, u.avatar, u.status
            FROM group_members gm
            JOIN users u ON gm.user_id = u.id
            WHERE gm.group_id = %s
            ORDER BY gm.role DESC, gm.joined_at
        """
        results = db.execute_query(sql, (group_id,))
        return results if results else []
    
    @staticmethod
    def is_member(group_id, user_id):
        """
        检查是否是群成员
        :param group_id: 群组ID
        :param user_id: 用户ID
        :return: 是否是成员
        """
        sql = "SELECT COUNT(*) as count FROM group_members WHERE group_id = %s AND user_id = %s"
        result = db.execute_query(sql, (group_id, user_id), fetch_one=True)
        return result and result['count'] > 0
    
    @staticmethod
    def get_role(group_id, user_id):
        """
        获取用户在群组中的角色
        :param group_id: 群组ID
        :param user_id: 用户ID
        :return: 角色 (0普通 1管理 2群主) 或 None
        """
        sql = "SELECT role FROM group_members WHERE group_id = %s AND user_id = %s"
        result = db.execute_query(sql, (group_id, user_id), fetch_one=True)
        return result['role'] if result else None
    
    @staticmethod
    def update_role(group_id, user_id, new_role):
        """
        更新成员角色
        :param group_id: 群组ID
        :param user_id: 用户ID
        :param new_role: 新角色
        :return: 是否成功
        """
        # 不能修改群主角色
        if new_role == 2:
            return False
        
        sql = "UPDATE group_members SET role = %s WHERE group_id = %s AND user_id = %s"
        result = db.execute_update(sql, (new_role, group_id, user_id))
        return result is not None


class GroupMessage:
    """群消息类"""
    
    @staticmethod
    def send_message(group_id, sender_id, content, msg_type=1):
        """
        发送群消息
        :param group_id: 群组ID
        :param sender_id: 发送者ID
        :param content: 消息内容
        :param msg_type: 消息类型 (1文本 2图片 3文件 4系统消息)
        :return: 消息ID，失败返回None
        """
        sql = """
            INSERT INTO group_messages (group_id, sender_id, content, msg_type)
            VALUES (%s, %s, %s, %s)
        """
        result = db.execute_update(sql, (group_id, sender_id, content, msg_type))
        
        if result:
            return db.get_last_insert_id()
        return None
    
    @staticmethod
    def send_system_message(group_id, user_id, action):
        """
        发送系统消息
        :param group_id: 群组ID
        :param user_id: 相关用户ID
        :param action: 动作描述
        :return: 消息ID
        """
        # 获取用户昵称
        sql_user = "SELECT nickname FROM users WHERE id = %s"
        user = db.execute_query(sql_user, (user_id,), fetch_one=True)
        nickname = user['nickname'] if user else "用户"
        
        content = f"{nickname} {action}"
        return GroupMessage.send_message(group_id, user_id, content, msg_type=4)
    
    @staticmethod
    def get_messages(group_id, limit=50):
        """
        获取群消息记录
        :param group_id: 群组ID
        :param limit: 获取数量
        :return: 消息列表
        """
        sql = """
            SELECT gm.*, u.nickname as sender_nickname, u.avatar
            FROM group_messages gm
            JOIN users u ON gm.sender_id = u.id
            WHERE gm.group_id = %s
            ORDER BY gm.created_at DESC
            LIMIT %s
        """
        results = db.execute_query(sql, (group_id, limit))
        
        # 反转顺序，让最早的消息在前面
        if results:
            return list(reversed(results))
        return []
    
    @staticmethod
    def get_message_count(group_id):
        """
        获取群消息总数
        :param group_id: 群组ID
        :return: 消息数量
        """
        sql = "SELECT COUNT(*) as count FROM group_messages WHERE group_id = %s"
        result = db.execute_query(sql, (group_id,), fetch_one=True)
        return result['count'] if result else 0

