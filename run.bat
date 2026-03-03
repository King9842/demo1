@echo off
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] 未找到虚拟环境解释器: venv\Scripts\python.exe
    echo 请先创建虚拟环境并安装依赖后再运行。
    pause
    exit /b 1
)

"venv\Scripts\python.exe" "tetris.py"

if errorlevel 1 (
    echo.
    echo [ERROR] 游戏异常退出，请检查 tetris.py 或依赖安装情况。
    pause
)
