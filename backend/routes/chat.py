"""
聊天接口路由
"""
import logging
from flask import Blueprint, request, jsonify

logger = logging.getLogger(__name__)
chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/send', methods=['POST'])
def send_message():
    """发送消息给AI助手"""
    try:
        from app import db, Conversation, Message, ChatLog
        from services.ai_service import AIService
        import time
        
        data = request.json
        message = data.get('message')
        session_id = data.get('session_id')
        user_id = data.get('user_id')
        
        if not message:
            return jsonify({'error': '消息内容不能为空'}), 400
        
        logger.info(f"Processing chat message: session={session_id}, user={user_id}")
        
        # 获取或创建对话
        if session_id:
            conversation = Conversation.query.filter_by(session_id=session_id).first()
        else:
            # 创建新的对话
            conversation = Conversation(
                user_id=user_id,
                session_id=f"chat_{int(time.time())}",
                title=message[:50]
            )
            db.session.add(conversation)
            db.session.commit()
            session_id = conversation.session_id
        
        if not conversation:
            return jsonify({'error': '对话不存在'}), 404
        
        # 保存用户消息
        user_msg = Message(
            conversation_id=conversation.id,
            sender_type='user',
            content=message
        )
        db.session.add(user_msg)
        
        # 调用AI服务生成回复
        ai_service = AIService()
        ai_response = ai_service.generate_response(message, conversation.id)
        
        # 保存AI回复
        ai_msg = Message(
            conversation_id=conversation.id,
            sender_type='assistant',
            content=ai_response['content'],
            ai_model=ai_response.get('model'),
            response_time=ai_response.get('response_time'),
            tokens_used=ai_response.get('tokens_used')
        )
        db.session.add(ai_msg)
        
        # 更新对话信息
        conversation.message_count += 2
        conversation.last_message_time = conversation.updated_at
        
        # 保存聊天日志
        chat_log = ChatLog(
            session_id=session_id,
            user_message=message,
            assistant_response=ai_response['content'],
            ai_model=ai_response.get('model'),
            response_time=ai_response.get('response_time'),
            knowledge_used=ai_response.get('knowledge_used')
        )
        db.session.add(chat_log)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'response': ai_response['content'],
            'session_id': session_id,
            'conversation_id': conversation.id,
            'model': ai_response.get('model'),
            'response_time': ai_response.get('response_time'),
            'tokens_used': ai_response.get('tokens_used')
        })
        
    except Exception as e:
        logger.error(f"Error in chat send: {e}")
        db.session.rollback()
        return jsonify({'error': '消息处理失败'}), 500

@chat_bp.route('/history/<session_id>', methods=['GET'])
def get_chat_history(session_id):
    """获取聊天历史"""
    try:
        from app import Conversation, Message
        
        conversation = Conversation.query.filter_by(session_id=session_id).first()
        if not conversation:
            return jsonify({'error': '对话不存在'}), 404
        
        # 获取该对话的所有消息
        messages = Message.query.filter_by(conversation_id=conversation.id)\
            .order_by(Message.created_at.asc()).all()
        
        history = []
        for msg in messages:
            history.append({
                'id': msg.id,
                'sender': msg.sender_type,
                'content': msg.content,
                'time': msg.created_at.isoformat() if msg.created_at else None,
                'model': msg.ai_model,
                'response_time': msg.response_time
            })
        
        return jsonify({
            'success': True,
            'conversation': conversation.to_dict(),
            'messages': history,
            'total': len(history)
        })
        
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        return jsonify({'error': '获取聊天历史失败'}), 500

@chat_bp.route('/conversations/<int:user_id>', methods=['GET'])
def get_user_conversations(user_id):
    """获取用户的所有对话"""
    try:
        from app import Conversation
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        conversations = Conversation.query.filter_by(user_id=user_id)\
            .order_by(Conversation.last_message_time.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        result = {
            'success': True,
            'conversations': [conv.to_dict() for conv in conversations.items],
            'total': conversations.total,
            'page': conversations.page,
            'per_page': conversations.per_page,
            'pages': conversations.pages
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error getting user conversations: {e}")
        return jsonify({'error': '获取对话列表失败'}), 500

@chat_bp.route('/conversation/<int:conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id):
    """删除对话"""
    try:
        from app import db, Conversation, Message
        
        conversation = Conversation.query.get(conversation_id)
        if not conversation:
            return jsonify({'error': '对话不存在'}), 404
        
        # 删除相关消息
        Message.query.filter_by(conversation_id=conversation_id).delete()
        
        # 删除对话
        db.session.delete(conversation)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '对话删除成功'})
        
    except Exception as e:
        logger.error(f"Error deleting conversation: {e}")
        db.session.rollback()
        return jsonify({'error': '删除对话失败'}), 500

@chat_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    """提交用户反馈"""
    try:
        from app import db, ChatLog
        
        data = request.json
        session_id = data.get('session_id')
        satisfaction = data.get('satisfaction')  # 1-5分
        feedback = data.get('feedback')
        
        if not session_id or not satisfaction:
            return jsonify({'error': '缺少必要参数'}), 400
        
        # 更新聊天日志的用户满意度
        chat_log = ChatLog.query.filter_by(session_id=session_id)\
            .order_by(ChatLog.created_at.desc()).first()
        
        if chat_log:
            chat_log.user_satisfaction = satisfaction
            db.session.commit()
        
        # 记录详细反馈（可选）
        if feedback:
            # TODO: 可以创建一个专门的feedback表来存储详细反馈
            logger.info(f"User feedback for session {session_id}: {satisfaction} stars, comment: {feedback}")
        
        return jsonify({
            'success': True,
            'message': '感谢您的反馈'
        })
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        return jsonify({'error': '提交反馈失败'}), 500
