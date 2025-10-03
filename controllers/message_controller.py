from models.message import Message
from controllers.user_controller import user_controller


class MessageController:
    def send_message(self, receiver_id, content):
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
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        messages = Message.get_chat_history(current_user.id, friend_id, limit)
        
        # 标记消息为已读
        Message.mark_as_read(current_user.id, friend_id)
        
        return True, "", messages
    
    def get_unread_count(self, friend_id=None):
        current_user = user_controller.get_current_user()
        if not current_user:
            return 0
        
        return Message.get_unread_count(current_user.id, friend_id)
    
    def get_recent_conversations(self):
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        conversations = Message.get_recent_conversations(current_user.id)
        return True, "", conversations

# 创建全局消息控制器实例
message_controller = MessageController()

