@echo off
echo 🚀 微信智能客服系统安装脚本
echo ==============================

REM 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查 pip
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 pip，请先安装 pip
    pause
    exit /b 1
)

echo ✅ Python: 
python --version
echo ✅ pip: 
pip --version

REM 检查 Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 Node.js，请先安装 Node.js 14+
    pause
    exit /b 1
)

echo ✅ Node.js:
node --version

REM 检查 npm
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 npm
    pause
    exit /b 1
)

echo ✅ npm:
npm --version

echo.
echo 📦 开始安装依赖...

REM 安装后端依赖
echo 安装后端依赖...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ 后端依赖安装失败
    pause
    exit /b 1
)
cd ..

REM 安装前端依赖
echo 安装前端依赖...
cd frontend
npm install
if %errorlevel% neq 0 (
    echo ❌ 前端依赖安装失败
    pause
    exit /b 1
)
cd ..

REM 配置环境文件
echo.
echo ⚙️  配置环境文件...

if not exist "backend\.env" (
    copy backend\.env.example backend\.env
    echo ✅ 已创建 backend\.env 文件
    echo ⚠️  请编辑 backend\.env 文件，填写实际配置
) else (
    echo ✅ backend\.env 文件已存在
)

if not exist "frontend\.env.local" (
    copy frontend\.env.development frontend\.env.local
    echo ✅ 已创建 frontend\.env.local 文件
) else (
    echo ✅ frontend\.env.local 文件已存在
)

echo.
echo 📊 初始化数据库...

REM 尝试初始化数据库
cd backend
python -c "
import sys
sys.path.append('.')
try:
    from app import app, db
    with app.app_context():
        db.create_all()
        print('✅ 数据库表创建成功')
except Exception as e:
    print(f'⚠️  数据库初始化失败: {e}')
    print('请确保数据库服务已启动，并且 .env 中的配置正确')
"
cd ..

echo.
echo 🎉 安装完成！
echo.
echo 📋 使用说明:
echo.
echo 1. 🚀 启动后端服务:
echo    cd backend
echo    python run.py
echo.
echo 2. 🎨 启动前端服务:
echo    cd frontend
echo    npm run serve
echo.
echo 3. 🌐 访问地址:
echo    前端: http://localhost:8080
echo    后端: http://localhost:5000
echo.
echo 4. 🔧 默认登录账号:
echo    用户名: admin
echo    密码: admin123
echo.
echo 5. 📱 微信配置:
echo    需要在微信公众平台配置服务器地址:
echo    http://你的域名/api/wechat/callback
echo.
echo 💡 提示:
echo - 首次运行前请确保数据库和Redis服务已启动
echo - 请根据实际情况修改配置文件
echo - 生产环境请修改密码和密钥

pause