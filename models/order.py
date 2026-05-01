# 订单模型
import sys
import os
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db
from models.dish import Dish
from models.user import User
from config.config import ORDER_STATUSES

class Order:
    """订单模型类"""
    
    # 订单状态
    VALID_STATUSES = ['pending', 'preparing', 'completed', 'cancelled']
    
    @staticmethod
    def validate_order_id(order_id):
        """验证订单ID"""
        if not order_id:
            raise ValueError("订单ID不能为空")
        
        try:
            order_id_int = int(order_id)
            if order_id_int <= 0:
                raise ValueError("订单ID必须是正整数")
            return order_id_int
        except (ValueError, TypeError):
            raise ValueError("订单ID格式无效")
    
    @staticmethod
    def validate_user_id(user_id):
        """验证用户ID"""
        if not user_id:
            raise ValueError("用户ID不能为空")
        
        try:
            user_id_int = int(user_id)
            if user_id_int <= 0:
                raise ValueError("用户ID必须是正整数")
            return user_id_int
        except (ValueError, TypeError):
            raise ValueError("用户ID格式无效")
    
    @staticmethod
    def validate_status(status):
        """验证订单状态"""
        if status not in Order.VALID_STATUSES:
            raise ValueError(f"无效的订单状态: {status}，有效状态: {Order.VALID_STATUSES}")
        return True
    
    @staticmethod
    def validate_order_items(items):
        """验证订单商品"""
        if not items:
            raise ValueError("订单商品不能为空")
        
        if not isinstance(items, list):
            raise ValueError("订单商品必须是列表格式")
        
        # 检查是否有重复的菜品ID
        dish_ids = set()
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("订单商品格式错误，必须是字典类型")
            
            # 检查菜品ID
            if 'dish_id' not in item:
                raise ValueError("订单商品缺少菜品ID")
            
            try:
                dish_id = int(item['dish_id'])
                if dish_id <= 0:
                    raise ValueError("菜品ID必须是正整数")
            except (ValueError, TypeError):
                raise ValueError(f"菜品ID格式无效: {item.get('dish_id')}")
            
            # 检查数量
            if 'quantity' not in item:
                raise ValueError("订单商品缺少数量")
            
            try:
                quantity = int(item['quantity'])
                if quantity <= 0:
                    raise ValueError("商品数量必须大于0")
            except (ValueError, TypeError):
                raise ValueError(f"商品数量格式无效: {item.get('quantity')}")
            
            # 检查重复
            if dish_id in dish_ids:
                raise ValueError(f"重复的菜品ID: {dish_id}")
            dish_ids.add(dish_id)
        
        return True
    
    @staticmethod
    def check_create_permission(user_id, operator_role):
        """检查创建订单的权限"""
        # 普通用户只能为自己创建订单
        # 管理员可以为任何用户创建订单
        if User.has_permission(operator_role, 'admin'):
            return True
        
        # 非管理员只能为自己创建订单
        try:
            operator_id = int(user_id)
            # 这里假设operator_role对应的用户ID就是user_id
            # 实际情况可能需要更复杂的权限检查
            return True
        except:
            return False
    
    @staticmethod
    def check_modify_permission(order, user_id, operator_role):
        """
        检查修改订单的权限
        order: 订单对象
        user_id: 当前操作用户ID
        operator_role: 当前操作用户角色
        """
        # 管理员可以修改任何订单
        if User.has_permission(operator_role, 'admin'):
            return True
        
        # 厨师可以修改订单状态
        if User.has_permission(operator_role, 'chef'):
            return True
        
        # 普通用户只能修改自己的订单，且只能在特定状态下
        try:
            user_id_int = int(user_id)
            order_user_id = order['user_id'] if order else None
            
            if order_user_id == user_id_int:
                # 只能修改待处理的订单
                if order and order['status'] in ['pending', 'preparing']:
                    return True
        except:
            pass
        
        return False
    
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
        order_id_int = Order.validate_order_id(order_id)
        
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.id = ?
        '''
        order = db.execute_query(query, (order_id_int,), fetch_one=True)
        
        if order:
            # 获取订单详情
            order_items = OrderItem.get_order_items_by_order_id(order_id_int)
            order['items'] = order_items
        
        return order
    
    @staticmethod
    def get_orders_by_user(user_id):
        """根据用户ID获取订单"""
        user_id_int = Order.validate_user_id(user_id)
        
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.user_id = ?
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, (user_id_int,), fetch_all=True)
    
    @staticmethod
    def get_orders_by_status(status):
        """根据状态获取订单"""
        Order.validate_status(status)
        
        query = '''
            SELECT o.*, u.username as user_name
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.id
            WHERE o.status = ?
            ORDER BY o.created_at DESC
        '''
        return db.execute_query(query, (status,), fetch_all=True)
    
    @staticmethod
    def create_order(user_id, items, operator_role=None):
        """
        创建新订单（带事务保障）
        user_id: 用户ID
        items: 订单商品列表 [{'dish_id': 1, 'quantity': 2}, ...]
        operator_role: 操作者角色，用于权限检查
        """
        # 参数校验
        user_id_int = Order.validate_user_id(user_id)
        Order.validate_order_items(items)
        
        # 权限检查
        if operator_role:
            if not Order.check_create_permission(user_id_int, operator_role):
                raise PermissionError("没有权限创建订单")
        
        # 检查用户是否存在
        user = User.get_user_by_id(user_id_int)
        if not user:
            raise ValueError(f"用户ID {user_id_int} 不存在")
        
        # 开始事务
        db.begin_transaction()
        
        try:
            # 计算总金额并检查库存
            total_amount = Decimal('0.00')
            dish_info = {}  # 存储菜品信息，避免重复查询
            
            for item in items:
                dish_id = int(item['dish_id'])
                quantity = int(item['quantity'])
                
                # 获取菜品信息（缓存）
                if dish_id not in dish_info:
                    dish = Dish.get_dish_by_id(dish_id)
                    if not dish:
                        raise ValueError(f"菜品ID {dish_id} 不存在")
                    
                    # 检查菜品状态
                    if dish['status'] != 'available':
                        raise ValueError(f"菜品 '{dish['name']}' 不可用")
                    
                    dish_info[dish_id] = dish
                else:
                    dish = dish_info[dish_id]
                
                # 检查库存
                if dish['stock'] < quantity:
                    raise ValueError(f"菜品 '{dish['name']}' 库存不足，当前库存: {dish['stock']}")
                
                # 计算金额
                price = Decimal(str(dish['price']))
                item_total = price * Decimal(str(quantity))
                total_amount += item_total
            
            # 格式化总金额
            total_amount = float(total_amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            
            # 创建订单
            query = '''
                INSERT INTO orders (user_id, total_amount, status)
                VALUES (?, ?, 'pending')
            '''
            order_id = db.execute_query(query, (user_id_int, total_amount))
            
            # 创建订单详情并更新库存
            for item in items:
                dish_id = int(item['dish_id'])
                quantity = int(item['quantity'])
                dish = dish_info[dish_id]
                
                # 创建订单详情
                OrderItem.create_order_item(order_id, dish_id, quantity, dish['price'])
                
                # 更新库存（使用专门的库存更新方法）
                db.execute_update_stock(dish_id, -quantity)
            
            # 提交事务
            db.commit_transaction()
            
            return order_id
            
        except Exception as e:
            # 回滚事务
            db.rollback_transaction()
            raise e
    
    @staticmethod
    def update_order_status(order_id, status, user_id=None, operator_role=None):
        """
        更新订单状态
        order_id: 订单ID
        status: 新状态
        user_id: 当前操作用户ID（用于权限检查）
        operator_role: 当前操作用户角色
        """
        # 参数校验
        order_id_int = Order.validate_order_id(order_id)
        Order.validate_status(status)
        
        # 获取订单信息
        order = Order.get_order_by_id(order_id_int)
        if not order:
            raise ValueError(f"订单ID {order_id_int} 不存在")
        
        # 权限检查
        if operator_role:
            if not Order.check_modify_permission(order, user_id, operator_role):
                raise PermissionError("没有权限修改订单状态")
        
        # 检查状态转换是否合法
        current_status = order['status']
        
        # 已完成和已取消的订单不能修改状态
        if current_status in ['completed', 'cancelled']:
            raise ValueError(f"当前订单状态为 '{ORDER_STATUSES[current_status]}'，无法修改")
        
        # 不能从已完成或已取消状态修改为其他状态
        if current_status == 'completed' and status != 'completed':
            raise ValueError("已完成的订单不能修改状态")
        
        if current_status == 'cancelled' and status != 'cancelled':
            raise ValueError("已取消的订单不能修改状态")
        
        # 更新订单状态
        query = "UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        db.execute_query(query, (status, order_id_int))
        return True
    
    @staticmethod
    def cancel_order(order_id, user_id=None, operator_role=None):
        """
        取消订单（带事务保障）
        order_id: 订单ID
        user_id: 当前操作用户ID
        operator_role: 当前操作用户角色
        """
        # 参数校验
        order_id_int = Order.validate_order_id(order_id)
        
        # 获取订单详情
        order = Order.get_order_by_id(order_id_int)
        if not order:
            raise ValueError(f"订单ID {order_id_int} 不存在")
        
        # 权限检查
        if operator_role:
            if not Order.check_modify_permission(order, user_id, operator_role):
                raise PermissionError("没有权限取消订单")
        
        # 检查状态是否可以取消
        if order['status'] not in ['pending', 'preparing']:
            raise ValueError(f"当前订单状态为 '{ORDER_STATUSES[order['status']]}'，无法取消")
        
        # 开始事务
        db.begin_transaction()
        
        try:
            # 恢复库存
            order_items = order.get('items', [])
            for item in order_items:
                dish_id = item['dish_id']
                quantity = item['quantity']
                
                # 恢复库存
                db.execute_update_stock(dish_id, quantity)
            
            # 更新订单状态
            Order.update_order_status(order_id_int, 'cancelled')
            
            # 提交事务
            db.commit_transaction()
            
            return True
            
        except Exception as e:
            # 回滚事务
            db.rollback_transaction()
            raise e
    
    @staticmethod
    def search_orders(keyword, start_date=None, end_date=None, user_id=None):
        """
        搜索订单
        keyword: 搜索关键词
        start_date: 开始日期
        end_date: 结束日期
        user_id: 用户ID（用于限制普通用户只能查看自己的订单）
        """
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
        
        # 如果指定了用户ID，限制只能查看该用户的订单
        if user_id:
            try:
                user_id_int = int(user_id)
                conditions.append("o.user_id = ?")
                params.append(user_id_int)
            except (ValueError, TypeError):
                pass
        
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
        # 参数校验
        try:
            order_id_int = int(order_id)
            if order_id_int <= 0:
                raise ValueError("订单ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("订单ID格式无效")
        
        query = '''
            SELECT oi.*, d.name as dish_name
            FROM order_items oi
            LEFT JOIN dishes d ON oi.dish_id = d.id
            WHERE oi.order_id = ?
        '''
        return db.execute_query(query, (order_id_int,), fetch_all=True)
    
    @staticmethod
    def create_order_item(order_id, dish_id, quantity, price):
        """创建订单详情"""
        # 参数校验
        try:
            order_id_int = int(order_id)
            if order_id_int <= 0:
                raise ValueError("订单ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("订单ID格式无效")
        
        try:
            dish_id_int = int(dish_id)
            if dish_id_int <= 0:
                raise ValueError("菜品ID必须是正整数")
        except (ValueError, TypeError):
            raise ValueError("菜品ID格式无效")
        
        try:
            quantity_int = int(quantity)
            if quantity_int <= 0:
                raise ValueError("数量必须大于0")
        except (ValueError, TypeError):
            raise ValueError("数量格式无效")
        
        try:
            price_float = float(price)
            if price_float < 0:
                raise ValueError("价格不能为负数")
        except (ValueError, TypeError):
            raise ValueError("价格格式无效")
        
        query = '''
            INSERT INTO order_items (order_id, dish_id, quantity, price)
            VALUES (?, ?, ?, ?)
        '''
        return db.execute_query(query, (order_id_int, dish_id_int, quantity_int, price_float))
