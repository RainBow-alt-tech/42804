# 财务统计模型
import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db
from models.order import Order

class Finance:
    """财务统计模型类"""
    
    @staticmethod
    def get_total_revenue(start_date=None, end_date=None):
        """获取指定日期范围内的总营收"""
        # 构建查询条件
        conditions = ["status = 'completed'"]
        params = []
        
        if start_date:
            conditions.append("date(created_at) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(created_at) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions)
        
        query = f'''
            SELECT SUM(total_amount) as total_revenue
            FROM orders
            WHERE {where_clause}
        '''
        
        result = db.execute_query(query, tuple(params), fetch_one=True)
        return result['total_revenue'] if result and result['total_revenue'] else 0.0
    
    @staticmethod
    def get_order_count(start_date=None, end_date=None, status=None):
        """获取指定日期范围内的订单数量"""
        # 构建查询条件
        conditions = []
        params = []
        
        if status:
            conditions.append("status = ?")
            params.append(status)
        
        if start_date:
            conditions.append("date(created_at) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(created_at) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        query = f'''
            SELECT COUNT(*) as order_count
            FROM orders
            WHERE {where_clause}
        '''
        
        result = db.execute_query(query, tuple(params), fetch_one=True)
        return result['order_count'] if result else 0
    
    @staticmethod
    def get_daily_statistics(start_date, end_date):
        """获取每日统计数据"""
        query = '''
            SELECT 
                date(created_at) as order_date,
                COUNT(*) as order_count,
                SUM(total_amount) as total_revenue
            FROM orders
            WHERE status = 'completed'
              AND date(created_at) >= ?
              AND date(created_at) <= ?
            GROUP BY date(created_at)
            ORDER BY order_date
        '''
        
        return db.execute_query(query, (start_date, end_date), fetch_all=True)
    
    @staticmethod
    def get_popular_dishes(start_date=None, end_date=None, limit=10):
        """获取热销菜品排行"""
        # 构建查询条件
        conditions = ["o.status = 'completed'"]
        params = []
        
        if start_date:
            conditions.append("date(o.created_at) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(o.created_at) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions)
        
        query = f'''
            SELECT 
                d.id as dish_id,
                d.name as dish_name,
                SUM(oi.quantity) as total_quantity,
                SUM(oi.quantity * oi.price) as total_sales
            FROM order_items oi
            LEFT JOIN orders o ON oi.order_id = o.id
            LEFT JOIN dishes d ON oi.dish_id = d.id
            WHERE {where_clause}
            GROUP BY d.id, d.name
            ORDER BY total_quantity DESC
            LIMIT ?
        '''
        
        params.append(limit)
        return db.execute_query(query, tuple(params), fetch_all=True)
    
    @staticmethod
    def get_sales_by_category(start_date=None, end_date=None):
        """按菜品种类统计销售额"""
        # 构建查询条件
        conditions = ["o.status = 'completed'"]
        params = []
        
        if start_date:
            conditions.append("date(o.created_at) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(o.created_at) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions)
        
        query = f'''
            SELECT 
                c.id as category_id,
                c.name as category_name,
                SUM(oi.quantity) as total_quantity,
                SUM(oi.quantity * oi.price) as total_sales
            FROM order_items oi
            LEFT JOIN orders o ON oi.order_id = o.id
            LEFT JOIN dishes d ON oi.dish_id = d.id
            LEFT JOIN categories c ON d.category_id = c.id
            WHERE {where_clause}
            GROUP BY c.id, c.name
            ORDER BY total_sales DESC
        '''
        
        return db.execute_query(query, tuple(params), fetch_all=True)
    
    @staticmethod
    def get_revenue_summary(period='today'):
        """获取营收摘要"""
        today = datetime.now().date()
        
        if period == 'today':
            start_date = today.strftime('%Y-%m-%d')
            end_date = today.strftime('%Y-%m-%d')
        elif period == 'week':
            # 本周开始（周一）
            start_date = (today - timedelta(days=today.weekday())).strftime('%Y-%m-%d')
            end_date = today.strftime('%Y-%m-%d')
        elif period == 'month':
            # 本月开始
            start_date = today.replace(day=1).strftime('%Y-%m-%d')
            end_date = today.strftime('%Y-%m-%d')
        else:
            # 全部时间
            start_date = None
            end_date = None
        
        # 获取统计数据
        total_revenue = Finance.get_total_revenue(start_date, end_date)
        completed_orders = Finance.get_order_count(start_date, end_date, 'completed')
        pending_orders = Finance.get_order_count(start_date, end_date, 'pending')
        cancelled_orders = Finance.get_order_count(start_date, end_date, 'cancelled')
        
        return {
            'period': period,
            'start_date': start_date,
            'end_date': end_date,
            'total_revenue': total_revenue,
            'completed_orders': completed_orders,
            'pending_orders': pending_orders,
            'cancelled_orders': cancelled_orders
        }
    
    @staticmethod
    def get_finance_report(start_date, end_date):
        """生成财务报表"""
        # 获取基础统计
        total_revenue = Finance.get_total_revenue(start_date, end_date)
        total_orders = Finance.get_order_count(start_date, end_date, 'completed')
        
        # 获取每日统计
        daily_stats = Finance.get_daily_statistics(start_date, end_date)
        
        # 获取热销菜品
        popular_dishes = Finance.get_popular_dishes(start_date, end_date)
        
        # 获取按种类统计
        category_stats = Finance.get_sales_by_category(start_date, end_date)
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'total_revenue': total_revenue,
            'total_orders': total_orders,
            'daily_statistics': daily_stats,
            'popular_dishes': popular_dishes,
            'category_statistics': category_stats
        }
