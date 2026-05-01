# 用户模型
import sys
import os
import re

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db

class User:
    """用户模型类"""
    
    # 用户名最小长度
    MIN_USERNAME_LENGTH = 3
    # 用户名最大长度
    MAX_USERNAME_LENGTH = 20
    # 密码最小长度
    MIN_PASSWORD_LENGTH = 6
    
    @staticmethod
    def get_user_by_id(user_id):
        """根据ID获取用户"""
        # 参数校验
        if not user_id:
            raise ValueError("用户ID不能为空")
        
        try:
            user_id_int = int(user_id)
            if user_id_int <= 0:
                raise ValueError("用户ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("用户ID格式无效")
        
        query = "SELECT * FROM users WHERE id = ?"
        return db.execute_query(query, (user_id_int,), fetch_one=True)
    
    @staticmethod
    def get_user_by_username(username):
        """根据用户名获取用户"""
        # 参数校验
        if not username or not username.strip():
            raise ValueError("用户名不能为空")
        
        username = username.strip()
        query = "SELECT * FROM users WHERE username = ?"
        return db.execute_query(query, (username,), fetch_one=True)
    
    @staticmethod
    def validate_username(username):
        """验证用户名格式"""
        if not username:
            raise ValueError("用户名不能为空")
        
        username = username.strip()
        
        if len(username) < User.MIN_USERNAME_LENGTH:
            raise ValueError(f"用户名长度不能少于 {User.MIN_USERNAME_LENGTH} 个字符")
        
        if len(username) > User.MAX_USERNAME_LENGTH:
            raise ValueError(f"用户名长度不能超过 {User.MAX_USERNAME_LENGTH} 个字符")
        
        # 用户名只能包含字母、数字和下划线
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValueError("用户名只能包含字母、数字和下划线")
        
        return True
    
    @staticmethod
    def validate_password(password):
        """验证密码格式"""
        if not password:
            raise ValueError("密码不能为空")
        
        if len(password) < User.MIN_PASSWORD_LENGTH:
            raise ValueError(f"密码长度不能少于 {User.MIN_PASSWORD_LENGTH} 个字符")
        
        return True
    
    @staticmethod
    def validate_role(role):
        """验证角色是否有效"""
        valid_roles = ['admin', 'chef', 'cashier', 'user']
        if role not in valid_roles:
            raise ValueError(f"无效的角色: {role}，有效角色: {valid_roles}")
        return True
    
    @staticmethod
    def create_user(username, password, role='user'):
        """创建新用户"""
        # 参数校验
        User.validate_username(username)
        User.validate_password(password)
        User.validate_role(role)
        
        username = username.strip()
        
        # 检查用户名是否已存在
        existing_user = User.get_user_by_username(username)
        if existing_user:
            raise ValueError(f"用户名 '{username}' 已存在")
        
        # 加密密码
        hashed_password = db._hash_password(password)
        
        # 创建用户
        query = '''
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        '''
        return db.execute_query(query, (username, hashed_password, role))
    
    @staticmethod
    def update_user(user_id, **kwargs):
        """更新用户信息"""
        # 参数校验
        if not user_id:
            raise ValueError("用户ID不能为空")
        
        try:
            user_id_int = int(user_id)
            if user_id_int <= 0:
                raise ValueError("用户ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("用户ID格式无效")
        
        allowed_fields = ['username', 'password', 'role']
        fields = []
        values = []
        
        # 验证并准备更新数据
        for key, value in kwargs.items():
            if key in allowed_fields:
                if key == 'username':
                    User.validate_username(value)
                    value = value.strip()
                    
                    # 检查新用户名是否已被其他用户使用
                    existing_user = User.get_user_by_username(value)
                    if existing_user and existing_user['id'] != user_id_int:
                        raise ValueError(f"用户名 '{value}' 已被其他用户使用")
                
                elif key == 'password':
                    if value:  # 只有提供新密码时才验证
                        User.validate_password(value)
                        # 加密密码
                        value = db._hash_password(value)
                    else:
                        # 如果密码为空，跳过这个字段
                        continue
                
                elif key == 'role':
                    User.validate_role(value)
                
                fields.append(f"{key} = ?")
                values.append(value)
        
        if not fields:
            return False
        
        # 添加更新时间
        fields.append("updated_at = CURRENT_TIMESTAMP")
        
        values.append(user_id_int)
        query = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
        db.execute_query(query, tuple(values))
        return True
    
    @staticmethod
    def check_user_orders(user_id):
        """检查用户是否有关联的订单"""
        # 参数校验
        if not user_id:
            raise ValueError("用户ID不能为空")
        
        try:
            user_id_int = int(user_id)
            if user_id_int <= 0:
                raise ValueError("用户ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("用户ID格式无效")
        
        query = "SELECT COUNT(*) as count FROM orders WHERE user_id = ?"
        result = db.execute_query(query, (user_id_int,), fetch_one=True)
        return result['count'] > 0 if result else False
    
    @staticmethod
    def check_user_reviews(user_id):
        """检查用户是否有关联的评价"""
        # 参数校验
        if not user_id:
            raise ValueError("用户ID不能为空")
        
        try:
            user_id_int = int(user_id)
            if user_id_int <= 0:
                raise ValueError("用户ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("用户ID格式无效")
        
        query = "SELECT COUNT(*) as count FROM reviews WHERE user_id = ?"
        result = db.execute_query(query, (user_id_int,), fetch_one=True)
        return result['count'] > 0 if result else False
    
    @staticmethod
    def delete_user(user_id, operator_role=None):
        """
        删除用户
        operator_role: 操作者的角色，用于权限检查
        """
        # 参数校验
        if not user_id:
            raise ValueError("用户ID不能为空")
        
        try:
            user_id_int = int(user_id)
            if user_id_int <= 0:
                raise ValueError("用户ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("用户ID格式无效")
        
        # 权限检查
        if operator_role and not User.has_permission(operator_role, 'admin'):
            raise PermissionError("只有管理员可以删除用户")
        
        # 检查用户是否存在
        user = User.get_user_by_id(user_id_int)
        if not user:
            raise ValueError(f"用户ID {user_id_int} 不存在")
        
        # 检查是否有关联的订单
        if User.check_user_orders(user_id_int):
            raise ValueError(f"用户 '{user['username']}' 有关联的订单，无法删除")
        
        # 检查是否有关联的评价
        if User.check_user_reviews(user_id_int):
            raise ValueError(f"用户 '{user['username']}' 有关联的评价，无法删除")
        
        # 删除用户
        query = "DELETE FROM users WHERE id = ?"
        db.execute_query(query, (user_id_int,))
        return True
    
    @staticmethod
    def get_all_users():
        """获取所有用户"""
        query = "SELECT * FROM users ORDER BY created_at DESC"
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def authenticate(username, password):
        """用户认证"""
        # 参数校验
        if not username or not username.strip():
            raise ValueError("用户名不能为空")
        
        if not password:
            raise ValueError("密码不能为空")
        
        username = username.strip()
        
        # 获取用户
        user = User.get_user_by_username(username)
        if not user:
            return None
        
        # 验证密码
        if db.verify_password(password, user['password']):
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
