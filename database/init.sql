-- 微信智能客服系统数据库初始化脚本
-- 创建时间: $(date)
-- 数据库版本: 1.0.0

-- 设置字符集
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- 创建用户表
CREATE TABLE IF NOT EXISTS `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `openid` varchar(128) NOT NULL COMMENT '微信openid',
  `unionid` varchar(128) DEFAULT NULL COMMENT '微信unionid',
  `nickname` varchar(100) DEFAULT NULL COMMENT '昵称',
  `avatar` varchar(500) DEFAULT NULL COMMENT '头像',
  `gender` int DEFAULT NULL COMMENT '性别: 0-未知, 1-男, 2-女',
  `country` varchar(50) DEFAULT NULL COMMENT '国家',
  `province` varchar(50) DEFAULT NULL COMMENT '省份',
  `city` varchar(50) DEFAULT NULL COMMENT '城市',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_openid` (`openid`),
  KEY `idx_unionid` (`unionid`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- 创建对话记录表
CREATE TABLE IF NOT EXISTS `conversations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `session_id` varchar(64) NOT NULL COMMENT '会话ID',
  `title` varchar(200) DEFAULT NULL COMMENT '对话标题',
  `message_count` int DEFAULT '0' COMMENT '消息数量',
  `last_message_time` datetime DEFAULT NULL COMMENT '最后消息时间',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_session_id` (`session_id`),
  KEY `idx_last_message_time` (`last_message_time`),
  CONSTRAINT `fk_conversations_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='对话记录表';

-- 创建消息表
CREATE TABLE IF NOT EXISTS `messages` (
  `id` int NOT NULL AUTO_INCREMENT,
  `conversation_id` int NOT NULL COMMENT '对话ID',
  `sender_type` enum('user','assistant','system') NOT NULL COMMENT '发送者类型',
  `content` text NOT NULL COMMENT '消息内容',
  `ai_model` varchar(50) DEFAULT NULL COMMENT 'AI模型',
  `response_time` float DEFAULT NULL COMMENT '响应时间(秒)',
  `tokens_used` int DEFAULT NULL COMMENT '使用的token数量',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_conversation_id` (`conversation_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_sender_type` (`sender_type`),
  CONSTRAINT `fk_messages_conversation_id` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息表';

-- 创建知识库表
CREATE TABLE IF NOT EXISTS `knowledge_base` (
  `id` int NOT NULL AUTO_INCREMENT,
  `category` varchar(100) NOT NULL COMMENT '知识分类',
  `title` varchar(200) NOT NULL COMMENT '知识标题',
  `content` longtext NOT NULL COMMENT '知识内容',
  `keywords` text COMMENT '关键词',
  `priority` int DEFAULT '0' COMMENT '优先级',
  `hit_count` int DEFAULT '0' COMMENT '命中次数',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否启用',
  `created_by` varchar(100) DEFAULT NULL COMMENT '创建人',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_category` (`category`),
  KEY `idx_priority` (`priority`),
  KEY `idx_hit_count` (`hit_count`),
  KEY `idx_is_active` (`is_active`),
  FULLTEXT KEY `ft_search` (`title`,`content`,`keywords`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='知识库表';

-- 创建常见问题表
CREATE TABLE IF NOT EXISTS `faqs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `question` varchar(500) NOT NULL COMMENT '问题',
  `answer` text NOT NULL COMMENT '答案',
  `category` varchar(100) DEFAULT NULL COMMENT '分类',
  `tags` varchar(200) DEFAULT NULL COMMENT '标签',
  `hit_count` int DEFAULT '0' COMMENT '命中次数',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否启用',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_category` (`category`),
  KEY `idx_hit_count` (`hit_count`),
  KEY `idx_is_active` (`is_active`),
  FULLTEXT KEY `ft_search` (`question`,`answer`,`tags`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='常见问题表';

-- 创建系统配置表
CREATE TABLE IF NOT EXISTS `system_configs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `config_key` varchar(100) NOT NULL COMMENT '配置键',
  `config_value` text COMMENT '配置值',
  `description` varchar(200) DEFAULT NULL COMMENT '描述',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_config_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- 创建聊天日志表
CREATE TABLE IF NOT EXISTS `chat_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `session_id` varchar(64) NOT NULL COMMENT '会话ID',
  `user_message` text NOT NULL COMMENT '用户消息',
  `assistant_response` text NOT NULL COMMENT '助手回复',
  `ai_model` varchar(50) DEFAULT NULL COMMENT 'AI模型',
  `response_time` float DEFAULT NULL COMMENT '响应时间',
  `knowledge_used` varchar(200) DEFAULT NULL COMMENT '使用的知识库',
  `user_satisfaction` int DEFAULT NULL COMMENT '用户满意度(1-5)',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_session_id` (`session_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_ai_model` (`ai_model`),
  KEY `idx_user_satisfaction` (`user_satisfaction`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='聊天日志表';

-- 插入初始配置数据
INSERT INTO `system_configs` (`config_key`, `config_value`, `description`) VALUES
('system_name', '微信智能客服系统', '系统名称'),
('system_version', '1.0.0', '系统版本'),
('ai_model', 'hunyuan-pro', '默认AI模型'),
('chat_timeout', '300', '对话超时时间(秒)'),
('max_history_messages', '10', '最大历史消息数'),
('welcome_message', '您好！我是智能客服助手，请问有什么可以帮您？', '欢迎语'),
('offline_message', '客服暂时不在线，请留言或稍后联系。', '离线回复'),
('wechat_app_id', '', '微信公众号APP ID'),
('wechat_app_secret', '', '微信公众号APP Secret'),
('openai_api_key', '', 'OpenAI API密钥'),
('tencent_secret_id', '', '腾讯云Secret ID'),
('tencent_secret_key', '', '腾讯云Secret Key');

-- 插入示例用户
INSERT INTO `users` (`openid`, `nickname`, `avatar`, `gender`, `city`, `created_at`) VALUES
('oXwY25Q-xxxxxxxxxxxxxx', '微信用户', 'https://thirdwx.qlogo.cn/xxxx', 1, '北京', NOW());

-- 插入示例知识库数据
INSERT INTO `knowledge_base` (`category`, `title`, `content`, `keywords`, `priority`, `created_by`) VALUES
('产品介绍', '智能客服系统介绍', '本系统是基于AI技术的智能客服解决方案，支持微信接入、自动问答、知识库管理等功能。', '客服,AI,智能,系统', 10, '系统'),
('使用指南', '��何开始使用', '1. 关注微信公众号\n2. 发送消息即可开始对话\n3. 输入"帮助"查看使用说明', '使用,开始,帮助', 5, '系统'),
('问题解决', '常见登录问题', 'Q: 无法登录怎么办？\nA: 请检查网络连接，或联系管理员重置密码。\nQ: 忘记密码怎么办？\nA: 通过手机号验证码重置密码。', '登录,密码,忘记', 8, '系统');

-- 插入示例FAQ数据
INSERT INTO `faqs` (`question`, `answer`, `category`, `tags`) VALUES
('客服工作时间是？', '我们的智能客服7x24小时在线服务，人工客服工作时间是周一至周五9:00-18:00。', '服务时间', '工作时间,客服'),
('如何联系人工客服？', '在对话中输入"人工客服"或"转人工"，系统将为您转接。', '人工客服', '人工,转接,联系'),
('系统支持哪些功能？', '支持智能问答、问题查询、订单跟踪、投诉建议等功能。', '功能说明', '功能,支持,问答'),
('数据安全如何保障？', '我们采用多重加密技术，严格遵循数据保护法规，确保用户数据安全。', '数据安全', '安全,隐私,数据');

-- 重置外键检查
SET FOREIGN_KEY_CHECKS = 1;

-- 创建存储过程：统计每日对话数据
DELIMITER $$
CREATE PROCEDURE `sp_daily_conversation_stats`(
    IN p_date DATE
)
BEGIN
    SELECT 
        DATE(created_at) AS date,
        COUNT(*) AS total_conversations,
        SUM(message_count) AS total_messages,
        COUNT(DISTINCT user_id) AS unique_users,
        AVG(message_count) AS avg_messages_per_conversation
    FROM conversations
    WHERE DATE(created_at) = p_date
    GROUP BY DATE(created_at);
END$$
DELIMITER ;

-- 创建视图：用户活跃度视图
CREATE VIEW `v_user_activity` AS
SELECT 
    u.id,
    u.nickname,
    u.avatar,
    COUNT(c.id) AS conversation_count,
    MAX(c.last_message_time) AS last_active_time,
    SUM(c.message_count) AS total_messages
FROM users u
LEFT JOIN conversations c ON u.id = c.user_id
GROUP BY u.id, u.nickname, u.avatar;

-- 创建索引优化查询性能
CREATE INDEX idx_knowledge_active ON knowledge_base(category, is_active);
CREATE INDEX idx_faq_active ON faqs(category, is_active);
CREATE INDEX idx_messages_conversation_time ON messages(conversation_id, created_at);
CREATE INDEX idx_chat_logs_time_model ON chat_logs(created_at, ai_model);

-- 添加注释
ALTER TABLE `users` COMMENT = '微信用户信息表';
ALTER TABLE `conversations` COMMENT = '用户对话记录表';
ALTER TABLE `messages` COMMENT = '对话消息内容表';
ALTER TABLE `knowledge_base` COMMENT = '智能客服知识库表';
ALTER TABLE `faqs` COMMENT = '常见问题解答表';
ALTER TABLE `system_configs` COMMENT = '系统配置表';
ALTER TABLE `chat_logs` COMMENT = '聊天日志分析表';

COMMIT;