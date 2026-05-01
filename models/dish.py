# 菜品模型
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db

class Dish:
    """菜品模型类"""
    
    @staticmethod
    def get_all_dishes():
        """获取所有菜品"""
        query = '''
            SELECT d.*, c.name as category_name
            FROM dishes d
            LEFT JOIN categories c ON d.category_id = c.id
        '''
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def get_dish_by_id(dish_id):
        """根据ID获取菜品"""
        query = '''
            SELECT d.*, c.name as category_name
            FROM dishes d
            LEFT JOIN categories c ON d.category_id = c.id
            WHERE d.id = ?
        '''
        return db.execute_query(query, (dish_id,), fetch_one=True)
    
    @staticmethod
    def get_dishes_by_category(category_id):
        """根据种类获取菜品"""
        query = '''
            SELECT d.*, c.name as category_name
            FROM dishes d
            LEFT JOIN categories c ON d.category_id = c.id
            WHERE d.category_id = ?
        '''
        return db.execute_query(query, (category_id,), fetch_all=True)
    
    @staticmethod
    def create_dish(name, category_id, price, stock=0, status='available', description=None, image=None):
        """创建新的菜品"""
        query = '''
            INSERT INTO dishes (name, category_id, price, stock, status, description, image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        '''
        return db.execute_query(query, (name, category_id, price, stock, status, description, image))
    
    @staticmethod
    def update_dish(dish_id, **kwargs):
        """更新菜品信息"""
        allowed_fields = ['name', 'category_id', 'price', 'stock', 'status', 'description', 'image']
        fields = []
        values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                fields.append(f"{key} = ?")
                values.append(value)
        
        if not fields:
            return False
        
        values.append(dish_id)
        query = f"UPDATE dishes SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        db.execute_query(query, tuple(values))
        return True
    
    @staticmethod
    def delete_dish(dish_id):
        """删除菜品"""
        # 检查是否有关联的订单
        query = "SELECT COUNT(*) as count FROM order_items WHERE dish_id = ?"
        result = db.execute_query(query, (dish_id,), fetch_one=True)
        
        if result and result['count'] > 0:
            # 如果有关联订单，软删除（修改状态为unavailable
            query = "UPDATE dishes SET status = 'unavailable' WHERE id = ?"
            db.execute_query(query, (dish_id,))
            return True
        else:
            # 没有关联订单，直接删除
            query = "DELETE FROM dishes WHERE id = ?"
            db.execute_query(query, (dish_id,))
            return True
    
    @staticmethod
    def update_stock(dish_id, quantity):
        """更新库存"""
        query = "UPDATE dishes SET stock = stock + ? WHERE id = ?"
        db.execute_query(query, (quantity, dish_id))
        return True
    
    @staticmethod
    def search_dishes(keyword):
        """搜索菜品"""
        query = '''
            SELECT d.*, c.name as category_name
            FROM dishes d
            LEFT JOIN categories c ON d.category_id = c.id
            WHERE d.name LIKE ? OR d.description LIKE ?
        '''
        like_keyword = f"%{keyword}%"
        return db.execute_query(query, (like_keyword, like_keyword), fetch_all=True)
    
    @staticmethod
    def get_available_dishes():
        """获取可用的菜品"""
        query = '''
            SELECT d.*, c.name as category_name
            FROM dishes d
            LEFT JOIN categories c ON d.category_id = c.id
            WHERE d.status = 'available' AND d.stock > 0
        '''
        return db.execute_query(query, fetch_all=True)
