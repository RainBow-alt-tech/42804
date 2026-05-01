# 订单列表窗口
import tkinter as tk
from tkinter import messagebox, ttk
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.order import Order
from models.user import User
from config.config import ORDER_STATUSES, ROLES

class OrderListWindow:
    """订单列表窗口类"""
    
    def __init__(self, parent, current_user):
        """初始化订单列表窗口"""
        self.parent = parent
        self.current_user = current_user
        
        # 设置窗口属性
        self.parent.title("订单管理")
        self.parent.geometry("900x600")
        self.parent.resizable(True, True)
        
        # 存储当前选中的订单
        self.selected_order_id = None
        
        # 创建界面组件
        self.create_widgets()
        
        # 刷新订单列表
        self.refresh_order_list()
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部工具栏
        toolbar_frame = tk.Frame(self.parent)
        toolbar_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 新建订单按钮
        self.new_order_button = tk.Button(
            toolbar_frame,
            text="新建订单",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.open_new_order
        )
        self.new_order_button.pack(side=tk.LEFT, padx=5)
        
        # 查看详情按钮
        self.view_button = tk.Button(
            toolbar_frame,
            text="查看详情",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.view_order_detail,
            state=tk.DISABLED
        )
        self.view_button.pack(side=tk.LEFT, padx=5)
        
        # 修改状态按钮（管理员和厨师可见）
        if User.has_permission(self.current_user['role'], 'chef'):
            self.status_button = tk.Button(
                toolbar_frame,
                text="修改状态",
                font=("Arial", 10, "bold"),
                width=10,
                command=self.open_status_dialog,
                state=tk.DISABLED
            )
            self.status_button.pack(side=tk.LEFT, padx=5)
        
        # 取消订单按钮
        self.cancel_button = tk.Button(
            toolbar_frame,
            text="取消订单",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.cancel_order,
            state=tk.DISABLED
        )
        self.cancel_button.pack(side=tk.LEFT, padx=5)
        
        # 刷新按钮
        self.refresh_button = tk.Button(
            toolbar_frame,
            text="刷新",
            font=("Arial", 10, "bold"),
            width=10,
            command=self.refresh_order_list
        )
        self.refresh_button.pack(side=tk.LEFT, padx=5)
        
        # 状态筛选
        filter_frame = tk.Frame(toolbar_frame)
        filter_frame.pack(side=tk.RIGHT, padx=5)
        
        tk.Label(filter_frame, text="状态筛选:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.status_var = tk.StringVar(value="全部")
        self.status_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.status_var,
            font=("Arial", 10),
            width=12,
            state="readonly"
        )
        self.status_combo.pack(side=tk.LEFT, padx=5)
        
        # 设置状态选项
        status_options = ["全部"] + list(ORDER_STATUSES.values())
        self.status_combo['values'] = status_options
        self.status_combo.bind("<<ComboboxSelected>>", self.filter_by_status)
        
        # 搜索区域
        search_frame = tk.Frame(self.parent)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(search_frame, text="搜索订单:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=25)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        
        self.search_button = tk.Button(
            search_frame,
            text="搜索",
            font=("Arial", 10),
            width=8,
            command=self.search_orders
        )
        self.search_button.pack(side=tk.LEFT, padx=5)
        
        # 订单列表
        list_frame = tk.Frame(self.parent)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建表格
        columns = ("ID", "用户", "总金额", "状态", "创建时间", "更新时间")
        self.order_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        # 设置列标题
        column_widths = {
            "ID": 80,
            "用户": 100,
            "总金额": 100,
            "状态": 100,
            "创建时间": 200,
            "更新时间": 200
        }
        
        for col in columns:
            self.order_tree.heading(col, text=col)
            self.order_tree.column(col, width=column_widths.get(col, 100), anchor=tk.CENTER)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.order_tree.yview)
        self.order_tree.configure(yscrollcommand=scrollbar_y.set)
        
        # 布局
        self.order_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.order_tree.bind("<<TreeviewSelect>>", self.on_order_select)
        
        # 底部状态栏
        status_frame = tk.Frame(self.parent)
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="共 0 个订单",
            font=("Arial", 10)
        )
        self.status_label.pack(side=tk.LEFT)
    
    def refresh_order_list(self):
        """刷新订单列表"""
        # 清空现有数据
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        
        # 获取订单列表
        # 普通用户只能看到自己的订单
        if User.has_permission(self.current_user['role'], 'cashier'):
            orders = Order.get_all_orders()
        else:
            orders = Order.get_orders_by_user(self.current_user['id'])
        
        # 填充表格
        for order in orders:
            # 转换状态
            status_text = ORDER_STATUSES.get(order['status'], order['status'])
            
            self.order_tree.insert(
                "",
                tk.END,
                values=(
                    order['id'],
                    order.get('user_name', ''),
                    f"¥{order['total_amount']:.2f}",
                    status_text,
                    order['created_at'],
                    order['updated_at']
                )
            )
        
        # 更新状态栏
        self.status_label.config(text=f"共 {len(orders)} 个订单")
        
        # 重置选中状态
        self.selected_order_id = None
        self.view_button.config(state=tk.DISABLED)
        self.cancel_button.config(state=tk.DISABLED)
        if hasattr(self, 'status_button'):
            self.status_button.config(state=tk.DISABLED)
    
    def filter_by_status(self, event=None):
        """按状态筛选"""
        status_text = self.status_var.get()
        
        if status_text == "全部":
            self.refresh_order_list()
            return
        
        # 找到对应的状态键
        status_key = None
        for key, value in ORDER_STATUSES.items():
            if value == status_text:
                status_key = key
                break
        
        if status_key:
            # 清空现有数据
            for item in self.order_tree.get_children():
                self.order_tree.delete(item)
            
            # 获取该状态的订单
            if User.has_permission(self.current_user['role'], 'cashier'):
                orders = Order.get_orders_by_status(status_key)
            else:
                # 普通用户只能看到自己的订单
                all_orders = Order.get_orders_by_user(self.current_user['id'])
                orders = [o for o in all_orders if o['status'] == status_key]
            
            # 填充表格
            for order in orders:
                status_text = ORDER_STATUSES.get(order['status'], order['status'])
                self.order_tree.insert(
                    "",
                    tk.END,
                    values=(
                        order['id'],
                        order.get('user_name', ''),
                        f"¥{order['total_amount']:.2f}",
                        status_text,
                        order['created_at'],
                        order['updated_at']
                    )
                )
            
            # 更新状态栏
            self.status_label.config(text=f"共 {len(orders)} 个订单")
    
    def search_orders(self):
        """搜索订单"""
        keyword = self.search_entry.get().strip()
        
        if not keyword:
            self.refresh_order_list()
            return
        
        # 清空现有数据
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        
        # 搜索订单
        # 普通用户只能搜索自己的订单
        if User.has_permission(self.current_user['role'], 'cashier'):
            orders = Order.search_orders(keyword)
        else:
            all_orders = Order.get_orders_by_user(self.current_user['id'])
            orders = [o for o in all_orders if keyword in str(o['id']) or keyword in o.get('user_name', '')]
        
        # 填充表格
        for order in orders:
            status_text = ORDER_STATUSES.get(order['status'], order['status'])
            self.order_tree.insert(
                "",
                tk.END,
                values=(
                    order['id'],
                    order.get('user_name', ''),
                    f"¥{order['total_amount']:.2f}",
                    status_text,
                    order['created_at'],
                    order['updated_at']
                )
            )
        
        # 更新状态栏
        self.status_label.config(text=f"共 {len(orders)} 个订单")
    
    def on_order_select(self, event=None):
        """订单选择事件"""
        selected_items = self.order_tree.selection()
        if selected_items:
            item = selected_items[0]
            values = self.order_tree.item(item, "values")
            self.selected_order_id = values[0]
            
            # 启用相关按钮
            self.view_button.config(state=tk.NORMAL)
            self.cancel_button.config(state=tk.NORMAL)
            if hasattr(self, 'status_button'):
                self.status_button.config(state=tk.NORMAL)
        else:
            self.selected_order_id = None
            self.view_button.config(state=tk.DISABLED)
            self.cancel_button.config(state=tk.DISABLED)
            if hasattr(self, 'status_button'):
                self.status_button.config(state=tk.DISABLED)
    
    def open_new_order(self):
        """打开新建订单窗口"""
        try:
            from views.new_order_window import NewOrderWindow
            new_order_window = tk.Toplevel(self.parent)
            NewOrderWindow(new_order_window, self.current_user, self.refresh_order_list)
        except ImportError:
            messagebox.showinfo("提示", "新建订单功能开发中...")
    
    def view_order_detail(self):
        """查看订单详情"""
        if not self.selected_order_id:
            messagebox.showwarning("警告", "请先选择一个订单")
            return
        
        # 获取订单信息
        order = Order.get_order_by_id(self.selected_order_id)
        if not order:
            messagebox.showerror("错误", "订单不存在")
            self.refresh_order_list()
            return
        
        # 创建详情窗口
        detail_window = tk.Toplevel(self.parent)
        detail_window.title(f"订单详情 - 订单ID: {order['id']}")
        detail_window.geometry("500x400")
        detail_window.resizable(False, False)
        detail_window.transient(self.parent)
        detail_window.grab_set()
        
        # 创建组件
        # 基本信息
        info_frame = tk.LabelFrame(detail_window, text="基本信息", font=("Arial", 10, "bold"))
        info_frame.pack(fill=tk.X, padx=10, pady=10)
        
        info_text = f"""
订单ID: {order['id']}
用户: {order.get('user_name', '')}
总金额: ¥{order['total_amount']:.2f}
状态: {ORDER_STATUSES.get(order['status'], order['status'])}
创建时间: {order['created_at']}
更新时间: {order['updated_at']}
        """
        info_label = tk.Label(info_frame, text=info_text, font=("Arial", 10), justify=tk.LEFT)
        info_label.pack(padx=10, pady=10, anchor=tk.W)
        
        # 订单详情
        items_frame = tk.LabelFrame(detail_window, text="订单详情", font=("Arial", 10, "bold"))
        items_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建表格
        columns = ("菜品", "数量", "单价", "小计")
        items_tree = ttk.Treeview(
            items_frame,
            columns=columns,
            show="headings",
            height=6
        )
        
        # 设置列标题
        for col in columns:
            items_tree.heading(col, text=col)
            items_tree.column(col, width=100, anchor=tk.CENTER)
        
        # 填充订单详情
        items = order.get('items', [])
        for item in items:
            subtotal = item['price'] * item['quantity']
            items_tree.insert(
                "",
                tk.END,
                values=(
                    item.get('dish_name', ''),
                    item['quantity'],
                    f"¥{item['price']:.2f}",
                    f"¥{subtotal:.2f}"
                )
            )
        
        items_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 关闭按钮
        button_frame = tk.Frame(detail_window)
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="关闭",
            font=("Arial", 10, "bold"),
            width=10,
            command=detail_window.destroy
        ).pack()
    
    def open_status_dialog(self):
        """打开状态修改对话框"""
        if not self.selected_order_id:
            messagebox.showwarning("警告", "请先选择一个订单")
            return
        
        # 获取订单信息
        order = Order.get_order_by_id(self.selected_order_id)
        if not order:
            messagebox.showerror("错误", "订单不存在")
            self.refresh_order_list()
            return
        
        # 创建对话框
        dialog = tk.Toplevel(self.parent)
        dialog.title("修改订单状态")
        dialog.geometry("300x200")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # 当前状态
        tk.Label(dialog, text="当前状态:", font=("Arial", 10)).pack(pady=10)
        current_status = ORDER_STATUSES.get(order['status'], order['status'])
        tk.Label(dialog, text=current_status, font=("Arial", 12, "bold")).pack(pady=5)
        
        # 选择新状态
        tk.Label(dialog, text="选择新状态:", font=("Arial", 10)).pack(pady=10)
        
        status_var = tk.StringVar(value=order['status'])
        status_frame = tk.Frame(dialog)
        status_frame.pack(pady=5)
        
        for status_key, status_name in ORDER_STATUSES.items():
            tk.Radiobutton(
                status_frame,
                text=status_name,
                variable=status_var,
                value=status_key,
                font=("Arial", 10)
            ).pack(side=tk.LEFT, padx=5)
        
        # 按钮区域
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        
        def save_status():
            """保存状态"""
            new_status = status_var.get()
            try:
                Order.update_order_status(self.selected_order_id, new_status)
                messagebox.showinfo("成功", "订单状态更新成功", parent=dialog)
                dialog.destroy()
                self.refresh_order_list()
            except Exception as e:
                messagebox.showerror("错误", f"更新状态失败: {str(e)}", parent=dialog)
        
        tk.Button(
            button_frame,
            text="保存",
            font=("Arial", 10, "bold"),
            width=10,
            command=save_status
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            button_frame,
            text="取消",
            font=("Arial", 10, "bold"),
            width=10,
            command=dialog.destroy
        ).pack(side=tk.LEFT, padx=10)
    
    def cancel_order(self):
        """取消订单"""
        if not self.selected_order_id:
            messagebox.showwarning("警告", "请先选择一个订单")
            return
        
        # 确认取消
        if not messagebox.askyesno("确认", "确定要取消该订单吗？"):
            return
        
        # 取消订单
        try:
            Order.cancel_order(self.selected_order_id)
            messagebox.showinfo("成功", "订单取消成功")
            self.refresh_order_list()
        except Exception as e:
            messagebox.showerror("错误", f"取消订单失败: {str(e)}")
