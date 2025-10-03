# -*- coding: utf-8 -*-
"""
主界面
"""

import wx
from controllers.user_controller import user_controller
from controllers.friend_controller import friend_controller
from controllers.message_controller import message_controller
from controllers.group_controller import group_controller
from utils.helpers import format_datetime


class MainFrame(wx.Frame):
    """主窗口"""
    
    def __init__(self, user):
        super().__init__(None, title=f"在线聊天系统 - {user.nickname}", size=(800, 600))
        
        self.user = user
        self.current_friend = None
        
        # 居中显示
        self.Centre()
        
        # 创建状态栏
        self.CreateStatusBar()
        self.SetStatusText(f"欢迎, {user.nickname}!")
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建面板
        panel = wx.Panel(self)
        
        # 创建主布局（使用标签页）
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 创建标签页控件
        self.notebook = wx.Notebook(panel)
        
        # 好友标签页
        friend_panel = self.create_friend_panel(self.notebook)
        self.notebook.AddPage(friend_panel, "💬 好友")
        
        # 群聊标签页
        group_panel = self.create_group_panel(self.notebook)
        self.notebook.AddPage(group_panel, "👥 群聊")
        
        main_sizer.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 5)
        
        panel.SetSizer(main_sizer)
        
        # 加载好友列表和群聊列表
        self.load_friends()
        self.load_groups()
        
        # 设置定时器刷新好友列表（每30秒）
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_timer, self.timer)
        self.timer.Start(30000)  # 30秒
        
        # 绑定关闭事件
        self.Bind(wx.EVT_CLOSE, self.on_close)
        
        # 显示窗口
        self.Show()
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = wx.MenuBar()
        
        # 好友菜单
        friend_menu = wx.Menu()
        add_friend_item = friend_menu.Append(wx.ID_ANY, "添加好友\tCtrl+A", "搜索并添加新好友")
        friend_requests_item = friend_menu.Append(wx.ID_ANY, "好友申请\tCtrl+R", "查看好友申请")
        friend_menu.AppendSeparator()
        refresh_item = friend_menu.Append(wx.ID_ANY, "刷新列表\tF5", "刷新好友列表")
        
        self.Bind(wx.EVT_MENU, self.on_add_friend, add_friend_item)
        self.Bind(wx.EVT_MENU, self.on_friend_requests, friend_requests_item)
        self.Bind(wx.EVT_MENU, self.on_refresh, refresh_item)
        
        menubar.Append(friend_menu, "好友")
        
        # 系统菜单
        system_menu = wx.Menu()
        logout_item = system_menu.Append(wx.ID_ANY, "退出登录\tCtrl+Q", "退出当前账号")
        exit_item = system_menu.Append(wx.ID_EXIT, "退出程序", "退出应用程序")
        
        self.Bind(wx.EVT_MENU, self.on_logout, logout_item)
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        
        menubar.Append(system_menu, "系统")
        
        self.SetMenuBar(menubar)
    
    def create_friend_panel(self, parent):
        """创建好友面板"""
        left_panel = wx.Panel(parent)
        left_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 搜索框
        search_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.search_text = wx.TextCtrl(left_panel, size=(-1, 30))
        self.search_text.SetHint("搜索好友...")
        search_btn = wx.Button(left_panel, label="搜索", size=(60, 30))
        search_btn.Bind(wx.EVT_BUTTON, self.on_search_friend)
        search_sizer.Add(self.search_text, 1, wx.EXPAND | wx.RIGHT, 5)
        search_sizer.Add(search_btn, 0)
        left_sizer.Add(search_sizer, 0, wx.EXPAND | wx.ALL, 5)
        
        # 好友列表
        self.friend_list = wx.ListCtrl(left_panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.friend_list.AppendColumn("好友", width=150)
        self.friend_list.AppendColumn("状态", width=60)
        self.friend_list.Bind(wx.EVT_LIST_ITEM_ACTIVATED, self.on_friend_double_click)
        self.friend_list.Bind(wx.EVT_LIST_ITEM_RIGHT_CLICK, self.on_friend_right_click)
        
        left_sizer.Add(self.friend_list, 1, wx.EXPAND | wx.ALL, 5)
        
        # 按钮区域（第一行）
        btn_sizer1 = wx.BoxSizer(wx.HORIZONTAL)
        add_btn = wx.Button(left_panel, label="添加好友")
        add_btn.Bind(wx.EVT_BUTTON, self.on_add_friend)
        self.request_btn = wx.Button(left_panel, label="好友申请")
        self.request_btn.Bind(wx.EVT_BUTTON, self.on_friend_requests)
        
        btn_sizer1.Add(add_btn, 1, wx.EXPAND | wx.RIGHT, 5)
        btn_sizer1.Add(self.request_btn, 1, wx.EXPAND)
        
        left_sizer.Add(btn_sizer1, 0, wx.EXPAND | wx.ALL, 5)
        
        # 按钮区域（第二行）
        btn_sizer2 = wx.BoxSizer(wx.HORIZONTAL)
        refresh_btn = wx.Button(left_panel, label="🔄 刷新")
        refresh_btn.SetBackgroundColour(wx.Colour(76, 175, 80))
        refresh_btn.SetForegroundColour(wx.WHITE)
        refresh_btn.Bind(wx.EVT_BUTTON, self.on_refresh)
        
        btn_sizer2.Add(refresh_btn, 1, wx.EXPAND)
        
        left_sizer.Add(btn_sizer2, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 5)
        
        left_panel.SetSizer(left_sizer)
        return left_panel
    
    def create_group_panel(self, parent):
        """创建群聊面板"""
        group_panel = wx.Panel(parent)
        group_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 搜索框
        search_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.group_search_text = wx.TextCtrl(group_panel, size=(-1, 30))
        self.group_search_text.SetHint("搜索群组...")
        search_btn = wx.Button(group_panel, label="搜索", size=(60, 30))
        search_btn.Bind(wx.EVT_BUTTON, self.on_search_group)
        search_sizer.Add(self.group_search_text, 1, wx.EXPAND | wx.RIGHT, 5)
        search_sizer.Add(search_btn, 0)
        group_sizer.Add(search_sizer, 0, wx.EXPAND | wx.ALL, 5)
        
        # 群组列表
        self.group_list = wx.ListCtrl(group_panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.group_list.AppendColumn("群组名称", width=180)
        self.group_list.AppendColumn("成员数", width=70)
        self.group_list.Bind(wx.EVT_LIST_ITEM_ACTIVATED, self.on_group_double_click)
        self.group_list.Bind(wx.EVT_LIST_ITEM_RIGHT_CLICK, self.on_group_right_click)
        
        group_sizer.Add(self.group_list, 1, wx.EXPAND | wx.ALL, 5)
        
        # 按钮区域（第一行）
        btn_sizer1 = wx.BoxSizer(wx.HORIZONTAL)
        create_group_btn = wx.Button(group_panel, label="➕ 创建群组")
        create_group_btn.Bind(wx.EVT_BUTTON, self.on_create_group)
        
        btn_sizer1.Add(create_group_btn, 1, wx.EXPAND)
        group_sizer.Add(btn_sizer1, 0, wx.EXPAND | wx.ALL, 5)
        
        # 按钮区域（第二行）
        btn_sizer2 = wx.BoxSizer(wx.HORIZONTAL)
        refresh_group_btn = wx.Button(group_panel, label="🔄 刷新")
        refresh_group_btn.SetBackgroundColour(wx.Colour(76, 175, 80))
        refresh_group_btn.SetForegroundColour(wx.WHITE)
        refresh_group_btn.Bind(wx.EVT_BUTTON, self.on_refresh_groups)
        
        btn_sizer2.Add(refresh_group_btn, 1, wx.EXPAND)
        group_sizer.Add(btn_sizer2, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 5)
        
        group_panel.SetSizer(group_sizer)
        return group_panel
    
    def load_groups(self):
        """加载群组列表"""
        from database.connection import db
        db.refresh_connection()
        
        self.group_list.DeleteAllItems()
        
        success, msg, groups = group_controller.get_my_groups()
        
        if success:
            for group in groups:
                group_name = group['group_name']
                member_count = group.get('member_count', 0)
                
                index = self.group_list.InsertItem(self.group_list.GetItemCount(), group_name)
                self.group_list.SetItem(index, 1, str(member_count))
                
                # 保存群组ID
                self.group_list.SetItemData(index, group['id'])
    
    def on_group_double_click(self, event):
        """双击群组打开群聊窗口"""
        index = event.GetIndex()
        if index >= 0:
            group_id = self.group_list.GetItemData(index)
            group_name = self.group_list.GetItemText(index, 0)
            
            # 打开群聊窗口
            from views.group_chat_frame import GroupChatFrame
            group_chat_frame = GroupChatFrame(self.user, group_id, group_name)
    
    def on_group_right_click(self, event):
        """群组右键菜单"""
        index = event.GetIndex()
        if index >= 0:
            menu = wx.Menu()
            chat_item = menu.Append(wx.ID_ANY, "打开群聊")
            quit_item = menu.Append(wx.ID_ANY, "退出群组")
            
            self.Bind(wx.EVT_MENU, lambda e: self.on_group_double_click(event), chat_item)
            self.Bind(wx.EVT_MENU, lambda e: self.on_quit_group(index), quit_item)
            
            self.PopupMenu(menu)
            menu.Destroy()
    
    def on_quit_group(self, index):
        """退出群组"""
        group_id = self.group_list.GetItemData(index)
        group_name = self.group_list.GetItemText(index, 0)
        
        dlg = wx.MessageDialog(self, f"确定要退出群组 {group_name} 吗？",
                               "确认退出", wx.YES_NO | wx.ICON_QUESTION)
        
        if dlg.ShowModal() == wx.ID_YES:
            success, msg = group_controller.quit_group(group_id)
            if success:
                wx.MessageBox(msg, "成功", wx.OK | wx.ICON_INFORMATION)
                self.load_groups()
            else:
                wx.MessageBox(msg, "错误", wx.OK | wx.ICON_ERROR)
        
        dlg.Destroy()
    
    def on_create_group(self, event):
        """创建群组"""
        from views.create_group_dialog import CreateGroupDialog
        dlg = CreateGroupDialog(self)
        if dlg.ShowModal() == wx.ID_OK:
            self.load_groups()
        dlg.Destroy()
    
    def on_search_group(self, event):
        """搜索群组"""
        keyword = self.group_search_text.GetValue().strip()
        if not keyword:
            self.load_groups()
            return
        
        # 在我的群组列表中搜索
        self.group_list.DeleteAllItems()
        success, msg, groups = group_controller.get_my_groups()
        
        if success:
            for group in groups:
                group_name = group['group_name']
                if keyword.lower() in group_name.lower():
                    member_count = group.get('member_count', 0)
                    index = self.group_list.InsertItem(self.group_list.GetItemCount(), group_name)
                    self.group_list.SetItem(index, 1, str(member_count))
                    self.group_list.SetItemData(index, group['id'])
    
    def on_refresh_groups(self, event):
        """刷新群组列表"""
        self.load_groups()
        
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.SetStatusText(f"✓ 群组列表已刷新 - {current_time}")
    
    def load_friends(self):
        """加载好友列表（实时刷新）"""
        # 强制刷新数据库连接，确保获取最新数据
        from database.connection import db
        db.refresh_connection()
        
        self.friend_list.DeleteAllItems()
        
        success, msg, friends = friend_controller.get_friends()
        
        if success:
            for friend in friends:
                # 显示备注或昵称
                display_name = friend['remark'] if friend['remark'] else friend['nickname']
                status_text = "在线" if friend['status'] == 1 else "离线"
                
                index = self.friend_list.InsertItem(self.friend_list.GetItemCount(), display_name)
                self.friend_list.SetItem(index, 1, status_text)
                
                # 设置状态颜色
                if friend['status'] == 1:
                    self.friend_list.SetItemTextColour(index, wx.Colour(0, 150, 0))
                else:
                    self.friend_list.SetItemTextColour(index, wx.Colour(128, 128, 128))
                
                # 保存好友ID
                self.friend_list.SetItemData(index, friend['id'])
        
        # 更新好友申请按钮显示
        self.update_request_button()
    
    def on_friend_double_click(self, event):
        """双击好友打开聊天窗口"""
        index = event.GetIndex()
        if index >= 0:
            friend_id = self.friend_list.GetItemData(index)
            friend_name = self.friend_list.GetItemText(index, 0)
            
            # 打开聊天窗口
            from views.chat_frame import ChatFrame
            chat_frame = ChatFrame(self.user, friend_id, friend_name)
    
    def on_friend_right_click(self, event):
        """右键菜单"""
        index = event.GetIndex()
        if index >= 0:
            menu = wx.Menu()
            chat_item = menu.Append(wx.ID_ANY, "发送消息")
            delete_item = menu.Append(wx.ID_ANY, "删除好友")
            
            self.Bind(wx.EVT_MENU, lambda e: self.on_friend_double_click(event), chat_item)
            self.Bind(wx.EVT_MENU, lambda e: self.on_delete_friend(index), delete_item)
            
            self.PopupMenu(menu)
            menu.Destroy()
    
    def on_delete_friend(self, index):
        """删除好友"""
        friend_id = self.friend_list.GetItemData(index)
        friend_name = self.friend_list.GetItemText(index, 0)
        
        dlg = wx.MessageDialog(self, f"确定要删除好友 {friend_name} 吗？", 
                               "确认删除", wx.YES_NO | wx.ICON_QUESTION)
        
        if dlg.ShowModal() == wx.ID_YES:
            success, msg = friend_controller.delete_friend(friend_id)
            if success:
                wx.MessageBox(msg, "成功", wx.OK | wx.ICON_INFORMATION)
                self.load_friends()
            else:
                wx.MessageBox(msg, "错误", wx.OK | wx.ICON_ERROR)
        
        dlg.Destroy()
    
    def on_search_friend(self, event):
        """搜索好友"""
        keyword = self.search_text.GetValue().strip()
        if not keyword:
            self.load_friends()
            return
        
        # 在好友列表中搜索
        self.friend_list.DeleteAllItems()
        success, msg, friends = friend_controller.get_friends()
        
        if success:
            for friend in friends:
                display_name = friend['remark'] if friend['remark'] else friend['nickname']
                if keyword.lower() in display_name.lower() or keyword.lower() in friend['username'].lower():
                    status_text = "在线" if friend['status'] == 1 else "离线"
                    index = self.friend_list.InsertItem(self.friend_list.GetItemCount(), display_name)
                    self.friend_list.SetItem(index, 1, status_text)
                    self.friend_list.SetItemData(index, friend['id'])
    
    def on_add_friend(self, event):
        """添加好友"""
        dlg = AddFriendDialog(self)
        dlg.ShowModal()
        dlg.Destroy()
        self.load_friends()
    
    def on_friend_requests(self, event):
        """查看好友申请"""
        dlg = FriendRequestDialog(self)
        dlg.ShowModal()
        dlg.Destroy()
        self.load_friends()
    
    def update_request_button(self):
        """更新好友申请按钮显示"""
        success, msg, requests = friend_controller.get_pending_requests()
        if success and requests:
            count = len(requests)
            self.request_btn.SetLabel(f"好友申请 ({count})")
            self.request_btn.SetBackgroundColour(wx.Colour(255, 87, 34))  # 橙色提示
            self.request_btn.SetForegroundColour(wx.WHITE)
        else:
            self.request_btn.SetLabel("好友申请")
            self.request_btn.SetBackgroundColour(wx.NullColour)
            self.request_btn.SetForegroundColour(wx.NullColour)
    
    def on_refresh(self, event):
        """刷新好友列表"""
        self.load_friends()
        
        # 获取好友申请数量
        success, msg, requests = friend_controller.get_pending_requests()
        request_count = len(requests) if (success and requests) else 0
        
        # 在状态栏显示刷新反馈
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        
        if request_count > 0:
            self.SetStatusText(f"✓ 刷新成功！当前有 {request_count} 条待处理的好友申请 - {current_time}")
        else:
            self.SetStatusText(f"✓ 刷新成功！- {current_time}")
    
    def on_timer(self, event):
        """定时刷新"""
        self.load_friends()
        self.load_groups()
        
        # 静默更新状态栏
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.SetStatusText(f"最后更新时间: {current_time}")
    
    def on_logout(self, event):
        """退出登录"""
        dlg = wx.MessageDialog(self, "确定要退出登录吗？", 
                               "确认退出", wx.YES_NO | wx.ICON_QUESTION)
        
        if dlg.ShowModal() == wx.ID_YES:
            user_controller.logout()
            from views.login_frame import LoginFrame
            LoginFrame()
            self.Close()
        
        dlg.Destroy()
    
    def on_exit(self, event):
        """退出程序"""
        self.Close()
    
    def on_close(self, event):
        """关闭窗口"""
        self.timer.Stop()
        user_controller.logout()
        self.Destroy()


class AddFriendDialog(wx.Dialog):
    """添加好友对话框"""
    
    def __init__(self, parent):
        super().__init__(parent, title="添加好友", size=(500, 400))
        
        self.Centre()
        
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 搜索区域
        search_sizer = wx.BoxSizer(wx.HORIZONTAL)
        search_label = wx.StaticText(panel, label="搜索用户:")
        self.search_text = wx.TextCtrl(panel, size=(250, -1))
        search_btn = wx.Button(panel, label="搜索")
        search_btn.Bind(wx.EVT_BUTTON, self.on_search)
        
        search_sizer.Add(search_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        search_sizer.Add(self.search_text, 1, wx.EXPAND | wx.RIGHT, 10)
        search_sizer.Add(search_btn, 0)
        
        sizer.Add(search_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        # 搜索结果列表
        self.result_list = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.result_list.AppendColumn("用户名", width=120)
        self.result_list.AppendColumn("昵称", width=120)
        self.result_list.AppendColumn("状态", width=60)
        
        sizer.Add(self.result_list, 1, wx.EXPAND | wx.ALL, 10)
        
        # 按钮区域
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        add_btn = wx.Button(panel, label="添加好友")
        add_btn.Bind(wx.EVT_BUTTON, self.on_add)
        close_btn = wx.Button(panel, label="关闭")
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        
        btn_sizer.Add(add_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(close_btn, 0)
        
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        
        panel.SetSizer(sizer)
    
    def on_search(self, event):
        """搜索用户"""
        keyword = self.search_text.GetValue().strip()
        if not keyword:
            wx.MessageBox("请输入搜索关键词", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        success, msg, users = user_controller.search_users(keyword)
        
        self.result_list.DeleteAllItems()
        
        if success and users:
            for user in users:
                status_text = "在线" if user.status == 1 else "离线"
                index = self.result_list.InsertItem(self.result_list.GetItemCount(), user.username)
                self.result_list.SetItem(index, 1, user.nickname)
                self.result_list.SetItem(index, 2, status_text)
                self.result_list.SetItemData(index, user.id)
        else:
            wx.MessageBox("没有找到匹配的用户", "提示", wx.OK | wx.ICON_INFORMATION)
    
    def on_add(self, event):
        """添加好友"""
        index = self.result_list.GetFirstSelected()
        if index < 0:
            wx.MessageBox("请选择要添加的用户", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        friend_id = self.result_list.GetItemData(index)
        friend_name = self.result_list.GetItemText(index, 1)
        
        # 弹出输入申请消息的对话框
        dlg = wx.TextEntryDialog(self, "请输入验证消息:", "添加好友", 
                                 f"我是{user_controller.get_current_user().nickname}")
        
        if dlg.ShowModal() == wx.ID_OK:
            message = dlg.GetValue()
            success, msg = friend_controller.add_friend(friend_id, message)
            wx.MessageBox(msg, "成功" if success else "错误", 
                         wx.OK | (wx.ICON_INFORMATION if success else wx.ICON_ERROR))
        
        dlg.Destroy()


class FriendRequestDialog(wx.Dialog):
    """好友申请对话框"""
    
    def __init__(self, parent):
        super().__init__(parent, title="好友申请", size=(600, 400))
        
        self.Centre()
        
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 申请列表
        self.request_list = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.request_list.AppendColumn("用户名", width=100)
        self.request_list.AppendColumn("昵称", width=100)
        self.request_list.AppendColumn("验证消息", width=200)
        self.request_list.AppendColumn("时间", width=150)
        
        sizer.Add(self.request_list, 1, wx.EXPAND | wx.ALL, 10)
        
        # 按钮区域
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        accept_btn = wx.Button(panel, label="同意")
        accept_btn.Bind(wx.EVT_BUTTON, self.on_accept)
        reject_btn = wx.Button(panel, label="拒绝")
        reject_btn.Bind(wx.EVT_BUTTON, self.on_reject)
        close_btn = wx.Button(panel, label="关闭")
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        
        btn_sizer.Add(accept_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(reject_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(close_btn, 0)
        
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        
        panel.SetSizer(sizer)
        
        # 加载申请列表
        self.load_requests()
    
    def load_requests(self):
        """加载好友申请"""
        self.request_list.DeleteAllItems()
        
        success, msg, requests = friend_controller.get_pending_requests()
        
        if success and requests:
            for req in requests:
                index = self.request_list.InsertItem(self.request_list.GetItemCount(), req['username'])
                self.request_list.SetItem(index, 1, req['nickname'])
                self.request_list.SetItem(index, 2, req['message'] or "")
                self.request_list.SetItem(index, 3, format_datetime(req['created_at']))
                self.request_list.SetItemData(index, req['id'])
    
    def on_accept(self, event):
        """同意好友申请"""
        index = self.request_list.GetFirstSelected()
        if index < 0:
            wx.MessageBox("请选择要处理的申请", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        request_id = self.request_list.GetItemData(index)
        success, msg = friend_controller.accept_friend_request(request_id)
        
        wx.MessageBox(msg, "成功" if success else "错误", 
                     wx.OK | (wx.ICON_INFORMATION if success else wx.ICON_ERROR))
        
        if success:
            self.load_requests()
    
    def on_reject(self, event):
        """拒绝好友申请"""
        index = self.request_list.GetFirstSelected()
        if index < 0:
            wx.MessageBox("请选择要处理的申请", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        request_id = self.request_list.GetItemData(index)
        success, msg = friend_controller.reject_friend_request(request_id)
        
        wx.MessageBox(msg, "成功" if success else "错误", 
                     wx.OK | (wx.ICON_INFORMATION if success else wx.ICON_ERROR))
        
        if success:
            self.load_requests()

