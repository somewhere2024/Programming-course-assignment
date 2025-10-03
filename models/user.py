from database.connection import db
from utils.helpers import hash_password

class User:

    def __init__(self, user_id=None, username=None, nickname=None, email=None, 
                 avatar=None, status=None, created_at=None):
        self.id = user_id
        self.username = username
        self.nickname = nickname
        self.email = email
        self.avatar = avatar
        self.status = status
        self.created_at = created_at
    
    @staticmethod
    def create(username, password, nickname, email=None):
        sql = """
            INSERT INTO users (username, password, nickname, email)
            VALUES (%s, %s, %s, %s)
        """
        hashed_pwd = hash_password(password)
        result = db.execute_update(sql, (username, hashed_pwd, nickname, email))
        
        if result:
            return db.get_last_insert_id()
        return None
    
    @staticmethod
    def get_by_username(username):
        sql = "SELECT * FROM users WHERE username = %s"
        result = db.execute_query(sql, (username,), fetch_one=True)
        
        if result:
            return User(
                user_id=result['id'],
                username=result['username'],
                nickname=result['nickname'],
                email=result['email'],
                avatar=result['avatar'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None
    
    @staticmethod
    def get_by_id(user_id):

        sql = "SELECT * FROM users WHERE id = %s"
        result = db.execute_query(sql, (user_id,), fetch_one=True)
        
        if result:
            return User(
                user_id=result['id'],
                username=result['username'],
                nickname=result['nickname'],
                email=result['email'],
                avatar=result['avatar'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None
    
    @staticmethod
    def verify_login(username, password):
        sql = "SELECT * FROM users WHERE username = %s AND password = %s"
        hashed_pwd = hash_password(password)
        result = db.execute_query(sql, (username, hashed_pwd), fetch_one=True)
        
        if result:
            return User(
                user_id=result['id'],
                username=result['username'],
                nickname=result['nickname'],
                email=result['email'],
                avatar=result['avatar'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None
    
    @staticmethod
    def update_status(user_id, status):
        sql = "UPDATE users SET status = %s WHERE id = %s"
        result = db.execute_update(sql, (status, user_id))
        return result is not None
    
    @staticmethod
    def search_users(keyword):
        sql = """
            SELECT * FROM users 
            WHERE username LIKE %s OR nickname LIKE %s
            LIMIT 50
        """
        keyword_pattern = f"%{keyword}%"
        results = db.execute_query(sql, (keyword_pattern, keyword_pattern))
        
        users = []
        if results:
            for row in results:
                users.append(User(
                    user_id=row['id'],
                    username=row['username'],
                    nickname=row['nickname'],
                    email=row['email'],
                    avatar=row['avatar'],
                    status=row['status'],
                    created_at=row['created_at']
                ))
        return users
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'email': self.email,
            'avatar': self.avatar,
            'status': self.status,
            'created_at': self.created_at
        }

