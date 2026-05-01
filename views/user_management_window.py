# 用户管理窗口
import tkinter as tk
from tkinter import messagebox, ttk
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from config.config import ROLES

class UserManagementWindow:
    """用户管理窗口类"""
    
    def __init__(self, parent, current_user):
        """初始化用户管理窗口"""
        self.parent = parent
        self.current_user = current_user
        
        # 设置窗口属性
        self.parent.title("用户管理")
        self.parent.geometry("800x600")
        self.parent.resizable(True, True)
        
        # 存储当前选中的用户
        self.selected_user_id = None
        
        # 创建界面组件
        self.create_widgets()
        
        # 刷新用户列表
        self.refresh_user_list()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部工具栏
        toolbar_frame = tk.Frame(self.parent)
        toolbar_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 添加用户按钮
        self.add_button = tk.Button(
            toolbar_frame,
            text="添加用户",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.open_add_user_dialog
        )
        self.add_button.pack(side=tk.LEFT, padx=5)
        
        # 编辑用户按钮
        self.edit_button = tk.Button(
            toolbar_frame,
            text="编辑用户",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.open_edit_user_dialog,
            state=tk.DISABLED
        )
        self.edit_button.pack(side=tk.LEFT, padx=5)
        
        # 删除用户按钮
        self.delete_button = tk.Button(
            toolbar_frame,
            text="删除用户",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.delete_user,
            state=tk.DISABLED
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        # 刷新按钮
        self.refresh_button = tk.Button(
            toolbar_frame,
            text="刷新",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.refresh_user_list
        )
        self.refresh_button.pack(side=tk.LEFT, padx=5)
        
        # 搜索框
        search_frame = tk.Frame(toolbar_frame)
        search_frame.pack(side=tk.RIGHT, padx=5)
        
        tk.Label(search_frame, text="搜索:").pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=20)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind("<KeyRelease>", self.search_users)
        
        # 用户列表
        list_frame = tk.Frame(self.parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建表格
        columns = ("ID", "用户名", "角色", "创建时间", "更新时间")
        self.user_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        # 设置列标题
        for col in columns:
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=120, anchor=tk.CENTER)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=scrollbar.set)
        
        # 布局
        self.user_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.user_tree.bind("<<TreeviewSelect>>", self.on_user_select)
        
        # 底部状态栏
        status_frame = tk.Frame(self.parent)
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="共 0 个用户",
            font=("Arial", 10)
        )
        self.status_label.pack(side=tk.LEFT)
    
    def refresh_user_list(self):
        """刷新用户列表"""
        # 清空现有数据
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        
        # 获取所有用户
        users = User.get_all_users()
        
        # 填充表格
        for user in users:
            # 转换角色名称
            role_name = ROLES.get(user['role'], user['role'])
            
            self.user_tree.insert(
                "",
                tk.END,
                values=(
                    user['id'],
                    user['username'],
                    role_name,
                    user['created_at'],
                    user['updated_at']
                )
            )
        
        # 更新状态栏
        self.status_label.config(text=f"共 {len(users)} 个用户")
        
        # 重置选中状态
        self.selected_user_id = None
        self.edit_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
    
    def search_users(self, event=None):
        """搜索用户"""
        keyword = self.search_entry.get().strip().lower()
        
        # 清空现有数据
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        
        # 获取所有用户
        all_users = User.get_all_users()
        
        # 过滤用户
        filtered_users = []
        for user in all_users:
            if (keyword in str(user['id']).lower() or
                keyword in user['username'].lower() or
                keyword in ROLES.get(user['role'], user['role']).lower()):
                filtered_users.append(user)
        
        # 填充表格
        for user in filtered_users:
            role_name = ROLES.get(user['role'], user['role'])
            self.user_tree.insert(
                "",
                tk.END,
                values=(
                    user['id'],
                    user['username'],
                    role_name,
                    user['created_at'],
                    user['updated_at']
                )
            )
        
        # 更新状态栏
        self.status_label.config(text=f"共 {len(filtered_users)} 个用户")
    
    def on_user_select(self, event=None):
        """用户选择事件"""
        selected_items = self.user_tree.selection()
        if selected_items:
            item = selected_items[0]
            values = self.user_tree.item(item, "values")
            self.selected_user_id = values[0]
            
            # 启用编辑和删除按钮
            self.edit_button.config(state=tk.NORMAL)
            self.delete_button.config(state=tk.NORMAL)
        else:
            self.selected_user_id = None
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
    
    def open_add_user_dialog(self):
        """打开添加用户对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.parent)
        dialog.title("添加用户")
        dialog.geometry("350x300")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # 创建组件
        # 用户名
        tk.Label(dialog, text="用户名:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        username_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        username_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # 密码
        tk.Label(dialog, text="密码:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        password_entry = tk.Entry(dialog, font=("Arial", 10), width=25, show="*")
        password_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # 确认密码
        tk.Label(dialog, text="确认密码:", font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        confirm_password_entry = tk.Entry(dialog, font=("Arial", 10), width=25, show="*")
        confirm_password_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # 角色
        tk.Label(dialog, text="角色:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        role_var = tk.StringVar(value="user")
        role_frame = tk.Frame(dialog)
        role_frame.grid(row=3, column=1, padx=10, pady=10, sticky=tk.W)
        
        for role_key, role_name in ROLES.items():
            tk.Radiobutton(
                role_frame,
                text=role_name,
                variable=role_var,
                value=role_key,
                font=("Arial", 10)
            ).pack(side=tk.LEFT, padx=5)
        
        # 按钮区域
        button_frame = tk.Frame(dialog)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        def save_user():
            """保存用户"""
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            confirm_password = confirm_password_entry.get().strip()
            role = role_var.get()
            
            # 验证输入
            if not username:
                messagebox.showwarning("警告", "请输入用户名", parent=dialog)
                username_entry.focus()
                return
            
            if not password:
                messagebox.showwarning("警告", "请输入密码", parent=dialog)
                password_entry.focus()
                return
            
            if password != confirm_password:
                messagebox.showerror("错误", "两次输入的密码不一致", parent=dialog)
                confirm_password_entry.delete(0, tk.END)
                confirm_password_entry.focus()
                return
            
            # 检查用户名是否已存在
            existing_user = User.get_user_by_username(username)
            if existing_user:
                messagebox.showerror("错误", "用户名已存在", parent=dialog)
                username_entry.delete(0, tk.END)
                username_entry.focus()
                return
            
            # 创建用户
            try:
                User.create_user(username, password, role)
                messagebox.showinfo("成功", "用户添加成功", parent=dialog)
                dialog.destroy()
                self.refresh_user_list()
            except Exception as e:
                messagebox.showerror("错误", f"添加用户失败: {str(e)}", parent=dialog)
        
        tk.Button(
            button_frame,
            text="保存",
            font=("Arial", 10, "bold"),
            width=10,
            command=save_user
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="取消",
            font=("Arial", 10, "bold"),
            width=10,
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def open_edit_user_dialog(self):
        """打开编辑用户对话框"""
        if not self.selected_user_id:
            messagebox.showwarning("警告", "请先选择一个用户")
            return
        
        # 获取用户信息
        user = User.get_user_by_id(self.selected_user_id)
        if not user:
            messagebox.showerror("错误", "用户不存在")
            self.refresh_user_list()
            return
        
        # 创建对话框
        dialog = tk.Toplevel(self.parent)
        dialog.title("编辑用户")
        dialog.geometry("350x300")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # 创建组件
        # 用户名
        tk.Label(dialog, text="用户名:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        username_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        username_entry.insert(0, user['username'])
        username_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # 密码（留空表示不修改）
        tk.Label(dialog, text="新密码:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        password_entry = tk.Entry(dialog, font=("Arial", 10), width=25, show="*")
        password_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # 确认密码
        tk.Label(dialog, text="确认密码:", font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        confirm_password_entry = tk.Entry(dialog, font=("Arial", 10), width=25, show="*")
        confirm_password_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # 角色
        tk.Label(dialog, text="角色:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        role_var = tk.StringVar(value=user['role'])
        role_frame = tk.Frame(dialog)
        role_frame.grid(row=3, column=1, padx=10, pady=10, sticky=tk.W)
        
        for role_key, role_name in ROLES.items():
            tk.Radiobutton(
                role_frame,
                text=role_name,
                variable=role_var,
                value=role_key,
                font=("Arial", 10)
            ).pack(side=tk.LEFT, padx=5)
        
        # 按钮区域
        button_frame = tk.Frame(dialog)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        def update_user():
            """更新用户"""
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            confirm_password = confirm_password_entry.get().strip()
            role = role_var.get()
            
            # 验证输入
            if not username:
                messagebox.showwarning("警告", "请输入用户名", parent=dialog)
                username_entry.focus()
                return
            
            # 检查密码
            if password:
                if password != confirm_password:
                    messagebox.showerror("错误", "两次输入的密码不一致", parent=dialog)
                    confirm_password_entry.delete(0, tk.END)
                    confirm_password_entry.focus()
                    return
            
            # 检查用户名是否已被其他用户使用
            existing_user = User.get_user_by_username(username)
            if existing_user and str(existing_user['id']) != str(self.selected_user_id):
                messagebox.showerror("错误", "用户名已被其他用户使用", parent=dialog)
                username_entry.delete(0, tk.END)
                username_entry.focus()
                return
            
            # 准备更新数据
            update_data = {
                'username': username,
                'role': role
            }
            
            if password:
                update_data['password'] = password
            
            # 更新用户
            try:
                User.update_user(self.selected_user_id, **update_data)
                messagebox.showinfo("成功", "用户信息更新成功", parent=dialog)
                dialog.destroy()
                self.refresh_user_list()
            except Exception as e:
                messagebox.showerror("错误", f"更新用户失败: {str(e)}", parent=dialog)
        
        tk.Button(
            button_frame,
            text="保存",
            font=("Arial", 10, "bold"),
            width=10,
            command=update_user
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="取消",
            font=("Arial", 10, "bold"),
            width=10,
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def delete_user(self):
        """删除用户"""
        if not self.selected_user_id:
            messagebox.showwarning("警告", "请先选择一个用户")
            return
        
        # 不能删除自己
        if str(self.selected_user_id) == str(self.current_user['id']):
            messagebox.showerror("错误", "不能删除当前登录的用户")
            return
        
        # 确认删除
        if not messagebox.askyesno("确认", "确定要删除该用户吗？"):
            return
        
        # 删除用户
        try:
            User.delete_user(self.selected_user_id)
            messagebox.showinfo("成功", "用户删除成功")
            self.refresh_user_list()
        except Exception as e:
            messagebox.showerror("错误", f"删除用户失败: {str(e)}")
