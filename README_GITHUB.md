# 微信智能客服系统

> 基于AI Agent架构的全栈智能客服解决方案

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)](https://flask.palletsprojects.com/)
[![Vue](https://img.shields.io/badge/Vue-3.0+-brightgreen.svg)](https://vuejs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📌 项目简介

这是一个**基于AI驱动的智能客服系统**，集成DeepSeek大语言模型和Hugging Face真实客服数据集，实现7×24小时智能自动应答。

### 核心特性

- 🤖 **AI智能对话**：集成DeepSeek大模型，自然语言理解
- 📚 **知识库管理**：灵活的内容组织和智能检索
- ❓ **FAQ系统**：53条真实客服场景FAQ
- 🔄 **三层容错机制**：AI → 知识库 → FAQ，确保100%响应
- 💬 **上下文记忆**：支持多轮对话，保持对话连贯性
- 📱 **微信接入**：支持微信公众号实时消息处理
- 📊 **数据统计**：实时监控系统运行状态

## 🏗️ 技术架构

```
┌─────────────────────────────────────────┐
│           用户输入问题                    │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│   第一层：DeepSeek AI 智能理解          │
│   • 语义理解和意图识别                   │
│   • 上下文感知（10轮对话记忆）           │
└─────────────────────────────────────────┘
            ↓ (AI失败或超时)
┌─────────────────────────────────────────┐
│   第二层：知识库语义搜索                 │
│   • 关键词匹配 + 优先级排序              │
└─────────────────────────────────────────┘
            ↓ (无匹配结果)
┌─────────────────────────────────────────┐
│   第三层：FAQ标签匹配                    │
│   • 53条常见问题库 + 智能兜底            │
└─────────────────────────────────────────┘
```

### 技术栈

**后端：**
- Python 3.8+
- Flask 2.3+
- DeepSeek API
- Hugging Face Datasets

**前端：**
- Vue 3
- Element Plus
- Axios

**数据：**
- SQLite / MySQL
- Hugging Face `ai-training-datasets/customer-service`

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

复制环境变量示例文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加你的API密钥：

```bash
# ==================== AI配置 ====================
# 必填：DeepSeek API密钥
AI_API_KEY=your_deepseek_api_key_here
AI_API_URL=https://api.deepseek.com/v1/chat/completions
AI_MODEL=deepseek-chat

# ==================== 微信配置（可选）====================
WECHAT_APP_ID=your-wechat-app-id
WECHAT_APP_SECRET=your-wechat-app-secret
WECHAT_TOKEN=your-wechat-token
```

**获取DeepSeek API密钥：**
1. 访问 [DeepSeek开放平台](https://platform.deepseek.com/)
2. 注册账号并登录
3. 在"API密钥"页面创建新密钥
4. 复制密钥到 `.env` 文件中

### 4. 启动服务

```bash
python app_final.py
```

### 5. 访问系统

- 🌐 **Web界面**：http://localhost:5000
- ✅ **健康检查**：http://localhost:5000/health
- 📊 **统计信息**：http://localhost:5000/api/admin/stats

## 📖 使用文档

详细的使用说明请参考：

- [使用说明文档](./使用说明文档.md) - 完整的功能使用指南
- [快速开始](./QUICK_START.md) - 快速上手指南
- [给HR的项目介绍](./给HR的项目介绍.md) - 项目详细介绍
- [API接口文档](#api-接口) - RESTful API说明

## 🔌 API 接口

### 发送消息

```bash
POST /api/chat/send
Content-Type: application/json

{
  "message": "我的订单没收到",
  "session_id": "user_123"
}
```

### 获取对话历史

```bash
GET /api/chat/history/:session_id
```

### 查询FAQ列表

```bash
GET /api/faq/list
```

### 搜索知识库

```bash
GET /api/knowledge/search?q=关键词
```

### 获取统计信息

```bash
GET /api/admin/stats
```

完整API文档请参考 [使用说明文档](./使用说明文档.md#api接口文档)

## 📊 项目数据

| 指标 | 数值 |
|------|------|
| FAQ总数 | 53条 |
| 知识库文档 | 3篇 |
| 平均响应时间 | 2.87秒 |
| 支持语言 | 中英文 |
| 数据来源 | Hugging Face真实数据集 |

## 🐳 Docker 部署

### 使用Docker Compose

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 手动构建

```bash
# 构建镜像
docker build -t wechat-customer-service .

# 运行容器
docker run -d -p 5000:5000 \
  -e AI_API_KEY=your_api_key \
  wechat-customer-service
```

## 📁 项目结构

```
kf/
├── backend/                    # 后端代码
│   ├── app_final.py           # 主应用（AI+数据集集成）
│   ├── models.py              # 数据模型
│   ├── requirements.txt       # Python依赖
│   ├── .env.example           # 环境变量示例
│   ├── dataset_import.json    # Hugging Face数据集
│   ├── load_dataset.py        # 数据集加载脚本
│   ├── routes/                # API路由
│   │   ├── chat.py           # 聊天接口
│   │   ├── knowledge.py      # 知识库接口
│   │   ├── admin.py          # 管理接口
│   │   └── wechat.py         # 微信接入
│   ├── services/              # 业务逻辑
│   │   ├── ai_service.py     # AI服务
│   │   ├── knowledge_service.py
│   │   └── wechat_service.py
│   └── static/                # 静态文件
│       └── index.html        # Web聊天界面
├── frontend/                   # 前端代码（Vue 3）
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   └── App.vue
│   └── package.json
├── docker/                     # Docker配置
│   ├── Dockerfile
│   └── nginx.conf
├── scripts/                    # 启动脚本
│   ├── start.bat             # Windows启动
│   └── start.sh              # Linux/macOS启动
├── docker-compose.yml          # Docker Compose配置
├── .gitignore                  # Git忽略文件
└── README.md                   # 本文件
```

## ⚙️ 配置说明

### 环境变量

所有配置项在 `.env` 文件中：

```bash
# AI配置（必填）
AI_API_KEY=your_deepseek_api_key_here
AI_API_URL=https://api.deepseek.com/v1/chat/completions
AI_MODEL=deepseek-chat
AI_TIMEOUT=30

# 微信配置（可选）
WECHAT_APP_ID=your_app_id
WECHAT_APP_SECRET=your_secret
WECHAT_TOKEN=your_token

# 服务器配置
HOST=0.0.0.0
PORT=5000
DEBUG=True
```

### AI模型参数

在 `app_final.py` 中可调整：

```python
payload = {
    "model": AI_MODEL,
    "messages": messages,
    "temperature": 0.7,      # 创造性 (0.0-2.0)
    "max_tokens": 800,       # 最大输出长度
    "stream": False          # 是否流式输出
}
```

## 🔧 开发指南

### 添加新的知识库

编辑 `backend/app_final.py`：

```python
knowledge_base = [
    {
        'id': 4,
        'category': '产品功能',
        'title': '新功能介绍',
        'content': '详细内容...',
        'keywords': '关键词1,关键词2',
        'priority': 9,
        'hit_count': 0
    }
]
```

### 添加新的FAQ

```python
base_faqs = [
    {
        'id': 4,
        'question': '新问题？',
        'answer': '答案...',
        'category': '分类',
        'tags': '标签1,标签2',
        'hit_count': 0
    }
]
```

### 导入更多数据集

```bash
# 修改 load_dataset.py 中的数据集名称
python load_dataset.py
```

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📝 更新日志

### v1.0.0 (2024-06-24)

**新增功能：**
- ✅ 集成DeepSeek AI大语言模型
- ✅ 实现三层智能决策架构
- ✅ 加载Hugging Face客服数据集（50条FAQ）
- ✅ Web聊天界面
- ✅ RESTful API
- ✅ 对话上下文管理
- ✅ 实时数据统计

**技术特性：**
- 平均响应时间：2.87秒
- FAQ总数：53条
- 知识库：3篇文档
- 支持中英文双语

## ⚠️ 安全提醒

**重要：请勿在代码中硬编码API密钥！**

- ✅ 使用 `.env` 文件存储敏感信息
- ✅ 确保 `.env` 在 `.gitignore` 中
- ✅ 使用环境变量读取配置
- ❌ 不要将 `.env` 文件提交到Git
- ❌ 不要在公开代码中暴露API密钥

## ❓ 常见问题

### Q: 如何获取DeepSeek API密钥？
访问 [DeepSeek开放平台](https://platform.deepseek.com/) 注册并创建API密钥。

### Q: 可以使用其他AI模型吗？
可以！修改 `.env` 中的 `AI_API_URL` 和 `AI_MODEL`，确保API接口兼容OpenAI格式。

### Q: 如何部署到生产环境？
建议使用Docker部署，并配置Nginx反向代理。详见 [使用说明文档](./使用说明文档.md#q6-如何部署到生产环境)

### Q: 数据会永久保存吗？
当前版本使用内存存储，重启后丢失。如需持久化，请参考文档配置数据库。

## 📞 联系方式

- 📧 Email: your-email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/your-username/your-repo/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/your-username/your-repo/discussions)

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [DeepSeek](https://platform.deepseek.com/) - AI模型支持
- [Hugging Face](https://huggingface.co/) - 数据集支持
- [Flask](https://flask.palletsprojects.com/) - Web框架
- [Vue.js](https://vuejs.org/) - 前端框架

---

**⭐ 如果这个项目对您有帮助，请给一个Star！**

---

*最后更新：2024年6月24日*
