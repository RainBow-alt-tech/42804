# 数据库连接和初始化
import sqlite3
import os
import sys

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
        return cls._instance
    
    def connect(self):
        """连接到数据库"""
        if self._connection is None:
            # 确保数据库目录存在
            os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
            self._connection = sqlite3.connect(DATABASE_PATH)
            self._connection.row_factory = sqlite3.Row
            print(f"已连接到数据库: {DATABASE_PATH}")
        return self._connection
    
    def close(self):
        """关闭数据库连接"""
        if self._connection is not None:
            self._connection.close()
            self._connection = None
            print("数据库连接已关闭")
    
    def init_database(self):
        """初始化数据库表"""
        conn = self.connect()
        cursor = conn.cursor()
        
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
                price REAL NOT NULL,
                stock INTEGER DEFAULT 0,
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
                total_amount REAL NOT NULL,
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
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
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
                rating INTEGER NOT NULL,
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
            # 创建默认管理员账户
            cursor.execute('''
                INSERT INTO users (username, password, role)
                VALUES (?, ?, ?)
            ''', (DEFAULT_ADMIN['username'], DEFAULT_ADMIN['password'], DEFAULT_ADMIN['role']))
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
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"数据库错误: {e}")
            conn.rollback()
            raise
        finally:
            cursor.close()

# 单例实例
db = Database()
