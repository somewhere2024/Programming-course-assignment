# -*- coding: utf-8 -*-
"""
创建群组对话框
"""

import wx
from controllers.group_controller import group_controller


class CreateGroupDialog(wx.Dialog):
    """创建群组对话框"""
    
    def __init__(self, parent):
        super().__init__(parent, title="创建群组", size=(450, 380))
        
        # 居中显示
        self.Centre()
        
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        # 标题
        title_label = wx.StaticText(panel, label="创建新群组")
        title_font = wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        title_label.SetFont(title_font)
        sizer.Add(title_label, 0, wx.ALL | wx.CENTER, 15)
        
        # 表单区域
        form_sizer = wx.FlexGridSizer(3, 2, 15, 10)
        form_sizer.AddGrowableCol(1)
        
        label_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        input_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        # 群组名称
        name_label = wx.StaticText(panel, label="群组名称:")
        name_label.SetFont(label_font)
        self.name_text = wx.TextCtrl(panel, size=(300, 30))
        self.name_text.SetFont(input_font)
        form_sizer.Add(name_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 20)
        form_sizer.Add(self.name_text, 0, wx.EXPAND | wx.RIGHT, 20)
        
        # 群组描述
        desc_label = wx.StaticText(panel, label="群组描述:")
        desc_label.SetFont(label_font)
        self.desc_text = wx.TextCtrl(panel, size=(300, 60), style=wx.TE_MULTILINE)
        self.desc_text.SetFont(input_font)
        form_sizer.Add(desc_label, 0, wx.ALIGN_TOP | wx.LEFT | wx.TOP, 20)
        form_sizer.Add(self.desc_text, 0, wx.EXPAND | wx.RIGHT, 20)
        
        # 最大成员数
        max_label = wx.StaticText(panel, label="最大成员数:")
        max_label.SetFont(label_font)
        self.max_text = wx.TextCtrl(panel, size=(300, 30), value="500")
        self.max_text.SetFont(input_font)
        form_sizer.Add(max_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 20)
        form_sizer.Add(self.max_text, 0, wx.EXPAND | wx.RIGHT, 20)
        
        sizer.Add(form_sizer, 0, wx.ALL | wx.EXPAND, 10)
        
        # 按钮区域
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        btn_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        
        create_btn = wx.Button(panel, label="创建群组", size=(110, 35))
        create_btn.SetBackgroundColour(wx.Colour(0, 120, 215))
        create_btn.SetForegroundColour(wx.WHITE)
        create_btn.SetFont(btn_font)
        create_btn.Bind(wx.EVT_BUTTON, self.on_create)
        
        cancel_btn = wx.Button(panel, label="取消", size=(110, 35))
        cancel_btn.SetFont(btn_font)
        cancel_btn.Bind(wx.EVT_BUTTON, lambda e: self.Close())
        
        btn_sizer.Add(create_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(cancel_btn, 0)
        
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 15)
        
        panel.SetSizer(sizer)
    
    def on_create(self, event):
        """创建群组"""
        group_name = self.name_text.GetValue().strip()
        description = self.desc_text.GetValue().strip()
        max_members_str = self.max_text.GetValue().strip()
        
        if not group_name:
            wx.MessageBox("群组名称不能为空", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        # 验证最大成员数
        try:
            max_members = int(max_members_str)
            if max_members < 3 or max_members > 2000:
                wx.MessageBox("最大成员数应在3-2000之间", "提示", wx.OK | wx.ICON_WARNING)
                return
        except ValueError:
            wx.MessageBox("最大成员数必须是数字", "提示", wx.OK | wx.ICON_WARNING)
            return
        
        # 创建群组
        success, msg, group_id = group_controller.create_group(
            group_name, description if description else None, max_members
        )
        
        if success:
            wx.MessageBox(f"{msg}\n群组ID: {group_id}", "成功", wx.OK | wx.ICON_INFORMATION)
            self.EndModal(wx.ID_OK)
        else:
            wx.MessageBox(msg, "失败", wx.OK | wx.ICON_ERROR)

