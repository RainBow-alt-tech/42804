# 登录窗口
import tkinter as tk
from tkinter import messagebox
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from config.config import ROLES

class LoginWindow:
    """登录窗口类"""
    
    def __init__(self, parent, on_login_success):
        """初始化登录窗口"""
        self.parent = parent
        self.on_login_success = on_login_success
        
        # 设置窗口属性
        self.parent.title("食堂管理系统 - 登录")
        self.parent.geometry("400x300")
        self.parent.resizable(False, False)
        
        # 创建界面组件
        self.create_widgets()
    
    def create_widgets(self):
        """创建界面组件"""
        # 标题
        title_label = tk.Label(self.parent, text="食堂管理系统", font=("Arial", 24, "bold"))
        title_label.pack(pady=30)
        
        # 用户名输入框
        username_frame = tk.Frame(self.parent)
        username_frame.pack(pady=10)
        
        tk.Label(username_frame, text="用户名:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.username_entry = tk.Entry(username_frame, font=("Arial", 12), width=20)
        self.username_entry.pack(side=tk.LEFT)
        self.username_entry.insert(0, "admin")
        
        # 密码输入框
        password_frame = tk.Frame(self.parent)
        password_frame.pack(pady=10)
        
        tk.Label(password_frame, text="密码:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.password_entry = tk.Entry(password_frame, font=("Arial", 12), width=20, show="*")
        self.password_entry.pack(side=tk.LEFT)
        self.password_entry.insert(0, "admin123")
        
        # 按钮区域
        button_frame = tk.Frame(self.parent)
        button_frame.pack(pady=20)
        
        self.login_button = tk.Button(button_frame, text="登录", font=("Arial", 12), width=10, command=self.login)
        self.login_button.pack(side=tk.LEFT, padx=10)
        
        self.register_button = tk.Button(button_frame, text="注册", font=("Arial", 12), width=10, command=self.open_register_window)
        self.register_button.pack(side=tk.LEFT, padx=10)
        
        # 绑定回车键
        self.parent.bind("<Return>", lambda event: self.login())
    
    def login(self):
        """登录功能"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        # 验证输入
        if not username:
            messagebox.showwarning("警告", "请输入用户名")
            self.username_entry.focus()
            return
        
        if not password:
            messagebox.showwarning("警告", "请输入密码")
            self.password_entry.focus()
            return
        
        # 验证用户
        try:
            user = User.authenticate(username, password)
            if user:
                messagebox.showinfo("成功", f"登录成功！欢迎 {ROLES[user['role']]}: {user['username']}")
                self.on_login_success(user)
            else:
                messagebox.showerror("错误", "用户名或密码错误")
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus()
        except Exception as e:
            messagebox.showerror("错误", f"登录失败: {str(e)}")
    
    def open_register_window(self):
        """打开注册窗口"""
        # 隐藏登录窗口
        self.parent.withdraw()
        
        # 创建注册窗口
        register_window = tk.Toplevel()
        RegisterWindow(register_window, self.on_register_success)
    
    def on_register_success(self):
        """注册成功回调"""
        # 显示登录窗口
        self.parent.deiconify()
        messagebox.showinfo("成功", "注册成功，请登录")


class RegisterWindow:
    """注册窗口类"""
    
    def __init__(self, parent, on_register_success):
        """初始化注册窗口"""
        self.parent = parent
        self.on_register_success = on_register_success
        
        # 设置窗口属性
        self.parent.title("食堂管理系统 - 注册")
        self.parent.geometry("400x350")
        self.parent.resizable(False, False)
        
        # 创建界面组件
        self.create_widgets()
        
        # 绑定关闭事件
        self.parent.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def create_widgets(self):
        """创建界面组件"""
        # 标题
        title_label = tk.Label(self.parent, text="用户注册", font=("Arial", 20, "bold"))
        title_label.pack(pady=20)
        
        # 用户名输入框
        username_frame = tk.Frame(self.parent)
        username_frame.pack(pady=8)
        
        tk.Label(username_frame, text="用户名:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.username_entry = tk.Entry(username_frame, font=("Arial", 12), width=20)
        self.username_entry.pack(side=tk.LEFT)
        
        # 密码输入框
        password_frame = tk.Frame(self.parent)
        password_frame.pack(pady=8)
        
        tk.Label(password_frame, text="密码:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.password_entry = tk.Entry(password_frame, font=("Arial", 12), width=20, show="*")
        self.password_entry.pack(side=tk.LEFT)
        
        # 确认密码输入框
        confirm_password_frame = tk.Frame(self.parent)
        confirm_password_frame.pack(pady=8)
        
        tk.Label(confirm_password_frame, text="确认密码:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.confirm_password_entry = tk.Entry(confirm_password_frame, font=("Arial", 12), width=20, show="*")
        self.confirm_password_entry.pack(side=tk.LEFT)
        
        # 角色选择
        role_frame = tk.Frame(self.parent)
        role_frame.pack(pady=8)
        
        tk.Label(role_frame, text="角色:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.role_var = tk.StringVar(value="user")
        role_options = [("普通用户", "user")]
        
        for text, value in role_options:
            tk.Radiobutton(role_frame, text=text, variable=self.role_var, value=value, font=("Arial", 12)).pack(side=tk.LEFT)
        
        # 按钮区域
        button_frame = tk.Frame(self.parent)
        button_frame.pack(pady=20)
        
        self.register_button = tk.Button(button_frame, text="注册", font=("Arial", 12), width=10, command=self.register)
        self.register_button.pack(side=tk.LEFT, padx=10)
        
        self.cancel_button = tk.Button(button_frame, text="取消", font=("Arial", 12), width=10, command=self.on_close)
        self.cancel_button.pack(side=tk.LEFT, padx=10)
    
    def register(self):
        """注册功能"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        confirm_password = self.confirm_password_entry.get().strip()
        role = self.role_var.get()
        
        # 验证输入
        if not username:
            messagebox.showwarning("警告", "请输入用户名")
            self.username_entry.focus()
            return
        
        if not password:
            messagebox.showwarning("警告", "请输入密码")
            self.password_entry.focus()
            return
        
        if not confirm_password:
            messagebox.showwarning("警告", "请确认密码")
            self.confirm_password_entry.focus()
            return
        
        if password != confirm_password:
            messagebox.showerror("错误", "两次输入的密码不一致")
            self.confirm_password_entry.delete(0, tk.END)
            self.confirm_password_entry.focus()
            return
        
        # 检查用户名是否已存在
        try:
            existing_user = User.get_user_by_username(username)
            if existing_user:
                messagebox.showerror("错误", "用户名已存在")
                self.username_entry.delete(0, tk.END)
                self.username_entry.focus()
                return
            
            # 创建用户
            User.create_user(username, password, role)
            messagebox.showinfo("成功", "注册成功！")
            self.on_close()
            self.on_register_success()
        except Exception as e:
            messagebox.showerror("错误", f"注册失败: {str(e)}")
    
    def on_close(self):
        """关闭窗口"""
        self.parent.destroy()
