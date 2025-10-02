# -*- coding: utf-8 -*-
"""
登录界面
"""

import wx
from controllers.user_controller import user_controller


class LoginFrame(wx.Frame):
    """登录窗口"""
    
    def __init__(self):
        super().__init__(None, title="登录 - 在线聊天系统", size=(450, 350))
        
        # 居中显示
        self.Centre()
        
        # 创建面板
        panel = wx.Panel(self)
        panel.SetBackgroundColour(wx.Colour(240, 240, 240))
        
        # 创建主布局
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 标题
        title = wx.StaticText(panel, label="欢迎登录")
        title_font = wx.Font(20, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        title.SetFont(title_font)
        main_sizer.Add(title, 0, wx.ALL | wx.CENTER, 25)
        
        # 表单区域
        form_sizer = wx.FlexGridSizer(2, 2, 15, 15)
        form_sizer.AddGrowableCol(1)
        
        # 设置标签字体
        label_font = wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        # 用户名
        username_label = wx.StaticText(panel, label="用户名:")
        username_label.SetFont(label_font)
        self.username_text = wx.TextCtrl(panel, size=(280, 35), style=wx.TE_PROCESS_ENTER)
        self.username_text.SetFont(wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        form_sizer.Add(username_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        form_sizer.Add(self.username_text, 0, wx.EXPAND | wx.RIGHT, 25)
        
        # 密码
        password_label = wx.StaticText(panel, label="密码:")
        password_label.SetFont(label_font)
        self.password_text = wx.TextCtrl(panel, size=(280, 35), style=wx.TE_PASSWORD | wx.TE_PROCESS_ENTER)
        self.password_text.SetFont(wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        form_sizer.Add(password_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 25)
        form_sizer.Add(self.password_text, 0, wx.EXPAND | wx.RIGHT, 25)
        
        main_sizer.Add(form_sizer, 0, wx.ALL | wx.EXPAND, 10)
        
        # 按钮区域
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        # 按钮字体
        button_font = wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        self.login_btn = wx.Button(panel, label="登录", size=(110, 40))
        self.login_btn.SetBackgroundColour(wx.Colour(0, 120, 215))
        self.login_btn.SetForegroundColour(wx.WHITE)
        self.login_btn.SetFont(button_font)
        self.login_btn.Bind(wx.EVT_BUTTON, self.on_login)
        
        self.register_btn = wx.Button(panel, label="注册", size=(110, 40))
        self.register_btn.SetFont(button_font)
        self.register_btn.Bind(wx.EVT_BUTTON, self.on_register)
        
        button_sizer.Add(self.login_btn, 0, wx.ALL, 8)
        button_sizer.Add(self.register_btn, 0, wx.ALL, 8)
        
        main_sizer.Add(button_sizer, 0, wx.ALL | wx.CENTER, 10)
        
        # 绑定回车键事件
        self.username_text.Bind(wx.EVT_TEXT_ENTER, self.on_login)
        self.password_text.Bind(wx.EVT_TEXT_ENTER, self.on_login)
        
        panel.SetSizer(main_sizer)
        
        # 显示窗口
        self.Show()
    
    def on_login(self, event):
        """处理登录"""
        username = self.username_text.GetValue().strip()
        password = self.password_text.GetValue()
        
        if not username or not password:
            wx.MessageBox("请输入用户名和密码", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        # 调用控制器进行登录
        success, message, user = user_controller.login(username, password)
        
        if success:
            wx.MessageBox(message, "成功", wx.OK | wx.ICON_INFORMATION)
            # 打开主窗口
            from views.main_frame import MainFrame
            main_frame = MainFrame(user)
            self.Close()
        else:
            wx.MessageBox(message, "错误", wx.OK | wx.ICON_ERROR)
    
    def on_register(self, event):
        """打开注册窗口"""
        from views.register_frame import RegisterFrame
        register_frame = RegisterFrame()
        self.Close()

