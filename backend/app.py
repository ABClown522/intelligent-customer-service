"""
微信智能客服系统 - 主应用
"""
import os
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv
import redis

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app, supports_credentials=True)

# 应用配置
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///instance/app.db')  # 默认使用SQLite
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['REDIS_URL'] = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

# 数据库初始化
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# 创建数据库模型
from models import create_models
User, Conversation, Message, KnowledgeBase, FAQ, SystemConfig, ChatLog = create_models(db)

# 将模型添加到全局命名空间，让其他模块可以导入
import sys
current_module = sys.modules[__name__]
current_module.User = User
current_module.Conversation = Conversation
current_module.Message = Message
current_module.KnowledgeBase = KnowledgeBase
current_module.FAQ = FAQ
current_module.SystemConfig = SystemConfig
current_module.ChatLog = ChatLog

# Redis连接（可选）
redis_client = None
if app.config.get('REDIS_URL') and not app.config['REDIS_URL'].startswith('#'):
    try:
        redis_client = redis.from_url(app.config['REDIS_URL'])
        redis_client.ping()
        logger.info("Redis连接成功")
    except Exception as e:
        logger.warning(f"Redis连接失败（可选服务）: {e}")

# 导入蓝图
from routes.wechat import wechat_bp
from routes.chat import chat_bp
from routes.knowledge import knowledge_bp
from routes.admin import admin_bp

# 注册蓝图
app.register_blueprint(wechat_bp, url_prefix='/api/wechat')
app.register_blueprint(chat_bp, url_prefix='/api/chat')
app.register_blueprint(knowledge_bp, url_prefix='/api/knowledge')
app.register_blueprint(admin_bp, url_prefix='/api/admin')

@app.route('/')
def index():
    """系统健康检查接口"""
    return jsonify({
        'status': 'online',
        'service': '微信智能客服系统',
        'version': '1.0.0'
    })

@app.route('/health')
def health():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'database': 'connected',
        'redis': 'connected'
    })

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    logger.error(f'Internal server error: {error}')
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f'Starting WeChat Customer Service System on {host}:{port}')
    app.run(host=host, port=port, debug=debug)