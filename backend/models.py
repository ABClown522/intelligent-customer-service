"""
数据库模型定义
"""
from datetime import datetime

# 这个文件将被app.py中的db实例使用
# 不在这里创建db实例，而是从app导入

def create_models(db):
    """创建数据库模型"""
    
    class User(db.Model):
        """用户表"""
        __tablename__ = 'users'
        
        id = db.Column(db.Integer, primary_key=True)
        openid = db.Column(db.String(128), unique=True, nullable=False, index=True)
        unionid = db.Column(db.String(128), nullable=True, index=True)
        nickname = db.Column(db.String(100))
        avatar = db.Column(db.String(500))
        gender = db.Column(db.Integer)
        country = db.Column(db.String(50))
        province = db.Column(db.String(50))
        city = db.Column(db.String(50))
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'openid': self.openid,
                'nickname': self.nickname,
                'avatar': self.avatar,
                'gender': self.gender,
                'created_at': self.created_at.isoformat() if self.created_at else None
            }

    class Conversation(db.Model):
        """对话记录表"""
        __tablename__ = 'conversations'
        
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        session_id = db.Column(db.String(64), nullable=False, index=True)
        title = db.Column(db.String(200))
        message_count = db.Column(db.Integer, default=0)
        last_message_time = db.Column(db.DateTime)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'session_id': self.session_id,
                'title': self.title,
                'message_count': self.message_count,
                'created_at': self.created_at.isoformat() if self.created_at else None
            }

    class Message(db.Model):
        """消息表"""
        __tablename__ = 'messages'
        
        id = db.Column(db.Integer, primary_key=True)
        conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
        sender_type = db.Column(db.String(20), nullable=False)
        content = db.Column(db.Text, nullable=False)
        ai_model = db.Column(db.String(50))
        response_time = db.Column(db.Float)
        tokens_used = db.Column(db.Integer)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'sender_type': self.sender_type,
                'content': self.content,
                'created_at': self.created_at.isoformat() if self.created_at else None
            }

    class KnowledgeBase(db.Model):
        """知识库表"""
        __tablename__ = 'knowledge_base'
        
        id = db.Column(db.Integer, primary_key=True)
        category = db.Column(db.String(100), nullable=False)
        title = db.Column(db.String(200), nullable=False)
        content = db.Column(db.Text, nullable=False)
        keywords = db.Column(db.Text)
        priority = db.Column(db.Integer, default=0)
        hit_count = db.Column(db.Integer, default=0)
        is_active = db.Column(db.Boolean, default=True)
        created_by = db.Column(db.String(100))
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'category': self.category,
                'title': self.title,
                'content': self.content,
                'keywords': self.keywords,
                'priority': self.priority,
                'hit_count': self.hit_count,
                'is_active': self.is_active,
                'created_at': self.created_at.isoformat() if self.created_at else None
            }

    class FAQ(db.Model):
        """常见问题表"""
        __tablename__ = 'faqs'
        
        id = db.Column(db.Integer, primary_key=True)
        question = db.Column(db.String(500), nullable=False)
        answer = db.Column(db.Text, nullable=False)
        category = db.Column(db.String(100))
        tags = db.Column(db.String(200))
        hit_count = db.Column(db.Integer, default=0)
        is_active = db.Column(db.Boolean, default=True)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'question': self.question,
                'answer': self.answer,
                'category': self.category,
                'hit_count': self.hit_count,
                'created_at': self.created_at.isoformat() if self.created_at else None
            }

    class SystemConfig(db.Model):
        """系统配置表"""
        __tablename__ = 'system_configs'
        
        id = db.Column(db.Integer, primary_key=True)
        config_key = db.Column(db.String(100), unique=True, nullable=False)
        config_value = db.Column(db.Text)
        description = db.Column(db.String(200))
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'config_key': self.config_key,
                'config_value': self.config_value,
                'description': self.description
            }

    class ChatLog(db.Model):
        """聊天日志表"""
        __tablename__ = 'chat_logs'
        
        id = db.Column(db.Integer, primary_key=True)
        session_id = db.Column(db.String(64), nullable=False)
        user_message = db.Column(db.Text, nullable=False)
        assistant_response = db.Column(db.Text, nullable=False)
        ai_model = db.Column(db.String(50))
        response_time = db.Column(db.Float)
        knowledge_used = db.Column(db.String(200))
        user_satisfaction = db.Column(db.Integer)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def to_dict(self):
            return {
                'id': self.id,
                'session_id': self.session_id,
                'user_message': self.user_message,
                'assistant_response': self.assistant_response,
                'ai_model': self.ai_model,
                'created_at': self.created_at.isoformat() if self.created_at else None
            }
    
    return User, Conversation, Message, KnowledgeBase, FAQ, SystemConfig, ChatLog
