# -*- coding: utf-8 -*-
"""
数据库连接模块
"""

import pymysql
from config.database import DB_CONFIG


class DatabaseConnection:
    """数据库连接类"""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_connection(self, autocommit=True):
        """
        获取数据库连接
        :param autocommit: 是否自动提交（默认True，立即提交）
        """
        try:
            if self._connection is None or not self._connection.open:
                self._connection = pymysql.connect(
                    host=DB_CONFIG['host'],
                    port=DB_CONFIG['port'],
                    user=DB_CONFIG['user'],
                    password=DB_CONFIG['password'],
                    database=DB_CONFIG['database'],
                    charset=DB_CONFIG['charset'],
                    autocommit=autocommit,  # 启用自动提交，确保立即生效
                    cursorclass=pymysql.cursors.DictCursor
                )
            return self._connection
        except pymysql.Error as e:
            print(f"数据库连接错误: {e}")
            return None
    
    def close_connection(self):
        """关闭数据库连接"""
        if self._connection and self._connection.open:
            self._connection.close()
            self._connection = None
    
    def execute_query(self, sql, params=None, fetch_one=False):
        """
        执行查询操作（实时查询，不使用缓存）
        :param sql: SQL语句
        :param params: 参数
        :param fetch_one: 是否只返回一条记录
        :return: 查询结果
        """
        connection = self.get_connection()
        if not connection:
            return None
        
        try:
            # 使用新游标，确保获取最新数据
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                if fetch_one:
                    return cursor.fetchone()
                else:
                    return cursor.fetchall()
        except pymysql.Error as e:
            print(f"查询错误: {e}")
            return None
    
    def execute_update(self, sql, params=None, auto_commit=True):
        """
        执行更新操作（INSERT、UPDATE、DELETE）- 立即提交
        :param sql: SQL语句
        :param params: 参数
        :param auto_commit: 是否立即提交（默认True）
        :return: 影响的行数，失败返回None
        """
        connection = self.get_connection()
        if not connection:
            return None
        
        try:
            with connection.cursor() as cursor:
                result = cursor.execute(sql, params)
                
                # 立即提交，确保数据实时生效
                if auto_commit:
                    connection.commit()
                    # 强制刷新连接，清除缓存
                    connection.ping(reconnect=True)
                
                return result
        except pymysql.Error as e:
            print(f"更新错误: {e}")
            # 出错时回滚
            try:
                connection.rollback()
            except:
                pass
            return None
    
    def get_last_insert_id(self):
        """获取最后插入的ID"""
        connection = self.get_connection()
        if not connection:
            return None
        
        try:
            # 使用普通cursor（非DictCursor）获取ID
            with connection.cursor(pymysql.cursors.Cursor) as cursor:
                cursor.execute("SELECT LAST_INSERT_ID() as id")
                result = cursor.fetchone()
                return result[0] if result else None
        except pymysql.Error as e:
            print(f"获取ID错误: {e}")
            return None
    
    def refresh_connection(self):
        """
        强制刷新数据库连接，清除所有缓存
        用于确保获取最新数据
        """
        try:
            if self._connection and self._connection.open:
                self._connection.ping(reconnect=True)
                return True
        except pymysql.Error as e:
            print(f"刷新连接错误: {e}")
            # 重新建立连接
            self.close_connection()
            self.get_connection()
            return False
    
    def begin_transaction(self):
        """开始事务"""
        connection = self.get_connection(autocommit=False)
        if connection:
            try:
                connection.begin()
                return True
            except pymysql.Error as e:
                print(f"开始事务错误: {e}")
                return False
        return False
    
    def commit_transaction(self):
        """提交事务"""
        connection = self.get_connection()
        if connection:
            try:
                connection.commit()
                # 刷新连接，确保数据立即可见
                connection.ping(reconnect=True)
                return True
            except pymysql.Error as e:
                print(f"提交事务错误: {e}")
                return False
        return False
    
    def rollback_transaction(self):
        """回滚事务"""
        connection = self.get_connection()
        if connection:
            try:
                connection.rollback()
                return True
            except pymysql.Error as e:
                print(f"回滚事务错误: {e}")
                return False
        return False


# 创建全局数据库连接实例
db = DatabaseConnection()

