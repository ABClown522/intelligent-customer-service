"""
简化的启动脚本
"""
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

print("🚀 启动微信智能客服系统后端服务...")
print("=" * 50)

# 检查Python版本
if sys.version_info < (3, 8):
    print(f"❌ Python版本需要3.8+，当前版本: {sys.version}")
    sys.exit(1)

print(f"✅ Python版本: {sys.version}")

# 导入Flask app
try:
    from app import app, db, User, Conversation, Message, KnowledgeBase, FAQ, SystemConfig, ChatLog
except ImportError as e:
    print(f"❌ 导入模块失败: {e}")
    print("请运行: pip install -r requirements.txt")
    sys.exit(1)

# 初始化数据库
print("\n📊 初始化数据库...")
try:
    with app.app_context():
        db.create_all()
        print("✅ 数据库表创建成功")
        
        # 添加初始数据
        # 检查是否已有配置
        if SystemConfig.query.count() == 0:
            print("📝 添加初始配置...")
            initial_configs = [
                SystemConfig(config_key='system_name', config_value='微信智能客服系统', description='系统名称'),
                SystemConfig(config_key='system_version', config_value='1.0.0', description='系统版本'),
                SystemConfig(config_key='welcome_message', config_value='您好！我是智能客服助手，请问有什么可以帮您？', description='欢迎语'),
            ]
            for config in initial_configs:
                db.session.add(config)
            
            # 添加示例知识库
            sample_kb = KnowledgeBase(
                category='产品介绍',
                title='智能客服系统介绍',
                content='本系统是基于AI技术的智能客服解决方案，支持微信接入、自动问答、知识库管理等功能。',
                keywords='客服,AI,智能',
                priority=10,
                created_by='系统'
            )
            db.session.add(sample_kb)
            
            # 添加示例FAQ
            sample_faq = FAQ(
                question='如何开始使用？',
                answer='1. 登录系统\n2. 配置微信公众号\n3. 添加知识库内容\n4. 开始对话',
                category='使用指南',
                tags='开始,使用,教程'
            )
            db.session.add(sample_faq)
            
            db.session.commit()
            print("✅ 初始数据添加成功")
        
except Exception as e:
    print(f"⚠️  数据库初始化警告: {e}")
    print("继续启动服务...")

# 启动应用
print("\n🎯 启动Flask应用...")
print("-" * 50)
print("📍 访问地址:")
print("   后端API: http://localhost:5000")
print("   健康检查: http://localhost:5000/health")
print("-" * 50)
print("\n💡 按 Ctrl+C 停止服务\n")

host = os.getenv('HOST', '0.0.0.0')
port = int(os.getenv('PORT', 5000))
debug = os.getenv('DEBUG', 'True').lower() == 'true'

app.run(host=host, port=port, debug=debug)
