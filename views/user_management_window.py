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
        
        # 权限检查 - 只有管理员可以访问用户管理
        if not User.has_permission(self.current_user['role'], 'admin'):
            messagebox.showerror("权限错误", "只有管理员可以访问用户管理")
            self.parent.destroy()
            return
        
        # 设置窗口属性
        self.parent.title("用户管理")
        self.parent.geometry("850x650")
        self.parent.resizable(True, True)
        
        # 存储当前选中的用户
        self.selected_user_id = None
        self.selected_user = None
        
        # 创建界面组件
        self.create_widgets()
        
        # 刷新用户列表
        self.refresh_user_list()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部工具栏
        toolbar_frame = tk.LabelFrame(self.parent, text="操作", font=("Arial", 10, "bold"))
        toolbar_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 左侧按钮区
        buttons_frame = tk.Frame(toolbar_frame)
        buttons_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=10)
        
        # 添加用户按钮
        self.add_button = tk.Button(
            buttons_frame,
            text="➕ 添加用户",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#4CAF50",
            fg="white",
            activebackground="#45a049",
            command=self.open_add_user_dialog
        )
        self.add_button.pack(side=tk.LEFT, padx=5)
        
        # 编辑用户按钮
        self.edit_button = tk.Button(
            buttons_frame,
            text="✏️ 编辑用户",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#2196F3",
            fg="white",
            activebackground="#1976D2",
            command=self.open_edit_user_dialog,
            state=tk.DISABLED
        )
        self.edit_button.pack(side=tk.LEFT, padx=5)
        
        # 删除用户按钮
        self.delete_button = tk.Button(
            buttons_frame,
            text="🗑️ 删除用户",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#f44336",
            fg="white",
            activebackground="#d32f2f",
            command=self.delete_user,
            state=tk.DISABLED
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        # 刷新按钮
        self.refresh_button = tk.Button(
            buttons_frame,
            text="🔄 刷新",
            font=("Arial", 10, "bold"),
            width=10,
            bg="#607D8B",
            fg="white",
            activebackground="#546E7A",
            command=self.refresh_user_list
        )
        self.refresh_button.pack(side=tk.LEFT, padx=5)
        
        # 右侧搜索区
        search_frame = tk.Frame(toolbar_frame)
        search_frame.pack(side=tk.RIGHT, padx=10, pady=10)
        
        tk.Label(search_frame, text="🔍 搜索:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.search_entry = tk.Entry(
            search_frame,
            font=("Arial", 10),
            width=25,
            relief=tk.SOLID,
            borderwidth=1
        )
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind("<KeyRelease>", self.search_users)
        
        self.search_button = tk.Button(
            search_frame,
            text="搜索",
            font=("Arial", 10),
            width=8,
            command=self.search_users
        )
        self.search_button.pack(side=tk.LEFT, padx=5)
        
        # 用户列表区域
        list_frame = tk.LabelFrame(self.parent, text="用户列表", font=("Arial", 10, "bold"))
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建表格
        columns = ("ID", "用户名", "角色", "创建时间", "更新时间")
        self.user_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=15
        )
        
        # 设置列标题和对齐方式
        column_config = {
            "ID": {"width": 80, "anchor": tk.CENTER},
            "用户名": {"width": 150, "anchor": tk.W},
            "角色": {"width": 100, "anchor": tk.CENTER},
            "创建时间": {"width": 200, "anchor": tk.CENTER},
            "更新时间": {"width": 200, "anchor": tk.CENTER}
        }
        
        for col in columns:
            config = column_config.get(col, {"width": 100, "anchor": tk.CENTER})
            self.user_tree.heading(col, text=col, anchor=config["anchor"])
            self.user_tree.column(col, width=config["width"], anchor=config["anchor"])
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.user_tree.yview)
        scrollbar_x = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.user_tree.xview)
        self.user_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # 布局
        self.user_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.user_tree.bind("<<TreeviewSelect>>", self.on_user_select)
        self.user_tree.bind("<Double-1>", lambda event: self.open_edit_user_dialog())
        
        # 底部状态栏
        status_frame = tk.Frame(self.parent, relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=5)
        
        self.status_label = tk.Label(
            status_frame,
            text="共 0 个用户 | 提示: 双击用户可编辑",
            font=("Arial", 9),
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # 当前用户信息
        self.user_info_label = tk.Label(
            status_frame,
            text=f"当前用户: {self.current_user['username']} ({ROLES[self.current_user['role']]})",
            font=("Arial", 9),
            anchor=tk.E
        )
        self.user_info_label.pack(side=tk.RIGHT, padx=10, pady=5)
    
    def refresh_user_list(self):
        """刷新用户列表"""
        try:
            # 清空现有数据
            for item in self.user_tree.get_children():
                self.user_tree.delete(item)
            
            # 获取所有用户
            users = User.get_all_users()
            
            # 填充表格
            for user in users:
                # 转换角色名称
                role_name = ROLES.get(user['role'], user['role'])
                
                # 添加标记用于区分不同角色
                tag = "admin" if user['role'] == 'admin' else "normal"
                
                self.user_tree.insert(
                    "",
                    tk.END,
                    values=(
                        user['id'],
                        user['username'],
                        role_name,
                        user['created_at'],
                        user['updated_at']
                    ),
                    tags=(tag,)
                )
            
            # 设置行颜色
            self.user_tree.tag_configure("admin", background="#FFF3E0")  # 管理员橙色背景
            
            # 更新状态栏
            self.status_label.config(text=f"共 {len(users)} 个用户 | 提示: 双击用户可编辑")
            
            # 重置选中状态
            self.selected_user_id = None
            self.selected_user = None
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("错误", f"刷新用户列表失败: {str(e)}")
    
    def search_users(self, event=None):
        """搜索用户"""
        try:
            keyword = self.search_entry.get().strip().lower()
            
            # 如果搜索词为空，刷新完整列表
            if not keyword:
                self.refresh_user_list()
                return
            
            # 清空现有数据
            for item in self.user_tree.get_children():
                self.user_tree.delete(item)
            
            # 获取所有用户
            all_users = User.get_all_users()
            
            # 过滤用户
            filtered_users = []
            for user in all_users:
                role_name = ROLES.get(user['role'], user['role'])
                if (keyword in str(user['id']).lower() or
                    keyword in user['username'].lower() or
                    keyword in role_name.lower()):
                    filtered_users.append(user)
            
            # 填充表格
            for user in filtered_users:
                role_name = ROLES.get(user['role'], user['role'])
                tag = "admin" if user['role'] == 'admin' else "normal"
                
                self.user_tree.insert(
                    "",
                    tk.END,
                    values=(
                        user['id'],
                        user['username'],
                        role_name,
                        user['created_at'],
                        user['updated_at']
                    ),
                    tags=(tag,)
                )
            
            # 更新状态栏
            self.status_label.config(text=f"搜索结果: 共 {len(filtered_users)} 个用户")
            
            # 重置选中状态
            self.selected_user_id = None
            self.selected_user = None
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("错误", f"搜索用户失败: {str(e)}")
    
    def on_user_select(self, event=None):
        """用户选择事件"""
        try:
            selected_items = self.user_tree.selection()
            if selected_items:
                item = selected_items[0]
                values = self.user_tree.item(item, "values")
                self.selected_user_id = values[0]
                
                # 获取完整的用户信息
                try:
                    self.selected_user = User.get_user_by_id(self.selected_user_id)
                except:
                    self.selected_user = None
                
                # 启用编辑和删除按钮
                self.edit_button.config(state=tk.NORMAL)
                self.delete_button.config(state=tk.NORMAL)
            else:
                self.selected_user_id = None
                self.selected_user = None
                self.edit_button.config(state=tk.DISABLED)
                self.delete_button.config(state=tk.DISABLED)
        except Exception as e:
            messagebox.showerror("错误", f"选择用户失败: {str(e)}")
    
    def _create_user_form(self, parent, title, user_data=None):
        """
        创建用户表单（通用方法，减少代码重复）
        user_data: 如果是编辑模式，传入用户数据
        """
        # 创建对话框
        dialog = tk.Toplevel(parent)
        dialog.title(title)
        dialog.geometry("400x380")
        dialog.resizable(False, False)
        dialog.transient(parent)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # 创建表单框架
        form_frame = tk.LabelFrame(dialog, text="用户信息", font=("Arial", 10, "bold"))
        form_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 用户名
        tk.Label(form_frame, text="用户名:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=12, sticky=tk.W)
        username_entry = tk.Entry(form_frame, font=("Arial", 10), width=28, relief=tk.SOLID, borderwidth=1)
        username_entry.grid(row=0, column=1, padx=10, pady=12)
        
        # 用户名提示
        username_hint = tk.Label(
            form_frame,
            text=f"(长度 {User.MIN_USERNAME_LENGTH}-{User.MAX_USERNAME_LENGTH} 个字符，只能包含字母、数字、下划线)",
            font=("Arial", 8),
            fg="gray"
        )
        username_hint.grid(row=1, column=0, columnspan=2, padx=10, sticky=tk.W)
        
        # 密码
        password_label_text = "新密码:" if user_data else "密码:"
        tk.Label(form_frame, text=password_label_text, font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=12, sticky=tk.W)
        password_entry = tk.Entry(form_frame, font=("Arial", 10), width=28, show="*", relief=tk.SOLID, borderwidth=1)
        password_entry.grid(row=2, column=1, padx=10, pady=12)
        
        # 确认密码
        tk.Label(form_frame, text="确认密码:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=12, sticky=tk.W)
        confirm_password_entry = tk.Entry(form_frame, font=("Arial", 10), width=28, show="*", relief=tk.SOLID, borderwidth=1)
        confirm_password_entry.grid(row=3, column=1, padx=10, pady=12)
        
        # 密码提示
        if not user_data:
            password_hint = tk.Label(
                form_frame,
                text=f"(密码长度不少于 {User.MIN_PASSWORD_LENGTH} 个字符)",
                font=("Arial", 8),
                fg="gray"
            )
            password_hint.grid(row=4, column=0, columnspan=2, padx=10, sticky=tk.W)
        else:
            password_hint = tk.Label(
                form_frame,
                text="(留空表示不修改密码)",
                font=("Arial", 8),
                fg="gray"
            )
            password_hint.grid(row=4, column=0, columnspan=2, padx=10, sticky=tk.W)
        
        # 角色
        tk.Label(form_frame, text="角色:", font=("Arial", 10)).grid(row=5, column=0, padx=10, pady=12, sticky=tk.W)
        role_var = tk.StringVar(value="user")
        role_frame = tk.Frame(form_frame)
        role_frame.grid(row=5, column=1, padx=10, pady=12, sticky=tk.W)
        
        # 角色选项
        role_options = [
            ("user", "普通用户"),
            ("cashier", "收银员"),
            ("chef", "厨师"),
            ("admin", "管理员")
        ]
        
        for i, (role_key, role_name) in enumerate(role_options):
            rb = tk.Radiobutton(
                role_frame,
                text=role_name,
                variable=role_var,
                value=role_key,
                font=("Arial", 10)
            )
            rb.grid(row=0, column=i, padx=5)
        
        # 如果是编辑模式，填充数据
        if user_data:
            username_entry.insert(0, user_data['username'])
            role_var.set(user_data['role'])
            
            # 不能修改自己的角色
            if str(user_data['id']) == str(self.current_user['id']):
                for widget in role_frame.winfo_children():
                    widget.config(state=tk.DISABLED)
        
        # 按钮区域
        button_frame = tk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=15, pady=15)
        
        def validate_and_get_data():
            """验证表单并返回数据"""
            username = username_entry.get().strip()
            password = password_entry.get()
            confirm_password = confirm_password_entry.get()
            role = role_var.get()
            
            # 验证用户名
            try:
                User.validate_username(username)
            except ValueError as e:
                messagebox.showwarning("输入错误", str(e), parent=dialog)
                username_entry.focus()
                return None
            
            # 验证密码
            if not user_data or password:  # 新增用户或修改密码时需要验证
                try:
                    if password:
                        User.validate_password(password)
                    elif not user_data:  # 新增用户必须输入密码
                        raise ValueError("密码不能为空")
                except ValueError as e:
                    messagebox.showwarning("输入错误", str(e), parent=dialog)
                    password_entry.focus()
                    return None
                
                # 确认密码匹配
                if password and password != confirm_password:
                    messagebox.showerror("输入错误", "两次输入的密码不一致", parent=dialog)
                    confirm_password_entry.delete(0, tk.END)
                    confirm_password_entry.focus()
                    return None
            
            return {
                'username': username,
                'password': password,
                'role': role
            }
        
        return dialog, validate_and_get_data, username_entry, password_entry
    
    def open_add_user_dialog(self):
        """打开添加用户对话框"""
        dialog, validate_and_get_data, username_entry, _ = self._create_user_form(
            self.parent,
            "添加用户"
        )
        
        def save_user():
            """保存用户"""
            data = validate_and_get_data()
            if not data:
                return
            
            try:
                # 检查用户名是否已存在
                existing_user = User.get_user_by_username(data['username'])
                if existing_user:
                    messagebox.showerror("错误", f"用户名 '{data['username']}' 已存在", parent=dialog)
                    username_entry.delete(0, tk.END)
                    username_entry.focus()
                    return
                
                # 创建用户
                User.create_user(
                    username=data['username'],
                    password=data['password'],
                    role=data['role']
                )
                
                messagebox.showinfo("成功", "用户添加成功！", parent=dialog)
                dialog.destroy()
                self.refresh_user_list()
                
            except ValueError as e:
                messagebox.showwarning("输入错误", str(e), parent=dialog)
            except Exception as e:
                messagebox.showerror("错误", f"添加用户失败: {str(e)}", parent=dialog)
        
        # 获取按钮区域
        button_frame = dialog.winfo_children()[-1]
        
        tk.Button(
            button_frame,
            text="💾 保存",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#4CAF50",
            fg="white",
            command=save_user
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="❌ 取消",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#9E9E9E",
            fg="white",
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def open_edit_user_dialog(self):
        """打开编辑用户对话框"""
        if not self.selected_user_id or not self.selected_user:
            messagebox.showwarning("提示", "请先选择一个用户")
            return
        
        dialog, validate_and_get_data, username_entry, _ = self._create_user_form(
            self.parent,
            f"编辑用户 - {self.selected_user['username']}",
            user_data=self.selected_user
        )
        
        def update_user():
            """更新用户"""
            data = validate_and_get_data()
            if not data:
                return
            
            try:
                # 检查用户名是否已被其他用户使用
                existing_user = User.get_user_by_username(data['username'])
                if existing_user and str(existing_user['id']) != str(self.selected_user_id):
                    messagebox.showerror("错误", f"用户名 '{data['username']}' 已被其他用户使用", parent=dialog)
                    username_entry.delete(0, tk.END)
                    username_entry.focus()
                    return
                
                # 准备更新数据
                update_data = {
                    'username': data['username'],
                    'role': data['role']
                }
                
                # 如果输入了新密码
                if data['password']:
                    update_data['password'] = data['password']
                
                # 更新用户
                User.update_user(self.selected_user_id, **update_data)
                
                messagebox.showinfo("成功", "用户信息更新成功！", parent=dialog)
                dialog.destroy()
                self.refresh_user_list()
                
            except ValueError as e:
                messagebox.showwarning("输入错误", str(e), parent=dialog)
            except Exception as e:
                messagebox.showerror("错误", f"更新用户失败: {str(e)}", parent=dialog)
        
        # 获取按钮区域
        button_frame = dialog.winfo_children()[-1]
        
        tk.Button(
            button_frame,
            text="💾 保存",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#2196F3",
            fg="white",
            command=update_user
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="❌ 取消",
            font=("Arial", 10, "bold"),
            width=12,
            bg="#9E9E9E",
            fg="white",
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def delete_user(self):
        """删除用户"""
        if not self.selected_user_id or not self.selected_user:
            messagebox.showwarning("提示", "请先选择一个用户")
            return
        
        username = self.selected_user['username']
        user_id = self.selected_user['id']
        
        # 不能删除自己
        if str(user_id) == str(self.current_user['id']):
            messagebox.showerror("错误", "不能删除当前登录的用户")
            return
        
        # 检查是否有关联数据
        try:
            has_orders = User.check_user_orders(user_id)
            has_reviews = User.check_user_reviews(user_id)
            
            if has_orders or has_reviews:
                related_info = []
                if has_orders:
                    related_info.append("订单")
                if has_reviews:
                    related_info.append("评价")
                
                messagebox.showerror(
                    "删除失败",
                    f"用户 '{username}' 有关联的{', '.join(related_info)}数据，无法删除。\n"
                    "请先删除或转移这些关联数据。"
                )
                return
        except Exception as e:
            messagebox.showerror("错误", f"检查关联数据失败: {str(e)}")
            return
        
        # 确认删除
        confirm_msg = f"确定要删除用户 '{username}' 吗？\n\n此操作不可恢复！"
        if not messagebox.askyesno("确认删除", confirm_msg, icon=messagebox.WARNING):
            return
        
        # 删除用户
        try:
            User.delete_user(user_id, operator_role=self.current_user['role'])
            messagebox.showinfo("成功", f"用户 '{username}' 删除成功！")
            self.refresh_user_list()
        except PermissionError as e:
            messagebox.showerror("权限错误", str(e))
        except ValueError as e:
            messagebox.showerror("错误", str(e))
        except Exception as e:
            messagebox.showerror("错误", f"删除用户失败: {str(e)}")
