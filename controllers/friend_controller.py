# -*- coding: utf-8 -*-
"""
好友控制器
"""

from models.friend import Friend, FriendRequest
from controllers.user_controller import user_controller


class FriendController:
    """好友控制器类"""
    
    def get_friends(self):
        """
        获取好友列表
        :return: (是否成功, 消息, 好友列表)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        friends = Friend.get_friends(current_user.id)
        return True, "", friends
    
    def add_friend(self, friend_id, message=None):
        """
        添加好友（发送好友申请）
        :return: (是否成功, 消息)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        if current_user.id == friend_id:
            return False, "不能添加自己为好友"
        
        # 检查是否已经是好友
        if Friend.is_friend(current_user.id, friend_id):
            return False, "对方已经是你的好友"
        
        # 发送好友申请
        request_id = FriendRequest.create_request(current_user.id, friend_id, message)
        if request_id:
            return True, "好友申请已发送"
        else:
            return False, "发送好友申请失败"
    
    def delete_friend(self, friend_id):
        """
        删除好友
        :return: (是否成功, 消息)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        # 检查是否是好友
        if not Friend.is_friend(current_user.id, friend_id):
            return False, "对方不是你的好友"
        
        # 删除好友
        if Friend.delete_friend(current_user.id, friend_id):
            return True, "已删除好友"
        else:
            return False, "删除好友失败"
    
    def get_pending_requests(self):
        """
        获取待处理的好友申请
        :return: (是否成功, 消息, 申请列表)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录", []
        
        requests = FriendRequest.get_pending_requests(current_user.id)
        return True, "", requests
    
    def accept_friend_request(self, request_id):
        """
        接受好友申请
        :return: (是否成功, 消息)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        if FriendRequest.accept_request(request_id):
            return True, "已同意好友申请"
        else:
            return False, "处理好友申请失败"
    
    def reject_friend_request(self, request_id):
        """
        拒绝好友申请
        :return: (是否成功, 消息)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        if FriendRequest.reject_request(request_id):
            return True, "已拒绝好友申请"
        else:
            return False, "处理好友申请失败"
    
    def update_remark(self, friend_id, remark):
        """
        更新好友备注
        :return: (是否成功, 消息)
        """
        current_user = user_controller.get_current_user()
        if not current_user:
            return False, "请先登录"
        
        if Friend.update_remark(current_user.id, friend_id, remark):
            return True, "备注已更新"
        else:
            return False, "更新备注失败"


# 创建全局好友控制器实例
friend_controller = FriendController()

