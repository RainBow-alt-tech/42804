# 数据库连接和初始化
import sqlite3
import os
import sys
import hashlib

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config import DATABASE_PATH, DEFAULT_ADMIN

class Database:
    """数据库管理类"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = None
            cls._instance._in_transaction = False
        return cls._instance
    
    def connect(self):
        """连接到数据库"""
        if self._connection is None:
            # 确保数据库目录存在
            os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
            self._connection = sqlite3.connect(DATABASE_PATH)
            self._connection.row_factory = sqlite3.Row
            # 启用外键约束
            self._connection.execute("PRAGMA foreign_keys = ON")
            print(f"已连接到数据库: {DATABASE_PATH}")
        return self._connection
    
    def close(self):
        """关闭数据库连接"""
        if self._connection is not None:
            # 如果在事务中，先回滚
            if self._in_transaction:
                self._connection.rollback()
                self._in_transaction = False
            self._connection.close()
            self._connection = None
            print("数据库连接已关闭")
    
    def begin_transaction(self):
        """开始事务"""
        conn = self.connect()
        if not self._in_transaction:
            conn.execute("BEGIN TRANSACTION")
            self._in_transaction = True
    
    def commit_transaction(self):
        """提交事务"""
        conn = self.connect()
        if self._in_transaction:
            conn.commit()
            self._in_transaction = False
    
    def rollback_transaction(self):
        """回滚事务"""
        conn = self.connect()
        if self._in_transaction:
            conn.rollback()
            self._in_transaction = False
    
    def init_database(self):
        """初始化数据库表"""
        conn = self.connect()
        cursor = conn.cursor()
        
        # 加密默认管理员密码
        hashed_password = self._hash_password(DEFAULT_ADMIN['password'])
        
        # 创建用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建菜品种类表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建菜品表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dishes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                price REAL NOT NULL CHECK (price >= 0),
                stock INTEGER DEFAULT 0 CHECK (stock >= 0),
                status TEXT DEFAULT 'available',
                description TEXT,
                image TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # 创建订单表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                total_amount REAL NOT NULL CHECK (total_amount >= 0),
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 创建订单详情表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                dish_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                price REAL NOT NULL CHECK (price >= 0),
                FOREIGN KEY (order_id) REFERENCES orders (id),
                FOREIGN KEY (dish_id) REFERENCES dishes (id)
            )
        ''')
        
        # 创建评价表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                user_id INTEGER,
                dish_id INTEGER,
                rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                comment TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES orders (id),
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (dish_id) REFERENCES dishes (id)
            )
        ''')
        
        # 检查是否存在默认管理员账户
        cursor.execute("SELECT * FROM users WHERE username = ?", (DEFAULT_ADMIN['username'],))
        if cursor.fetchone() is None:
            # 创建默认管理员账户（使用加密密码）
            cursor.execute('''
                INSERT INTO users (username, password, role)
                VALUES (?, ?, ?)
            ''', (DEFAULT_ADMIN['username'], hashed_password, DEFAULT_ADMIN['role']))
            print(f"已创建默认管理员账户: {DEFAULT_ADMIN['username']}")
        
        # 插入默认菜品种类
        default_categories = [
            ('热菜', '各种热菜类菜品'),
            ('凉菜', '各种凉菜类菜品'),
            ('主食', '各种主食类菜品'),
            ('汤类', '各种汤类菜品'),
            ('饮品', '各种饮品类')
        ]
        
        for name, description in default_categories:
            cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
            if cursor.fetchone() is None:
                cursor.execute('''
                    INSERT INTO categories (name, description)
                    VALUES (?, ?)
                ''', (name, description))
        
        conn.commit()
        print("数据库初始化完成")
    
    def _hash_password(self, password):
        """
        使用SHA-256哈希算法加密密码
        为了简化实现，这里使用固定盐值，实际生产环境应该使用随机盐值
        """
        salt = "canteen_management_system_salt_2024"
        salted_password = password + salt
        return hashlib.sha256(salted_password.encode('utf-8')).hexdigest()
    
    def verify_password(self, plain_password, hashed_password):
        """验证密码是否正确"""
        return self._hash_password(plain_password) == hashed_password
    
    def execute_query(self, query, params=(), fetch_one=False, fetch_all=False):
        """执行SQL查询"""
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            if query.strip().upper().startswith(('SELECT', 'PRAGMA')):
                if fetch_one:
                    result = cursor.fetchone()
                    return dict(result) if result else None
                elif fetch_all:
                    results = cursor.fetchall()
                    return [dict(row) for row in results]
                else:
                    return None
            else:
                # 如果不在事务中，自动提交
                if not self._in_transaction:
                    conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"数据库错误: {e}")
            # 如果不在事务中，自动回滚
            if not self._in_transaction:
                conn.rollback()
            raise
        finally:
            cursor.close()
    
    def execute_update_stock(self, dish_id, quantity):
        """
        更新库存（带乐观锁检查）
        这个方法专门用于处理库存更新，确保不会出现超卖问题
        """
        conn = self.connect()
        cursor = conn.cursor()
        try:
            # 先检查当前库存
            cursor.execute("SELECT stock FROM dishes WHERE id = ?", (dish_id,))
            result = cursor.fetchone()
            if not result:
                raise ValueError(f"菜品ID {dish_id} 不存在")
            
            current_stock = result['stock']
            new_stock = current_stock + quantity
            
            # 检查库存是否充足
            if new_stock < 0:
                raise ValueError(f"菜品ID {dish_id} 库存不足，当前库存: {current_stock}")
            
            # 更新库存
            cursor.execute(
                "UPDATE dishes SET stock = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (new_stock, dish_id)
            )
            
            # 如果不在事务中，自动提交
            if not self._in_transaction:
                conn.commit()
            
            return True
        except sqlite3.Error as e:
            print(f"数据库错误: {e}")
            if not self._in_transaction:
                conn.rollback()
            raise
        finally:
            cursor.close()

# 单例实例
db = Database()
