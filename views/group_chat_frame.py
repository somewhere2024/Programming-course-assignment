# -*- coding: utf-8 -*-
"""
群聊天界面
"""

import wx
from controllers.group_controller import group_controller
from utils.helpers import format_datetime


class GroupChatFrame(wx.Frame):
    """群聊天窗口"""
    
    def __init__(self, user, group_id, group_name):
        super().__init__(None, title=f"群聊 - {group_name}", size=(800, 650))
        
        self.user = user
        self.group_id = group_id
        self.group_name = group_name
        
        # 居中显示
        self.Centre()
        
        # 创建状态栏
        self.CreateStatusBar()
        self.SetStatusText("提示: 按 Enter 发送，Shift+Enter 换行")
        
        # 创建主面板
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        # 左侧：聊天区域
        left_panel = self.create_chat_panel(panel)
        main_sizer.Add(left_panel, 3, wx.EXPAND | wx.ALL, 5)
        
        # 分隔线
        line = wx.StaticLine(panel, style=wx.LI_VERTICAL)
        main_sizer.Add(line, 0, wx.EXPAND | wx.ALL, 5)
        
        # 右侧：成员列表
        right_panel = self.create_member_panel(panel)
        main_sizer.Add(right_panel, 1, wx.EXPAND | wx.ALL, 5)
        
        panel.SetSizer(main_sizer)
        
        # 加载群信息和成员
        self.load_group_info()
        self.load_members()
        self.load_messages()
        
        # 设置定时器刷新消息（每5秒）
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_timer, self.timer)
        self.timer.Start(5000)  # 5秒
        
        # 绑定关闭事件
        self.Bind(wx.EVT_CLOSE, self.on_close)
        
        # 显示窗口
        self.Show()
    
    def create_chat_panel(self, parent):
        """创建聊天面板"""
        chat_panel = wx.Panel(parent)
        chat_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 顶部信息栏
        info_panel = wx.Panel(chat_panel)
        info_panel.SetBackgroundColour(wx.Colour(245, 245, 245))
        info_sizer = wx.BoxSizer(wx.VERTICAL)
        
        self.group_title = wx.StaticText(info_panel, label=f"👥 {self.group_name}")
        title_font = wx.Font(13, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.group_title.SetFont(title_font)
        
        self.group_desc = wx.StaticText(info_panel, label="")
        desc_font = wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.group_desc.SetFont(desc_font)
        self.group_desc.SetForegroundColour(wx.Colour(128, 128, 128))
        
        info_sizer.Add(self.group_title, 0, wx.ALL, 8)
        info_sizer.Add(self.group_desc, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)
        info_panel.SetSizer(info_sizer)
        
        chat_sizer.Add(info_panel, 0, wx.EXPAND)
        
        # 分隔线
        line1 = wx.StaticLine(chat_panel)
        chat_sizer.Add(line1, 0, wx.EXPAND)
        
        # 消息显示区域
        self.chat_display = wx.TextCtrl(chat_panel, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        self.chat_display.SetBackgroundColour(wx.Colour(250, 250, 250))
        display_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.chat_display.SetFont(display_font)
        chat_sizer.Add(self.chat_display, 1, wx.EXPAND | wx.ALL, 5)
        
        # 分隔线
        line2 = wx.StaticLine(chat_panel)
        chat_sizer.Add(line2, 0, wx.EXPAND)
        
        # 输入区域
        input_panel = wx.Panel(chat_panel)
        input_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 输入提示
        hint_label = wx.StaticText(input_panel, label="输入消息 (Enter发送, Shift+Enter换行):")
        hint_font = wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        hint_label.SetFont(hint_font)
        hint_label.SetForegroundColour(wx.Colour(128, 128, 128))
        input_sizer.Add(hint_label, 0, wx.LEFT | wx.TOP, 8)
        
        # 输入框
        self.input_text = wx.TextCtrl(input_panel, style=wx.TE_MULTILINE, size=(-1, 90))
        input_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.input_text.SetFont(input_font)
        self.input_text.Bind(wx.EVT_KEY_DOWN, self.on_key_down)
        input_sizer.Add(self.input_text, 1, wx.EXPAND | wx.ALL, 5)
        
        # 按钮区域
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        btn_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        refresh_btn = wx.Button(input_panel, label="🔄 刷新", size=(90, 35))
        refresh_btn.SetFont(btn_font)
        refresh_btn.Bind(wx.EVT_BUTTON, self.on_refresh)
        
        btn_sizer.Add(refresh_btn, 0, wx.RIGHT, 5)
        btn_sizer.AddStretchSpacer()
        
        close_btn = wx.Button(input_panel, label="关闭", size=(90, 35))
        close_btn.SetFont(btn_font)
        close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        
        self.send_btn = wx.Button(input_panel, label="发送 (Enter)", size=(120, 35))
        self.send_btn.SetBackgroundColour(wx.Colour(0, 120, 215))
        self.send_btn.SetForegroundColour(wx.WHITE)
        self.send_btn.SetFont(btn_font)
        self.send_btn.Bind(wx.EVT_BUTTON, self.on_send)
        
        btn_sizer.Add(close_btn, 0, wx.RIGHT, 5)
        btn_sizer.Add(self.send_btn, 0)
        
        input_sizer.Add(btn_sizer, 0, wx.EXPAND | wx.ALL, 5)
        
        input_panel.SetSizer(input_sizer)
        chat_sizer.Add(input_panel, 0, wx.EXPAND)
        
        chat_panel.SetSizer(chat_sizer)
        
        # 输入框获得焦点
        self.input_text.SetFocus()
        
        return chat_panel
    
    def create_member_panel(self, parent):
        """创建成员面板"""
        member_panel = wx.Panel(parent)
        member_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 标题
        title_label = wx.StaticText(member_panel, label="群成员")
        title_font = wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        title_label.SetFont(title_font)
        member_sizer.Add(title_label, 0, wx.ALL, 10)
        
        # 成员列表
        self.member_list = wx.ListCtrl(member_panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.member_list.AppendColumn("昵称", width=120)
        self.member_list.AppendColumn("角色", width=60)
        
        member_sizer.Add(self.member_list, 1, wx.EXPAND | wx.ALL, 5)
        
        # 按钮
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        add_member_btn = wx.Button(member_panel, label="➕ 添加", size=(85, 30))
        add_member_btn.Bind(wx.EVT_BUTTON, self.on_add_member)
        
        quit_btn = wx.Button(member_panel, label="退出群聊", size=(85, 30))
        quit_btn.Bind(wx.EVT_BUTTON, self.on_quit_group)
        
        btn_sizer.Add(add_member_btn, 0, wx.RIGHT, 5)
        btn_sizer.Add(quit_btn, 0)
        
        member_sizer.Add(btn_sizer, 0, wx.ALL | wx.CENTER, 5)
        
        member_panel.SetSizer(member_sizer)
        return member_panel
    
    def load_group_info(self):
        """加载群组信息"""
        success, msg, group_info = group_controller.get_group_info(self.group_id)
        if success and group_info:
            desc = group_info.get('description', '')
            member_count = group_info.get('member_count', 0)
            desc_text = f"{desc} | {member_count}人" if desc else f"{member_count}人"
            self.group_desc.SetLabel(desc_text)
    
    def load_members(self):
        """加载成员列表"""
        self.member_list.DeleteAllItems()
        
        success, msg, members = group_controller.get_members(self.group_id)
        
        if success:
            for member in members:
                display_name = member.get('nickname') or member.get('user_nickname', '')
                role_text = {0: '成员', 1: '管理员', 2: '群主'}.get(member['role'], '成员')
                
                index = self.member_list.InsertItem(self.member_list.GetItemCount(), display_name)
                self.member_list.SetItem(index, 1, role_text)
                
                # 设置颜色
                if member['role'] == 2:  # 群主
                    self.member_list.SetItemTextColour(index, wx.Colour(255, 100, 0))
                elif member['role'] == 1:  # 管理员
                    self.member_list.SetItemTextColour(index, wx.Colour(0, 120, 215))
                
                self.member_list.SetItemData(index, member['user_id'])
    
    def load_messages(self):
        """加载消息记录"""
        success, msg, messages = group_controller.get_messages(self.group_id)
        
        if success:
            self.chat_display.Clear()
            
            for message in messages:
                time_str = format_datetime(message['created_at'])
                sender_name = message['sender_nickname']
                
                # 判断消息类型
                if message['msg_type'] == 4:  # 系统消息
                    self.chat_display.SetDefaultStyle(wx.TextAttr(wx.Colour(128, 128, 128)))
                    self.chat_display.AppendText(f"[系统消息] {message['content']} - {time_str}\n\n")
                else:
                    # 判断是不是自己发送的
                    if message['sender_id'] == self.user.id:
                        self.chat_display.SetDefaultStyle(wx.TextAttr(wx.Colour(0, 100, 200)))
                        display_name = "我"
                    else:
                        self.chat_display.SetDefaultStyle(wx.TextAttr(wx.Colour(50, 50, 50)))
                        display_name = sender_name
                    
                    # 添加消息头
                    msg_header = f"[{display_name}] {time_str}\n"
                    self.chat_display.AppendText(msg_header)
                    
                    # 消息内容
                    self.chat_display.SetDefaultStyle(wx.TextAttr(wx.BLACK))
                    self.chat_display.AppendText(f"{message['content']}\n\n")
            
            # 滚动到底部
            self.chat_display.SetInsertionPointEnd()
    
    def on_send(self, event=None):
        """发送消息"""
        content = self.input_text.GetValue().strip()
        
        if not content:
            self.SetStatusText("❌ 消息内容不能为空")
            return
        
        # 禁用发送按钮
        self.send_btn.Enable(False)
        self.SetStatusText("发送中...")
        
        # 发送消息
        success, msg, message_id = group_controller.send_message(self.group_id, content)
        
        if success:
            # 清空输入框
            self.input_text.Clear()
            
            # 强制刷新数据库连接
            from database.connection import db
            db.refresh_connection()
            
            # 刷新消息
            self.load_messages()
            
            # 更新状态栏
            import datetime
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            self.SetStatusText(f"✓ 发送成功 - {current_time}")
            
            # 重新聚焦
            self.input_text.SetFocus()
        else:
            self.SetStatusText(f"❌ 发送失败: {msg}")
            wx.MessageBox(msg, "发送失败", wx.OK | wx.ICON_ERROR)
        
        # 重新启用按钮
        self.send_btn.Enable(True)
    
    def on_key_down(self, event):
        """键盘事件处理"""
        keycode = event.GetKeyCode()
        
        if keycode == wx.WXK_RETURN:
            if event.ShiftDown():
                event.Skip()  # Shift+Enter换行
            else:
                self.on_send()  # Enter发送
        else:
            event.Skip()
    
    def on_refresh(self, event):
        """刷新"""
        from database.connection import db
        db.refresh_connection()
        
        self.load_group_info()
        self.load_members()
        self.load_messages()
        
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.SetStatusText(f"✓ 已刷新 - {current_time}")
    
    def on_timer(self, event):
        """定时刷新"""
        from database.connection import db
        db.refresh_connection()
        
        self.load_messages()
        self.load_members()
        
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.SetStatusText(f"最后更新: {current_time}")
    
    def on_add_member(self, event):
        """添加成员"""
        from views.add_group_member_dialog import AddGroupMemberDialog
        dlg = AddGroupMemberDialog(self, self.group_id)
        dlg.ShowModal()
        dlg.Destroy()
        
        # 刷新成员列表
        self.load_members()
        self.load_group_info()
    
    def on_quit_group(self, event):
        """退出群组"""
        dlg = wx.MessageDialog(self, f"确定要退出群组 {self.group_name} 吗？",
                               "确认退出", wx.YES_NO | wx.ICON_QUESTION)
        
        if dlg.ShowModal() == wx.ID_YES:
            success, msg = group_controller.quit_group(self.group_id)
            if success:
                wx.MessageBox(msg, "成功", wx.OK | wx.ICON_INFORMATION)
                self.Close()
            else:
                wx.MessageBox(msg, "错误", wx.OK | wx.ICON_ERROR)
        
        dlg.Destroy()
    
    def on_close(self, event):
        """关闭窗口"""
        self.timer.Stop()
        self.Destroy()

