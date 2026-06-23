"""
微信智能客服系统 - 简化版主应用
用于快速启动和测试
"""
import os
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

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
app.config['DEBUG'] = os.getenv('DEBUG', 'True').lower() == 'true'

@app.route('/')
def index():
    """系统健康检查接口"""
    return jsonify({
        'status': 'online',
        'service': '微信智能客服系统（简化版）',
        'version': '1.0.0',
        'message': '后端服务正常运行中，数据库功能暂不可用'
    })

@app.route('/health')
def health():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'database': 'disabled',
        'message': '使用简化版本，数据库功能已禁用'
    })

@app.route('/api/test', methods=['GET'])
def test_api():
    """测试API接口"""
    return jsonify({
        'success': True,
        'message': 'API接口正常工作',
        'timestamp': '2024-01-01T00:00:00Z',
        'data': {
            'user_count': 0,
            'conversation_count': 0,
            'system_status': 'running'
        }
    })

@app.route('/api/chat/test', methods=['POST'])
def test_chat():
    """测试聊天接口"""
    try:
        data = request.json
        message = data.get('message', '你好')
        
        # 模拟AI回复
        responses = {
            '你好': '你好！我是智能客服助手，有什么可以帮助您的吗？',
            '你是谁': '我是微信智能客服系统的AI助手',
            '帮助': '我可以帮您解答问题、查询信息，请直接问我任何问题',
            '默认': '我理解您的意思，但作为测试版本，我暂时只能提供基础回复'
        }
        
        response = responses.get(message, responses['默认'])
        
        return jsonify({
            'success': True,
            'response': response,
            'session_id': 'test_session_123',
            'model': 'test_model',
            'response_time': 0.1
        })
        
    except Exception as e:
        logger.error(f"Error in test chat: {e}")
        return jsonify({
            'success': False,
            'error': '消息处理失败',
            'message': str(e)
        }), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """模拟登录接口"""
    try:
        data = request.json
        username = data.get('username', '')
        password = data.get('password', '')
        
        # 模拟登录验证
        if username == 'admin' and password == 'admin123':
            return jsonify({
                'success': True,
                'user': {
                    'id': 1,
                    'username': 'admin',
                    'nickname': '管理员',
                    'avatar': 'https://picsum.photos/100/100',
                    'roles': ['admin']
                },
                'token': 'mock-jwt-token-admin-123456'
            })
        else:
            return jsonify({
                'success': False,
                'error': '用户名或密码错误'
            }), 401
            
    except Exception as e:
        logger.error(f"Error in login: {e}")
        return jsonify({
            'success': False,
            'error': '登录失败'
        }), 500

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': 'Resource not found', 'path': request.path}), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    logger.error(f'Internal server error: {error}')
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    logger.info(f'Starting WeChat Customer Service System (Simple) on {host}:{port}')
    print(f"🚀 启动微信智能客服系统（简化版）")
    print(f"🌐 访问地址: http://{host}:{port}")
    print(f"📡 API端点:")
    print(f"  - GET  /              - 健康检查")
    print(f"  - GET  /health        - 系统状态")
    print(f"  - GET  /api/test      - 测试API")
    print(f"  - POST /api/chat/test - 测试对话")
    print(f"  - POST /api/auth/login - 登录")
    
    app.run(host=host, port=port, debug=debug)