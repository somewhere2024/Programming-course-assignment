# -*- coding: utf-8 -*-
"""
用户控制器
"""

from models.user import User
from utils.helpers import validate_username, validate_password, validate_email


class UserController:
    """用户控制器类"""
    
    def __init__(self):
        self.current_user = None
    
    def register(self, username, password, confirm_password, nickname, email=None):
        """
        用户注册
        :return: (是否成功, 消息, 用户ID)
        """
        # 验证用户名
        valid, msg = validate_username(username)
        if not valid:
            return False, msg, None
        
        # 验证密码
        valid, msg = validate_password(password)
        if not valid:
            return False, msg, None
        
        # 验证两次密码是否一致
        if password != confirm_password:
            return False, "两次密码输入不一致", None
        
        # 验证昵称
        if not nickname or len(nickname.strip()) == 0:
            return False, "昵称不能为空", None
        
        # 验证邮箱
        if email:
            valid, msg = validate_email(email)
            if not valid:
                return False, msg, None
        
        # 检查用户名是否已存在
        existing_user = User.get_by_username(username)
        if existing_user:
            return False, "用户名已存在", None
        
        # 创建用户
        user_id = User.create(username, password, nickname, email)
        if user_id:
            return True, "注册成功", user_id
        else:
            return False, "注册失败，请稍后重试", None
    
    def login(self, username, password):
        """
        用户登录
        :return: (是否成功, 消息, User对象)
        """
        if not username or not password:
            return False, "用户名和密码不能为空", None
        
        # 验证登录
        user = User.verify_login(username, password)
        if user:
            self.current_user = user
            # 更新用户状态为在线
            User.update_status(user.id, 1)
            return True, "登录成功", user
        else:
            return False, "用户名或密码错误", None
    
    def logout(self):
        """
        退出登录
        :return: 是否成功
        """
        if self.current_user:
            # 更新用户状态为离线
            User.update_status(self.current_user.id, 0)
            self.current_user = None
            return True
        return False
    
    def get_current_user(self):
        """
        获取当前登录用户
        :return: User对象
        """
        return self.current_user
    
    def search_users(self, keyword):
        """
        搜索用户
        :return: (是否成功, 消息, 用户列表)
        """
        if not keyword or len(keyword.strip()) == 0:
            return False, "搜索关键词不能为空", []
        
        users = User.search_users(keyword)
        
        # 过滤掉当前用户
        if self.current_user:
            users = [u for u in users if u.id != self.current_user.id]
        
        return True, f"找到 {len(users)} 个用户", users


# 创建全局用户控制器实例
user_controller = UserController()

