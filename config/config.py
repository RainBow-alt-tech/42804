# 系统配置
import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据库配置
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'canteen.db')

# 角色配置
ROLES = {
    'admin': '管理员',
    'chef': '厨师',
    'cashier': '收银员',
    'user': '普通用户'
}

# 订单状态
ORDER_STATUSES = {
    'pending': '待处理',
    'preparing': '制作中',
    'completed': '已完成',
    'cancelled': '已取消'
}

# 评价等级
REVIEW_RATINGS = [1, 2, 3, 4, 5]

# 默认管理员账户
DEFAULT_ADMIN = {
    'username': 'admin',
    'password': 'admin123',
    'role': 'admin'
}
