#!/usr/bin/env python3
"""
启动脚本
"""
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def check_environment():
    """检查环境配置"""
    required_vars = [
        'SECRET_KEY',
        'DATABASE_URL',
        'WECHAT_APP_ID',
        'WECHAT_APP_SECRET'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ 缺少必要的环境变量:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\n请复制 .env.example 为 .env 并填写配置")
        return False
    
    print("✅ 环境变量检查通过")
    return True

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print(f"❌ Python版本需要 3.8+，当前版本: {sys.version}")
        return False
    
    print(f"✅ Python版本检查通过: {sys.version}")
    return True

def check_dependencies():
    """检查依赖"""
    try:
        import flask
        import pymysql
        import redis
        print("✅ 依赖检查通过")
        return True
    except ImportError as e:
        print(f"❌ 依赖检查失败: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def init_database():
    """初始化数据库"""
    try:
        from flask_migrate import Migrate
        from app import app, db
        
        with app.app_context():
            # 创建数据库表
            db.create_all()
            print("✅ 数据库初始化完成")
            return True
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 启动微信智能客服系统")
    print("=" * 50)
    
    # 检查环境
    if not check_python_version():
        return
    
    if not check_dependencies():
        return
    
    if not check_environment():
        print("\n💡 提示: 你可以暂时使用默认配置继续")
        print("是否继续? (y/n): ", end="")
        choice = input().strip().lower()
        if choice != 'y':
            return
    
    # 初始化数据库
    print("\n📊 初始化数据库...")
    if not init_database():
        print("是否继续? (y/n): ", end="")
        choice = input().strip().lower()
        if choice != 'y':
            return
    
    # 启动应用
    print("\n🎯 启动应用...")
    os.system("flask run --host=0.0.0.0 --port=5000")

if __name__ == "__main__":
    main()