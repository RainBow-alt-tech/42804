# 主窗口
import tkinter as tk
from tkinter import messagebox
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config import ROLES
from models.user import User

class MainWindow:
    """主窗口类"""
    
    def __init__(self, parent, current_user):
        """初始化主窗口"""
        self.parent = parent
        self.current_user = current_user
        
        # 设置窗口属性
        self.parent.title(f"食堂管理系统 - {ROLES[current_user['role']]}: {current_user['username']}")
        self.parent.geometry("800x600")
        self.parent.resizable(True, True)
        
        # 创建界面组件
        self.create_widgets()
        
        # 显示欢迎信息
        self.show_welcome_message()
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建菜单栏
        self.create_menu()
        
        # 创建主内容区域
        self.create_main_content()
        
        # 创建状态栏
        self.create_status_bar()
    
    def create_menu(self):
        """创建菜单栏"""
        # 创建菜单栏
        self.menu_bar = tk.Menu(self.parent)
        self.parent.config(menu=self.menu_bar)
        
        # 系统菜单
        self.system_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="系统", menu=self.system_menu)
        self.system_menu.add_command(label="修改密码", command=self.change_password)
        self.system_menu.add_separator()
        self.system_menu.add_command(label="退出登录", command=self.logout)
        self.system_menu.add_command(label="退出系统", command=self.exit_system)
        
        # 用户管理菜单（仅管理员可见）
        if User.has_permission(self.current_user['role'], 'admin'):
            self.user_menu = tk.Menu(self.menu_bar, tearoff=0)
            self.menu_bar.add_cascade(label="用户管理", menu=self.user_menu)
            self.user_menu.add_command(label="用户列表", command=self.open_user_management)
        
        # 菜品管理菜单（管理员和厨师可见）
        if User.has_permission(self.current_user['role'], 'chef'):
            self.dish_menu = tk.Menu(self.menu_bar, tearoff=0)
            self.menu_bar.add_cascade(label="菜品管理", menu=self.dish_menu)
            self.dish_menu.add_command(label="菜品列表", command=self.open_dish_management)
            self.dish_menu.add_command(label="菜品种类", command=self.open_category_management)
        
        # 订单管理菜单（所有用户可见）
        self.order_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="订单管理", menu=self.order_menu)
        self.order_menu.add_command(label="新建订单", command=self.open_new_order)
        self.order_menu.add_command(label="订单列表", command=self.open_order_list)
        
        # 消费结算菜单（管理员和收银员可见）
        if User.has_permission(self.current_user['role'], 'cashier'):
            self.finance_menu = tk.Menu(self.menu_bar, tearoff=0)
            self.menu_bar.add_cascade(label="消费结算", menu=self.finance_menu)
            self.finance_menu.add_command(label="营业统计", command=self.open_finance_statistics)
            self.finance_menu.add_command(label="结算对账", command=self.open_finance_check)
        
        # 评价管理菜单（管理员和厨师可见）
        if User.has_permission(self.current_user['role'], 'chef'):
            self.review_menu = tk.Menu(self.menu_bar, tearoff=0)
            self.menu_bar.add_cascade(label="评价管理", menu=self.review_menu)
            self.review_menu.add_command(label="评价列表", command=self.open_review_list)
            self.review_menu.add_command(label="差评处理", command=self.open_negative_review_handling)
        
        # 帮助菜单
        self.help_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="帮助", menu=self.help_menu)
        self.help_menu.add_command(label="关于", command=self.show_about)
    
    def create_main_content(self):
        """创建主内容区域"""
        # 主内容框架
        self.main_frame = tk.Frame(self.parent)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 欢迎标签
        welcome_label = tk.Label(
            self.main_frame, 
            text=f"欢迎使用食堂管理系统", 
            font=("Arial", 24, "bold")
        )
        welcome_label.pack(pady=40)
        
        # 用户信息
        user_info = f"""
当前用户: {self.current_user['username']}
用户角色: {ROLES[self.current_user['role']]}
登录时间: {self.current_user['created_at']}
        """
        user_info_label = tk.Label(
            self.main_frame,
            text=user_info,
            font=("Arial", 14),
            justify=tk.LEFT
        )
        user_info_label.pack(pady=20)
        
        # 功能按钮区域
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(pady=40)
        
        # 快捷功能按钮
        buttons = []
        
        # 新建订单（所有用户）
        buttons.append(("新建订单", self.open_new_order))
        
        # 订单列表（所有用户）
        buttons.append(("订单列表", self.open_order_list))
        
        # 菜品列表（管理员和厨师）
        if User.has_permission(self.current_user['role'], 'chef'):
            buttons.append(("菜品管理", self.open_dish_management))
        
        # 用户管理（仅管理员）
        if User.has_permission(self.current_user['role'], 'admin'):
            buttons.append(("用户管理", self.open_user_management))
        
        # 营业统计（管理员和收银员）
        if User.has_permission(self.current_user['role'], 'cashier'):
            buttons.append(("营业统计", self.open_finance_statistics))
        
        # 排列按钮
        for i, (text, command) in enumerate(buttons):
            row = i // 3
            col = i % 3
            btn = tk.Button(
                button_frame,
                text=text,
                font=("Arial", 14, "bold"),
                width=15,
                height=2,
                command=command
            )
            btn.grid(row=row, column=col, padx=10, pady=10)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = tk.Label(
            self.parent,
            text=f"当前用户: {self.current_user['username']} | 角色: {ROLES[self.current_user['role']]}",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def show_welcome_message(self):
        """显示欢迎信息"""
        pass  # 可以在这里添加欢迎信息的显示逻辑
    
    # 菜单功能实现
    def change_password(self):
        """修改密码"""
        messagebox.showinfo("提示", "修改密码功能开发中...")
    
    def logout(self):
        """退出登录"""
        if messagebox.askyesno("确认", "确定要退出登录吗？"):
            self.parent.destroy()
            # 重新启动登录窗口
            from views.login_window import LoginWindow
            root = tk.Tk()
            def on_login_success(user):
                root.destroy()
                main_root = tk.Tk()
                MainWindow(main_root, user)
                main_root.mainloop()
            LoginWindow(root, on_login_success)
            root.mainloop()
    
    def exit_system(self):
        """退出系统"""
        if messagebox.askyesno("确认", "确定要退出系统吗？"):
            self.parent.destroy()
    
    # 功能窗口打开方法
    def open_user_management(self):
        """打开用户管理窗口"""
        try:
            from views.user_management_window import UserManagementWindow
            user_management_window = tk.Toplevel(self.parent)
            UserManagementWindow(user_management_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "用户管理功能开发中...")
    
    def open_dish_management(self):
        """打开菜品管理窗口"""
        try:
            from views.dish_management_window import DishManagementWindow
            dish_management_window = tk.Toplevel(self.parent)
            DishManagementWindow(dish_management_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "菜品管理功能开发中...")
    
    def open_category_management(self):
        """打开菜品种类管理窗口"""
        try:
            from views.category_management_window import CategoryManagementWindow
            category_management_window = tk.Toplevel(self.parent)
            CategoryManagementWindow(category_management_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "菜品种类管理功能开发中...")
    
    def open_new_order(self):
        """打开新建订单窗口"""
        try:
            from views.new_order_window import NewOrderWindow
            new_order_window = tk.Toplevel(self.parent)
            NewOrderWindow(new_order_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "新建订单功能开发中...")
    
    def open_order_list(self):
        """打开订单列表窗口"""
        try:
            from views.order_list_window import OrderListWindow
            order_list_window = tk.Toplevel(self.parent)
            OrderListWindow(order_list_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "订单列表功能开发中...")
    
    def open_finance_statistics(self):
        """打开营业统计窗口"""
        try:
            from views.finance_statistics_window import FinanceStatisticsWindow
            finance_statistics_window = tk.Toplevel(self.parent)
            FinanceStatisticsWindow(finance_statistics_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "营业统计功能开发中...")
    
    def open_finance_check(self):
        """打开结算对账窗口"""
        try:
            from views.finance_check_window import FinanceCheckWindow
            finance_check_window = tk.Toplevel(self.parent)
            FinanceCheckWindow(finance_check_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "结算对账功能开发中...")
    
    def open_review_list(self):
        """打开评价列表窗口"""
        try:
            from views.review_list_window import ReviewListWindow
            review_list_window = tk.Toplevel(self.parent)
            ReviewListWindow(review_list_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "评价列表功能开发中...")
    
    def open_negative_review_handling(self):
        """打开差评处理窗口"""
        try:
            from views.negative_review_handling_window import NegativeReviewHandlingWindow
            negative_review_window = tk.Toplevel(self.parent)
            NegativeReviewHandlingWindow(negative_review_window, self.current_user)
        except ImportError:
            messagebox.showinfo("提示", "差评处理功能开发中...")
    
    def show_about(self):
        """显示关于信息"""
        messagebox.showinfo(
            "关于",
            "食堂管理系统 v1.0\n\n"
            "技术栈: Python + Tkinter + SQLite\n\n"
            "功能: 用户管理、菜品管理、订单管理、消费结算、评价反馈\n\n"
            "默认管理员账户: admin / admin123"
        )
