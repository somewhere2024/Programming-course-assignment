# -*- coding: utf-8 -*-
"""
数据库初始化辅助脚本
"""

import pymysql
import sys
import os


def setup_database():
    """初始化数据库"""
    print("=" * 50)
    print("在线聊天系统 - 数据库初始化工具")
    print("=" * 50)
    print()
    
    # 获取数据库连接信息
    print("请输入数据库连接信息：")
    host = input("主机地址 (默认: localhost): ").strip() or "localhost"
    port = input("端口 (默认: 3306): ").strip() or "3306"
    user = input("用户名 (默认: root): ").strip() or "root"
    password = input("密码: ").strip()
    
    try:
        port = int(port)
    except ValueError:
        print("❌ 端口号必须是数字")
        return False
    
    print("\n正在连接数据库...")
    
    try:
        # 连接到MySQL（不指定数据库）
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            charset='utf8mb4'
        )
        
        print("✓ 数据库连接成功")
        
        # 读取SQL脚本
        script_dir = os.path.dirname(os.path.abspath(__file__))
        sql_file = os.path.join(script_dir, 'init_db.sql')
        
        if not os.path.exists(sql_file):
            print(f"❌ SQL脚本文件不存在: {sql_file}")
            return False
        
        print(f"✓ 找到SQL脚本: {sql_file}")
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # 执行SQL脚本
        print("\n正在初始化数据库...")
        
        cursor = connection.cursor()
        
        # 分割SQL语句并执行
        statements = sql_script.split(';')
        
        for statement in statements:
            statement = statement.strip()
            if statement:
                try:
                    cursor.execute(statement)
                    connection.commit()
                except pymysql.Error as e:
                    print(f"⚠ 警告: {e}")
        
        cursor.close()
        connection.close()
        
        print("\n✓ 数据库初始化完成！")
        print("\n现在请修改 config/database.py 文件中的数据库配置信息：")
        print(f"  - host: {host}")
        print(f"  - port: {port}")
        print(f"  - user: {user}")
        print(f"  - password: {password}")
        print(f"  - database: chat_system")
        print("\n然后运行 python main.py 启动程序")
        
        return True
        
    except pymysql.Error as e:
        print(f"❌ 数据库错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False


if __name__ == "__main__":
    try:
        success = setup_database()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n用户取消操作")
        sys.exit(1)

