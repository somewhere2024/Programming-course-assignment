# -*- coding: utf-8 -*-
"""
在线互动聊天系统 - 主程序入口

Author: AI Assistant
Date: 2024
"""

import wx
import sys
from views.login_frame import LoginFrame


def main():
    """主函数"""
    # 创建应用程序
    app = wx.App(False)
    
    # 显示登录窗口
    login_frame = LoginFrame()
    
    # 运行应用程序
    app.MainLoop()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"程序运行错误: {e}")
        sys.exit(1)

