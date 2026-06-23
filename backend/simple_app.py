"""
微信智能客服系统 - 简化版
可以直接运行，无需复杂配置
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import os

# 创建Flask应用
app = Flask(__name__)
CORS(app)

print("=" * 60)
print("🚀 微信智能客服系统 - 演示版")
print("=" * 60)

# 模拟数据存储
conversations = []
messages = []
knowledge_base = [
    {
        'id': 1,
        'category': '产品介绍',
        'title': '智能客服系统介绍',
        'content': '本系统是基于AI技术的智能客服解决方案，支持微信接入、自动问答、知识库管理等功能。',
        'keywords': '客服,AI,智能',
        'priority': 10,
        'hit_count': 0,
        'is_active': True,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 2,
        'category': '使用指南',
        'title': '如何开始使用',
        'content': '1. 登录系统\n2. 配置微信公众号\n3. 添加知识库内容\n4. 开始对话',
        'keywords': '使用,开始,教程',
        'priority': 8,
        'hit_count': 0,
        'is_active': True,
        'created_at': datetime.now().isoformat()
    }
]

faqs = [
    {
        'id': 1,
        'question': '如何开始使用？',
        'answer': '1. 登录系统\n2. 测试对话功能\n3. 添加知识库内容\n4. 配置微信接入',
        'category': '使用指南',
        'tags': '开始,使用',
        'hit_count': 0,
        'is_active': True
    },
    {
        'id': 2,
        'question': '客服工作时间是？',
        'answer': '智能客服7x24小时在线服务，人工客服工作时间是周一至周五9:00-18:00。',
        'category': '服务时间',
        'tags': '工作时间,客服',
        'hit_count': 0,
        'is_active': True
    }
]

@app.route('/')
def index():
    """首页"""
    return jsonify({
        'status': 'online',
        'service': '微信智能客服系统',
        'version': '1.0.0',
        'message': '服务运行正常'
    })

@app.route('/health')
def health():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/chat/send', methods=['POST'])
def send_message():
    """发送消息"""
    try:
        data = request.json
        user_message = data.get('message', '')
        session_id = data.get('session_id', f'session_{len(conversations) + 1}')
        
        # 简单的关键词匹配回复
        response = generate_simple_response(user_message)
        
        # 保存消息
        msg = {
            'id': len(messages) + 1,
            'session_id': session_id,
            'user_message': user_message,
            'assistant_response': response,
            'timestamp': datetime.now().isoformat()
        }
        messages.append(msg)
        
        return jsonify({
            'success': True,
            'response': response,
            'session_id': session_id,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_simple_response(message):
    """生成简单回复"""
    message_lower = message.lower()
    
    # 关键词匹配
    if '你好' in message or 'hello' in message_lower or 'hi' in message_lower:
        return '您好！我是智能客服助手，很高兴为您服务。请问有什么可以帮助您的？'
    
    elif '帮助' in message or 'help' in message_lower:
        return '我可以帮您：\n1. 回答常见问题\n2. 查询产品信息\n3. 提供使用指南\n\n请直接告诉我您的问题。'
    
    elif '时间' in message or '工作时间' in message:
        return '智能客服7x24小时在线服务，人工客服工作时间是周一至周五9:00-18:00。'
    
    elif '如何使用' in message or '怎么用' in message:
        return '使用步骤：\n1. 登录系统\n2. 测试对话功能\n3. 添加知识库内容\n4. 配置微信接入\n\n需要详细说明吗？'
    
    elif '功能' in message or 'feature' in message_lower:
        return '系统主要功能：\n✅ 智能AI对话\n✅ 知识库管理\n✅ FAQ管理\n✅ 微信公众号接入\n✅ 对话历史记录\n✅ 数据统计分析'
    
    elif '谢谢' in message or 'thank' in message_lower:
        return '不客气！很高兴能帮到您。还有其他问题吗？'
    
    else:
        # 尝试从知识库搜索
        for kb in knowledge_base:
            if any(keyword in message for keyword in kb['keywords'].split(',')):
                kb['hit_count'] += 1
                return f"{kb['title']}\n\n{kb['content']}"
        
        # 尝试从FAQ搜索
        for faq in faqs:
            if any(keyword in message for keyword in faq['tags'].split(',')):
                faq['hit_count'] += 1
                return f"Q: {faq['question']}\nA: {faq['answer']}"
        
        return '感谢您的咨询。我会尽力为您解答。您可以问我关于：\n- 系统功能\n- 使用方法\n- 工作时间\n- 产品介绍\n\n或者输入"帮助"查看更多信息。'

@app.route('/api/chat/history', methods=['GET'])
def get_history():
    """获取聊天历史"""
    return jsonify({
        'success': True,
        'messages': messages[-20:],  # 返回最近20条
        'total': len(messages)
    })

@app.route('/api/knowledge/list', methods=['GET'])
def list_knowledge():
    """获取知识库列表"""
    return jsonify({
        'success': True,
        'knowledge': knowledge_base,
        'total': len(knowledge_base)
    })

@app.route('/api/knowledge/search', methods=['GET'])
def search_knowledge():
    """搜索知识库"""
    query = request.args.get('q', '')
    results = [kb for kb in knowledge_base if query.lower() in kb['content'].lower() or query.lower() in kb['title'].lower()]
    
    return jsonify({
        'success': True,
        'results': results,
        'total': len(results)
    })

@app.route('/api/knowledge/faq/list', methods=['GET'])
def list_faqs():
    """获取FAQ列表"""
    return jsonify({
        'success': True,
        'faqs': faqs,
        'total': len(faqs)
    })

@app.route('/api/admin/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    return jsonify({
        'success': True,
        'stats': {
            'total_messages': len(messages),
            'total_conversations': len(set(m['session_id'] for m in messages)),
            'total_knowledge': len(knowledge_base),
            'total_faqs': len(faqs),
            'knowledge_hits': sum(kb['hit_count'] for kb in knowledge_base),
            'faq_hits': sum(faq['hit_count'] for faq in faqs)
        }
    })

@app.route('/api/wechat/callback', methods=['GET', 'POST'])
def wechat_callback():
    """微信回调接口"""
    if request.method == 'GET':
        # 验证服务器配置
        return request.args.get('echostr', '')
    else:
        # 处理微信消息
        return 'success'

if __name__ == '__main__':
    print("\n✅ 服务启动成功！")
    print("\n" + "=" * 60)
    print("📍 访问地址:")
    print("   🌐 后端API:  http://localhost:5000")
    print("   ✅ 健康检查:  http://localhost:5000/health")
    print("   💬 发送消息:  POST http://localhost:5000/api/chat/send")
    print("=" * 60)
    print("\n💡 使用方法:")
    print("   1. 打开浏览器访问: http://localhost:5000")
    print("   2. 使用Postman或curl测试API")
    print("   3. 或者启动前端界面（在另一个终端）")
    print("\n📝 测试示例:")
    print('   curl -X POST http://localhost:5000/api/chat/send \\')
    print('        -H "Content-Type: application/json" \\')
    print('        -d "{\\"message\\": \\"你好\\"}"')
    print("\n⚡ 按 Ctrl+C 停止服务")
    print("=" * 60)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True)
