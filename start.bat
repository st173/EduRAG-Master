@echo off
chcp 65001 >nul
echo ============================================
echo    EduRAG-Master 一键启动脚本
echo ============================================
echo.

:: 启动后端服务
echo [1/3] 启动后端 API 服务...
start "EduRAG-API" cmd /k "cd /d %~dp0 && python run.py"
timeout /t 5 >nul

:: 启动前端服务
echo [2/3] 启动前端服务...
cd /d %~dp0frontend
if not exist "node_modules" (
    echo [提示] 正在安装前端依赖...
    call npm install
)
start "EduRAG-Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
timeout /t 3 >nul

:: 检查后端是否启动
echo [3/3] 检查服务状态...
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo    启动成功！
    echo ============================================
    echo.
    echo    后端 API: http://localhost:8000
    echo    前端界面: http://localhost:3000
    echo    API 文档: http://localhost:8000/docs
    echo.
    echo    请在浏览器打开 http://localhost:3000
) else (
    echo.
    echo 服务启动中，请稍后访问...
)

echo.
echo 按任意键退出...
pause >nul
