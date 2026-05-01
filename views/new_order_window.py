# 新建订单窗口
import tkinter as tk
from tkinter import messagebox, ttk
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.dish import Dish
from models.category import Category
from models.order import Order
from models.user import User
from config.config import ORDER_STATUSES

class NewOrderWindow:
    """新建订单窗口类"""
    
    def __init__(self, parent, current_user, on_order_created=None):
        """初始化新建订单窗口"""
        self.parent = parent
        self.current_user = current_user
        self.on_order_created = on_order_created
        
        # 设置窗口属性
        self.parent.title("新建订单")
        self.parent.geometry("800x600")
        self.parent.resizable(True, True)
        
        # 存储购物车中的菜品
        self.cart_items = []
        
        # 创建界面组件
        self.create_widgets()
        
        # 加载菜品
        self.load_dishes()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部菜单选择区
        menu_frame = tk.LabelFrame(self.parent, text="菜单选择", font=("Arial", 10, "bold"))
        menu_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 种类筛选
        filter_frame = tk.Frame(menu_frame)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(filter_frame, text="菜品种类:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.category_var = tk.StringVar(value="全部")
        self.category_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.category_var,
            font=("Arial", 10),
            width=15,
            state="readonly"
        )
        self.category_combo.pack(side=tk.LEFT, padx=5)
        self.category_combo.bind("<<ComboboxSelected>>", self.filter_dishes_by_category)
        
        # 加载种类
        self.load_categories()
        
        # 菜品列表
        list_frame = tk.Frame(menu_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建表格
        columns = ("ID", "菜品名称", "种类", "价格", "库存", "状态")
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
            "库存": 60,
            "状态": 80
        }
        
        for col in columns:
            self.dish_tree.heading(col, text=col)
            self.dish_tree.column(col, width=column_widths.get(col, 100), anchor=tk.CENTER)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.dish_tree.yview)
        self.dish_tree.configure(yscrollcommand=scrollbar_y.set)
        
        # 布局
        self.dish_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击事件
        self.dish_tree.bind("<Double-1>", self.add_to_cart)
        
        # 添加按钮区
        button_frame = tk.Frame(menu_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 数量选择
        tk.Label(button_frame, text="数量:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.quantity_var = tk.IntVar(value=1)
        self.quantity_spin = tk.Spinbox(
            button_frame,
            from_=1,
            to=999,
            textvariable=self.quantity_var,
            font=("Arial", 10),
            width=8
        )
        self.quantity_spin.pack(side=tk.LEFT, padx=5)
        
        # 添加到购物车按钮
        self.add_cart_button = tk.Button(
            button_frame,
            text="添加到购物车",
            font=("Arial", 10, "bold"),
            width=15,
            command=self.add_to_cart
        )
        self.add_cart_button.pack(side=tk.LEFT, padx=10)
        
        # 购物车区域
        cart_frame = tk.LabelFrame(self.parent, text="购物车", font=("Arial", 10, "bold"))
        cart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 购物车列表
        cart_list_frame = tk.Frame(cart_frame)
        cart_list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建购物车表格
        cart_columns = ("菜品ID", "菜品名称", "单价", "数量", "小计", "操作")
        self.cart_tree = ttk.Treeview(
            cart_list_frame,
            columns=cart_columns,
            show="headings",
            selectmode="browse"
        )
        
        # 设置列标题
        cart_column_widths = {
            "菜品ID": 60,
            "菜品名称": 150,
            "单价": 80,
            "数量": 60,
            "小计": 80,
            "操作": 100
        }
        
        for col in cart_columns:
            self.cart_tree.heading(col, text=col)
            self.cart_tree.column(col, width=cart_column_widths.get(col, 100), anchor=tk.CENTER)
        
        # 添加滚动条
        cart_scrollbar = ttk.Scrollbar(cart_list_frame, orient=tk.VERTICAL, command=self.cart_tree.yview)
        self.cart_tree.configure(yscrollcommand=cart_scrollbar.set)
        
        # 布局
        self.cart_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cart_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定删除按钮点击
        self.cart_tree.bind("<Button-1>", self.on_cart_click)
        
        # 底部操作区
        bottom_frame = tk.Frame(self.parent)
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 总金额显示
        self.total_label = tk.Label(
            bottom_frame,
            text="总金额: ¥0.00",
            font=("Arial", 14, "bold")
        )
        self.total_label.pack(side=tk.LEFT, padx=10)
        
        # 清空购物车按钮
        self.clear_cart_button = tk.Button(
            bottom_frame,
            text="清空购物车",
            font=("Arial", 10, "bold"),
            width=12,
            command=self.clear_cart
        )
        self.clear_cart_button.pack(side=tk.RIGHT, padx=10)
        
        # 确认下单按钮
        self.submit_button = tk.Button(
            bottom_frame,
            text="确认下单",
            font=("Arial", 10, "bold"),
            width=12,
            command=self.submit_order
        )
        self.submit_button.pack(side=tk.RIGHT, padx=10)
    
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
    
    def load_dishes(self):
        """加载菜品"""
        # 清空现有数据
        for item in self.dish_tree.get_children():
            self.dish_tree.delete(item)
        
        # 获取所有可用菜品
        dishes = Dish.get_available_dishes()
        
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
                    status_text
                )
            )
    
    def filter_dishes_by_category(self, event=None):
        """按种类筛选菜品"""
        category_name = self.category_var.get()
        
        if category_name == "全部":
            self.load_dishes()
            return
        
        # 获取选中的种类ID
        category_id = self.category_id_map.get(category_name)
        
        if category_id:
            # 清空现有数据
            for item in self.dish_tree.get_children():
                self.dish_tree.delete(item)
            
            # 获取该种类的菜品
            dishes = Dish.get_dishes_by_category(category_id)
            
            # 只显示可用的菜品
            available_dishes = [d for d in dishes if d['status'] == 'available' and d['stock'] > 0]
            
            # 填充表格
            for dish in available_dishes:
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
                        status_text
                    )
                )
    
    def add_to_cart(self, event=None):
        """添加到购物车"""
        # 获取选中的菜品
        selected_items = self.dish_tree.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择一个菜品")
            return
        
        # 获取菜品信息
        item = selected_items[0]
        values = self.dish_tree.item(item, "values")
        dish_id = values[0]
        dish_name = values[1]
        price_str = values[3]
        price = float(price_str.replace('¥', ''))
        stock = int(values[4])
        
        # 获取数量
        quantity = self.quantity_var.get()
        
        # 验证库存
        if quantity > stock:
            messagebox.showwarning("警告", f"库存不足！当前库存: {stock}")
            return
        
        # 检查是否已在购物车中
        for cart_item in self.cart_items:
            if cart_item['dish_id'] == dish_id:
                # 更新数量
                new_quantity = cart_item['quantity'] + quantity
                if new_quantity > stock:
                    messagebox.showwarning("警告", f"库存不足！当前库存: {stock}")
                    return
                cart_item['quantity'] = new_quantity
                self.refresh_cart_display()
                return
        
        # 添加到购物车
        self.cart_items.append({
            'dish_id': dish_id,
            'dish_name': dish_name,
            'price': price,
            'quantity': quantity
        })
        
        # 刷新购物车显示
        self.refresh_cart_display()
    
    def refresh_cart_display(self):
        """刷新购物车显示"""
        # 清空现有数据
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        # 计算总金额
        total_amount = 0
        
        # 填充购物车
        for cart_item in self.cart_items:
            dish_id = cart_item['dish_id']
            dish_name = cart_item['dish_name']
            price = cart_item['price']
            quantity = cart_item['quantity']
            subtotal = price * quantity
            
            total_amount += subtotal
            
            self.cart_tree.insert(
                "",
                tk.END,
                values=(
                    dish_id,
                    dish_name,
                    f"¥{price:.2f}",
                    quantity,
                    f"¥{subtotal:.2f}",
                    "删除"
                )
            )
        
        # 更新总金额
        self.total_label.config(text=f"总金额: ¥{total_amount:.2f}")
    
    def on_cart_click(self, event):
        """购物车点击事件"""
        # 获取点击的列
        column = self.cart_tree.identify_column(event.x)
        if column == "#6":  # 操作列
            # 获取选中的行
            selected_items = self.cart_tree.selection()
            if selected_items:
                item = selected_items[0]
                values = self.cart_tree.item(item, "values")
                dish_id = values[0]
                
                # 从购物车中移除
                for i, cart_item in enumerate(self.cart_items):
                    if cart_item['dish_id'] == dish_id:
                        self.cart_items.pop(i)
                        break
                
                # 刷新显示
                self.refresh_cart_display()
    
    def clear_cart(self):
        """清空购物车"""
        if not self.cart_items:
            return
        
        if messagebox.askyesno("确认", "确定要清空购物车吗？"):
            self.cart_items = []
            self.refresh_cart_display()
    
    def submit_order(self):
        """提交订单"""
        if not self.cart_items:
            messagebox.showwarning("警告", "购物车为空，请先添加菜品")
            return
        
        # 准备订单数据
        order_items = []
        for cart_item in self.cart_items:
            order_items.append({
                'dish_id': cart_item['dish_id'],
                'quantity': cart_item['quantity']
            })
        
        # 确认下单
        total_amount = sum(item['price'] * item['quantity'] for item in self.cart_items)
        
        if not messagebox.askyesno("确认", f"确认下单？\n总金额: ¥{total_amount:.2f}"):
            return
        
        # 创建订单
        try:
            order_id = Order.create_order(self.current_user['id'], order_items)
            messagebox.showinfo("成功", f"订单创建成功！\n订单ID: {order_id}")
            
            # 清空购物车
            self.cart_items = []
            self.refresh_cart_display()
            
            # 刷新菜品列表（库存可能已变化）
            self.load_dishes()
            
            # 回调函数
            if self.on_order_created:
                self.on_order_created()
            
        except Exception as e:
            messagebox.showerror("错误", f"创建订单失败: {str(e)}")
