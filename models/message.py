# -*- coding: utf-8 -*-
"""
消息模型
"""

from database.connection import db


class Message:
    """消息类"""
    
    @staticmethod
    def send_message(sender_id, receiver_id, content, msg_type=1):
        """
        发送消息
        :param sender_id: 发送者ID
        :param receiver_id: 接收者ID
        :param content: 消息内容
        :param msg_type: 消息类型 (1文本 2图片 3文件)
        :return: 消息ID，失败返回None
        """
        sql = """
            INSERT INTO messages (sender_id, receiver_id, content, msg_type)
            VALUES (%s, %s, %s, %s)
        """
        result = db.execute_update(sql, (sender_id, receiver_id, content, msg_type))
        
        if result:
            return db.get_last_insert_id()
        return None
    
    @staticmethod
    def get_chat_history(user_id, friend_id, limit=50):
        """
        获取聊天记录
        :param user_id: 用户ID
        :param friend_id: 好友ID
        :param limit: 获取数量
        :return: 消息列表
        """
        sql = """
            SELECT m.*, 
                   sender.nickname as sender_nickname,
                   receiver.nickname as receiver_nickname
            FROM messages m
            JOIN users sender ON m.sender_id = sender.id
            JOIN users receiver ON m.receiver_id = receiver.id
            WHERE (m.sender_id = %s AND m.receiver_id = %s)
               OR (m.sender_id = %s AND m.receiver_id = %s)
            ORDER BY m.created_at DESC
            LIMIT %s
        """
        results = db.execute_query(sql, (user_id, friend_id, friend_id, user_id, limit))
        
        # 反转顺序，让最早的消息在前面
        if results:
            return list(reversed(results))
        return []
    
    @staticmethod
    def mark_as_read(user_id, friend_id):
        """
        标记消息为已读
        :param user_id: 当前用户ID
        :param friend_id: 好友ID（发送者）
        :return: 是否成功
        """
        sql = """
            UPDATE messages 
            SET is_read = 1 
            WHERE sender_id = %s AND receiver_id = %s AND is_read = 0
        """
        result = db.execute_update(sql, (friend_id, user_id))
        return result is not None
    
    @staticmethod
    def get_unread_count(user_id, friend_id=None):
        """
        获取未读消息数量
        :param user_id: 用户ID
        :param friend_id: 好友ID（可选，不指定则返回所有未读消息数）
        :return: 未读消息数
        """
        if friend_id:
            sql = """
                SELECT COUNT(*) as count 
                FROM messages 
                WHERE receiver_id = %s AND sender_id = %s AND is_read = 0
            """
            result = db.execute_query(sql, (user_id, friend_id), fetch_one=True)
        else:
            sql = """
                SELECT COUNT(*) as count 
                FROM messages 
                WHERE receiver_id = %s AND is_read = 0
            """
            result = db.execute_query(sql, (user_id,), fetch_one=True)
        
        return result['count'] if result else 0
    
    @staticmethod
    def get_recent_conversations(user_id):
        """
        获取最近会话列表
        :param user_id: 用户ID
        :return: 会话列表
        """
        sql = """
            SELECT 
                CASE 
                    WHEN m.sender_id = %s THEN m.receiver_id
                    ELSE m.sender_id
                END as friend_id,
                u.username,
                u.nickname,
                u.avatar,
                u.status,
                m.content as last_message,
                m.created_at as last_time,
                (SELECT COUNT(*) 
                 FROM messages 
                 WHERE receiver_id = %s 
                   AND sender_id = CASE 
                       WHEN m.sender_id = %s THEN m.receiver_id
                       ELSE m.sender_id
                   END
                   AND is_read = 0
                ) as unread_count
            FROM messages m
            JOIN users u ON u.id = CASE 
                WHEN m.sender_id = %s THEN m.receiver_id
                ELSE m.sender_id
            END
            WHERE m.sender_id = %s OR m.receiver_id = %s
            GROUP BY friend_id
            ORDER BY m.created_at DESC
            LIMIT 20
        """
        results = db.execute_query(sql, (user_id, user_id, user_id, user_id, user_id, user_id))
        return results if results else []

