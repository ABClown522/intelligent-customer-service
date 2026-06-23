"""
微信服务 - 处理微信相关功能
"""
import os
import logging
import time
import hashlib
import requests
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class WeChatService:
    """微信服务类"""
    
    def __init__(self):
        self.app_id = os.getenv('WECHAT_APP_ID')
        self.app_secret = os.getenv('WECHAT_APP_SECRET')
        self.token = os.getenv('WECHAT_TOKEN', '')
        self.encoding_aes_key = os.getenv('WECHAT_ENCODING_AES_KEY', '')
        
        # 缓存access_token
        self._access_token = None
        self._token_expire_time = 0
    
    def verify_signature(self, signature: str, timestamp: str, nonce: str) -> bool:
        """
        验证微信服务器签名
        
        Args:
            signature: 微信签名
            timestamp: 时间戳
            nonce: 随机数
            
        Returns:
            bool: 签名是否有效
        """
        try:
            # 将token、timestamp、nonce按字典序排序
            tmp_list = sorted([self.token, timestamp, nonce])
            tmp_str = ''.join(tmp_list)
            
            # 进行sha1加密
            tmp_str = hashlib.sha1(tmp_str.encode('utf-8')).hexdigest()
            
            # 对比签名
            return tmp_str == signature
            
        except Exception as e:
            logger.error(f"Error verifying signature: {e}")
            return False
    
    def get_access_token(self, force_refresh: bool = False) -> Optional[str]:
        """
        获取微信access_token
        
        Args:
            force_refresh: 是否强制刷新
            
        Returns:
            str: access_token，失败返回None
        """
        try:
            # 检查缓存是否有效
            current_time = int(time.time())
            if not force_refresh and self._access_token and current_time < self._token_expire_time:
                return self._access_token
            
            # 从微信服务器获取新的access_token
            url = "https://api.weixin.qq.com/cgi-bin/token"
            params = {
                'grant_type': 'client_credential',
                'appid': self.app_id,
                'secret': self.app_secret
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'access_token' in data:
                self._access_token = data['access_token']
                # 设置过期时间（提前5分钟过期）
                self._token_expire_time = current_time + data.get('expires_in', 7200) - 300
                return self._access_token
            else:
                logger.error(f"Failed to get access token: {data}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting access token: {e}")
            return None
    
    def get_user_info_by_code(self, code: str) -> Dict:
        """
        通过授权码获取用户信息
        
        Args:
            code: 微信授权码
            
        Returns:
            Dict: 用户信息
        """
        try:
            # 1. 通过code获取access_token和openid
            auth_url = "https://api.weixin.qq.com/sns/oauth2/access_token"
            auth_params = {
                'appid': self.app_id,
                'secret': self.app_secret,
                'code': code,
                'grant_type': 'authorization_code'
            }
            
            auth_response = requests.get(auth_url, params=auth_params, timeout=10)
            auth_response.raise_for_status()
            auth_data = auth_response.json()
            
            if 'errcode' in auth_data and auth_data['errcode'] != 0:
                return {'error': f"微信授权失败: {auth_data.get('errmsg', '未知错误')}"}
            
            access_token = auth_data.get('access_token')
            openid = auth_data.get('openid')
            
            if not access_token or not openid:
                return {'error': '获取用户信息失败'}
            
            # 2. 获取用户详细信息
            user_info_url = "https://api.weixin.qq.com/sns/userinfo"
            user_info_params = {
                'access_token': access_token,
                'openid': openid,
                'lang': 'zh_CN'
            }
            
            user_info_response = requests.get(user_info_url, params=user_info_params, timeout=10)
            user_info_response.raise_for_status()
            user_info_data = user_info_response.json()
            
            if 'errcode' in user_info_data and user_info_data['errcode'] != 0:
                return {'error': f"获取用户信息失败: {user_info_data.get('errmsg', '未知错误')}"}
            
            return {
                'openid': openid,
                'unionid': auth_data.get('unionid'),
                'nickname': user_info_data.get('nickname'),
                'headimgurl': user_info_data.get('headimgurl'),
                'sex': user_info_data.get('sex'),  # 1:男, 2:女, 0:未知
                'country': user_info_data.get('country'),
                'province': user_info_data.get('province'),
                'city': user_info_data.get('city'),
                'privilege': user_info_data.get('privilege', [])
            }
            
        except requests.exceptions.Timeout:
            logger.error("WeChat API timeout")
            return {'error': '微信API请求超时'}
        except requests.exceptions.RequestException as e:
            logger.error(f"WeChat API request error: {e}")
            return {'error': f'微信API请求失败: {str(e)}'}
        except Exception as e:
            logger.error(f"Error getting user info by code: {e}")
            return {'error': '获取用户信息失败'}
    
    def send_template_message(self, openid: str, template_id: str, data: Dict, 
                             url: Optional[str] = None, mini_program: Optional[Dict] = None) -> bool:
        """
        发送模板消息
        
        Args:
            openid: 接收者openid
            template_id: 模板ID
            data: 模板数据
            url: 跳转链接
            mini_program: 跳转小程序
            
        Returns:
            bool: 是否发送成功
        """
        try:
            access_token = self.get_access_token()
            if not access_token:
                logger.error("Failed to get access token for template message")
                return False
            
            send_url = f"https://api.weixin.qq.com/cgi-bin/message/template/send?access_token={access_token}"
            
            payload = {
                'touser': openid,
                'template_id': template_id,
                'data': data
            }
            
            if url:
                payload['url'] = url
            
            if mini_program:
                payload['miniprogram'] = mini_program
            
            response = requests.post(send_url, json=payload, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('errcode') == 0:
                logger.info(f"Template message sent successfully to {openid}")
                return True
            else:
                logger.error(f"Failed to send template message: {result}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending template message: {e}")
            return False
    
    def create_menu(self, menu_data: Dict) -> bool:
        """
        创建自定义菜单
        
        Args:
            menu_data: 菜单数据
            
        Returns:
            bool: 是否创建成功
        """
        try:
            access_token = self.get_access_token()
            if not access_token:
                logger.error("Failed to get access token for menu creation")
                return False
            
            menu_url = f"https://api.weixin.qq.com/cgi-bin/menu/create?access_token={access_token}"
            
            response = requests.post(menu_url, json=menu_data, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('errcode') == 0:
                logger.info("WeChat menu created successfully")
                return True
            else:
                logger.error(f"Failed to create WeChat menu: {result}")
                return False
                
        except Exception as e:
            logger.error(f"Error creating WeChat menu: {e}")
            return False
    
    def get_default_menu(self) -> Dict:
        """
        获取默认菜单配置
        
        Returns:
            Dict: 菜单配置
        """
        return {
            "button": [
                {
                    "type": "click",
                    "name": "智能客服",
                    "key": "V1001_CUSTOMER_SERVICE"
                },
                {
                    "name": "我的",
                    "sub_button": [
                        {
                            "type": "view",
                            "name": "个人中心",
                            "url": "https://your-domain.com/profile"
                        },
                        {
                            "type": "click",
                            "name": "使用帮助",
                            "key": "V1001_HELP"
                        }
                    ]
                },
                {
                    "type": "view",
                    "name": "在线商城",
                    "url": "https://your-domain.com/shop"
                }
            ]
        }
    
    def handle_event_message(self, event_type: str, event_key: str, from_user: str) -> str:
        """
        处理事件消息
        
        Args:
            event_type: 事件类型
            event_key: 事件KEY值
            from_user: 发送方帐号
            
        Returns:
            str: 回复内容
        """
        if event_type == 'CLICK':
            if event_key == 'V1001_CUSTOMER_SERVICE':
                return "您好！我是智能客服助手，请问有什么可以帮您？"
            elif event_key == 'V1001_HELP':
                return "使用帮助：\n1. 直接发送问题，我会尽力解答\n2. 输入'人工客服'转接人工\n3. 输入'常见问题'查看FAQ"
        
        elif event_type == 'subscribe':
            return "欢迎关注！我是智能客服助手，随时为您服务。\n\n发送'帮助'查看使用说明。"
        
        elif event_type == 'unsubscribe':
            logger.info(f"User {from_user} unsubscribed")
            return ""
        
        return "收到事件消息"
    
    def generate_reply_xml(self, to_user: str, from_user: str, content: str) -> str:
        """
        生成回复XML
        
        Args:
            to_user: 接收方
            from_user: 发送方
            content: 回复内容
            
        Returns:
            str: XML格式的回复
        """
        timestamp = int(time.time())
        
        return f"""<xml>
<ToUserName><![CDATA[{to_user}]]></ToUserName>
<FromUserName><![CDATA[{from_user}]]></FromUserName>
<CreateTime>{timestamp}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content}]]></Content>
</xml>"""
    
    def get_qrcode(self, scene_str: str, expire_seconds: int = 604800) -> Optional[Dict]:
        """
        获取带参数的二维码
        
        Args:
            scene_str: 场景值字符串
            expire_seconds: 过期时间（秒），最长30天
            
        Returns:
            Dict: 二维码信息
        """
        try:
            access_token = self.get_access_token()
            if not access_token:
                return None
            
            qrcode_url = f"https://api.weixin.qq.com/cgi-bin/qrcode/create?access_token={access_token}"
            
            if expire_seconds > 0:
                # 临时二维码
                payload = {
                    "expire_seconds": min(expire_seconds, 2592000),  # 最长30天
                    "action_name": "QR_STR_SCENE",
                    "action_info": {
                        "scene": {
                            "scene_str": scene_str
                        }
                    }
                }
            else:
                # 永久二维码
                payload = {
                    "action_name": "QR_LIMIT_STR_SCENE",
                    "action_info": {
                        "scene": {
                            "scene_str": scene_str
                        }
                    }
                }
            
            response = requests.post(qrcode_url, json=payload, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            
            if 'ticket' in result:
                return {
                    'ticket': result['ticket'],
                    'expire_seconds': result.get('expire_seconds', 0),
                    'url': result.get('url', '')
                }
            else:
                logger.error(f"Failed to get QR code: {result}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting QR code: {e}")
            return None
    
    @staticmethod
    def get_user_info_by_code(code: str) -> Dict:
        """
        静态方法：通过授权码获取用户信息
        
        用于在其他模块中调用
        """
        service = WeChatService()
        return service.get_user_info_by_code(code)