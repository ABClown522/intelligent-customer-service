"""
微信接口路由
"""
import hashlib
import time
import logging
from flask import Blueprint, request, jsonify
import requests

logger = logging.getLogger(__name__)
wechat_bp = Blueprint('wechat', __name__)

@wechat_bp.route('/callback', methods=['GET', 'POST'])
def wechat_callback():
    """
    微信服务器回调接口
    GET: 验证服务器配置
    POST: 接收用户消息
    """
    if request.method == 'GET':
        # 验证微信服务器配置
        signature = request.args.get('signature', '')
        timestamp = request.args.get('timestamp', '')
        nonce = request.args.get('nonce', '')
        echostr = request.args.get('echostr', '')
        
        # TODO: 验证签名逻辑
        # 这里需要实现签名验证，暂时直接返回echostr
        return echostr
    
    elif request.method == 'POST':
        # 接收微信推送的消息
        try:
            xml_data = request.data
            logger.info(f"Received WeChat message: {xml_data}")
            
            # 解析XML数据
            from xml.etree import ElementTree as ET
            root = ET.fromstring(xml_data)
            
            msg_type = root.find('MsgType').text
            from_user = root.find('FromUserName').text
            to_user = root.find('ToUserName').text
            content = root.find('Content').text if root.find('Content') is not None else ""
            msg_id = root.find('MsgId').text if root.find('MsgId') is not None else ""
            
            logger.info(f"Message type: {msg_type}, from: {from_user}, content: {content}")
            
            # 处理不同类型的消息
            if msg_type == 'text':
                # 处理文本消息
                response_content = process_user_message(from_user, content)
                
                # 构建回复XML
                response_xml = f"""<xml>
<ToUserName><![CDATA[{from_user}]]></ToUserName>
<FromUserName><![CDATA[{to_user}]]></FromUserName>
<CreateTime>{int(time.time())}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{response_content}]]></Content>
</xml>"""
                
                return response_xml
            
            elif msg_type == 'event':
                # 处理事件消息
                event = root.find('Event').text
                logger.info(f"Event received: {event}")
                
                if event == 'subscribe':
                    # 用户关注事件
                    response_content = "欢迎关注！我是智能客服助手，随时为您服务。"
                elif event == 'unsubscribe':
                    # 用户取消关注
                    logger.info(f"User {from_user} unsubscribed")
                    return "success"
                else:
                    response_content = "收到事件消息"
                
                response_xml = f"""<xml>
<ToUserName><![CDATA[{from_user}]]></ToUserName>
<FromUserName><![CDATA[{to_user}]]></FromUserName>
<CreateTime>{int(time.time())}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{response_content}]]></Content>
</xml>"""
                
                return response_xml
            
            return "success"
            
        except Exception as e:
            logger.error(f"Error processing WeChat message: {e}")
            return "error"
    
    return "success"

def process_user_message(openid, content):
    """处理用户消息"""
    try:
        # 从app导入模型
        from app import db, User, Conversation, Message
        
        # 获取或创建用户
        user = User.query.filter_by(openid=openid).first()
        if not user:
            user = User(openid=openid)
            db.session.add(user)
            db.session.commit()
        
        # 获取最近的对话或创建新对话
        session_id = f"{openid}_{int(time.time())}"
        conversation = Conversation(
            user_id=user.id,
            session_id=session_id,
            title=content[:50] if content else "新对话"
        )
        db.session.add(conversation)
        db.session.commit()
        
        # 保存用户消息
        user_message = Message(
            conversation_id=conversation.id,
            sender_type='user',
            content=content
        )
        db.session.add(user_message)
        
        # 调用AI服务生成回复
        from services.ai_service import AIService
        ai_service = AIService()
        response = ai_service.generate_response(content, conversation.id)
        
        # 保存AI回复
        ai_message = Message(
            conversation_id=conversation.id,
            sender_type='assistant',
            content=response['content'],
            ai_model=response.get('model'),
            response_time=response.get('response_time'),
            tokens_used=response.get('tokens_used')
        )
        db.session.add(ai_message)
        
        # 更新对话信息
        conversation.message_count = 2
        conversation.last_message_time = conversation.updated_at
        
        db.session.commit()
        
        return response['content']
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        return "抱歉，我遇到了一个问题，请稍后再试。"

@wechat_bp.route('/auth', methods=['POST'])
def wechat_auth():
    """微信授权登录"""
    try:
        from app import db, User
        from services.wechat_service import WeChatService
        
        data = request.json
        code = data.get('code')
        
        if not code:
            return jsonify({'error': '缺少授权码'}), 400
        
        # 获取access_token和用户信息
        result = WeChatService.get_user_info_by_code(code)
        
        if 'error' in result:
            return jsonify({'error': result['error']}), 400
        
        # 查找或创建用户
        user = User.query.filter_by(openid=result['openid']).first()
        if not user:
            user = User(
                openid=result['openid'],
                unionid=result.get('unionid'),
                nickname=result.get('nickname'),
                avatar=result.get('headimgurl'),
                gender=result.get('sex'),
                country=result.get('country'),
                province=result.get('province'),
                city=result.get('city')
            )
            db.session.add(user)
        else:
            # 更新用户信息
            user.nickname = result.get('nickname')
            user.avatar = result.get('headimgurl')
            user.gender = result.get('sex')
            user.country = result.get('country')
            user.province = result.get('province')
            user.city = result.get('city')
        
        db.session.commit()
        
        # 生成JWT token或session
        # TODO: 实现token生成逻辑
        
        return jsonify({
            'success': True,
            'user': user.to_dict(),
            'token': 'jwt-token-placeholder'  # 需要替换为实际token
        })
        
    except Exception as e:
        logger.error(f"Error in wechat auth: {e}")
        return jsonify({'error': '授权失败'}), 500

@wechat_bp.route('/user/<openid>', methods=['GET'])
def get_user_info(openid):
    """获取用户信息"""
    try:
        from app import User
        
        user = User.query.filter_by(openid=openid).first()
        if not user:
            return jsonify({'error': '用户���存在'}), 404
        
        return jsonify({
            'success': True,
            'user': user.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error getting user info: {e}")
        return jsonify({'error': '获取用户信息失败'}), 500