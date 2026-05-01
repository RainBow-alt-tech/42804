# 菜品管理窗口
import tkinter as tk
from tkinter import messagebox, ttk
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.dish import Dish
from models.category import Category
from config.config import ROLES

class DishManagementWindow:
    """菜品管理窗口类"""
    
    def __init__(self, parent, current_user):
        """初始化菜品管理窗口"""
        self.parent = parent
        self.current_user = current_user
        
        # 设置窗口属性
        self.parent.title("菜品管理")
        self.parent.geometry("900x600")
        self.parent.resizable(True, True)
        
        # 存储当前选中的菜品
        self.selected_dish_id = None
        
        # 创建界面组件
        self.create_widgets()
        
        # 刷新菜品列表
        self.refresh_dish_list()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部工具栏
        toolbar_frame = tk.Frame(self.parent)
        toolbar_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 添加菜品按钮
        self.add_button = tk.Button(
            toolbar_frame,
            text="添加菜品",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.open_add_dish_dialog
        )
        self.add_button.pack(side=tk.LEFT, padx=5)
        
        # 编辑菜品按钮
        self.edit_button = tk.Button(
            toolbar_frame,
            text="编辑菜品",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.open_edit_dish_dialog,
            state=tk.DISABLED
        )
        self.edit_button.pack(side=tk.LEFT, padx=5)
        
        # 删除菜品按钮
        self.delete_button = tk.Button(
            toolbar_frame,
            text="删除菜品",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.delete_dish,
            state=tk.DISABLED
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        # 刷新按钮
        self.refresh_button = tk.Button(
            toolbar_frame,
            text="刷新",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.refresh_dish_list
        )
        self.refresh_button.pack(side=tk.LEFT, padx=5)
        
        # 种类筛选
        filter_frame = tk.Frame(toolbar_frame)
        filter_frame.pack(side=tk.RIGHT, padx=5)
        
        tk.Label(filter_frame, text="种类筛选:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.category_var = tk.StringVar(value="全部")
        self.category_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.category_var,
            font=("Arial", 10),
            width=15,
            state="readonly"
        )
        self.category_combo.pack(side=tk.LEFT, padx=5)
        self.category_combo.bind("<<ComboboxSelected>>", self.filter_by_category)
        
        # 加载种类列表
        self.load_categories()
        
        # 搜索框
        search_frame = tk.Frame(self.parent)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(search_frame, text="搜索:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        
        self.search_button = tk.Button(
            search_frame,
            text="搜索",
            font=("Arial", 10),
            width=8,
            command=self.search_dishes
        )
        self.search_button.pack(side=tk.LEFT, padx=5)
        
        # 菜品列表
        list_frame = tk.Frame(self.parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建表格
        columns = ("ID", "菜品名称", "种类", "价格", "库存", "状态", "创建时间", "更新时间")
        self.dish_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        # 设置列标题
        column_widths = {
            "ID": 50,
            "菜品名称": 150,
            "种类": 100,
            "价格": 80,
            "库存": 80,
            "状态": 80,
            "创建时间": 150,
            "更新时间": 150
        }
        
        for col in columns:
            self.dish_tree.heading(col, text=col)
            self.dish_tree.column(col, width=column_widths.get(col, 100), anchor=tk.CENTER)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.dish_tree.yview)
        scrollbar_x = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.dish_tree.xview)
        self.dish_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # 布局
        self.dish_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.dish_tree.bind("<<TreeviewSelect>>", self.on_dish_select)
        
        # 底部状态栏
        status_frame = tk.Frame(self.parent)
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="共 0 个菜品",
            font=("Arial", 10)
        )
        self.status_label.pack(side=tk.LEFT)
    
    def load_categories(self):
        """加载菜品种类"""
        categories = Category.get_all_categories()
        
        # 准备下拉列表选项
        category_names = ["全部"]
        self.category_id_map = {"全部": None}
        
        for category in categories:
            category_names.append(category['name'])
            self.category_id_map[category['name']] = category['id']
        
        # 设置下拉列表
        self.category_combo['values'] = category_names
    
    def refresh_dish_list(self):
        """刷新菜品列表"""
        # 清空现有数据
        for item in self.dish_tree.get_children():
            self.dish_tree.delete(item)
        
        # 获取所有菜品
        dishes = Dish.get_all_dishes()
        
        # 填充表格
        for dish in dishes:
            # 转换状态
            status_text = "可用" if dish['status'] == 'available' else "不可用"
            
            self.dish_tree.insert(
                "",
                tk.END,
                values=(
                    dish['id'],
                    dish['name'],
                    dish.get('category_name', ''),
                    f"¥{dish['price']:.2f}",
                    dish['stock'],
                    status_text,
                    dish['created_at'],
                    dish['updated_at']
                )
            )
        
        # 更新状态栏
        self.status_label.config(text=f"共 {len(dishes)} 个菜品")
        
        # 重置选中状态
        self.selected_dish_id = None
        self.edit_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)
    
    def filter_by_category(self, event=None):
        """按种类筛选"""
        category_name = self.category_var.get()
        
        if category_name == "全部":
            self.refresh_dish_list()
            return
        
        # 获取选中的种类ID
        category_id = self.category_id_map.get(category_name)
        
        if category_id:
            # 清空现有数据
            for item in self.dish_tree.get_children():
                self.dish_tree.delete(item)
            
            # 获取该种类的菜品
            dishes = Dish.get_dishes_by_category(category_id)
            
            # 填充表格
            for dish in dishes:
                status_text = "可用" if dish['status'] == 'available' else "不可用"
                self.dish_tree.insert(
                    "",
                    tk.END,
                    values=(
                        dish['id'],
                        dish['name'],
                        dish.get('category_name', ''),
                        f"¥{dish['price']:.2f}",
                        dish['stock'],
                        status_text,
                        dish['created_at'],
                        dish['updated_at']
                    )
                )
            
            # 更新状态栏
            self.status_label.config(text=f"共 {len(dishes)} 个菜品")
    
    def search_dishes(self):
        """搜索菜品"""
        keyword = self.search_entry.get().strip()
        
        if not keyword:
            self.refresh_dish_list()
            return
        
        # 清空现有数据
        for item in self.dish_tree.get_children():
            self.dish_tree.delete(item)
        
        # 搜索菜品
        dishes = Dish.search_dishes(keyword)
        
        # 填充表格
        for dish in dishes:
            status_text = "可用" if dish['status'] == 'available' else "不可用"
            self.dish_tree.insert(
                "",
                tk.END,
                values=(
                    dish['id'],
                    dish['name'],
                    dish.get('category_name', ''),
                    f"¥{dish['price']:.2f}",
                    dish['stock'],
                    status_text,
                    dish['created_at'],
                    dish['updated_at']
                )
            )
        
        # 更新状态栏
        self.status_label.config(text=f"共 {len(dishes)} 个菜品")
    
    def on_dish_select(self, event=None):
        """菜品选择事件"""
        selected_items = self.dish_tree.selection()
        if selected_items:
            item = selected_items[0]
            values = self.dish_tree.item(item, "values")
            self.selected_dish_id = values[0]
            
            # 启用编辑和删除按钮
            self.edit_button.config(state=tk.NORMAL)
            self.delete_button.config(state=tk.NORMAL)
        else:
            self.selected_dish_id = None
            self.edit_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.DISABLED)
    
    def open_add_dish_dialog(self):
        """打开添加菜品对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.parent)
        dialog.title("添加菜品")
        dialog.geometry("400x450")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # 创建组件
        # 菜品名称
        tk.Label(dialog, text="菜品名称:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        name_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # 菜品种类
        tk.Label(dialog, text="菜品种类:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(
            dialog,
            textvariable=category_var,
            font=("Arial", 10),
            width=23,
            state="readonly"
        )
        category_combo.grid(row=1, column=1, padx=10, pady=10)
        
        # 加载种类
        categories = Category.get_all_categories()
        category_names = [c['name'] for c in categories]
        category_combo['values'] = category_names
        category_id_map = {c['name']: c['id'] for c in categories}
        
        # 价格
        tk.Label(dialog, text="价格:", font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        price_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        price_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # 库存
        tk.Label(dialog, text="库存:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        stock_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        stock_entry.grid(row=3, column=1, padx=10, pady=10)
        stock_entry.insert(0, "0")
        
        # 状态
        tk.Label(dialog, text="状态:", font=("Arial", 10)).grid(row=4, column=0, padx=10, pady=10, sticky=tk.W)
        status_var = tk.StringVar(value="available")
        status_frame = tk.Frame(dialog)
        status_frame.grid(row=4, column=1, padx=10, pady=10, sticky=tk.W)
        
        tk.Radiobutton(status_frame, text="可用", variable=status_var, value="available", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(status_frame, text="不可用", variable=status_var, value="unavailable", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # 描述
        tk.Label(dialog, text="描述:", font=("Arial", 10)).grid(row=5, column=0, padx=10, pady=10, sticky=tk.W+tk.N)
        description_text = tk.Text(dialog, font=("Arial", 10), width=25, height=4)
        description_text.grid(row=5, column=1, padx=10, pady=10)
        
        # 按钮区域
        button_frame = tk.Frame(dialog)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def save_dish():
            """保存菜品"""
            name = name_entry.get().strip()
            category_name = category_var.get()
            price_str = price_entry.get().strip()
            stock_str = stock_entry.get().strip()
            status = status_var.get()
            description = description_text.get("1.0", tk.END).strip()
            
            # 验证输入
            if not name:
                messagebox.showwarning("警告", "请输入菜品名称", parent=dialog)
                name_entry.focus()
                return
            
            if not category_name:
                messagebox.showwarning("警告", "请选择菜品种类", parent=dialog)
                category_combo.focus()
                return
            
            if not price_str:
                messagebox.showwarning("警告", "请输入价格", parent=dialog)
                price_entry.focus()
                return
            
            # 验证价格
            try:
                price = float(price_str)
                if price < 0:
                    raise ValueError("价格不能为负数")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的价格", parent=dialog)
                price_entry.delete(0, tk.END)
                price_entry.focus()
                return
            
            # 验证库存
            try:
                stock = int(stock_str)
                if stock < 0:
                    raise ValueError("库存不能为负数")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的库存数量", parent=dialog)
                stock_entry.delete(0, tk.END)
                stock_entry.focus()
                return
            
            # 获取种类ID
            category_id = category_id_map.get(category_name)
            
            # 创建菜品
            try:
                Dish.create_dish(
                    name=name,
                    category_id=category_id,
                    price=price,
                    stock=stock,
                    status=status,
                    description=description if description else None
                )
                messagebox.showinfo("成功", "菜品添加成功", parent=dialog)
                dialog.destroy()
                self.refresh_dish_list()
            except Exception as e:
                messagebox.showerror("错误", f"添加菜品失败: {str(e)}", parent=dialog)
        
        tk.Button(
            button_frame,
            text="保存",
            font=("Arial", 10, "bold"),
            width=10,
            command=save_dish
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="取消",
            font=("Arial", 10, "bold"),
            width=10,
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def open_edit_dish_dialog(self):
        """打开编辑菜品对话框"""
        if not self.selected_dish_id:
            messagebox.showwarning("警告", "请先选择一个菜品")
            return
        
        # 获取菜品信息
        dish = Dish.get_dish_by_id(self.selected_dish_id)
        if not dish:
            messagebox.showerror("错误", "菜品不存在")
            self.refresh_dish_list()
            return
        
        # 创建对话框
        dialog = tk.Toplevel(self.parent)
        dialog.title("编辑菜品")
        dialog.geometry("400x450")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # 创建组件
        # 菜品名称
        tk.Label(dialog, text="菜品名称:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        name_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        name_entry.insert(0, dish['name'])
        name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # 菜品种类
        tk.Label(dialog, text="菜品种类:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        category_var = tk.StringVar(value=dish.get('category_name', ''))
        category_combo = ttk.Combobox(
            dialog,
            textvariable=category_var,
            font=("Arial", 10),
            width=23,
            state="readonly"
        )
        category_combo.grid(row=1, column=1, padx=10, pady=10)
        
        # 加载种类
        categories = Category.get_all_categories()
        category_names = [c['name'] for c in categories]
        category_combo['values'] = category_names
        category_id_map = {c['name']: c['id'] for c in categories}
        
        # 价格
        tk.Label(dialog, text="价格:", font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        price_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        price_entry.insert(0, str(dish['price']))
        price_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # 库存
        tk.Label(dialog, text="库存:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        stock_entry = tk.Entry(dialog, font=("Arial", 10), width=25)
        stock_entry.insert(0, str(dish['stock']))
        stock_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # 状态
        tk.Label(dialog, text="状态:", font=("Arial", 10)).grid(row=4, column=0, padx=10, pady=10, sticky=tk.W)
        status_var = tk.StringVar(value=dish['status'])
        status_frame = tk.Frame(dialog)
        status_frame.grid(row=4, column=1, padx=10, pady=10, sticky=tk.W)
        
        tk.Radiobutton(status_frame, text="可用", variable=status_var, value="available", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(status_frame, text="不可用", variable=status_var, value="unavailable", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # 描述
        tk.Label(dialog, text="描述:", font=("Arial", 10)).grid(row=5, column=0, padx=10, pady=10, sticky=tk.W+tk.N)
        description_text = tk.Text(dialog, font=("Arial", 10), width=25, height=4)
        if dish.get('description'):
            description_text.insert("1.0", dish['description'])
        description_text.grid(row=5, column=1, padx=10, pady=10)
        
        # 按钮区域
        button_frame = tk.Frame(dialog)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def update_dish():
            """更新菜品"""
            name = name_entry.get().strip()
            category_name = category_var.get()
            price_str = price_entry.get().strip()
            stock_str = stock_entry.get().strip()
            status = status_var.get()
            description = description_text.get("1.0", tk.END).strip()
            
            # 验证输入
            if not name:
                messagebox.showwarning("警告", "请输入菜品名称", parent=dialog)
                name_entry.focus()
                return
            
            if not category_name:
                messagebox.showwarning("警告", "请选择菜品种类", parent=dialog)
                category_combo.focus()
                return
            
            if not price_str:
                messagebox.showwarning("警告", "请输入价格", parent=dialog)
                price_entry.focus()
                return
            
            # 验证价格
            try:
                price = float(price_str)
                if price < 0:
                    raise ValueError("价格不能为负数")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的价格", parent=dialog)
                price_entry.delete(0, tk.END)
                price_entry.focus()
                return
            
            # 验证库存
            try:
                stock = int(stock_str)
                if stock < 0:
                    raise ValueError("库存不能为负数")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的库存数量", parent=dialog)
                stock_entry.delete(0, tk.END)
                stock_entry.focus()
                return
            
            # 获取种类ID
            category_id = category_id_map.get(category_name)
            
            # 准备更新数据
            update_data = {
                'name': name,
                'category_id': category_id,
                'price': price,
                'stock': stock,
                'status': status,
                'description': description if description else None
            }
            
            # 更新菜品
            try:
                Dish.update_dish(self.selected_dish_id, **update_data)
                messagebox.showinfo("成功", "菜品信息更新成功", parent=dialog)
                dialog.destroy()
                self.refresh_dish_list()
            except Exception as e:
                messagebox.showerror("错误", f"更新菜品失败: {str(e)}", parent=dialog)
        
        tk.Button(
            button_frame,
            text="保存",
            font=("Arial", 10, "bold"),
            width=10,
            command=update_dish
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="取消",
            font=("Arial", 10, "bold"),
            width=10,
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def delete_dish(self):
        """删除菜品"""
        if not self.selected_dish_id:
            messagebox.showwarning("警告", "请先选择一个菜品")
            return
        
        # 确认删除
        if not messagebox.askyesno("确认", "确定要删除该菜品吗？\n如果该菜品有关联订单，将标记为不可用。"):
            return
        
        # 删除菜品
        try:
            Dish.delete_dish(self.selected_dish_id)
            messagebox.showinfo("成功", "菜品删除成功")
            self.refresh_dish_list()
        except Exception as e:
            messagebox.showerror("错误", f"删除菜品失败: {str(e)}")
