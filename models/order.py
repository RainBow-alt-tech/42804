# 订单模型
import sys
import os
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db
from models.dish import Dish

class Order:
    """订单模型类"""
    
    @staticmethod
    def get_all_orders():
        """获取所有订单"""
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def get_order_by_id(order_id):
        """根据ID获取订单"""
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.id = ?
        '''
        order = db.execute_query(query, (order_id,), fetch_one=True)
        
        if order:
            # 获取订单详情
            order_items = OrderItem.get_order_items_by_order_id(order_id)
            order['items'] = order_items
        
        return order
    
    @staticmethod
    def get_orders_by_user(user_id):
        """根据用户ID获取订单"""
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.user_id = ?
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, (user_id,), fetch_all=True)
    
    @staticmethod
    def get_orders_by_status(status):
        """根据状态获取订单"""
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.status = ?
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, (status,), fetch_all=True)
    
    @staticmethod
    def create_order(user_id, items):
        """创建新订单"""
        # 计算总金额
        total_amount = 0
        for item in items:
            dish = Dish.get_dish_by_id(item['dish_id'])
            if not dish:
                raise Exception(f"菜品ID {item['dish_id']} 不存在")
            
            if dish['stock'] < item['quantity']:
                raise Exception(f"菜品 {dish['name']} 库存不足")
            
            total_amount += dish['price'] * item['quantity']
        
        # 创建订单
        query = '''
            INSERT INTO orders (user_id, total_amount, status)
            VALUES (?, ?, 'pending')
        '''
        order_id = db.execute_query(query, (user_id, total_amount))
        
        # 创建订单详情并更新库存
        for item in items:
            dish = Dish.get_dish_by_id(item['dish_id'])
            OrderItem.create_order_item(order_id, item['dish_id'], item['quantity'], dish['price'])
            Dish.update_stock(item['dish_id'], -item['quantity'])
        
        return order_id
    
    @staticmethod
    def update_order_status(order_id, status):
        """更新订单状态"""
        query = "UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        db.execute_query(query, (status, order_id))
        return True
    
    @staticmethod
    def cancel_order(order_id):
        """取消订单"""
        # 获取订单详情
        order = Order.get_order_by_id(order_id)
        if not order:
            raise Exception("订单不存在")
        
        if order['status'] not in ['pending', 'preparing']:
            raise Exception("当前状态无法取消订单")
        
        # 恢复库存
        for item in order['items']:
            Dish.update_stock(item['dish_id'], item['quantity'])
        
        # 更新订单状态
        Order.update_order_status(order_id, 'cancelled')
        return True
    
    @staticmethod
    def search_orders(keyword, start_date=None, end_date=None):
        """搜索订单"""
        conditions = []
        params = []
        
        if keyword:
            conditions.append("(o.id LIKE ? OR u.username LIKE ?)")
            like_keyword = f"%{keyword}%"
            params.extend([like_keyword, like_keyword])
        
        if start_date:
            conditions.append("date(o.created_at) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(o.created_at) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        query = f'''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE {where_clause}
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, tuple(params), fetch_all=True)
    
    @staticmethod
    def get_orders_by_date_range(start_date, end_date):
        """根据日期范围获取订单"""
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE date(o.created_at) >= ? AND date(o.created_at) <= ?
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, (start_date, end_date), fetch_all=True)


class OrderItem:
    """订单详情模型类"""
    
    @staticmethod
    def get_order_items_by_order_id(order_id):
        """根据订单ID获取订单详情"""
        query = '''
            SELECT oi.*, d.name as dish_name
            FROM order_items oi
            LEFT JOIN dishes d ON oi.dish_id = d.id
            WHERE oi.order_id = ?
        '''
        return db.execute_query(query, (order_id,), fetch_all=True)
    
    @staticmethod
    def create_order_item(order_id, dish_id, quantity, price):
        """创建订单详情"""
        query = '''
            INSERT INTO order_items (order_id, dish_id, quantity, price)
            VALUES (?, ?, ?, ?)
        '''
        return db.execute_query(query, (order_id, dish_id, quantity, price))
