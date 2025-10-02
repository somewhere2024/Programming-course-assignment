# -*- coding: utf-8 -*-
"""
聊天界面
"""

import wx
from controllers.message_controller import message_controller
from utils.helpers import format_datetime


class ChatFrame(wx.Frame):
    """聊天窗口"""
    
    def __init__(self, user, friend_id, friend_name):
        super().__init__(None, title=f"与 {friend_name} 聊天", size=(750, 650))
        
        self.user = user
        self.friend_id = friend_id
        self.friend_name = friend_name
        
        # 居中显示
        self.Centre()
        
        # 创建状态栏
        self.CreateStatusBar()
        self.SetStatusText("提示: 按 Enter 发送，Shift+Enter 换行")
        
        # 创建面板
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 顶部信息栏
        info_panel = wx.Panel(panel)
        info_panel.SetBackgroundColour(wx.Colour(245, 245, 245))
        info_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        info_text = wx.StaticText(info_panel, label=f"💬 {friend_name}")
        info_font = wx.Font(13, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        info_text.SetFont(info_font)
        
        info_sizer.Add(info_text, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 12)
        info_panel.SetSizer(info_sizer)
        
        main_sizer.Add(info_panel, 0, wx.EXPAND)
        
        # 分隔线
        line1 = wx.StaticLine(panel)
        main_sizer.Add(line1, 0, wx.EXPAND)
        
        # 聊天记录显示区域
        self.chat_display = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        self.chat_display.SetBackgroundColour(wx.Colour(250, 250, 250))
        display_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.chat_display.SetFont(display_font)
        main_sizer.Add(self.chat_display, 1, wx.EXPAND | wx.ALL, 5)
        
        # 分隔线
        line2 = wx.StaticLine(panel)
        main_sizer.Add(line2, 0, wx.EXPAND)
        
        # 输入区域
        input_panel = wx.Panel(panel)
        input_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 输入提示标签
        hint_label = wx.StaticText(input_panel, label="输入消息 (Enter发送, Shift+Enter换行):")
        hint_font = wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        hint_label.SetFont(hint_font)
        hint_label.SetForegroundColour(wx.Colour(128, 128, 128))
        input_sizer.Add(hint_label, 0, wx.LEFT | wx.TOP, 8)
        
        # 输入框
        self.input_text = wx.TextCtrl(input_panel, style=wx.TE_MULTILINE, size=(-1, 90))
        input_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.input_text.SetFont(input_font)
        input_sizer.Add(self.input_text, 1, wx.EXPAND | wx.ALL, 5)
        
        # 按钮区域
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        # 设置按钮字体
        btn_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        # 左侧按钮
        refresh_btn = wx.Button(input_panel, label="🔄 刷新", size=(90, 35))
        refresh_btn.SetFont(btn_font)
        refresh_btn.Bind(wx.EVT_BUTTON, self.on_refresh)
        btn_sizer.Add(refresh_btn, 0, wx.RIGHT, 5)
        
        # 右侧按钮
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
        main_sizer.Add(input_panel, 0, wx.EXPAND)
        
        panel.SetSizer(main_sizer)
        
        # 绑定键盘事件 - Enter发送，Shift+Enter换行
        self.input_text.Bind(wx.EVT_KEY_DOWN, self.on_key_down)
        
        # 输入框获得焦点
        self.input_text.SetFocus()
        
        # 加载聊天记录
        self.load_chat_history()
        
        # 设置定时器刷新消息（每5秒）
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_timer, self.timer)
        self.timer.Start(5000)  # 5秒
        
        # 绑定关闭事件
        self.Bind(wx.EVT_CLOSE, self.on_close)
        
        # 显示窗口
        self.Show()
    
    def load_chat_history(self):
        """加载聊天记录"""
        success, msg, messages = message_controller.get_chat_history(self.friend_id)
        
        if success:
            self.chat_display.Clear()
            
            for message in messages:
                time_str = format_datetime(message['created_at'])
                
                # 判断是发送还是接收
                if message['sender_id'] == self.user.id:
                    # 自己发送的消息
                    sender_name = "我"
                    self.chat_display.SetDefaultStyle(wx.TextAttr(wx.Colour(0, 100, 200)))
                else:
                    # 好友发送的消息
                    sender_name = self.friend_name
                    self.chat_display.SetDefaultStyle(wx.TextAttr(wx.Colour(50, 50, 50)))
                
                # 添加消息
                msg_header = f"[{sender_name}] {time_str}\n"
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
        
        # 禁用发送按钮，防止重复点击
        self.send_btn.Enable(False)
        self.SetStatusText("发送中...")
        
        # 发送消息
        success, msg, message_id = message_controller.send_message(self.friend_id, content)
        
        if success:
            # 立即清空输入框
            self.input_text.Clear()
            
            # 强制刷新数据库连接
            from database.connection import db
            db.refresh_connection()
            
            # 刷新聊天记录
            self.load_chat_history()
            
            # 更新状态栏
            import datetime
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            self.SetStatusText(f"✓ 发送成功 - {current_time}")
            
            # 输入框重新获得焦点
            self.input_text.SetFocus()
        else:
            self.SetStatusText(f"❌ 发送失败: {msg}")
            wx.MessageBox(msg, "发送失败", wx.OK | wx.ICON_ERROR)
        
        # 重新启用发送按钮
        self.send_btn.Enable(True)
    
    def on_key_down(self, event):
        """
        键盘事件处理
        - Enter: 发送消息
        - Shift+Enter: 换行
        - Ctrl+Enter: 也可以发送
        """
        keycode = event.GetKeyCode()
        
        if keycode == wx.WXK_RETURN:
            # 按下Enter键
            if event.ShiftDown():
                # Shift+Enter: 插入换行
                event.Skip()
            else:
                # 单独Enter 或 Ctrl+Enter: 发送消息
                self.on_send()
                # 不调用Skip()，阻止默认行为（不换行）
        else:
            # 其他键，正常处理
            event.Skip()
    
    def on_refresh(self, event):
        """手动刷新消息"""
        # 强制刷新数据库连接
        from database.connection import db
        db.refresh_connection()
        
        # 加载聊天记录
        self.load_chat_history()
        
        # 更新状态栏
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.SetStatusText(f"✓ 消息已刷新 - {current_time}")
    
    def on_timer(self, event):
        """定时自动刷新消息（静默刷新）"""
        # 强制刷新数据库连接
        from database.connection import db
        db.refresh_connection()
        
        # 加载聊天记录
        self.load_chat_history()
        
        # 静默更新状态栏
        import datetime
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.SetStatusText(f"最后更新: {current_time}")
    
    def on_close(self, event):
        """关闭窗口"""
        self.timer.Stop()
        self.Destroy()

