@echo off
echo ========================================
echo      食堂管理系统 - 一键运行脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.x
    echo.
    pause
    exit /b 1
)

echo [信息] 检测到Python，版本信息：
python --version
echo.

REM 切换到脚本所在目录
cd /d "%~dp0"

echo [信息] 正在启动食堂管理系统...
echo.

REM 运行主程序
python main.py

echo.
echo [信息] 程序已退出
pause
