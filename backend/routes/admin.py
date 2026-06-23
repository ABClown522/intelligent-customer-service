"""
管理接口路由
"""
import logging
from flask import Blueprint, request, jsonify

logger = logging.getLogger(__name__)
admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取系统统计信息"""
    try:
        from app import User, Conversation, Message, KnowledgeBase, FAQ
        
        stats = {
            'total_users': User.query.count(),
            'total_conversations': Conversation.query.count(),
            'total_messages': Message.query.count(),
            'total_knowledge': KnowledgeBase.query.count(),
            'total_faqs': FAQ.query.count(),
            'active_knowledge': KnowledgeBase.query.filter_by(is_active=True).count(),
            'active_faqs': FAQ.query.filter_by(is_active=True).count()
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({'error': '获取统计信息失败'}), 500

@admin_bp.route('/configs', methods=['GET'])
def get_configs():
    """获取系统配置"""
    try:
        from app import SystemConfig
        
        configs = SystemConfig.query.all()
        
        config_dict = {}
        for config in configs:
            config_dict[config.config_key] = config.config_value
        
        return jsonify({
            'success': True,
            'configs': config_dict
        })
        
    except Exception as e:
        logger.error(f"Error getting configs: {e}")
        return jsonify({'error': '获取配置失败'}), 500

@admin_bp.route('/config', methods=['POST'])
def update_config():
    """更新系统配置"""
    try:
        from app import db, SystemConfig
        
        data = request.json
        config_key = data.get('key')
        config_value = data.get('value')
        
        if not config_key:
            return jsonify({'error': '缺少配置键'}), 400
        
        config = SystemConfig.query.filter_by(config_key=config_key).first()
        
        if config:
            config.config_value = config_value
        else:
            config = SystemConfig(
                config_key=config_key,
                config_value=config_value
            )
            db.session.add(config)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '配置更新成功'
        })
        
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        db.session.rollback()
        return jsonify({'error': '更新配置失败'}), 500

@admin_bp.route('/users', methods=['GET'])
def get_users():
    """获取用户列表"""
    try:
        from app import User
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        users = User.query.order_by(User.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'users': [user.to_dict() for user in users.items],
            'total': users.total,
            'page': users.page,
            'pages': users.pages
        })
        
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        return jsonify({'error': '获取用户列表失败'}), 500

@admin_bp.route('/logs', methods=['GET'])
def get_logs():
    """获取聊天日志"""
    try:
        from app import ChatLog
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        logs = ChatLog.query.order_by(ChatLog.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'logs': [log.to_dict() for log in logs.items],
            'total': logs.total,
            'page': logs.page,
            'pages': logs.pages
        })
        
    except Exception as e:
        logger.error(f"Error getting logs: {e}")
        return jsonify({'error': '获取日志失败'}), 500
