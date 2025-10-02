# -*- coding: utf-8 -*-
"""
好友模型
"""

from database.connection import db


class Friend:
    """好友类"""
    
    @staticmethod
    def add_friend(user_id, friend_id, remark=None):
        """
        添加好友（双向关系）
        :param user_id: 用户ID
        :param friend_id: 好友ID
        :param remark: 备注
        :return: 是否成功
        """
        # 添加双向好友关系
        sql = "INSERT INTO friends (user_id, friend_id, remark) VALUES (%s, %s, %s)"
        
        result1 = db.execute_update(sql, (user_id, friend_id, remark))
        result2 = db.execute_update(sql, (friend_id, user_id, None))
        
        return result1 is not None and result2 is not None
    
    @staticmethod
    def delete_friend(user_id, friend_id):
        """
        删除好友（双向删除）
        :param user_id: 用户ID
        :param friend_id: 好友ID
        :return: 是否成功
        """
        sql = "DELETE FROM friends WHERE user_id = %s AND friend_id = %s"
        
        result1 = db.execute_update(sql, (user_id, friend_id))
        result2 = db.execute_update(sql, (friend_id, user_id))
        
        return result1 is not None and result2 is not None
    
    @staticmethod
    def get_friends(user_id):
        """
        获取用户的好友列表
        :param user_id: 用户ID
        :return: 好友列表
        """
        sql = """
            SELECT u.*, f.remark, f.created_at as friend_since
            FROM friends f
            JOIN users u ON f.friend_id = u.id
            WHERE f.user_id = %s
            ORDER BY u.status DESC, u.nickname
        """
        results = db.execute_query(sql, (user_id,))
        return results if results else []
    
    @staticmethod
    def is_friend(user_id, friend_id):
        """
        检查是否是好友关系
        :param user_id: 用户ID
        :param friend_id: 好友ID
        :return: 是否是好友
        """
        sql = "SELECT COUNT(*) as count FROM friends WHERE user_id = %s AND friend_id = %s"
        result = db.execute_query(sql, (user_id, friend_id), fetch_one=True)
        return result and result['count'] > 0
    
    @staticmethod
    def update_remark(user_id, friend_id, remark):
        """
        更新好友备注
        :param user_id: 用户ID
        :param friend_id: 好友ID
        :param remark: 新备注
        :return: 是否成功
        """
        sql = "UPDATE friends SET remark = %s WHERE user_id = %s AND friend_id = %s"
        result = db.execute_update(sql, (remark, user_id, friend_id))
        return result is not None


class FriendRequest:
    """好友申请类"""
    
    @staticmethod
    def create_request(from_user_id, to_user_id, message=None):
        """
        创建好友申请
        :param from_user_id: 申请人ID
        :param to_user_id: 被申请人ID
        :param message: 申请消息
        :return: 申请ID，失败返回None
        """
        # 检查是否已经是好友
        if Friend.is_friend(from_user_id, to_user_id):
            return None
        
        # 检查是否已有待处理的申请
        sql_check = """
            SELECT id FROM friend_requests 
            WHERE from_user_id = %s AND to_user_id = %s AND status = 0
        """
        existing = db.execute_query(sql_check, (from_user_id, to_user_id), fetch_one=True)
        if existing:
            return existing['id']
        
        sql = """
            INSERT INTO friend_requests (from_user_id, to_user_id, message)
            VALUES (%s, %s, %s)
        """
        result = db.execute_update(sql, (from_user_id, to_user_id, message))
        
        if result:
            return db.get_last_insert_id()
        return None
    
    @staticmethod
    def get_pending_requests(user_id):
        """
        获取待处理的好友申请
        :param user_id: 用户ID
        :return: 申请列表
        """
        sql = """
            SELECT fr.*, u.username, u.nickname, u.avatar
            FROM friend_requests fr
            JOIN users u ON fr.from_user_id = u.id
            WHERE fr.to_user_id = %s AND fr.status = 0
            ORDER BY fr.created_at DESC
        """
        results = db.execute_query(sql, (user_id,))
        return results if results else []
    
    @staticmethod
    def accept_request(request_id):
        """
        接受好友申请
        :param request_id: 申请ID
        :return: 是否成功
        """
        # 获取申请信息
        sql_get = "SELECT from_user_id, to_user_id FROM friend_requests WHERE id = %s"
        request = db.execute_query(sql_get, (request_id,), fetch_one=True)
        
        if not request:
            return False
        
        # 添加好友关系
        if not Friend.add_friend(request['to_user_id'], request['from_user_id']):
            return False
        
        # 更新申请状态
        sql_update = "UPDATE friend_requests SET status = 1 WHERE id = %s"
        result = db.execute_update(sql_update, (request_id,))
        return result is not None
    
    @staticmethod
    def reject_request(request_id):
        """
        拒绝好友申请
        :param request_id: 申请ID
        :return: 是否成功
        """
        sql = "UPDATE friend_requests SET status = 2 WHERE id = %s"
        result = db.execute_update(sql, (request_id,))
        return result is not None

