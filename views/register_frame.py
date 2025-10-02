# -*- coding: utf-8 -*-
"""
注册界面
"""

import wx
from controllers.user_controller import user_controller


class RegisterFrame(wx.Frame):
    """注册窗口"""
    
    def __init__(self):
        super().__init__(None, title="注册 - 在线聊天系统", size=(500, 520))
        
        # 居中显示
        self.Centre()
        
        # 创建面板
        panel = wx.Panel(self)
        panel.SetBackgroundColour(wx.Colour(240, 240, 240))
        
        # 创建主布局
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 标题
        title = wx.StaticText(panel, label="用户注册")
        title_font = wx.Font(20, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        title.SetFont(title_font)
        main_sizer.Add(title, 0, wx.ALL | wx.CENTER, 25)
        
        # 设置字体
        label_font = wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        input_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        hint_font = wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        # 表单区域
        form_sizer = wx.FlexGridSizer(5, 2, 15, 15)
        form_sizer.AddGrowableCol(1)
        
        # 用户名
        username_label = wx.StaticText(panel, label="用户名:")
        username_label.SetFont(label_font)
        self.username_text = wx.TextCtrl(panel, size=(300, 35))
        self.username_text.SetFont(input_font)
        username_hint = wx.StaticText(panel, label="3-20个字符，字母数字下划线")
        username_hint.SetFont(hint_font)
        username_hint.SetForegroundColour(wx.Colour(128, 128, 128))
        form_sizer.Add(username_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        username_box = wx.BoxSizer(wx.VERTICAL)
        username_box.Add(self.username_text, 0, wx.EXPAND)
        username_box.Add(username_hint, 0, wx.TOP, 3)
        form_sizer.Add(username_box, 0, wx.EXPAND | wx.RIGHT, 25)
        
        # 昵称
        nickname_label = wx.StaticText(panel, label="昵称:")
        nickname_label.SetFont(label_font)
        self.nickname_text = wx.TextCtrl(panel, size=(300, 35))
        self.nickname_text.SetFont(input_font)
        form_sizer.Add(nickname_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        form_sizer.Add(self.nickname_text, 0, wx.EXPAND | wx.RIGHT, 25)
        
        # 密码
        password_label = wx.StaticText(panel, label="密码:")
        password_label.SetFont(label_font)
        self.password_text = wx.TextCtrl(panel, size=(300, 35), style=wx.TE_PASSWORD)
        self.password_text.SetFont(input_font)
        password_hint = wx.StaticText(panel, label="6-20个字符")
        password_hint.SetFont(hint_font)
        password_hint.SetForegroundColour(wx.Colour(128, 128, 128))
        form_sizer.Add(password_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        password_box = wx.BoxSizer(wx.VERTICAL)
        password_box.Add(self.password_text, 0, wx.EXPAND)
        password_box.Add(password_hint, 0, wx.TOP, 3)
        form_sizer.Add(password_box, 0, wx.EXPAND | wx.RIGHT, 25)
        
        # 确认密码
        confirm_label = wx.StaticText(panel, label="确认密码:")
        confirm_label.SetFont(label_font)
        self.confirm_text = wx.TextCtrl(panel, size=(300, 35), style=wx.TE_PASSWORD)
        self.confirm_text.SetFont(input_font)
        form_sizer.Add(confirm_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        form_sizer.Add(self.confirm_text, 0, wx.EXPAND | wx.RIGHT, 25)
        
        # 邮箱（可选）
        email_label = wx.StaticText(panel, label="邮箱:")
        email_label.SetFont(label_font)
        self.email_text = wx.TextCtrl(panel, size=(300, 35))
        self.email_text.SetFont(input_font)
        email_hint = wx.StaticText(panel, label="选填")
        email_hint.SetFont(hint_font)
        email_hint.SetForegroundColour(wx.Colour(128, 128, 128))
        form_sizer.Add(email_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        email_box = wx.BoxSizer(wx.VERTICAL)
        email_box.Add(self.email_text, 0, wx.EXPAND)
        email_box.Add(email_hint, 0, wx.TOP, 3)
        form_sizer.Add(email_box, 0, wx.EXPAND | wx.RIGHT, 25)
        
        main_sizer.Add(form_sizer, 0, wx.ALL | wx.EXPAND, 10)
        
        # 按钮区域
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        # 按钮字体
        button_font = wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        self.register_btn = wx.Button(panel, label="注册", size=(110, 40))
        self.register_btn.SetBackgroundColour(wx.Colour(0, 120, 215))
        self.register_btn.SetForegroundColour(wx.WHITE)
        self.register_btn.SetFont(button_font)
        self.register_btn.Bind(wx.EVT_BUTTON, self.on_register)
        
        self.back_btn = wx.Button(panel, label="返回登录", size=(110, 40))
        self.back_btn.SetFont(button_font)
        self.back_btn.Bind(wx.EVT_BUTTON, self.on_back)
        
        button_sizer.Add(self.register_btn, 0, wx.ALL, 8)
        button_sizer.Add(self.back_btn, 0, wx.ALL, 8)
        
        main_sizer.Add(button_sizer, 0, wx.ALL | wx.CENTER, 10)
        
        panel.SetSizer(main_sizer)
        
        # 显示窗口
        self.Show()
    
    def on_register(self, event):
        """处理注册"""
        username = self.username_text.GetValue().strip()
        nickname = self.nickname_text.GetValue().strip()
        password = self.password_text.GetValue()
        confirm = self.confirm_text.GetValue()
        email = self.email_text.GetValue().strip()
        
        if not username or not nickname or not password:
            wx.MessageBox("请填写必填项", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        # 调用控制器进行注册
        success, message, user_id = user_controller.register(
            username, password, confirm, nickname, email if email else None
        )
        
        if success:
            wx.MessageBox(f"{message}，请登录", "成功", wx.OK | wx.ICON_INFORMATION)
            # 返回登录窗口
            self.on_back(None)
        else:
            wx.MessageBox(message, "错误", wx.OK | wx.ICON_ERROR)
    
    def on_back(self, event):
        """返回登录窗口"""
        from views.login_frame import LoginFrame
        login_frame = LoginFrame()
        self.Close()

