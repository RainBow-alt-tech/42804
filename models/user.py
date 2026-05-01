# 用户模型
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db

class User:
    """用户模型类"""
    
    @staticmethod
    def get_user_by_id(user_id):
        """根据ID获取用户"""
        query = "SELECT * FROM users WHERE id = ?"
        return db.execute_query(query, (user_id,), fetch_one=True)
    
    @staticmethod
    def get_user_by_username(username):
        """根据用户名获取用户"""
        query = "SELECT * FROM users WHERE username = ?"
        return db.execute_query(query, (username,), fetch_one=True)
    
    @staticmethod
    def create_user(username, password, role='user'):
        """创建新用户"""
        query = '''
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        '''
        return db.execute_query(query, (username, password, role))
    
    @staticmethod
    def update_user(user_id, **kwargs):
        """更新用户信息"""
        allowed_fields = ['username', 'password', 'role']
        fields = []
        values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                fields.append(f"{key} = ?")
                values.append(value)
        
        if not fields:
            return False
        
        values.append(user_id)
        query = f"UPDATE users SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        db.execute_query(query, tuple(values))
        return True
    
    @staticmethod
    def delete_user(user_id):
        """删除用户"""
        query = "DELETE FROM users WHERE id = ?"
        db.execute_query(query, (user_id,))
        return True
    
    @staticmethod
    def get_all_users():
        """获取所有用户"""
        query = "SELECT * FROM users"
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def authenticate(username, password):
        """用户认证"""
        user = User.get_user_by_username(username)
        if user and user['password'] == password:
            return user
        return None
    
    @staticmethod
    def has_permission(user_role, required_role):
        """检查用户权限"""
        role_hierarchy = {
            'admin': 4,
            'chef': 3,
            'cashier': 2,
            'user': 1
        }
        
        return role_hierarchy.get(user_role, 0) >= role_hierarchy.get(required_role, 0)
