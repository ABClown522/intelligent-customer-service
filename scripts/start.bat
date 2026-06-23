@echo off
echo 🚀 启动微信智能客服系统
echo ==============================

REM 检查环境
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 Node.js，请先安装 Node.js 14+
    pause
    exit /b 1
)

echo ✅ 环境检查通过

REM 设置颜色
set GREEN=[92m
set YELLOW=[93m
set RED=[91m
set NC=[0m

echo.
echo 📋 选择启动方式:
echo.
echo 1. 🔧 开发模式 (分别启动前后端)
echo 2. 🐳 Docker模式 (需要安装Docker)
echo 3. 📊 仅启动后端
echo 4. 🎨 仅启动前端
echo.
set /p choice=请选择 (1-4): 

if "%choice%"=="1" (
    goto dev_mode
) else if "%choice%"=="2" (
    goto docker_mode
) else if "%choice%"=="3" (
    goto backend_only
) else if "%choice%"=="4" (
    goto frontend_only
) else (
    echo ❌ 无效选择
    pause
    exit /b 1
)

:dev_mode
echo.
echo 🔧 启动开发模式...
echo.

REM 启动后端
echo 🚀 启动后端服务...
start "微信客服后端" cmd /k "cd backend && python run.py"

REM 等待后端启动
timeout /t 3 /nobreak >nul

REM 启动前端
echo 🎨 启动前端服务...
start "微信客服前端" cmd /k "cd frontend && npm run serve"

echo.
echo ✅ 服务启动完成！
echo 🌐 访问地址:
echo     前端: http://localhost:8080
echo     后端: http://localhost:5000
echo     账号: admin / admin123
echo.
pause
exit /b 0

:docker_mode
echo.
echo 🐳 启动Docker模式...
echo.

REM 检查Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 Docker，请先安装 Docker Desktop
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 Docker Compose
    pause
    exit /b 1
)

echo ✅ Docker 环境检查通过

REM 构建并启动容器
echo 🚀 启动Docker容器...
docker-compose up -d

echo.
echo ⏳ 等待服务启动...
timeout /t 10 /nobreak >nul

echo 📊 服务状态:
docker-compose ps

echo.
echo ✅ Docker服务启动完成！
echo 🌐 访问地址:
echo     前端: http://localhost:8080
echo     后端: http://localhost:5000
echo     数据库管理: http://localhost:8081
echo     Redis管理: http://localhost:8082
echo     账号: admin / admin123
echo.
echo 💡 停止服务: docker-compose down
echo 💡 查看日志: docker-compose logs -f
echo.
pause
exit /b 0

:backend_only
echo.
echo 📊 仅启动后端服务...
echo.

cd backend
python run.py

pause
exit /b 0

:frontend_only
echo.
echo 🎨 仅启动前端服务...
echo.

cd frontend
npm run serve

pause
exit /b 0