# 食堂管理系统主程序
import tkinter as tk
from tkinter import messagebox
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database import db
from views.login_window import LoginWindow
from views.main_window import MainWindow

def main():
    """主函数"""
    try:
        # 初始化数据库
        print("正在初始化数据库...")
        db.init_database()
        print("数据库初始化完成")
        
        # 创建主窗口
        root = tk.Tk()
        
        # 定义登录成功回调函数
        def on_login_success(user):
            """登录成功回调"""
            root.destroy()
            # 创建主应用窗口
            main_root = tk.Tk()
            MainWindow(main_root, user)
            main_root.mainloop()
        
        # 创建登录窗口
        LoginWindow(root, on_login_success)
        
        # 启动主循环
        root.mainloop()
        
    except Exception as e:
        print(f"程序启动失败: {str(e)}")
        messagebox.showerror("错误", f"程序启动失败: {str(e)}")
    finally:
        # 关闭数据库连接
        db.close()

if __name__ == "__main__":
    main()
