# 菜品种类模型
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db

class Category:
    """菜品种类模型类"""
    
    @staticmethod
    def get_all_categories():
        """获取所有菜品种类"""
        query = "SELECT * FROM categories"
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def get_category_by_id(category_id):
        """根据ID获取菜品种类"""
        query = "SELECT * FROM categories WHERE id = ?"
        return db.execute_query(query, (category_id,), fetch_one=True)
    
    @staticmethod
    def get_category_by_name(name):
        """根据名称获取菜品种类"""
        query = "SELECT * FROM categories WHERE name = ?"
        return db.execute_query(query, (name,), fetch_one=True)
    
    @staticmethod
    def create_category(name, description=None):
        """创建新的菜品种类"""
        query = '''
            INSERT INTO categories (name, description)
            VALUES (?, ?)
        '''
        return db.execute_query(query, (name, description))
    
    @staticmethod
    def update_category(category_id, **kwargs):
        """更新菜品种类信息"""
        allowed_fields = ['name', 'description']
        fields = []
        values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                fields.append(f"{key} = ?")
                values.append(value)
        
        if not fields:
            return False
        
        values.append(category_id)
        query = f"UPDATE categories SET {', '.join(fields)} WHERE id = ?"
        db.execute_query(query, tuple(values))
        return True
    
    @staticmethod
    def delete_category(category_id):
        """删除菜品种类"""
        # 检查是否有关联的菜品
        query = "SELECT COUNT(*) as count FROM dishes WHERE category_id = ?"
        result = db.execute_query(query, (category_id,), fetch_one=True)
        
        if result and result['count'] > 0:
            raise Exception("该菜品种类下还有菜品，无法删除")
        
        query = "DELETE FROM categories WHERE id = ?"
        db.execute_query(query, (category_id,))
        return True
