#!/bin/bash

echo "🚀 微信智能客服系统安装脚本"
echo "=============================="

# 检查操作系统
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "✅ 检测到 Linux 系统"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "✅ 检测到 macOS 系统"
elif [[ "$OSTYPE" == "cygwin" || "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "⚠️  检测到 Windows 系统"
    echo "请使用 scripts/setup.bat 脚本"
    exit 1
else
    echo "⚠️  未知操作系统"
fi

# 检查 Python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ 未找到 Python，请先安装 Python 3.8+"
    exit 1
fi

# 检查 pip
if ! command -v pip3 &> /dev/null; then
    if ! command -v pip &> /dev/null; then
        echo "❌ 未找到 pip，请先安装 pip"
        exit 1
    fi
    PIP_CMD="pip"
else
    PIP_CMD="pip3"
fi

echo "✅ Python: $($PYTHON_CMD --version)"
echo "✅ pip: $($PIP_CMD --version)"

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "❌ 未找到 Node.js，请先安装 Node.js 14+"
    exit 1
fi

echo "✅ Node.js: $(node --version)"

# 检查 npm
if ! command -v npm &> /dev/null; then
    echo "❌ 未找到 npm"
    exit 1
fi

echo "✅ npm: $(npm --version)"

# 检查 MySQL
if ! command -v mysql &> /dev/null; then
    echo "⚠️  未找到 MySQL，请先安装 MySQL"
    echo "或者修改 backend/.env 文件中的数据库配置"
fi

# 检查 Redis
if ! command -v redis-server &> /dev/null; then
    echo "⚠️  未找到 Redis，请先安装 Redis"
    echo "或者修改 backend/.env 文件中的 Redis 配置"
fi

echo ""
echo "📦 开始安装依赖..."

# 安装后端依赖
echo "安装后端依赖..."
cd backend
$PIP_CMD install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ 后端依赖安装失败"
    exit 1
fi
cd ..

# 安装前端依赖
echo "安装前端依赖..."
cd frontend
npm install
if [ $? -ne 0 ]; then
    echo "❌ 前端依赖安装失败"
    exit 1
fi
cd ..

# 配置环境文件
echo ""
echo "⚙️  配置环境文件..."

if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "✅ 已创建 backend/.env 文件"
    echo "⚠️  请编辑 backend/.env 文件，填写实际配置"
else
    echo "✅ backend/.env 文件已存在"
fi

if [ ! -f "frontend/.env.local" ]; then
    cp frontend/.env.development frontend/.env.local
    echo "✅ 已创建 frontend/.env.local 文件"
else
    echo "✅ frontend/.env.local 文件已存在"
fi

echo ""
echo "📊 初始化数据库..."

# 尝试初始化数据库
cd backend
$PYTHON_CMD -c "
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

echo ""
echo "🎉 安装完成！"
echo ""
echo "📋 使用说明:"
echo ""
echo "1. 🚀 启动后端服务:"
echo "   cd backend"
echo "   python run.py"
echo ""
echo "2. 🎨 启动前端服务:"
echo "   cd frontend"
echo "   npm run serve"
echo ""
echo "3. 🌐 访问地址:"
echo "   前端: http://localhost:8080"
echo "   后端: http://localhost:5000"
echo ""
echo "4. 🔧 默认登录账号:"
echo "   用户名: admin"
echo "   密码: admin123"
echo ""
echo "5. 📱 微信配置:"
echo "   需要在微信公众平台配置服务器地址:"
echo "   http://你的域名/api/wechat/callback"
echo ""
echo "💡 提示:"
echo "- 首次运行前请确保数据库和Redis服务已启动"
echo "- 请根据实际情况修改配置文件"
echo "- 生产环境请修改密码和密钥"