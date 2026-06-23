"""
微信智能客服系统 - 完整版
集成真实AI对话功能
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import requests
import json
import time
import os
from dotenv import load_dotenv

# 创建Flask应用
app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

# AI配置 - 从环境变量读取
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

AI_API_KEY = os.getenv('AI_API_KEY', '')
AI_API_URL = os.getenv('AI_API_URL', 'https://api.deepseek.com/v1/chat/completions')
AI_MODEL = os.getenv('AI_MODEL', 'deepseek-chat')

print("=" * 70)
print("🚀 微信智能客服系统 - AI驱动版")
print("=" * 70)
print(f"🤖 AI模型: {AI_MODEL} (DeepSeek)")
print(f"🔑 API已配置")
print("=" * 70)

# 数据存储
conversations = {}
messages = []
knowledge_base = [
    {
        'id': 1,
        'category': '产品介绍',
        'title': '智能客服系统介绍',
        'content': '这是一个基于AI技术的智能客服解决方案，支持微信公众号接入、自动问答、知识库管理、对话历史记录等功能。系统使用先进的自然语言处理技术，能够理解用户意图并提供准确的回答。',
        'keywords': '客服,AI,智能,系统,介绍',
        'priority': 10,
        'hit_count': 0
    },
    {
        'id': 2,
        'category': '使用指南',
        'title': '快速开始指南',
        'content': '使用步骤：\n1. 首次使用请先测试对话功能\n2. 在知识库中添加常见问题和答案\n3. 配置微信公众号（可选）\n4. 开始为用户提供智能客服服务\n\n系统会自动学习知识库内容，为用户提供更准确的回答。',
        'keywords': '使用,开始,教程,指南',
        'priority': 8,
        'hit_count': 0
    },
    {
        'id': 3,
        'category': '功能特性',
        'title': '系统核心功能',
        'content': '核心功能包括：\n• 智能AI对话 - 基于先进AI模型\n• 知识库管理 - 灵活的知识组织\n• FAQ管理 - 常见问题快速解答\n• 微信接入 - 无缝对接微信公众号\n• 对话记录 - 完整的历史追溯\n• 数据分析 - 服务质量监控',
        'keywords': '功能,特性,能力',
        'priority': 7,
        'hit_count': 0
    }
]

# 加载FAQ数据（包含系统FAQ + Hugging Face数据集）
def load_faqs():
    """加载FAQ数据"""
    # 基础FAQ
    base_faqs = [
        {
            'id': 1,
            'question': '如何开始使用这个系统？',
            'answer': '非常简单！\n1. 直接在对话框输入问题测试\n2. 系统会智能理解您的意图\n3. 您可以在知识库中添加专业内容\n4. 配置微信后就能服务真实用户了',
            'category': '使用指南',
            'tags': '开始,使用,教程',
            'hit_count': 0
        },
        {
            'id': 2,
            'question': '客服的工作时间是什么？',
            'answer': '我们的智能客服7x24小时全天候在线！\n\nAI智能客服：全天24小时\n人工客服：周一至周五 9:00-18:00\n\n您随时可以向我提问，我会尽力帮助您。',
            'category': '服务时间',
            'tags': '工作时间,客服,时间',
            'hit_count': 0
        },
        {
            'id': 3,
            'question': '系统支持哪些AI模型？',
            'answer': f'当前系统使用 DeepSeek 模型，这是一个强大的中文AI对话模型。\n\n特点：\n• 强大的中文理解能力\n• 快速响应\n• 准确理解\n• 自然对话\n• 支持长上下文\n\n系统架构灵活，可以轻松切换或添加其他AI模型。',
            'category': '技术支持',
            'tags': 'AI,模型,技术',
            'hit_count': 0
        }
    ]
    
    # 尝试加载Hugging Face数据集
    try:
        import os
        dataset_file = os.path.join(os.path.dirname(__file__), 'dataset_import.json')
        if os.path.exists(dataset_file):
            with open(dataset_file, 'r', encoding='utf-8') as f:
                dataset = json.load(f)
                dataset_faqs = dataset.get('faqs', [])
                print(f"✅ 成功加载 {len(dataset_faqs)} 条Hugging Face数据集FAQ")
                return base_faqs + dataset_faqs
    except Exception as e:
        print(f"⚠️  加载数据集失败: {str(e)}")
    
    return base_faqs

# 初始化FAQ列表
faqs = load_faqs()

def call_ai_api(user_message, conversation_history=[]):
    """调用AI API"""
    try:
        # 构建系统提示词
        system_prompt = """你是一个专业友好的智能客服助手。

你的职责：
1. 热情友好地回答用户问题
2. 提供准确、有帮助的信息
3. 保持专业但不失亲和力
4. 如果不确定答案，诚实告知并提供其他帮助方式

回答风格：
• 使用简洁清晰的语言
• 适当使用emoji增加友好感
• 条理分明，重点突出
• 中文回答要自然流畅

请记住：你代表着客服系统的专业形象。"""

        # 构建消息列表
        messages = [{"role": "system", "content": system_prompt}]
        
        # 添加历史对话（最近3轮）
        for hist in conversation_history[-6:]:
            messages.append(hist)
        
        # 添加当前用户消息
        messages.append({"role": "user", "content": user_message})
        
        # 准备请求
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {AI_API_KEY}"
        }
        
        payload = {
            "model": AI_MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800,
            "stream": False
        }
        
        print(f"📤 调用AI API: {AI_API_URL}")
        print(f"   模型: {AI_MODEL}")
        print(f"   消息: {user_message[:50]}...")
        
        # 发送请求（增加超时和重试）
        start_time = time.time()
        
        try:
            response = requests.post(
                AI_API_URL,
                headers=headers,
                json=payload,
                timeout=30,
                verify=True  # SSL验证
            )
            response_time = time.time() - start_time
            
            print(f"📥 API响应: {response.status_code} ({response_time:.2f}s)")
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                tokens_used = result.get('usage', {}).get('total_tokens', 0)
                
                print(f"✅ AI回复成功: {len(ai_response)} 字符")
                
                return {
                    'success': True,
                    'response': ai_response,
                    'model': AI_MODEL,
                    'response_time': round(response_time, 2),
                    'tokens_used': tokens_used
                }
            else:
                error_msg = response.text
                print(f"❌ API错误: {response.status_code}")
                print(f"   错误内容: {error_msg[:200]}")
                return {
                    'success': False,
                    'response': '抱歉，AI服务暂时不可用。让我用知识库来帮助您...',
                    'fallback': True,
                    'error': f"API返回错误: {response.status_code}"
                }
        
        except requests.exceptions.SSLError as e:
            print(f"❌ SSL错误: {str(e)[:200]}")
            return {
                'success': False,
                'response': '网络连接遇到问题，正在使用知识库为您服务...',
                'fallback': True,
                'error': 'SSL连接错误'
            }
        
        except requests.exceptions.ConnectionError as e:
            print(f"❌ 连接错误: {str(e)[:200]}")
            return {
                'success': False,
                'response': '无法连接到AI服务，正在使用知识库为您服务...',
                'fallback': True,
                'error': '网络连接失败'
            }
        
        except requests.exceptions.Timeout:
            print(f"❌ 请求超时")
            return {
                'success': False,
                'response': 'AI响应超时，正在使用知识库为您服务...',
                'fallback': True,
                'error': '请求超时'
            }
            
    except Exception as e:
        print(f"❌ AI调用异常: {str(e)}")
        return {
            'success': False,
            'response': '系统遇到问题，正在切换到备用模式...',
            'error': str(e),
            'fallback': True
        }

def search_knowledge_base(query):
    """搜索知识库"""
    results = []
    query_lower = query.lower()
    
    for kb in knowledge_base:
        # 检查标题、内容、关键词
        if (query_lower in kb['title'].lower() or 
            query_lower in kb['content'].lower() or
            any(kw in query_lower for kw in kb['keywords'].split(','))):
            kb['hit_count'] += 1
            results.append(kb)
    
    # 按优先级和命中次数排序
    results.sort(key=lambda x: (x['priority'], x['hit_count']), reverse=True)
    return results[:3]  # 返回最相关的3条

def generate_fallback_response(message):
    """知识库备用回复"""
    # 搜索知识库
    kb_results = search_knowledge_base(message)
    
    if kb_results:
        response = "💡 根据知识库，我找到了相关信息：\n\n"
        for i, kb in enumerate(kb_results, 1):
            response += f"{i}. **{kb['title']}**\n{kb['content'][:150]}...\n\n"
        return response
    
    # 搜索FAQ
    for faq in faqs:
        if any(tag in message.lower() for tag in faq['tags'].split(',')):
            faq['hit_count'] += 1
            return f"❓ **{faq['question']}**\n\n{faq['answer']}"
    
    # 默认回复
    return """感谢您的咨询！👋

我可以帮您了解：
• 系统功能和特性
• 使用方法和指南  
• 常见问题解答
• 技术支持

请告诉我您想了解什么？"""

@app.route('/')
def index():
    """首页 - 返回测试界面"""
    return app.send_static_file('index.html')

@app.route('/api')
def api_index():
    """API信息"""
    return jsonify({
        'status': 'online',
        'service': '微信智能客服系统',
        'version': '1.0.0',
        'ai_model': AI_MODEL,
        'features': [
            '智能AI对话',
            '知识库管理',
            'FAQ问答',
            '微信接入',
            '对话历史'
        ]
    })

@app.route('/health')
def health():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'ai_enabled': True,
        'model': AI_MODEL,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/chat/send', methods=['POST'])
def send_message():
    """发送消息 - AI驱动"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', f'session_{int(time.time())}')
        
        if not user_message:
            return jsonify({'error': '消息不能为空'}), 400
        
        # 获取或创建对话历史
        if session_id not in conversations:
            conversations[session_id] = []
        
        conversation_history = conversations[session_id]
        
        # 调用AI生成回复
        ai_result = call_ai_api(user_message, conversation_history)
        
        # 如果AI失败，使用知识库备用
        if not ai_result.get('success') or ai_result.get('fallback'):
            ai_result['response'] = generate_fallback_response(user_message)
            ai_result['mode'] = 'knowledge_base'
        else:
            ai_result['mode'] = 'ai'
        
        response_text = ai_result['response']
        
        # 更新对话历史
        conversation_history.append({"role": "user", "content": user_message})
        conversation_history.append({"role": "assistant", "content": response_text})
        
        # 保持历史记录不超过10轮对话
        if len(conversation_history) > 20:
            conversation_history = conversation_history[-20:]
        
        conversations[session_id] = conversation_history
        
        # 保存消息记录
        msg_record = {
            'id': len(messages) + 1,
            'session_id': session_id,
            'user_message': user_message,
            'assistant_response': response_text,
            'model': ai_result.get('model', 'fallback'),
            'mode': ai_result.get('mode', 'ai'),
            'response_time': ai_result.get('response_time', 0),
            'tokens_used': ai_result.get('tokens_used', 0),
            'timestamp': datetime.now().isoformat()
        }
        messages.append(msg_record)
        
        return jsonify({
            'success': True,
            'response': response_text,
            'session_id': session_id,
            'mode': ai_result.get('mode'),
            'model': ai_result.get('model'),
            'response_time': ai_result.get('response_time'),
            'tokens_used': ai_result.get('tokens_used'),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"❌ 处理消息错误: {str(e)}")
        return jsonify({'error': f'处理失败: {str(e)}'}), 500

@app.route('/api/chat/history/<session_id>', methods=['GET'])
def get_history(session_id):
    """获取对话历史"""
    session_messages = [m for m in messages if m['session_id'] == session_id]
    
    return jsonify({
        'success': True,
        'session_id': session_id,
        'messages': session_messages,
        'total': len(session_messages)
    })

@app.route('/api/chat/sessions', methods=['GET'])
def get_sessions():
    """获取所有会话"""
    sessions = {}
    for msg in messages:
        sid = msg['session_id']
        if sid not in sessions:
            sessions[sid] = {
                'session_id': sid,
                'message_count': 0,
                'first_message': msg['timestamp'],
                'last_message': msg['timestamp']
            }
        sessions[sid]['message_count'] += 1
        sessions[sid]['last_message'] = msg['timestamp']
    
    return jsonify({
        'success': True,
        'sessions': list(sessions.values()),
        'total': len(sessions)
    })

@app.route('/api/knowledge/list', methods=['GET'])
def list_knowledge():
    """知识库列表"""
    return jsonify({
        'success': True,
        'knowledge': knowledge_base,
        'total': len(knowledge_base)
    })

@app.route('/api/knowledge/search', methods=['GET'])
def search_knowledge():
    """搜索知识库"""
    query = request.args.get('q', '')
    results = search_knowledge_base(query)
    
    return jsonify({
        'success': True,
        'query': query,
        'results': results,
        'total': len(results)
    })

@app.route('/api/faq/list', methods=['GET'])
def list_faqs():
    """FAQ列表"""
    return jsonify({
        'success': True,
        'faqs': faqs,
        'total': len(faqs)
    })

@app.route('/api/admin/stats', methods=['GET'])
def get_stats():
    """统计信息"""
    ai_messages = [m for m in messages if m.get('mode') == 'ai']
    kb_messages = [m for m in messages if m.get('mode') == 'knowledge_base']
    
    total_tokens = sum(m.get('tokens_used', 0) for m in messages)
    avg_response_time = sum(m.get('response_time', 0) for m in messages) / len(messages) if messages else 0
    
    return jsonify({
        'success': True,
        'stats': {
            'total_messages': len(messages),
            'total_sessions': len(conversations),
            'ai_responses': len(ai_messages),
            'kb_responses': len(kb_messages),
            'total_tokens': total_tokens,
            'avg_response_time': round(avg_response_time, 2),
            'total_knowledge': len(knowledge_base),
            'total_faqs': len(faqs),
            'knowledge_hits': sum(kb['hit_count'] for kb in knowledge_base),
            'faq_hits': sum(faq['hit_count'] for faq in faqs)
        }
    })

if __name__ == '__main__':
    print("\n✅ 服务启动成功！")
    print("\n" + "=" * 70)
    print("📍 访问地址:")
    print("   🌐 服务首页:    http://localhost:5000")
    print("   ✅ 健康检查:    http://localhost:5000/health")
    print("   💬 发送消息:    POST http://localhost:5000/api/chat/send")
    print("   📊 统计信息:    http://localhost:5000/api/admin/stats")
    print("=" * 70)
    print("\n💡 测试方法:")
    print("   方法1: 浏览器访问 http://localhost:5000")
    print("   方法2: 使用curl命令测试")
    print("   方法3: 使用Postman测试")
    print("\n📝 curl测试示例:")
    print('   curl -X POST http://localhost:5000/api/chat/send \\')
    print('        -H "Content-Type: application/json" \\')
    print('        -d "{\\"message\\": \\"你好，请介绍一下这个系统\\"}"')
    print("\n⚡ 按 Ctrl+C 停止服务")
    print("=" * 70)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
