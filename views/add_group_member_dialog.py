# -*- coding: utf-8 -*-
"""
添加群成员对话框
"""

import wx
from controllers.group_controller import group_controller
from controllers.friend_controller import friend_controller


class AddGroupMemberDialog(wx.Dialog):
    """添加群成员对话框"""
    
    def __init__(self, parent, group_id):
        super().__init__(parent, title="添加群成员", size=(500, 450))
        
        self.group_id = group_id
        
        # 居中显示
        self.Centre()
        
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 说明文字
        hint_label = wx.StaticText(panel, label="从好友列表中选择要添加的成员：")
        hint_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        hint_label.SetFont(hint_font)
        sizer.Add(hint_label, 0, wx.ALL, 10)
        
        # 好友列表
        self.friend_list = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.friend_list.AppendColumn("好友昵称", width=150)
        self.friend_list.AppendColumn("用户名", width=120)
        self.friend_list.AppendColumn("状态", width=60)
        
        sizer.Add(self.friend_list, 1, wx.EXPAND | wx.ALL, 10)
        
        # 按钮区域
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        add_btn = wx.Button(panel, label="添加到群组")
        add_btn.SetBackgroundColour(wx.Colour(0, 120, 215))
        add_btn.SetForegroundColour(wx.WHITE)
        add_btn.Bind(wx.EVT_BUTTON, self.on_add)
        
        close_btn = wx.Button(panel, label="关闭")
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        
        btn_sizer.Add(add_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(close_btn, 0)
        
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        
        panel.SetSizer(sizer)
        
        # 加载好友列表
        self.load_friends()
    
    def load_friends(self):
        """加载好友列表"""
        self.friend_list.DeleteAllItems()
        
        success, msg, friends = friend_controller.get_friends()
        
        if success:
            for friend in friends:
                display_name = friend['remark'] if friend['remark'] else friend['nickname']
                username = friend['username']
                status_text = "在线" if friend['status'] == 1 else "离线"
                
                index = self.friend_list.InsertItem(self.friend_list.GetItemCount(), display_name)
                self.friend_list.SetItem(index, 1, username)
                self.friend_list.SetItem(index, 2, status_text)
                
                self.friend_list.SetItemData(index, friend['id'])
    
    def on_add(self, event):
        """添加成员"""
        index = self.friend_list.GetFirstSelected()
        if index < 0:
            wx.MessageBox("请选择要添加的好友", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        friend_id = self.friend_list.GetItemData(index)
        friend_name = self.friend_list.GetItemText(index, 0)
        
        # 添加成员
        success, msg = group_controller.add_member(self.group_id, friend_id)
        
        if success:
            wx.MessageBox(f"已将 {friend_name} 添加到群组", "成功", 
                         wx.OK | wx.ICON_INFORMATION)
            self.Close()
        else:
            wx.MessageBox(msg, "失败", wx.OK | wx.ICON_ERROR)

