# 营业统计窗口
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.finance import Finance
from models.user import User

class FinanceStatisticsWindow:
    """营业统计窗口类"""
    
    def __init__(self, parent, current_user):
        """初始化营业统计窗口"""
        self.parent = parent
        self.current_user = current_user
        
        # 设置窗口属性
        self.parent.title("营业统计")
        self.parent.geometry("900x700")
        self.parent.resizable(True, True)
        
        # 创建界面组件
        self.create_widgets()
        
        # 加载默认统计（今日）
        self.load_statistics('today')
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部时间选择区
        period_frame = tk.LabelFrame(self.parent, text="统计周期", font=("Arial", 10, "bold"))
        period_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 快速选择按钮
        quick_frame = tk.Frame(period_frame)
        quick_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(quick_frame, text="快速选择:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.today_button = tk.Button(
            quick_frame,
            text="今日",
            font=("Arial", 10),
            width=8,
            command=lambda: self.load_statistics('today')
        )
        self.today_button.pack(side=tk.LEFT, padx=5)
        
        self.week_button = tk.Button(
            quick_frame,
            text="本周",
            font=("Arial", 10),
            width=8,
            command=lambda: self.load_statistics('week')
        )
        self.week_button.pack(side=tk.LEFT, padx=5)
        
        self.month_button = tk.Button(
            quick_frame,
            text="本月",
            font=("Arial", 10),
            width=8,
            command=lambda: self.load_statistics('month')
        )
        self.month_button.pack(side=tk.LEFT, padx=5)
        
        self.all_button = tk.Button(
            quick_frame,
            text="全部",
            font=("Arial", 10),
            width=8,
            command=lambda: self.load_statistics('all')
        )
        self.all_button.pack(side=tk.LEFT, padx=5)
        
        # 自定义日期范围
        custom_frame = tk.Frame(period_frame)
        custom_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(custom_frame, text="自定义:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Label(custom_frame, text="开始日期:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        today = datetime.now().strftime('%Y-%m-%d')
        self.start_date_var = tk.StringVar(value=today)
        self.start_date_entry = tk.Entry(
            custom_frame,
            textvariable=self.start_date_var,
            font=("Arial", 10),
            width=12
        )
        self.start_date_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(custom_frame, text="结束日期:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.end_date_var = tk.StringVar(value=today)
        self.end_date_entry = tk.Entry(
            custom_frame,
            textvariable=self.end_date_var,
            font=("Arial", 10),
            width=12
        )
        self.end_date_entry.pack(side=tk.LEFT, padx=5)
        
        self.query_button = tk.Button(
            custom_frame,
            text="查询",
            font=("Arial", 10, "bold"),
            width=8,
            command=self.query_custom_date
        )
        self.query_button.pack(side=tk.LEFT, padx=10)
        
        # 统计摘要区
        summary_frame = tk.LabelFrame(self.parent, text="统计摘要", font=("Arial", 10, "bold"))
        summary_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 创建四个统计卡片
        cards_frame = tk.Frame(summary_frame)
        cards_frame.pack(fill=tk.X, padx=5, pady=10)
        
        # 总营收卡片
        self.revenue_card = tk.LabelFrame(cards_frame, text="总营收", font=("Arial", 10))
        self.revenue_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.revenue_label = tk.Label(
            self.revenue_card,
            text="¥0.00",
            font=("Arial", 20, "bold"),
            fg="green"
        )
        self.revenue_label.pack(pady=10)
        
        # 已完成订单卡片
        self.completed_card = tk.LabelFrame(cards_frame, text="已完成订单", font=("Arial", 10))
        self.completed_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.completed_label = tk.Label(
            self.completed_card,
            text="0",
            font=("Arial", 20, "bold"),
            fg="blue"
        )
        self.completed_label.pack(pady=10)
        
        # 待处理订单卡片
        self.pending_card = tk.LabelFrame(cards_frame, text="待处理订单", font=("Arial", 10))
        self.pending_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.pending_label = tk.Label(
            self.pending_card,
            text="0",
            font=("Arial", 20, "bold"),
            fg="orange"
        )
        self.pending_label.pack(pady=10)
        
        # 已取消订单卡片
        self.cancelled_card = tk.LabelFrame(cards_frame, text="已取消订单", font=("Arial", 10))
        self.cancelled_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.cancelled_label = tk.Label(
            self.cancelled_card,
            text="0",
            font=("Arial", 20, "bold"),
            fg="red"
        )
        self.cancelled_label.pack(pady=10)
        
        # 详细统计区（使用Notebook）
        notebook_frame = tk.Frame(self.parent)
        notebook_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 每日统计标签页
        self.daily_frame = tk.Frame(self.notebook)
        self.notebook.add(self.daily_frame, text="每日统计")
        
        # 创建每日统计表格
        daily_columns = ("日期", "订单数量", "营收")
        self.daily_tree = ttk.Treeview(
            self.daily_frame,
            columns=daily_columns,
            show="headings"
        )
        
        for col in daily_columns:
            self.daily_tree.heading(col, text=col)
            self.daily_tree.column(col, width=150, anchor=tk.CENTER)
        
        daily_scrollbar = ttk.Scrollbar(self.daily_frame, orient=tk.VERTICAL, command=self.daily_tree.yview)
        self.daily_tree.configure(yscrollcommand=daily_scrollbar.set)
        
        self.daily_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        daily_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 热销菜品标签页
        self.popular_frame = tk.Frame(self.notebook)
        self.notebook.add(self.popular_frame, text="热销菜品")
        
        # 创建热销菜品表格
        popular_columns = ("排名", "菜品名称", "销售数量", "销售额")
        self.popular_tree = ttk.Treeview(
            self.popular_frame,
            columns=popular_columns,
            show="headings"
        )
        
        for col in popular_columns:
            self.popular_tree.heading(col, text=col)
            self.popular_tree.column(col, width=150, anchor=tk.CENTER)
        
        popular_scrollbar = ttk.Scrollbar(self.popular_frame, orient=tk.VERTICAL, command=self.popular_tree.yview)
        self.popular_tree.configure(yscrollcommand=popular_scrollbar.set)
        
        self.popular_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        popular_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 种类统计标签页
        self.category_frame = tk.Frame(self.notebook)
        self.notebook.add(self.category_frame, text="种类统计")
        
        # 创建种类统计表格
        category_columns = ("种类名称", "销售数量", "销售额", "占比")
        self.category_tree = ttk.Treeview(
            self.category_frame,
            columns=category_columns,
            show="headings"
        )
        
        for col in category_columns:
            self.category_tree.heading(col, text=col)
            self.category_tree.column(col, width=150, anchor=tk.CENTER)
        
        category_scrollbar = ttk.Scrollbar(self.category_frame, orient=tk.VERTICAL, command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=category_scrollbar.set)
        
        self.category_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        category_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def load_statistics(self, period):
        """加载统计数据"""
        try:
            # 获取统计摘要
            summary = Finance.get_revenue_summary(period)
            
            # 更新摘要显示
            self.revenue_label.config(text=f"¥{summary['total_revenue']:.2f}")
            self.completed_label.config(text=str(summary['completed_orders']))
            self.pending_label.config(text=str(summary['pending_orders']))
            self.cancelled_label.config(text=str(summary['cancelled_orders']))
            
            # 获取详细统计
            if period == 'all':
                # 如果是全部时间，设置一个较早的开始日期
                start_date = '2000-01-01'
                end_date = datetime.now().strftime('%Y-%m-%d')
            else:
                start_date = summary['start_date']
                end_date = summary['end_date']
            
            if start_date and end_date:
                # 获取详细报表
                report = Finance.get_finance_report(start_date, end_date)
                
                # 更新每日统计
                self.update_daily_statistics(report['daily_statistics'])
                
                # 更新热销菜品
                self.update_popular_dishes(report['popular_dishes'])
                
                # 更新种类统计
                self.update_category_statistics(report['category_statistics'], report['total_revenue'])
            
        except Exception as e:
            messagebox.showerror("错误", f"加载统计数据失败: {str(e)}")
    
    def query_custom_date(self):
        """查询自定义日期范围"""
        start_date = self.start_date_var.get().strip()
        end_date = self.end_date_var.get().strip()
        
        # 验证日期格式
        try:
            datetime.strptime(start_date, '%Y-%m-%d')
            datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("错误", "日期格式错误，请使用 YYYY-MM-DD 格式")
            return
        
        # 验证日期范围
        if start_date > end_date:
            messagebox.showerror("错误", "开始日期不能晚于结束日期")
            return
        
        try:
            # 获取统计摘要
            total_revenue = Finance.get_total_revenue(start_date, end_date)
            completed_orders = Finance.get_order_count(start_date, end_date, 'completed')
            pending_orders = Finance.get_order_count(start_date, end_date, 'pending')
            cancelled_orders = Finance.get_order_count(start_date, end_date, 'cancelled')
            
            # 更新摘要显示
            self.revenue_label.config(text=f"¥{total_revenue:.2f}")
            self.completed_label.config(text=str(completed_orders))
            self.pending_label.config(text=str(pending_orders))
            self.cancelled_label.config(text=str(cancelled_orders))
            
            # 获取详细报表
            report = Finance.get_finance_report(start_date, end_date)
            
            # 更新每日统计
            self.update_daily_statistics(report['daily_statistics'])
            
            # 更新热销菜品
            self.update_popular_dishes(report['popular_dishes'])
            
            # 更新种类统计
            self.update_category_statistics(report['category_statistics'], report['total_revenue'])
            
        except Exception as e:
            messagebox.showerror("错误", f"查询统计数据失败: {str(e)}")
    
    def update_daily_statistics(self, daily_stats):
        """更新每日统计表格"""
        # 清空现有数据
        for item in self.daily_tree.get_children():
            self.daily_tree.delete(item)
        
        # 填充数据
        for stat in daily_stats:
            self.daily_tree.insert(
                "",
                tk.END,
                values=(
                    stat['order_date'],
                    stat['order_count'],
                    f"¥{stat['total_revenue']:.2f}"
                )
            )
    
    def update_popular_dishes(self, popular_dishes):
        """更新热销菜品表格"""
        # 清空现有数据
        for item in self.popular_tree.get_children():
            self.popular_tree.delete(item)
        
        # 填充数据
        for i, dish in enumerate(popular_dishes, 1):
            self.popular_tree.insert(
                "",
                tk.END,
                values=(
                    i,
                    dish['dish_name'],
                    dish['total_quantity'],
                    f"¥{dish['total_sales']:.2f}"
                )
            )
    
    def update_category_statistics(self, category_stats, total_revenue):
        """更新种类统计表格"""
        # 清空现有数据
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        # 计算总销售额（用于计算占比）
        total_sales = sum(stat['total_sales'] for stat in category_stats) if category_stats else 0
        
        # 填充数据
        for stat in category_stats:
            # 计算占比
            percentage = (stat['total_sales'] / total_sales * 100) if total_sales > 0 else 0
            
            self.category_tree.insert(
                "",
                tk.END,
                values=(
                    stat['category_name'] or '未分类',
                    stat['total_quantity'],
                    f"¥{stat['total_sales']:.2f}",
                    f"{percentage:.1f}%"
                )
            )
