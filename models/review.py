# 评价模型
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database import db

class Review:
    """评价模型类"""
    
    @staticmethod
    def get_all_reviews():
        """获取所有评价"""
        query = '''
            SELECT r.*, u.username as user_name, d.name as dish_name
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN dishes d ON r.dish_id = d.id
            ORDER BY r.created_at DESC
        '''
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def get_review_by_id(review_id):
        """根据ID获取评价"""
        query = '''
            SELECT r.*, u.username as user_name, d.name as dish_name
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN dishes d ON r.dish_id = d.id
            WHERE r.id = ?
        '''
        return db.execute_query(query, (review_id,), fetch_one=True)
    
    @staticmethod
    def get_reviews_by_user(user_id):
        """根据用户ID获取评价"""
        query = '''
            SELECT r.*, u.username as user_name, d.name as dish_name
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN dishes d ON r.dish_id = d.id
            WHERE r.user_id = ?
            ORDER BY r.created_at DESC
        '''
        return db.execute_query(query, (user_id,), fetch_all=True)
    
    @staticmethod
    def get_reviews_by_dish(dish_id):
        """根据菜品ID获取评价"""
        query = '''
            SELECT r.*, u.username as user_name, d.name as dish_name
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN dishes d ON r.dish_id = d.id
            WHERE r.dish_id = ?
            ORDER BY r.created_at DESC
        '''
        return db.execute_query(query, (dish_id,), fetch_all=True)
    
    @staticmethod
    def get_pending_reviews():
        """获取待处理的评价（差评）"""
        query = '''
            SELECT r.*, u.username as user_name, d.name as dish_name
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN dishes d ON r.dish_id = d.id
            WHERE r.rating <= 2 AND r.status = 'pending'
            ORDER BY r.created_at DESC
        '''
        return db.execute_query(query, fetch_all=True)
    
    @staticmethod
    def create_review(order_id, user_id, dish_id, rating, comment=None):
        """创建新评价"""
        query = '''
            INSERT INTO reviews (order_id, user_id, dish_id, rating, comment, status)
            VALUES (?, ?, ?, ?, ?, 'pending')
        '''
        return db.execute_query(query, (order_id, user_id, dish_id, rating, comment))
    
    @staticmethod
    def update_review_status(review_id, status):
        """更新评价状态"""
        query = "UPDATE reviews SET status = ? WHERE id = ?"
        db.execute_query(query, (status, review_id))
        return True
    
    @staticmethod
    def handle_negative_review(review_id, handle_note=None):
        """处理差评"""
        # 这里可以添加处理逻辑，比如记录处理笔记等
        return Review.update_review_status(review_id, 'handled')
    
    @staticmethod
    def get_average_rating(dish_id):
        """获取菜品的平均评分"""
        query = '''
            SELECT AVG(rating) as average_rating
            FROM reviews
            WHERE dish_id = ?
        '''
        result = db.execute_query(query, (dish_id,), fetch_one=True)
        return result['average_rating'] if result else None
    
    @staticmethod
    def search_reviews(keyword, min_rating=None, max_rating=None, status=None):
        """搜索评价"""
        conditions = []
        params = []
        
        if keyword:
            conditions.append("(r.comment LIKE ? OR u.username LIKE ? OR d.name LIKE ?)")
            like_keyword = f"%{keyword}%"
            params.extend([like_keyword, like_keyword, like_keyword])
        
        if min_rating is not None:
            conditions.append("r.rating >= ?")
            params.append(min_rating)
        
        if max_rating is not None:
            conditions.append("r.rating <= ?")
            params.append(max_rating)
        
        if status:
            conditions.append("r.status = ?")
            params.append(status)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        query = f'''
            SELECT r.*, u.username as user_name, d.name as dish_name
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.id
            LEFT JOIN dishes d ON r.dish_id = d.id
            WHERE {where_clause}
            ORDER BY r.created_at DESC
        '''
        return db.execute_query(query, tuple(params), fetch_all=True)
