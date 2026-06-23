"""
AI服务 - 处理对话和知识库检索
"""
import os
import time
import logging
import openai
from typing import Dict, List, Optional
from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.hunyuan.v20230901 import hunyuan_client, models

logger = logging.getLogger(__name__)

class AIService:
    """AI对话服务"""
    
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.tencent_secret_id = os.getenv('TENCENT_SECRET_ID')
        self.tencent_secret_key = os.getenv('TENCENT_SECRET_KEY')
        
        # 初始化OpenAI客户端
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        
        # 初始化腾讯混元客户端
        self.hunyuan_client = None
        if self.tencent_secret_id and self.tencent_secret_key:
            try:
                cred = credential.Credential(self.tencent_secret_id, self.tencent_secret_key)
                http_profile = HttpProfile()
                http_profile.endpoint = "hunyuan.tencentcloudapi.com"
                
                client_profile = ClientProfile()
                client_profile.httpProfile = http_profile
                
                self.hunyuan_client = hunyuan_client.HunyuanClient(cred, "", client_profile)
            except Exception as e:
                logger.error(f"Failed to initialize Hunyuan client: {e}")
    
    def generate_response(self, user_message: str, conversation_id: Optional[int] = None) -> Dict:
        """
        生成AI回复
        
        Args:
            user_message: 用户消息
            conversation_id: 对话ID（用于获取上下文）
            
        Returns:
            Dict: 包含回复内容和元数据
        """
        start_time = time.time()
        
        try:
            # 1. 从知识库中检索相关信息
            from .knowledge_service import KnowledgeService
            knowledge_service = KnowledgeService()
            relevant_knowledge = knowledge_service.retrieve_relevant_knowledge(user_message)
            
            # 2. 构建系统提示词
            system_prompt = self._build_system_prompt(relevant_knowledge)
            
            # 3. 获取对话上下文（如果有）
            messages = []
            messages.append({"role": "system", "content": system_prompt})
            
            if conversation_id:
                # 获取最近的几条消息作为上下文
                from models import Message
                recent_messages = Message.query.filter_by(conversation_id=conversation_id)\
                    .order_by(Message.created_at.desc())\
                    .limit(5)\
                    .all()
                
                # 按时间顺序排序
                recent_messages.reverse()
                
                for msg in recent_messages:
                    role = "user" if msg.sender_type == "user" else "assistant"
                    messages.append({"role": role, "content": msg.content})
            
            # 添加当前用户消息
            messages.append({"role": "user", "content": user_message})
            
            # 4. 调用AI模型生成回复
            response = self._call_ai_model(messages)
            
            # 5. 计算响应时间
            response_time = time.time() - start_time
            
            # 6. 提取使用到的知识库ID
            knowledge_used = None
            if relevant_knowledge:
                knowledge_ids = [str(kb.get('id')) for kb in relevant_knowledge if kb.get('id')]
                if knowledge_ids:
                    knowledge_used = ','.join(knowledge_ids)
            
            return {
                'content': response['content'],
                'model': response['model'],
                'response_time': round(response_time, 2),
                'tokens_used': response.get('tokens_used'),
                'knowledge_used': knowledge_used
            }
            
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return {
                'content': "抱歉，我遇到了一些技术问题，请稍后再试。",
                'model': 'error',
                'response_time': round(time.time() - start_time, 2),
                'tokens_used': 0
            }
    
    def _build_system_prompt(self, relevant_knowledge: List[Dict]) -> str:
        """构建系统提示词"""
        base_prompt = """你是一个专业的客服助手，帮助用户解决问题。请保持友好、专业、有帮助的态度。"""
        
        if relevant_knowledge:
            knowledge_text = "\n\n相关参考信息：\n"
            for i, kb in enumerate(relevant_knowledge, 1):
                knowledge_text += f"{i}. {kb.get('title', '')}: {kb.get('content', '')[:200]}...\n"
            
            base_prompt += knowledge_text
        
        base_prompt += """
        
        回答要求：
        1. 基于提供的参考信息回答问题
        2. 如果参考信息不充分，可以基于自己的知识回答
        3. 用中文回答
        4. 保持回答简洁明了
        5. 如果不知道答案，可以说"抱歉，我暂时没有这个信息，建议您联系人工客服"
        """
        
        return base_prompt
    
    def _call_ai_model(self, messages: List[Dict]) -> Dict:
        """
        调用AI模型生成回复
        
        优先使用腾讯混元，备选OpenAI
        """
        try:
            # 优先尝试腾讯混元
            if self.hunyuan_client:
                return self._call_hunyuan(messages)
            
            # 备选OpenAI
            elif self.openai_api_key:
                return self._call_openai(messages)
            
            else:
                # 如果没有配置AI服务，返回默认回复
                return {
                    'content': "我是客服助手，目前AI服务暂不可用，请稍后再试。",
                    'model': 'default'
                }
                
        except Exception as e:
            logger.error(f"Error calling AI model: {e}")
            
            # 如果主要服务失败，尝试备选
            if self.hunyuan_client and self.openai_api_key:
                try:
                    # 如果混元失败，尝试OpenAI
                    if self._get_model_name(messages[0]) == 'hunyuan':
                        return self._call_openai(messages)
                except:
                    pass
            
            return {
                'content': "抱歉，AI服务暂时不可用，请稍后再试。",
                'model': 'error'
            }
    
    def _call_hunyuan(self, messages: List[Dict]) -> Dict:
        """调用腾讯混元模型"""
        try:
            # 提取系统提示词
            system_prompt = ""
            user_messages = []
            
            for msg in messages:
                if msg['role'] == 'system':
                    system_prompt = msg['content']
                else:
                    user_messages.append(msg)
            
            # 构建请求
            req = models.ChatCompletionsRequest()
            
            # 设置模型参数
            req.Model = "hunyuan-pro"  # 或其他可用模型
            
            # 构建消息列表
            req.Messages = []
            
            if system_prompt:
                sys_msg = models.Message()
                sys_msg.Role = "system"
                sys_msg.Content = system_prompt
                req.Messages.append(sys_msg)
            
            for msg in user_messages:
                user_msg = models.Message()
                user_msg.Role = msg['role']
                user_msg.Content = msg['content']
                req.Messages.append(user_msg)
            
            # 调用API
            resp = self.hunyuan_client.ChatCompletions(req)
            
            # 提取回复
            if hasattr(resp, 'Choices') and resp.Choices:
                content = resp.Choices[0].Message.Content
                
                return {
                    'content': content,
                    'model': req.Model,
                    'tokens_used': getattr(resp, 'Usage', getattr(resp, 'usage', {})).get('TotalTokens', 0)
                }
            else:
                raise Exception("No response from Hunyuan")
                
        except Exception as e:
            logger.error(f"Hunyuan API error: {e}")
            raise
    
    def _call_openai(self, messages: List[Dict]) -> Dict:
        """调用OpenAI模型"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            
            return {
                'content': response.choices[0].message.content,
                'model': response.model,
                'tokens_used': response.usage.total_tokens
            }
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def _get_model_name(self, system_message: Dict) -> str:
        """从系统消息中推断使用的模型"""
        content = system_message.get('content', '').lower()
        
        if 'hunyuan' in content:
            return 'hunyuan'
        elif 'openai' in content or 'gpt' in content:
            return 'openai'
        else:
            return 'default'