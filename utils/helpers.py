# -*- coding: utf-8 -*-
"""
辅助工具函数
"""

import hashlib
import re
from datetime import datetime


def hash_password(password):
    """
    密码加密
    :param password: 原始密码
    :return: 加密后的密码
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def verify_password(password, hashed_password):
    """
    验证密码
    :param password: 原始密码
    :param hashed_password: 加密后的密码
    :return: 是否匹配
    """
    return hash_password(password) == hashed_password


def validate_username(username):
    """
    验证用户名格式
    :param username: 用户名
    :return: (是否有效, 错误信息)
    """
    if not username:
        return False, "用户名不能为空"
    if len(username) < 3 or len(username) > 20:
        return False, "用户名长度必须在3-20个字符之间"
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "用户名只能包含字母、数字和下划线"
    return True, ""


def validate_password(password):
    """
    验证密码格式
    :param password: 密码
    :return: (是否有效, 错误信息)
    """
    if not password:
        return False, "密码不能为空"
    if len(password) < 6 or len(password) > 20:
        return False, "密码长度必须在6-20个字符之间"
    return True, ""


def validate_email(email):
    """
    验证邮箱格式
    :param email: 邮箱
    :return: (是否有效, 错误信息)
    """
    if not email:
        return True, ""  # 邮箱可以为空
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not re.match(pattern, email):
        return False, "邮箱格式不正确"
    return True, ""


def format_datetime(dt):
    """
    格式化日期时间
    :param dt: datetime对象
    :return: 格式化后的字符串
    """
    if not dt:
        return ""
    
    now = datetime.now()
    diff = now - dt
    
    if diff.days == 0:
        # 今天
        return dt.strftime("%H:%M")
    elif diff.days == 1:
        # 昨天
        return "昨天 " + dt.strftime("%H:%M")
    elif diff.days < 7:
        # 一周内
        weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        return weekdays[dt.weekday()] + " " + dt.strftime("%H:%M")
    else:
        # 更早
        return dt.strftime("%Y-%m-%d %H:%M")

