# -*- coding: utf-8 -*-
"""
消息控制器
"""

from models.message import Message
from controllers.user_controller import user_controller


class MessageController:
    """消息控制器类"""
    
    def send_message(self, receiver_id, content):
        """
        发送消息
        :return: (是否成功, 消息, 消息ID)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", None
        
        if not content or len(content.strip()) == 0:
            return False, "消息内容不能为空", None
        
        message_id = Message.send_message(current_user.id, receiver_id, content)
        if message_id:
            return True, "发送成功", message_id
        else:
            return False, "发送失败", None
    
    def get_chat_history(self, friend_id, limit=50):
        """
        获取聊天记录
        :return: (是否成功, 消息, 聊天记录)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        messages = Message.get_chat_history(current_user.id, friend_id, limit)
        
        # 标记消息为已读
        Message.mark_as_read(current_user.id, friend_id)
        
        return True, "", messages
    
    def get_unread_count(self, friend_id=None):
        """
        获取未读消息数量
        :return: 未读消息数
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return 0
        
        return Message.get_unread_count(current_user.id, friend_id)
    
    def get_recent_conversations(self):
        """
        获取最近会话列表
        :return: (是否成功, 消息, 会话列表)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        conversations = Message.get_recent_conversations(current_user.id)
        return True, "", conversations


# 创建全局消息控制器实例
message_controller = MessageController()

