# -*- coding: utf-8 -*-
"""
用户模型
"""

from database.connection import db
from utils.helpers import hash_password


class User:
    """用户类"""
    
    def __init__(self, user_id=None, username=None, nickname=None, email=None, 
                 avatar=None, status=None, created_at=None):
        self.id = user_id
        self.username = username
        self.nickname = nickname
        self.email = email
        self.avatar = avatar
        self.status = status
        self.created_at = created_at
    
    @staticmethod
    def create(username, password, nickname, email=None):
        """
        创建新用户
        :param username: 用户名
        :param password: 密码
        :param nickname: 昵称
        :param email: 邮箱
        :return: 用户ID，失败返回None
        """
        sql = """
            INSERT INTO users (username, password, nickname, email)
            VALUES (%s, %s, %s, %s)
        """
        hashed_pwd = hash_password(password)
        result = db.execute_update(sql, (username, hashed_pwd, nickname, email))
        
        if result:
            return db.get_last_insert_id()
        return None
    
    @staticmethod
    def get_by_username(username):
        """
        根据用户名查询用户
        :param username: 用户名
        :return: User对象或None
        """
        sql = "SELECT * FROM users WHERE username = %s"
        result = db.execute_query(sql, (username,), fetch_one=True)
        
        if result:
            return User(
                user_id=result['id'],
                username=result['username'],
                nickname=result['nickname'],
                email=result['email'],
                avatar=result['avatar'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None
    
    @staticmethod
    def get_by_id(user_id):
        """
        根据ID查询用户
        :param user_id: 用户ID
        :return: User对象或None
        """
        sql = "SELECT * FROM users WHERE id = %s"
        result = db.execute_query(sql, (user_id,), fetch_one=True)
        
        if result:
            return User(
                user_id=result['id'],
                username=result['username'],
                nickname=result['nickname'],
                email=result['email'],
                avatar=result['avatar'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None
    
    @staticmethod
    def verify_login(username, password):
        """
        验证登录
        :param username: 用户名
        :param password: 密码
        :return: User对象或None
        """
        sql = "SELECT * FROM users WHERE username = %s AND password = %s"
        hashed_pwd = hash_password(password)
        result = db.execute_query(sql, (username, hashed_pwd), fetch_one=True)
        
        if result:
            return User(
                user_id=result['id'],
                username=result['username'],
                nickname=result['nickname'],
                email=result['email'],
                avatar=result['avatar'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None
    
    @staticmethod
    def update_status(user_id, status):
        """
        更新用户状态
        :param user_id: 用户ID
        :param status: 状态 (0离线 1在线)
        :return: 是否成功
        """
        sql = "UPDATE users SET status = %s WHERE id = %s"
        result = db.execute_update(sql, (status, user_id))
        return result is not None
    
    @staticmethod
    def search_users(keyword):
        """
        搜索用户
        :param keyword: 关键词（用户名或昵称）
        :return: 用户列表
        """
        sql = """
            SELECT * FROM users 
            WHERE username LIKE %s OR nickname LIKE %s
            LIMIT 50
        """
        keyword_pattern = f"%{keyword}%"
        results = db.execute_query(sql, (keyword_pattern, keyword_pattern))
        
        users = []
        if results:
            for row in results:
                users.append(User(
                    user_id=row['id'],
                    username=row['username'],
                    nickname=row['nickname'],
                    email=row['email'],
                    avatar=row['avatar'],
                    status=row['status'],
                    created_at=row['created_at']
                ))
        return users
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'email': self.email,
            'avatar': self.avatar,
            'status': self.status,
            'created_at': self.created_at
        }

